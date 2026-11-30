"""One bounded native-tool leave-agent experiment,dev only,with durable SQLite resume."""
from __future__ import annotations
import argparse,fcntl,hashlib,json,os,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.db_tools import DBTools
from src.leave_agent_v1_1 import initial_state,consume_turn,recover_tools,TOOLS,MAX_STEPS,MAX_TOOL_CALLS
from src.llm import ToolCallingClient,Settings,LLMError,http_transport
from src.contracts import prompt_info
from evals.leave_trace_audit_v1_1 import audit_all
from evals.eval_answer_generator import checkpoint
from evals.credential_aliases import stable_aliases
from scripts.diagnose_free_slots import credentials,get,quota
from urllib.error import HTTPError
from datetime import datetime,timezone
FOLDER=ROOT/'evals/results/leave_agent_dev_v1_1_2026-11-14'
MODEL='nvidia/nemotron-3.5-super-vl:free';BUDGET=180
CONFIG={'model':MODEL,'provider':'Nvidia','reasoning':'off','max_tokens':2048,'timeout':60,'retries':0,'temperature':0,'require_parameters':True,'allow_fallbacks':False,'max_steps':MAX_STEPS,'max_tools':MAX_TOOL_CALLS,'budget':BUDGET}
def now():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(snapshot):return {k:sorted(v,key=lambda r:json.dumps(r,sort_keys=True)) for k,v in snapshot.items()}

def summarize(state,rows):
 out=[]
 for row in rows:
  sc=state['scenarios'].get(row['id'])
  if not sc:continue
  tools=DBTools(FOLDER/'dbs'/f"{row['id']}.sqlite",row['reference_timestamp'],row['reference_timezone'])
  actual=tools.snapshot();final=sc.get('final');calls=sc['tool_calls'];names=[c['name'] for c in calls]
  toolmatch=set(names)==set(row['expected_tool_names']) and all(c.get('status')=='completed' for c in calls)
  # Dependencies matter; independent balance reads have no prescribed ordering.
  if 'decide_request' in names and 'create_request' in names:toolmatch &= names.index('create_request')<names.index('decide_request')
  try:valid_years={str(y) for y in range(int(row['request']['start_date'][:4]),int(row['request']['end_date'][:4])+1)}
  except (TypeError,ValueError):valid_years=set()
  args_ok=all(c['arguments']==({k:row['request'].get(k) for k in ['employee_id','country','leave_type','start_date','end_date','idempotency_key']} if c['name']=='create_request' else {'request_id':row['request']['idempotency_key']} if c['name']=='decide_request' else {'employee_id':row['request']['employee_id'],'leave_type':row['request']['leave_type'],'year':c['arguments']['year']}) for c in calls)
  args_ok &= all(c['arguments']['year'] in valid_years for c in calls if c['name']=='check_balance')
  decision_ok=bool(final and final['decision']==row['expected_decision']);state_ok=canonical(actual)==canonical(row['expected_final_db'])
  result={'id':row['id'],'status':sc['status'],'final':final,'expected_decision':row['expected_decision'],'decision_correct':decision_ok,'reason_correct':bool(final and final['reason']==row['expected_reason']),'tool_names':names,'tool_plan_match':bool(toolmatch),'tool_arguments_match':bool(args_ok),'db_state_match':state_ok,'actual_final_db':actual,'expected_final_db':row['expected_final_db'],'staged_requests_remaining':tools.internal_pending(),'branch':sc['branch'],'clarification':sc.get('clarification'),'error':sc.get('error'),'traces':sc['steps'],'tool_calls':calls}
  charge=next((c['result'].get('charge_days_by_year') for c in reversed(calls) if c.get('result',{}).get('charge_days_by_year') is not None),{});result['charge_days_match']=charge==row['expected_charge_days_by_year'];out.append(result)
 complete=len(out)==30 and all(x['status'] in ['completed','failed','blocked'] for x in out)
 metrics={'N':30,'decision_accuracy':sum(x['decision_correct'] for x in out)/30,'decision_correct':sum(x['decision_correct'] for x in out),'valid_finals':sum(x['final'] is not None for x in out),'db_state_matches':sum(x['db_state_match'] for x in out),'tool_plan_matches':sum(x['tool_plan_match'] for x in out),'tool_arguments_matches':sum(x['tool_arguments_match'] for x in out),'charge_days_matches':sum(x['charge_days_match'] for x in out)} if complete else None
 failures=[x for x in out if x['status'] in ['failed','blocked'] or (x['status']=='completed' and not all(x[k] for k in ['decision_correct','db_state_match','tool_plan_match','tool_arguments_match','charge_days_match']))]
 report={'status':'completed' if complete else state['status'],'N_planned':30,'N_terminal':sum(x['status'] in ['completed','failed','blocked'] for x in out),'generation_requests':state['generation_requests'],'metrics':metrics,'per_example':out,'failure_analysis':[{'id':x['id'],'error':x['error'],'decision_correct':x['decision_correct'],'db_state_match':x['db_state_match'],'tool_plan_match':x['tool_plan_match'],'cause':'Inspect actual model/tool trace; no fabricated explanation for missing API output.'} for x in failures[:5]],'identity':state['identity'],'preflights':state['sessions'],'actual_native_tool_calling_observed':any(step.get('turn',{}).get('tool_calls') for sc in state['scenarios'].values() for step in sc['steps']),'human_review':'not_performed'}
 audit=audit_all(rows,state['scenarios']);report['proposed_call_audit']=audit
 if complete:
  report['metrics']['reason_accuracy']=sum(x['reason_correct'] for x in out)/30
  report['metrics']['workflow_compliance']=audit['workflow_compliant']/30
 report['branches']={}
 for branch in ['deterministic_preflight','llm_tool_calling']:
  subset=[x for x in out if x['branch']==branch];terminal=all(x['status'] in ['completed','failed','blocked'] for x in subset)
  report['branches'][branch]={'N_initialized':len(subset),'N_terminal':sum(x['status'] in ['completed','failed','blocked'] for x in subset),'metrics':{'decision_correct':sum(x['decision_correct'] for x in subset),'reason_correct':sum(x['reason_correct'] for x in subset),'db_state_match':sum(x['db_state_match'] for x in subset)} if terminal and subset else None}
 # Presentation only: do not expose inherited executed-only checks as proposed correctness.
 if report['metrics'] is not None:
  report['legacy_executed_checks']={k:report['metrics'].pop(k) for k in ['tool_plan_matches','tool_arguments_matches']}
  report['metrics'].update(proposed_argument_violations=audit['argument_violating_calls'],argument_applicable_N=audit['argument_applicable_scenarios'],no_proposal_N=audit['no_proposal_scenarios'])
 byid={x['id']:x for x in audit['records']}
 for record in report['per_example']:
  record['legacy_executed_tool_plan_match']=record.pop('tool_plan_match')
  record['legacy_executed_argument_match']=record.pop('tool_arguments_match')
  record['proposal_audit']=byid[record['id']]
 report['metric_contract']='All-proposal audit is authoritative; no-call argument validity is null. Executed-only legacy checks are explicitly segregated.'
 checkpoint(FOLDER/'results.json',report);checkpoint(ROOT/'evals/results/leave_agent_v1_1.json',report)
 return report

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--resume',action='store_true');parser.parse_args()
 dataset=ROOT/'data/eval/leave_agent/dev.jsonl';rows=[json.loads(l) for l in dataset.read_text().splitlines()];assert len(rows)==30 and all(r['split']=='dev' for r in rows)
 files=['src/leave_agent_v1_1.py','evals/leave_trace_audit_v1_1.py','src/db_tools.py','src/leave_agent.py','src/llm.py','data/eval/leave_agent/dev.jsonl','data/calendars/company_holidays.json','data/policies/source_catalog.json']
 identity={'hashes':{p:sha(ROOT/p) for p in files},'prompt':prompt_info('leave_agent'),'config':CONFIG,'tools':TOOLS}
 path=FOLDER/'resume_state.json';state=json.loads(path.read_text()) if path.exists() else {'identity':identity,'generation_requests':0,'scenarios':{},'sessions':[],'status':'not_run'}
 if state['identity']!=identity:raise ValueError('Immutable experiment changed; refusing mixed resume')
 def save():checkpoint(path,state)
 if state['status']=='completed':return summarize(state,rows)
 # Initialize ALL fresh scenarios before quota preflight, so terminal paths need no API.
 for row in rows:
  if row['id'] not in state['scenarios']:
   db=DBTools(FOLDER/'dbs'/f"{row['id']}.sqlite",row['reference_timestamp'],row['reference_timezone'])
   if not db.snapshot()['employees']:db.load_fixture(row['initial_db'])
   state['scenarios'][row['id']]=initial_state(row['request'],row['reference_timestamp'],row['reference_timezone'],db);save()
 lines,keys=credentials();aliases=stable_aliases([k for k,_ in keys],ROOT/'.env.credential-aliases.json');active=[k for k,n in keys if not lines[n].lstrip().startswith('#')];assert len(active)==1;key=active[0];alias=aliases[key]
 raw,meta=get('key',key);q=quota(raw) if raw else {};endpoint,emeta=get('models/'+MODEL+'/endpoints')
 compatible=[]
 from decimal import Decimal
 for e in (endpoint or {}).get('data',{}).get('endpoints',[]):
  prices=e.get('pricing',{});zero=all(Decimal(str(prices.get(k,-1)))==0 for k in ['prompt','completion']) and all(Decimal(str(v))==0 for k,v in prices.items() if k!='discount' and v is not None)
  if e.get('tag')=='nvidia' and e.get('status')==0 and zero and {'tools','tool_choice','reasoning','max_tokens','temperature','structured_outputs'}<=set(e.get('supported_parameters',[])):
   compatible.append({k:e.get(k) for k in ['tag','provider_name','pricing','supported_parameters']})
 pre={'timestamp':now(),'alias':alias,'quota':{**meta,**q},'endpoint_read':emeta,'native_tools_metadata':compatible,'environment_key_present':bool(os.environ.get('OPENROUTER_API_KEY'))};state['sessions'].append(pre);save();left=q.get('confirmed_remaining')
 if not compatible or type(left) not in [int,float] or left<1:
  state.update(status='waiting_for_quota',stop_reason='quota_unknown_or_zero_or_native_tool_endpoint_unconfirmed');save();r=summarize(state,rows);print(json.dumps({'status':r['status'],'requests':r['generation_requests'],'metrics':r['metrics'],'quota':q.get('free_model_daily_requests'),'tools_metadata_confirmed':bool(compatible)}));return
 settings=Settings.from_env(environ={**os.environ,'OPENROUTER_API_KEY':key,'OPENROUTER_MODEL':MODEL,'OPENROUTER_REASONING':'off','OPENROUTER_MAX_TOKENS':'2048','OPENROUTER_TIMEOUT_SECONDS':'60','OPENROUTER_MAX_RETRIES':'0','LLM_TRACE_PATH':''});assert settings.api_key==key
 remaining=[int(left)];last=[0.0];active_step=[None]
 def clean(value):
  text=json.dumps(value)
  for secret,_ in keys:text=text.replace(secret,'[REDACTED]')
  return json.loads(text)
 def transport(request,timeout):
  step=active_step[0];body=json.loads(request.data);assert body['model']==MODEL and body['provider']=={'order':['nvidia'],'allow_fallbacks':False,'require_parameters':True}
  if remaining[0]<1 or state['generation_requests']>=BUDGET:raise RuntimeError('No generation budget')
  time.sleep(max(0,3.2-(time.monotonic()-last[0])));last[0]=time.monotonic()
  step.update(status='in_flight',started_at=now(),key_alias=alias,request_hash=hashlib.sha256(request.data).hexdigest());remaining[0]-=1;state['generation_requests']+=1;save()
  try:response=http_transport(request,timeout)
  except HTTPError as error:
   step.update(http_status=error.code,headers={k:error.headers.get(k) for k in ['Retry-After','X-RateLimit-Reset'] if error.headers and error.headers.get(k)})
   if error.code==429:
    raw,meta=get('key',key);step['quota_after_429']={**meta,**(quota(raw) if raw else {})}
   save();raise
  step.update(status='received',response_received_at=now(),raw_response=clean(response),actual_model=response.get('model'),actual_provider=response.get('provider'));save()
  if response.get('model')!=MODEL or response.get('provider')!='Nvidia' or float(response.get('usage',{}).get('cost',0) or 0)!=0:raise RuntimeError('Model/provider/free-contract mismatch')
  return response
 client=ToolCallingClient(settings,transport=transport);state.update(status='running',stop_reason=None)
 stop=False
 for row in rows:
  sid=row['id'];sc=state['scenarios'].get(sid)
  if sc and sc['status'] in ['completed','failed','blocked']:continue
  db=DBTools(FOLDER/'dbs'/f'{sid}.sqlite',row['reference_timestamp'],row['reference_timezone'])
  if sc is None:
   if not db.snapshot()['employees']:db.load_fixture(row['initial_db'])
   sc=initial_state(row['request'],row['reference_timestamp'],row['reference_timezone'],db);state['scenarios'][sid]=sc;save()
  try:
   for oldstep in sc['steps']:
    if oldstep.get('processed'):continue
    if oldstep.get('turn'):
     if oldstep['turn'].get('tool_calls'):recover_tools(sc,db,save)
     else:consume_turn(sc,oldstep['turn'],db,save)
     oldstep['processed']=True;save()
    elif oldstep.get('raw_response'):
     # Parse the ACTUAL durable API response locally, not a new model generation.
     raw=oldstep['raw_response']
     if raw.get('model')!=MODEL or raw.get('provider')!='Nvidia' or float(raw.get('usage',{}).get('cost',0) or 0)!=0:raise RuntimeError('Saved response violates native model/provider/free contract')
     replay=ToolCallingClient(settings,transport=lambda request,timeout,raw=oldstep['raw_response']:raw)
     oldstep['turn']=replay.tool_turn(sc['messages'],TOOLS);save()
     consume_turn(sc,oldstep['turn'],db,save);oldstep['processed']=True;save()
    else:raise RuntimeError('Prior in-flight call has unknown outcome; do not resend')
   while sc['status']=='running':
    if len(sc['steps'])>=MAX_STEPS:raise RuntimeError('Scenario model-step ceiling')
    if remaining[0]<1 or state['generation_requests']>=BUDGET:
     state.update(status='waiting_for_quota',stop_reason='quota_or_total_budget_exhausted');stop=True;break
    step={'index':len(sc['steps']),'status':'prepared','prepared_at':now()};sc['steps'].append(step);active_step[0]=step;save()
    turn=client.tool_turn(sc['messages'],TOOLS);step.update(turn=turn,trace=client.last_trace,status='validated');save()
    consume_turn(sc,turn,db,save);step['processed']=True;save()
  except (LLMError,RuntimeError,ValueError,KeyError) as error:
   sc.update(status='failed',error={'code':getattr(error,'code',type(error).__name__),'message':'Model/tool stage failed; inspect sanitized durable trace.'});save()
   if (isinstance(error,LLMError) and (error.code.startswith('http_') or error.code in ['network_unavailable','provider_error'])) or not any(step.get('turn',{}).get('tool_calls') for scenario in state['scenarios'].values() for step in scenario['steps']):state.update(status='partial',stop_reason=getattr(error,'code','native_tool_contract_not_demonstrated'));stop=True
  summarize(state,rows)
  if stop:break
 if all(state['scenarios'].get(r['id'],{}).get('status') in ['completed','failed','blocked'] for r in rows):state['status']='completed'
 save();result=summarize(state,rows);print(json.dumps({'status':result['status'],'requests':result['generation_requests'],'terminal':result['N_terminal'],'metrics':result['metrics']}))

if __name__=='__main__':
 FOLDER.mkdir(exist_ok=True);(FOLDER/'dbs').mkdir(exist_ok=True)
 with (FOLDER/'resume.lock').open('a') as lock:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);main()
