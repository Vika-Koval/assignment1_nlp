"""Explicit one-shot known-429 resume. Historical v2 transport/code stays unchanged."""
from __future__ import annotations
import hashlib,json,time,uuid
from datetime import timezone
from email.utils import parsedate_to_datetime
from decimal import Decimal
from urllib.error import HTTPError,URLError
from .runtime_clients import (RuntimeBlocked,manifest,active_key,readiness)
from .llm import ROOT,Settings,OpenRouterClient,ToolCallingClient,http_transport
from .demo_store import atomic


def latest_ledger(root: dict) -> dict:
    return root['retry_branches'][-1]['ledger'] if root.get('retry_branches') else root


def retry_after(headers,now: float) -> dict:
    value=headers.get('Retry-After') if headers else None
    if value is None:return {'retry_after_present':False}
    try:
        if str(value).isdigit():deadline=now+int(value)
        else:
            date=parsedate_to_datetime(str(value))
            if date.tzinfo is None:raise ValueError()
            deadline=date.timestamp()
        return {'retry_after_present':True,'retry_not_before':deadline}
    except (ValueError,TypeError,OverflowError):
        return {'retry_after_present':True,'retry_after_invalid':True}


class ResumeGrant:
    """A persisted explicit click/CLI action,scoped to one logical turn;never a loop."""
    def __init__(self,path,scope,action_id):
        self.path=path;self.scope=scope;self.action_id=action_id
    def claim(self,previous_id):
        record=json.loads(self.path.read_text()) if self.path.exists() else {'scope':self.scope,'action_id':self.action_id}
        if record['scope']!=self.scope or record['action_id']!=self.action_id:
            raise RuntimeBlocked('resume_scope','Resume action belongs to a different turn.')
        if record.get('claimed'):raise RuntimeBlocked('resume_attempt_spent','This explicit Resume already granted its one additional attempt.')
        record.update(claimed=True,previous_attempt_id=previous_id,claimed_at=time.time());atomic(self.path,record)


class RuntimeClientsV3:
    def __init__(self,spec=None,grant: ResumeGrant|None=None):
        self.spec=manifest(ROOT/'config/runtime_manifest_v3.json') if spec is None else spec
        self.grant=grant;self._last_send=0.
    def client(self,component,root,save,budget=None):
        conf=self.spec['components'][component]
        if conf['max_retries']!=0:raise RuntimeBlocked('unsupported_retry_config','Explicit-resume runtime requires zero automatic retries.')
        key=active_key();settings=Settings(api_key=key,model=conf['model'],timeout=conf['timeout'],max_retries=0,max_tokens=conf['max_tokens'],reasoning=conf['reasoning'])
        def checked(raw):
            if raw.get('model')!=conf['model'] or raw.get('provider')!=conf['expected_provider'] or Decimal(str(raw.get('usage',{}).get('cost',0) or 0))!=0:
                raise RuntimeBlocked('unexpected_route','Saved/received response violates pinned free model/provider contract.')
            return raw
        def transport(request,timeout):
            current=latest_ledger(root)
            if current.get('status')=='route_rejected':raise RuntimeBlocked('unexpected_route','Previous model route was rejected.')
            if current.get('raw_response') is not None:return checked(current['raw_response'])
            old=current.get('attempts',[]);previous=None
            if old:
                previous=old[-1]
                known429=(current.get('status')=='api_error' and previous.get('status')=='api_error' and previous.get('http_status')==429)
                evidence=any(current.get(k) for k in ['tool_calls','response','response_received']) or any(a.get('tool_calls') or a.get('response_received') or a.get('raw_response') for a in old)
                if not known429 or evidence:raise RuntimeBlocked('prior_attempt_blocked','No retry for responses,tool calls,timeout or unknown network outcome.')
                if self.grant is None:raise RuntimeBlocked('explicit_resume_required','Known429 requires a new explicit Resume action.')
                if previous.get('retry_after_invalid'):raise RuntimeBlocked('retry_after_unverified','Cannot verify Retry-After;no dispatch.')
                if time.time()<previous.get('retry_not_before',0):raise RuntimeBlocked('retry_after_pending','Retry-After has not elapsed;no waiting loop.')
            pre=readiness(component,key,self.spec)
            if budget is not None and budget['used']>=budget['limit']:raise RuntimeBlocked('smoke_budget','Request budget exhausted.')
            previous_id=None
            if previous is not None:
                previous_id=previous.get('attempt_id')
                if previous_id is None:
                    previous_id='legacy-'+hashlib.sha256(json.dumps(previous,sort_keys=True).encode()).hexdigest()[:32]
                    previous['attempt_id']=previous_id
                self.grant.claim(previous_id)
                branch={'attempt_id':uuid.uuid4().hex,'previous_attempt_id':previous_id,'resume_action_id':self.grant.action_id,'ledger':{}}
                root.setdefault('retry_branches',[]).append(branch);current=branch['ledger'];save()
            body=json.loads(request.data);body['provider']=conf['provider']
            assert body['model']==conf['model'] and body['temperature']==0 and body['max_tokens']==conf['max_tokens'] and timeout==conf['timeout']
            if conf['reasoning']=='off':assert body['reasoning']=={'enabled':False}
            request.data=json.dumps(body).encode()
            time.sleep(max(0,3.2-(time.monotonic()-self._last_send)));self._last_send=time.monotonic()
            attempt_id=root['retry_branches'][-1]['attempt_id'] if previous is not None else uuid.uuid4().hex
            attempt={'attempt_id':attempt_id,'previous_attempt_id':previous_id,'resume_action_id':self.grant.action_id if previous is not None else None,'started_at':time.time(),'status':'in_flight','readiness':pre,'request_hash':hashlib.sha256(request.data).hexdigest()}
            current.setdefault('attempts',[]).append(attempt);current['status']='in_flight'
            if budget is not None:budget['used']+=1
            save()
            if budget is not None and hasattr(budget,'checkpoint'):budget.checkpoint()
            try:raw=http_transport(request,timeout)
            except HTTPError as error:
                attempt.update(status='api_error',http_status=error.code,finished_at=time.time())
                if error.code==429:attempt.update(retry_after(error.headers,time.time()))
                current['status']='api_error';save();raise
            except (URLError,TimeoutError,OSError):
                attempt.update(status='unknown_outcome',finished_at=time.time());current['status']='unknown_outcome';save()
                raise RuntimeBlocked('network_unknown_outcome','Network outcome unknown;explicit known429 retry does not apply.') from None
            attempt.update(status='received',finished_at=time.time(),model=raw.get('model'),provider=raw.get('provider'),usage=raw.get('usage'))
            current.update(status='received',raw_response=raw);save()
            try:return checked(raw)
            except RuntimeBlocked:current['status']='route_rejected';save();raise
        cls=ToolCallingClient if component=='leave_agent' else OpenRouterClient
        return cls(settings,transport=transport)
