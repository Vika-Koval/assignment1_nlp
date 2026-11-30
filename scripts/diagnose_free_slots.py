"""Bounded, opt-in slot diagnostic. Never run as part of full evaluation."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import re
import shlex
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.llm import Settings, OpenRouterClient, LLMError, strict_json, validate_schema, http_transport
from src.slot_extractor import extract, SCHEMA
from src.contracts import prompt_info
from evals.common import component_input

MODEL='nvidia/nemotron-3.5-super-vl:free'
IDS=['slot-dev-clinc-804','slot-dev-synthetic-5-PL','slot-dev-hr-40']
KEYLINE=re.compile(r'^\s*(?:#\s*)?(?:export\s+)?OPENROUTER_API_KEY\s*=')
CONFIG={'OPENROUTER_MODEL':MODEL,'OPENROUTER_REASONING':'off','OPENROUTER_MAX_TOKENS':'2048',
        'OPENROUTER_TIMEOUT_SECONDS':'60','OPENROUTER_MAX_RETRIES':'0','LLM_TRACE_PATH':''}

def save(folder: Path,name: str,value: object)->None:
    (folder/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')

def credentials()->tuple[list[str],list[tuple[str,int]]]:
    lines=(ROOT/'.env').read_text().splitlines(keepends=True)
    found=[]
    for i,line in enumerate(lines):
        if not KEYLINE.match(line):continue
        try:tokens=shlex.split(line.split('=',1)[1],comments=True)
        except ValueError:continue
        if len(tokens)==1 and tokens[0] and all(tokens[0]!=key for key,_ in found):found.append((tokens[0],i))
    return lines,found

def get(path: str,key: str|None=None)->tuple[dict|None,dict]:
    headers={'Authorization':'Bearer '+key} if key else {}
    try:
        with urlopen(Request('https://openrouter.ai/api/v1/'+path,headers=headers),timeout=60) as response:
            data=json.load(response)
        return data,{'http_status':200}
    except HTTPError as error:
        meta={'http_status':error.code,'retry_after':error.headers.get('Retry-After') if error.headers else None}
        error.close();return None,meta
    except (URLError,TimeoutError,OSError,ValueError):return None,{'error':'read_only_request_failed'}

def quota(data: dict)->dict:
    raw=data.get('data',{})
    q=raw.get('free_model_daily_requests',data.get('free_model_daily_requests'))
    result={'valid':True,'free_model_daily_requests':None,'confirmed_remaining':None,
            'key_spending_limit_remaining':raw.get('limit_remaining'),
            'is_free_tier':raw.get('is_free_tier'),'expires_at':raw.get('expires_at')}
    if isinstance(q,dict):
        result['free_model_daily_requests']={k:q[k] for k in ['used','limit','remaining','resets_at','reset_at'] if k in q}
        remaining=q.get('remaining')
        if type(remaining) in [int,float] and remaining>=0:result['confirmed_remaining']=remaining
        elif all(type(q.get(k)) in [int,float] for k in ['used','limit']) and q['limit']>=0:
            result['confirmed_remaining']=max(0,q['limit']-q['used']);result['remaining_calculated_from_used_limit']=True
    return result

def preflight(folder: Path)->None:
    if (folder/'results.json').exists():raise SystemExit('Run already recorded; refusing credential reselection or another batch.')
    envlines,keys=credentials()
    original_lines=envlines.copy()
    result={'model':MODEL,'timestamp':datetime.now(timezone.utc).isoformat(),'generation_requests':0,
            'environment_key_present':bool(os.environ.get('OPENROUTER_API_KEY')),'keys':[],
            'selected_key':None,'endpoint':{},'stop_reason':None}
    for index,(key,line) in enumerate(keys,1):
        raw,meta=get('key',key)
        record={'alias':f'key_{index}',**meta}
        record.update(quota(raw) if raw else {'valid':False if meta.get('http_status') in [401,403] else None,'confirmed_remaining':None})
        result['keys'].append(record)
        if meta.get('http_status')==429:
            result['stop_reason']='read_only_rate_limited';break
    if not result['stop_reason']:
        model,meta=get('models/nvidia/nemotron-3.5-super-vl:free/endpoints')
        result['endpoint_read']=meta
        compatible=[]
        if model:
            info=model.get('data',{})
            result['endpoint']['id']=info.get('id')
            endpoints=[]
            for e in info.get('endpoints',[]):
                price=e.get('pricing',{})
                try:zero=all(Decimal(str(price[k]))==0 for k in ['prompt','completion']) and all(Decimal(str(v))==0 for k,v in price.items() if k!='discount' and v is not None)
                except (KeyError,InvalidOperation):zero=False
                supported=set(e.get('supported_parameters',[]))
                good=zero and {'response_format','structured_outputs','reasoning','max_tokens','temperature'}<=supported and e.get('status')==0
                clean={k:e[k] for k in ['name','provider_name','tag','status','supported_parameters','pricing'] if k in e}
                clean.update(zero_priced=zero,compatible=good);endpoints.append(clean)
                if good:compatible.append(e.get('tag') or e.get('provider_name'))
            result['endpoint']['endpoints']=endpoints
            result['endpoint']['compatible_zero_price_endpoints']=compatible
        if not compatible:result['stop_reason']='free_endpoint_compatibility_or_zero_price_unconfirmed'
    candidates=[r for r in result['keys'] if r.get('valid') and r.get('confirmed_remaining') is not None and r['confirmed_remaining']>=3]
    if not result['stop_reason'] and not candidates:
        result['stop_reason']='no_confirmed_three_request_free_quota'
    if not result['stop_reason']:
        result['selected_key']=candidates[0]['alias']
        selected_index=int(candidates[0]['alias'].split('_')[1])-1
        selected,selected_line=keys[selected_index]
        # No change to model or classifier settings in .env. Preserve all key values.
        for i,line in enumerate(envlines):
            if KEYLINE.match(line):
                uncommented=re.sub(r'^(\s*)#\s*',r'\1',line,count=1)
                envlines[i]=uncommented if i==selected_line else '# '+uncommented
        assert sum(bool(re.match(r'^\s*(?:export\s+)?OPENROUTER_API_KEY\s*=',x)) for x in envlines)==1
        current=credentials()[0]
        if current!=original_lines:raise RuntimeError('Environment file changed concurrently')
        (ROOT/'.env').write_text(''.join(envlines))
        result['env_active_key_selected']=True
        result['diagnostic_process_forces_selected_key']=True
    save(folder,'preflight.json',result)
    print(json.dumps(result,indent=2))


def generate(folder: Path)->None:
    pre=json.loads((folder/'preflight.json').read_text())
    destination=folder/'results.json'
    if destination.exists():raise SystemExit('Run already recorded; refusing another generation batch.')
    rows={r['id']:r for r in map(json.loads,(ROOT/'data/eval/slot_extractor/dev.jsonl').read_text().splitlines()) if r['id'] in IDS}
    result={'model':MODEL,'prompt':prompt_info('slot_extractor'),'max_generation_requests':3,
            'generation_requests':0,'selected_key':pre.get('selected_key'),'config':CONFIG,
            'status':'not_run','stop_reason':pre.get('stop_reason'),'metrics':None,'cases':[]}
    if pre.get('stop_reason') or not pre.get('selected_key'):
        for case in IDS:result['cases'].append({'id':case,'status':'not_run','finish_reason':None,'json_valid':None,'schema_valid':None,'token_usage':None,'expected':expected(rows[case]),'received':None,'differences':None})
        save(folder,'results.json',result);print('No confirmed quota or endpoint compatibility; zero generations.');return
    _,keys=credentials()
    key=keys[int(pre['selected_key'].split('_')[1])-1][0]
    settings=Settings.from_env(environ={**os.environ,**CONFIG,'OPENROUTER_API_KEY':key})
    assert settings.api_key==key and settings.reasoning=='off' and settings.model.endswith(':free') and settings.max_retries==0
    result['status']='running'
    capture={}
    def transport(request,timeout):
        body=json.loads(request.data)
        assert body['model']==MODEL and body['reasoning']=={'enabled':False} and body['max_tokens']==2048 and timeout==60
        assert body['response_format']['json_schema']['strict'] is True and body['provider']['require_parameters'] is True
        assert not any(k in body for k in ['plugins','models','tools'])
        # Pin only a confirmed free provider: no fallback to another model/provider.
        body['provider']['order']=[pre['endpoint']['compatible_zero_price_endpoints'][0]]
        body['provider']['allow_fallbacks']=False
        request.data=json.dumps(body).encode()
        result['generation_requests']+=1
        assert result['generation_requests']<=3
        save(folder,'results.json',result) # Persist count before network I/O; never replay this batch.
        try:response=http_transport(request,timeout)
        except HTTPError as error:
            capture['http_status']=error.code;capture['retry_after']=error.headers.get('Retry-After') if error.headers else None
            raise
        capture['provider']=response.get('provider')
        capture['model']=response.get('model')
        capture['usage']=response.get('usage')
        choices=response.get('choices') or []
        if choices:
            capture['finish_reason']=choices[0].get('finish_reason')
            text=choices[0].get('message',{}).get('content')
            try:
                parsed=strict_json(text);capture['json_valid']=True
                try:validate_schema(parsed,SCHEMA);capture['schema_valid']=True
                except LLMError:capture['schema_valid']=False
                capture['parsed']=parsed
            except LLMError:capture['json_valid']=False;capture['schema_valid']=False
        return response
    client=OpenRouterClient(settings,transport)
    for case in IDS:
        item={'id':case,'status':'not_run','finish_reason':None,'json_valid':None,'schema_valid':None,'token_usage':None,'received':None,'differences':None}
        if result['stop_reason']:
            item['expected']=expected(rows[case]);result['cases'].append(item);continue
        capture.clear()
        try:
            # Explicitly allowlisted input only. Gold is accessed for comparison AFTER response.
            output=extract(client=client,**component_input(rows[case],'slot_extractor'))
            item.update(status='ok',received=output.to_dict())
        except LLMError as error:
            item.update(status='error',error={'code':error.code,'message':str(error).replace(key,'[REDACTED]')})
            result['stop_reason']=error.code
        item.update(finish_reason=capture.get('finish_reason'),json_valid=capture.get('json_valid'),schema_valid=capture.get('schema_valid'),token_usage=capture.get('usage'),provider=capture.get('provider'),response_model=capture.get('model'),retry_after=capture.get('retry_after'))
        item['response_object']=capture.get('parsed')
        item['expected']=expected(rows[case])
        if item['received']:
            item['differences']={k:{'expected':v,'received':item['received'].get(k)} for k,v in item['expected'].items() if (set(v)!=set(item['received'].get(k,[])) if isinstance(v,list) else v!=item['received'].get(k))}
        result['cases'].append(item);save(folder,'results.json',result)
        print(case+': '+item['status'],flush=True)
    result['status']='stopped' if result['stop_reason'] else 'completed'
    save(folder,'results.json',result)


def expected(row: dict)->dict:
    return {'slots':row['gold_slots'],'missing_fields':row['missing_fields'],'ambiguous_fields':row['ambiguous_fields'],'validation_errors':row['validation_errors']}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['preflight','generate']);parser.add_argument('--folder',type=Path,required=True)
    args=parser.parse_args();args.folder.mkdir(parents=True,exist_ok=True)
    try:
        (preflight if args.phase=='preflight' else generate)(args.folder)
    except Exception as error:
        # No exception object, env content, request headers or credentials are printed.
        print('Diagnostic stopped safely: '+type(error).__name__);raise SystemExit(1)
