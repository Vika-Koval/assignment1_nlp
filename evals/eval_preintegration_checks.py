"""Frozen slots-v1.1 dev + separate fresh-DB leave supplement; <=36 API requests."""
from __future__ import annotations
import argparse, fcntl, hashlib, json, os, sys, time
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.llm import Settings, OpenRouterClient, ToolCallingClient, LLMError, ResponseError, http_transport
from src.slot_extractor import extract
from src.contracts import prompt_info
from src.db_tools import DBTools
from src.leave_agent_v1_1 import initial_state,consume_turn,recover_tools,TOOLS,MAX_STEPS
from evals.eval_answer_generator import checkpoint
from evals.eval_slot_nemotron_full import difference,analyze,OVERRIDES,MODEL
from evals.common import component_input
from evals.leave_trace_audit_v1_1 import audit_scenario
from evals.credential_aliases import stable_aliases
from scripts.diagnose_free_slots import credentials,get,quota
FOLDER=ROOT/'evals/results/preintegration_checks_v1_2026-11-14'
SID='leave-dev-05-UA';BUDGET=36
CONFIG={**OVERRIDES,'provider':{'order':['nvidia'],'require_parameters':True,'allow_fallbacks':False},'temperature':0,'budget':36,'slots_budget':30,'leave_turns':6}
def now():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(s):return {k:sorted(v,key=lambda r:json.dumps(r,sort_keys=True)) for k,v in s.items()}
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--resume',action='store_true');parser.parse_args()
 rows=[json.loads(l) for l in (ROOT/'data/eval/slot_extractor/dev.jsonl').read_text().splitlines()];assert len(rows)==30
 row=next(json.loads(l) for l in (ROOT/'data/eval/leave_agent/dev.jsonl').read_text().splitlines() if json.loads(l)['id']==SID)
 old=ROOT/'evals/results/slot_nemotron_full_dev_v1_1_2026-11-13'
 protected=json.loads((old/'protected_hashes.json').read_text())
 mismatch=[p for p,h in protected.items() if sha(ROOT/p)!=h];assert mismatch==['src/llm.py'],mismatch
 prefix=(ROOT/'src/llm.py').read_text().split('class ToolCallingClient')[0]
 assert any(hashlib.sha256((prefix.rstrip()+'\n'*n).encode()).hexdigest()==protected['src/llm.py'] for n in range(1,8))
 assert prompt_info('slot_extractor')['sha256']==json.loads((old/'prompt.json').read_text())['sha256']
 files=['src/llm.py','src/slot_extractor.py','src/leave_agent.py','src/leave_agent_v1_1.py','src/db_tools.py','src/prompts/slot_extractor.md','src/prompts/leave_agent.md','evals/eval_preintegration_checks.py','evals/metrics.py','evals/common.py','evals/eval_slot_nemotron_full.py','evals/leave_trace_audit_v1_1.py','data/eval/README.md','data/eval/slot_extractor/dev.jsonl','data/eval/leave_agent/dev.jsonl','data/calendars/company_holidays.json','data/policies/source_catalog.json']
 files += [str(p.relative_to(ROOT)) for p in (ROOT/'data/policies').glob('*.md')]
 for folder in ['slot_nemotron_full_dev_v1_2026-11-13','slot_nemotron_full_dev_v1_1_2026-11-13','leave_agent_dev_v1_1_2026-11-14']:
  files += [str(p.relative_to(ROOT)) for p in (ROOT/'evals/results'/folder).rglob('*') if p.is_file() and p.suffix in ['.json','.sqlite']]
 identity={'version':'preintegration-checks-v1','hashes':{p:sha(ROOT/p) for p in sorted(set(files))},'config':CONFIG,'slots_prompt':prompt_info('slot_extractor'),'leave_prompt':prompt_info('leave_agent'),'tools':TOOLS,'compatibility':{'historical_mismatches':mismatch,'structured_client_prefix_matches':True},'input_hashes':{r['id']:hashlib.sha256(json.dumps(component_input(r,'slot_extractor'),sort_keys=True).encode()).hexdigest() for r in rows}}
 path=FOLDER/'resume_state.json'
 state=json.loads(path.read_text()) if path.exists() else {'identity':identity,'requests':0,'calls':{},'slots':{},'leave':None,'sessions':[],'status':'not_run'}
 if state['identity']!=identity:raise ValueError('Immutable identity mismatch; resume refused')
 def save():checkpoint(path,state)
 def reports():
  cases=[state['slots'][r['id']] for r in rows if r['id'] in state['slots']]
  report={'run_id':FOLDER.name,'N':30,'N_attempted':len(cases),'N_completed':sum(c['status'] in ['ok','response_error'] for c in cases),'per_example':cases,'model':MODEL,'provider':'Nvidia','prompt':identity['slots_prompt'],'generation_requests':sum(k.startswith('slot:') for k in state['calls']),'identity':identity}
  analyze(rows,report)
  baseline=json.loads((ROOT/'evals/results/slot_nemotron_full_dev_v1_2026-11-13/results.json').read_text());byid={c['id']:c for c in baseline['per_example']}
  report['regressions']=[{'id':c['id'],'new_differences':{k:v for k,v in c.get('differences',{}).items() if k not in byid[c['id']].get('differences',{}) or v!=byid[c['id']]['differences'][k]}} for c in cases if any(k not in byid[c['id']].get('differences',{}) or v!=byid[c['id']]['differences'][k] for k,v in c.get('differences',{}).items())]
  checkpoint(FOLDER/'slots_results.json',report)
  sc=state['leave']
  if sc:
   db=DBTools(FOLDER/'dbs'/f'{SID}.sqlite',row['reference_timestamp'],row['reference_timezone']);actual=db.snapshot();audit=audit_scenario(row,sc)
   charges=next((c['result']['charge_days_by_year'] for c in reversed(sc['tool_calls']) if 'charge_days_by_year' in c.get('result',{})),{})
   checkpoint(FOLDER/'leave_supplemental.json',{'kind':'supplemental_not_primary','N':1,'id':SID,'status':sc['status'],'final':sc['final'],'expected_decision':row['expected_decision'],'expected_reason':row['expected_reason'],'actual_final_db':actual,'expected_final_db':row['expected_final_db'],'full_db_match':canonical(actual)==canonical(row['expected_final_db']),'charges':charges,'charges_match':charges==row['expected_charge_days_by_year'],'proposal_audit':audit,'staged_remaining':db.internal_pending(),'model_requests':len(sc['steps']),'identity':identity})
  return report
 if state['status']=='completed':reports();return
 lines,keys=credentials();active=[k for k,n in keys if not lines[n].lstrip().startswith('#')];assert len(active)==1
 key=active[0];aliases=stable_aliases([k for k,_ in keys],ROOT/'.env.credential-aliases.json');alias=aliases[key]
 raw,meta=get('key',key);q=quota(raw) if raw else {};end,emeta=get('models/'+MODEL+'/endpoints')
 compatible=[]
 for e in (end or {}).get('data',{}).get('endpoints',[]):
  prices=e.get('pricing',{});params=set(e.get('supported_parameters',[]))
  if e.get('tag')=='nvidia' and e.get('status')==0 and all(Decimal(str(prices.get(k,-1)))==0 for k in ['prompt','completion']) and all(Decimal(str(v))==0 for k,v in prices.items() if k!='discount' and v is not None) and {'tools','tool_choice','reasoning','max_tokens','temperature','structured_outputs','response_format'}<=params:compatible.append({k:e.get(k) for k in ['tag','provider_name','pricing','supported_parameters']})
 settings=Settings.from_env(environ={**os.environ,**OVERRIDES,'OPENROUTER_API_KEY':key});assert settings.api_key==key and settings.max_retries==0
 session={'at':now(),'alias':alias,'quota':{**meta,**q},'endpoint_read':emeta,'compatible_endpoints':compatible,'explicit_current_dotenv_override':True,'inherited_key_present':bool(os.environ.get('OPENROUTER_API_KEY')),'inherited_key_matches_active':os.environ.get('OPENROUTER_API_KEY')==key if os.environ.get('OPENROUTER_API_KEY') else None}
 state['sessions'].append(session);save();left=q.get('confirmed_remaining')
 print(json.dumps({'alias':alias,'quota':q.get('free_model_daily_requests'),'compatible':bool(compatible),'current_dotenv_override':True}),flush=True)
 if not compatible or type(left) not in [int,float] or left<1:
  state.update(status='waiting_for_quota',stop_reason='quota_unknown_or_zero_or_endpoint_unconfirmed');save();reports();return
 remaining=int(left);last=0.;active_call=None
 def clean(value):
  text=json.dumps(value)
  for secret,_ in keys:text=text.replace(secret,'[REDACTED]')
  return json.loads(text)
 def transport(req,timeout):
  nonlocal remaining,last
  body=json.loads(req.data);assert body['model']==MODEL and body['reasoning']=={'enabled':False} and body['max_tokens']==2048 and body['temperature']==0 and timeout==60
  body['provider']=CONFIG['provider'];assert 'plugins' not in body and 'models' not in body
  if 'response_format' in body:assert body['response_format']['json_schema']['strict'] is True
  req.data=json.dumps(body).encode()
  if active_call in state['calls']:raise RuntimeError('Never resend an attempted call')
  if remaining<1 or state['requests']>=BUDGET:raise RuntimeError('No remaining confirmed quota/budget')
  time.sleep(max(0,3.2-(time.monotonic()-last)));last=time.monotonic();remaining-=1;state['requests']+=1
  call={'status':'in_flight','at':now(),'key_alias':alias,'request_hash':hashlib.sha256(req.data).hexdigest()};state['calls'][active_call]=call;save()
  try:response=http_transport(req,timeout)
  except HTTPError as e:
   call.update(status='api_error',http_status=e.code,at_finished=now(),headers={k:e.headers.get(k) for k in ['Retry-After','X-RateLimit-Reset'] if e.headers and e.headers.get(k)})
   if e.code==429:
    latest,m=get('key',key);call['quota_after_429']={**m,**(quota(latest) if latest else {})}
   save();raise
  call.update(status='received',raw_response=clean(response),at_finished=now(),actual_model=response.get('model'),actual_provider=response.get('provider'));save()
  if response.get('model')!=MODEL or response.get('provider')!='Nvidia' or float(response.get('usage',{}).get('cost',0) or 0)!=0:raise RuntimeError('Pinned free-route mismatch')
  return response
 client=OpenRouterClient(settings,transport=transport);native=ToolCallingClient(settings,transport=transport)
 def quota_ready():return remaining>0 and state['requests']<BUDGET
 try:
  state.update(status='running',stop_reason=None)
  for r in rows:
   sid=r['id'];active_call='slot:'+sid
   if sid in state['slots']:continue
   prior=state['calls'].get(active_call)
   if prior and not prior.get('raw_response'):raise RuntimeError('Prior attempt without response; never resend')
   if not prior and not quota_ready():state.update(status='waiting_for_quota');save();reports();return
   c={'id':sid,'status':'prepared','output':None}
   use=OpenRouterClient(settings,transport=lambda req,timeout,raw=prior['raw_response']:raw) if prior else client
   try:c.update(status='ok',output=extract(client=use,**component_input(r,'slot_extractor')).to_dict())
   except ResponseError as e:c.update(status='response_error',error={'code':e.code,'message':str(e)})
   call=state['calls'][active_call];raw=call['raw_response'];choice=(raw.get('choices') or [{}])[0]
   c.update(trace=use.last_trace,finish_reason=choice.get('finish_reason'),provider=raw.get('provider'),response_model=raw.get('model'),usage=raw.get('usage'),differences=difference(r,c['output']))
   state['slots'][sid]=c;save();reports();print(f"slots {len(state['slots'])}/30 {c['status']}",flush=True)
  db=DBTools(FOLDER/'dbs'/f'{SID}.sqlite',row['reference_timestamp'],row['reference_timezone'])
  if state['leave'] is None:
   assert not db.snapshot()['employees'];db.load_fixture(row['initial_db']);state['leave']=initial_state(row['request'],row['reference_timestamp'],row['reference_timezone'],db);save()
  sc=state['leave']
  for step in sc['steps']:
   if step.get('processed'):continue
   active_call=f"leave:{SID}:{step['index']}";call=state['calls'].get(active_call,{})
   if not call.get('raw_response'):raise RuntimeError('Prior native attempt has no response; never resend')
   if not step.get('turn'):step['turn']=ToolCallingClient(settings,transport=lambda req,timeout,raw=call['raw_response']:raw).tool_turn(sc['messages'],TOOLS);save()
   if step['turn'].get('tool_calls'):recover_tools(sc,db,save)
   else:consume_turn(sc,step['turn'],db,save)
   step['processed']=True;save()
  while sc['status']=='running':
   if len(sc['steps'])>=MAX_STEPS:sc.update(status='failed',error='model_step_ceiling');break
   if not quota_ready():state.update(status='waiting_for_quota');save();reports();return
   step={'index':len(sc['steps']),'status':'prepared'};sc['steps'].append(step);save();active_call=f"leave:{SID}:{step['index']}"
   turn=native.tool_turn(sc['messages'],TOOLS);step.update(turn=turn,trace=native.last_trace,status='validated');save();consume_turn(sc,turn,db,save);step['processed']=True;save();reports();print(f"supplemental model turns {len(sc['steps'])}: {sc['status']}",flush=True)
  state['status']='completed'
 except (LLMError,RuntimeError,ValueError,KeyError) as e:
  state.update(status='partial',stop_reason={'code':getattr(e,'code',type(e).__name__),'message':clean(str(e))})
 finally:save();report=reports();print(json.dumps({'status':state['status'],'requests':state['requests'],'slots_completed':report['N_completed'],'slots_valid':report['N_valid'],'leave_status':(state['leave'] or {}).get('status'),'stop_reason':state.get('stop_reason')}),flush=True)
if __name__=='__main__':
 FOLDER.mkdir(exist_ok=True);(FOLDER/'dbs').mkdir(exist_ok=True)
 with (FOLDER/'resume.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);main()
