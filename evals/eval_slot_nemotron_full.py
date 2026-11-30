"""One checkpointed, free-only dev run. Refuses to replay an existing run."""
from __future__ import annotations
import hashlib
import io
import json
import os
import re
import sys
import time
from datetime import datetime,timezone,timedelta
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.llm import Settings,OpenRouterClient,LLMError,ResponseError,http_transport,strict_json,validate_schema
from src.slot_extractor import extract,SCHEMA
from src.contracts import prompt_info
from evals.common import component_input
from evals.metrics import slots
from scripts.diagnose_free_slots import credentials,get,quota
from urllib.error import HTTPError

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'evals/results/slot_nemotron_full_dev_v1_2026-11-13'
MODEL='nvidia/nemotron-3.5-super-vl:free'
OVERRIDES={'OPENROUTER_MODEL':MODEL,'OPENROUTER_REASONING':'off','OPENROUTER_MAX_TOKENS':'2048','OPENROUTER_TIMEOUT_SECONDS':'60','OPENROUTER_MAX_RETRIES':'0','LLM_TRACE_PATH':''}


def checkpoint(report: dict)->None:
    temporary=FOLDER/'result.tmp'
    with temporary.open('w') as handle:
        json.dump(report,handle,indent=2,ensure_ascii=False);handle.write('\n');handle.flush();os.fsync(handle.fileno())
    temporary.replace(FOLDER/'results.json')


def difference(row: dict,output: dict|None)->dict:
    expected={'slots':row['gold_slots'],**{k:row[k] for k in ['missing_fields','ambiguous_fields','validation_errors','expected_action']}}
    if output is None:return {k:{'expected':v,'received':None} for k,v in expected.items()}
    differences={}
    for key,wanted in expected.items():
        got=output[key]
        if key=='slots':
            values={field:{'expected':value,'received':got[field]} for field,value in wanted.items() if got[field]!=value}
            if values:differences[key]=values
        elif (set(wanted)!=set(got)) if isinstance(wanted,list) else wanted!=got:
            differences[key]={'expected':wanted,'received':got}
    return differences


def analyze(rows: list[dict],report: dict)->None:
    cases=report['per_example']
    done=report['N_completed']==report['N']==30
    report['status']='completed' if done else 'partial'
    report['N_valid']=sum(c['status']=='ok' for c in cases)
    report['N_finished_stop']=sum(c.get('finish_reason')=='stop' for c in cases)
    report['metrics']=slots([r['gold_slots'] for r in rows],[c['output']['slots'] if c.get('output') else None for c in cases]) if done else None
    diagnostics={}
    for field in ['missing_fields','ambiguous_fields','validation_errors','expected_action']:
        mismatches=[c['id'] for c in cases if field in c.get('differences',{})]
        unavailable=[c['id'] for c in cases if not c.get('output')]
        diagnostics[field]={'mismatch_ids':mismatches,'N_mismatches':len(mismatches),'N_without_valid_output':len(unavailable),'denominator_completed':report['N_completed']}
    report['diagnostic_discrepancies']=diagnostics
    report['missing_vs_ambiguous']=[]
    for row,case in zip(rows,cases):
        if not case.get('output'):continue
        gold_missing=set(row['missing_fields']);gold_ambiguous=set(row['ambiguous_fields']);predicted=set(case['output']['ambiguous_fields'])
        extra=(gold_missing-gold_ambiguous)&predicted
        if extra:report['missing_vs_ambiguous'].append({'id':row['id'],'unknown_fields_marked_ambiguous':sorted(extra)})
    failures=[c for c in cases if c.get('differences') or c['status']!='ok']
    failures.sort(key=lambda c:(c['status']!='ok',len(c.get('differences',{}).get('slots',{})),len(c.get('differences',{}))),reverse=True)
    report['failure_analysis']=[]
    for case in failures[:5]:
        diff=case.get('differences',{})
        cause='Response contract/API error' if case['status']!='ok' else 'Visible slot extraction mismatch' if 'slots' in diff else 'Diagnostic unknown-versus-ambiguous or validation interpretation mismatch'
        fix='Inspect provider finish/error metadata; do not accept failed responses' if case['status']!='ok' else 'In a future authorized prompt iteration clarify explicit identifiers/dates' if 'slots' in diff else 'In a future prompt version distinguish absent facts from contradictory/multiple interpretations; ambiguous_reference only for unresolved relative dates'
        report['failure_analysis'].append({'id':case['id'],'observed':diff,'error':case.get('error'),'likely_cause':cause,'proposed_fix':fix})


def run()->None:
    if (FOLDER/'results.json').exists():raise SystemExit('Existing run found; no second run or replay is allowed.')
    pre=json.loads((FOLDER/'preflight.json').read_text())
    if pre['stop_reason']:raise SystemExit('Preflight did not confirm sufficient quota and free endpoint.')
    lines,keys=credentials();alias=pre['key_alias'];index=int(alias.split('_')[1])-1;key,line=keys[index]
    if not re.match(r'^\s*(?:export\s+)?OPENROUTER_API_KEY\s*=',lines[line]):raise SystemExit('Active key changed since preflight; recheck before any generation.')
    # Explicit selected-key override, independent of process environment precedence.
    settings=Settings.from_env(environ={**os.environ,**OVERRIDES,'OPENROUTER_API_KEY':key})
    assert settings.api_key==key and settings.max_retries==0 and settings.reasoning=='off'
    raw=(ROOT/'data/eval/slot_extractor/dev.jsonl').read_bytes();rows=[json.loads(x) for x in raw.decode().splitlines()]
    assert len(rows)==30 and prompt_info('slot_extractor')['version']=='slots-v1.0'
    report={'run_id':FOLDER.name,'timestamp':datetime.now(timezone.utc).isoformat(),'status':'running','N':30,'N_completed':0,'N_attempted':0,'generation_requests':0,'model':MODEL,'provider':'Nvidia','prompt':prompt_info('slot_extractor'),'dataset_version':'nordlight-data-v1.1','dataset_sha256':hashlib.sha256(raw).hexdigest(),'config':OVERRIDES,'key_alias':alias,'key_switches':[],'metrics':None,'per_example':[],'stop_reason':None,'notes':['Only fresh generation outputs; no diagnostic reuse.','Gold used after response, never in allowlisted inference input.','Strict response failure => no prediction, nonnull gold counted FN on completed run.','null/null excluded; wrong nonnull contributes FP+FN.','No cross-model aggregation; classifier not run.','Account switching to circumvent service use limits is disabled under OpenRouter terms.']}
    capture={};last_send=0.0
    def scrub(value:str)->str:
        for secret,_ in keys:value=value.replace(secret,'[REDACTED]')
        return re.sub(r'sk-or-[A-Za-z0-9_-]+','[REDACTED]',value)[:600]
    def transport(request,timeout):
        nonlocal last_send
        body=json.loads(request.data)
        assert body['model']==MODEL and body['reasoning']=={'enabled':False} and body['max_tokens']==2048 and timeout==60
        assert body['response_format']['json_schema']['strict'] and body['provider']['require_parameters']
        assert not any(k in body for k in ['plugins','models','tools'])
        body['provider'].update(order=['nvidia'],allow_fallbacks=False)
        request.data=json.dumps(body).encode()
        delay=3.2-(time.monotonic()-last_send)
        if delay>0:time.sleep(delay)
        last_send=time.monotonic();report['generation_requests']+=1
        assert report['generation_requests']<=30
        checkpoint(report)
        try:response=http_transport(request,timeout)
        except HTTPError as error:
            capture['http_status']=error.code
            capture['headers']={name:error.headers[name] for name in ['Retry-After','X-RateLimit-Limit','X-RateLimit-Remaining','X-RateLimit-Reset'] if error.headers and error.headers.get(name) is not None}
            try:
                data=json.loads(error.read(16384));err=data.get('error',{});metadata=err.get('metadata',{})
                capture['api_error']={'code':err.get('code'),'message':scrub(str(err.get('message',''))),'metadata':{k:scrub(str(metadata[k])) for k in ['limit_source','error_type','provider_name','reset_at','resets_at','retry_after'] if k in metadata}}
            except (ValueError,AttributeError,TypeError):capture['api_error']={'code':error.code,'message':'No parseable sanitized error metadata'}
            raise
        capture['response_received']=True
        capture['provider']=response.get('provider');capture['response_model']=response.get('model');capture['usage']=response.get('usage')
        choices=response.get('choices') or []
        if choices:
            capture['finish_reason']=choices[0].get('finish_reason')
            try:
                parsed=strict_json(choices[0].get('message',{}).get('content'));capture['json_valid']=True;capture['response_object']=parsed
                try:validate_schema(parsed,SCHEMA);capture['schema_valid']=True
                except LLMError:capture['schema_valid']=False
            except LLMError:capture.update(json_valid=False,schema_valid=False)
        if capture['response_model']!=MODEL or capture['provider'] not in ['Nvidia','NVIDIA']:
            raise LLMError('unexpected_route','Returned model/provider differs from pinned free endpoint.')
        cost=(capture['usage'] or {}).get('cost')
        if cost is not None and float(cost)!=0:raise LLMError('unexpected_cost','Provider returned nonzero cost; stopping.')
        return response
    client=OpenRouterClient(settings,transport)
    checkpoint(report)
    for row in rows:
        case={'id':row['id'],'status':'in_flight','key_alias':alias,'output':None}
        report['per_example'].append(case);report['N_attempted']+=1;checkpoint(report)
        capture.clear()
        try:
            output=extract(client=client,**component_input(row,'slot_extractor'))
            case.update(status='ok',output=output.to_dict())
        except LLMError as error:
            case.update(status='response_error' if isinstance(error,ResponseError) else 'api_error',error={'code':error.code,'message':scrub(str(error))})
        except Exception:
            case.update(status='internal_error',error={'code':'internal_error','message':'Uncaught local error; request will not be replayed automatically.'})
        case.update({k:capture.get(k) for k in ['finish_reason','provider','response_model','usage','json_valid','schema_valid','response_object','http_status','headers','api_error']})
        case['trace']=client.last_trace
        # Gold comparisons happen only after the response/error has been recorded.
        if case['status'] in ['ok','response_error']:
            report['N_completed']+=1
            case['differences']=difference(row,case['output'])
        else:
            report['stop_reason']=case['error']['code']
            if case.get('http_status')==429:
                latest,meta=get('key',key);report['quota_after_429']=quota(latest) if latest else {'unknown':True,'read_status':meta}
                remaining=report['quota_after_429'].get('confirmed_remaining')
                source=((case.get('api_error') or {}).get('metadata') or {}).get('limit_source','')
                report['rate_limit_classification']='confirmed_current_account_free_quota_exhausted' if remaining==0 else 'provider_shared_limit' if 'upstream' in source or 'shared' in source else 'unknown_or_burst_rate_limit'
                report['reported_recovery']=case.get('headers') or {}
        checkpoint(report)
        print(f"slot dev {len(report['per_example'])}/30: {case['status']}",flush=True)
        if report['stop_reason']:break
    analyze(rows,report)
    report['finished_at']=datetime.now(timezone.utc).isoformat()
    checkpoint(report)
    print(json.dumps({k:report[k] for k in ['status','N','N_completed','N_valid','generation_requests','metrics','stop_reason']},indent=2))

if __name__=='__main__':run()
