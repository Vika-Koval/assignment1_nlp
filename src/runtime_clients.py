"""Pinned per-component clients; official read-only readiness, no model fallback."""
from __future__ import annotations
import hashlib,json,time
from decimal import Decimal
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from .llm import (ROOT,Settings,OpenRouterClient,ToolCallingClient,LLMError,
                  load_settings,http_transport)

class RequestBudget(dict):
    def __init__(self,values,checkpoint):
        super().__init__(values);self.checkpoint=checkpoint

class RuntimeBlocked(LLMError):
    pass

def manifest(path: Path|None=None) -> dict:
    if path is None:
        selection=ROOT/'config/runtime_selection.json'
        path=ROOT/json.loads(selection.read_text())['manifest'] if selection.exists() else ROOT/'config/runtime_manifest.json'
    path=path.resolve()
    if not path.is_relative_to((ROOT/'config').resolve()) or path.suffix!='.json':raise RuntimeBlocked('invalid_manifest','Runtime manifest must be a config JSON file.')
    spec=json.loads(path.read_text())
    for path,digest in spec['hashes'].items():
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise RuntimeBlocked('runtime_hash_mismatch','Pinned runtime file changed: '+path)
    return spec

def active_key() -> str:
    # Deliberate fresh .env read: stale inherited OPENROUTER_API_KEY cannot win.
    values=load_settings(ROOT/'.env',{})
    key=values.get('OPENROUTER_API_KEY','').strip()
    if not key:raise RuntimeBlocked('missing_key','No active API key in .env.')
    return key

def read_api(path: str,key: str|None=None) -> dict:
    headers={'Authorization':'Bearer '+key} if key else {}
    try:
        with urlopen(Request('https://openrouter.ai/api/v1/'+path,headers=headers),timeout=15) as response:
            return json.load(response)
    except HTTPError as e:
        raise RuntimeBlocked('read_http_'+str(e.code),'Official endpoint metadata/quota is unavailable.') from None
    except (URLError,TimeoutError,OSError,ValueError):
        raise RuntimeBlocked('read_unavailable','Cannot read official endpoint metadata/quota.') from None

def readiness(component: str,key: str,spec: dict) -> dict:
    conf=spec['components'][component]
    endpoints=read_api('models/'+conf['model']+'/endpoints').get('data',{}).get('endpoints',[])
    required={'max_tokens','temperature','structured_outputs','response_format'}
    if conf['reasoning']!='auto':required.add('reasoning')
    if component=='leave_agent':required|={'tools','tool_choice'}
    matches=[]
    for e in endpoints:
        prices=e.get('pricing',{})
        zero=all(Decimal(str(prices.get(k,-1)))==0 for k in ['prompt','completion']) and all(Decimal(str(v))==0 for k,v in prices.items() if k!='discount' and v is not None)
        if e.get('tag') in conf['provider']['order'] and e.get('status')==0 and zero and required<=set(e.get('supported_parameters',[])):
            matches.append({k:e.get(k) for k in ['tag','provider_name','status','pricing','supported_parameters']})
    if not matches:
        statuses=[{'tag':e.get('tag'),'status':e.get('status')} for e in endpoints if e.get('tag') in conf['provider']['order']]
        raise RuntimeBlocked('endpoint_unavailable',conf['model']+' pinned endpoint unavailable/incompatible: '+json.dumps(statuses))
    quota_raw=read_api('key',key)
    raw=quota_raw.get('data',{})
    free=raw.get('free_model_daily_requests',quota_raw.get('free_model_daily_requests'))
    remaining=free.get('remaining') if isinstance(free,dict) else None
    if type(remaining) not in (int,float) or remaining<1:
        raise RuntimeBlocked('quota_unknown_or_zero','Confirmed free request quota is unavailable or exhausted.')
    return {'endpoint':matches,'free_model_daily_requests':free}

class RuntimeClients:
    def __init__(self,spec: dict|None=None) -> None:
        self.spec=manifest() if spec is None else spec
        self._last_send=0.

    def client(self,component: str,ledger: dict,save,budget: dict|None=None):
        conf=self.spec['components'][component]
        key=active_key()
        settings=Settings(api_key=key,model=conf['model'],timeout=conf['timeout'],
                          max_retries=conf['max_retries'],max_tokens=conf['max_tokens'],reasoning=conf['reasoning'])
        attempts_this_process=0
        def transport(request,timeout):
            nonlocal attempts_this_process
            if ledger.get('status')=='route_rejected':raise RuntimeBlocked('unexpected_route','Saved response used an unapproved route.')
            if ledger.get('raw_response'):
                cached=ledger['raw_response']
                if cached.get('model')!=conf['model'] or cached.get('provider')!=conf['expected_provider'] or Decimal(str(cached.get('usage',{}).get('cost',0) or 0))!=0:
                    raise RuntimeBlocked('unexpected_route','Saved response violates pinned model/provider/free contract.')
                return cached
            if ledger.get('status') in ('in_flight','received') or (ledger.get('attempts') and not attempts_this_process):
                raise RuntimeBlocked('prior_attempt_blocked','Prior API attempt cannot be automatically repeated.')
            pre=readiness(component,key,self.spec)
            if budget is not None and budget['used']>=budget['limit']:
                raise RuntimeBlocked('smoke_budget','Smoke request budget exhausted.')
            body=json.loads(request.data)
            body['provider']=conf['provider']
            assert body['model']==conf['model'] and body['temperature']==0 and body['max_tokens']==conf['max_tokens']
            if conf['reasoning']=='off':assert body['reasoning']=={'enabled':False}
            request.data=json.dumps(body).encode()
            time.sleep(max(0,3.2-(time.monotonic()-self._last_send)));self._last_send=time.monotonic()
            attempts_this_process+=1
            entry={'started_at':time.time(),'status':'in_flight','readiness':pre,'request_hash':hashlib.sha256(request.data).hexdigest()}
            ledger.setdefault('attempts',[]).append(entry);ledger['status']='in_flight'
            if budget is not None:budget['used']+=1
            save()
            if budget is not None and hasattr(budget,'checkpoint'):budget.checkpoint()
            try:response=http_transport(request,timeout)
            except HTTPError as e:
                entry.update(status='api_error',http_status=e.code,finished_at=time.time())
                ledger['status']='api_error';save();raise
            except (URLError,TimeoutError,OSError):
                entry.update(status='unknown_outcome',finished_at=time.time());save()
                raise RuntimeBlocked('network_unknown_outcome','API outcome unknown; no automatic replay.') from None
            entry.update(status='received',finished_at=time.time(),model=response.get('model'),provider=response.get('provider'),usage=response.get('usage'))
            ledger.update(raw_response=response,status='received');save()
            if response.get('model')!=conf['model'] or response.get('provider')!=conf['expected_provider'] or Decimal(str(response.get('usage',{}).get('cost',0) or 0))!=0:
                ledger['status']='route_rejected';save()
                raise RuntimeBlocked('unexpected_route','Returned model/provider/free cost differs from pinned runtime.')
            return response
        cls=ToolCallingClient if component=='leave_agent' else OpenRouterClient
        return cls(settings,transport=transport)
