"""Fixed three-case real clarification smoke,24 total model requests;no prompt tuning."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.assistant_v4 import AssistantV4
from src.demo_store import DemoStore,atomic
from src.runtime_clients import active_key,read_api,readiness,manifest,RequestBudget,RuntimeBlocked
from src.runtime_clients_v3 import RuntimeClientsV3
from scripts.diagnose_free_slots import credentials,quota
from evals.credential_aliases import stable_aliases
P=ROOT/'evals/results/clarification_v4_2026-11-14'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canon(d):return {k:sorted(v,key=lambda r:json.dumps(r,sort_keys=True)) for k,v in d.items()}
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--resume',action='store_true');args=parser.parse_args()
 spec=manifest(ROOT/'config/runtime_manifest_v4.json');model=Path('/tmp/nordlight-potion-base-8M')
 for f,h in spec['components']['retriever']['model_files_sha256'].items():assert sha(model/f)==h
 qa={r['id']:r for r in map(json.loads,(ROOT/'data/eval/shared_qa/dev.jsonl').read_text().splitlines())};r=next(r for r in map(json.loads,(ROOT/'data/eval/leave_agent/dev.jsonl').read_text().splitlines()) if r['id']=='leave-dev-00-UA');req=r['request']
 plan=[{'id':'policy-country','source':'qa-dev-29','turns':[qa['qa-dev-29']['question'],'UA']}, {'id':'leave-dates','source':'leave-dev-00-UA','turns':[f"Please request {req['leave_type']} leave for {req['employee_id']} in {req['country']}.",f"From {req['start_date']} through {req['end_date']}."]}, {'id':'new-topic','source':'qa-dev-29 -> explicit new qa-dev-00','turns':[qa['qa-dev-29']['question'],'New question: '+qa['qa-dev-00']['question']]}]
 files=['config/runtime_manifest_v4.json','src/assistant_v4.py','src/clarification.py','evals/smoke_clarification_v4.py','data/eval/shared_qa/dev.jsonl','data/eval/leave_agent/dev.jsonl']
 identity={'hashes':{f:sha(ROOT/f) for f in files},'runtime_manifest':spec,'plan':plan,'budget':24,'criteria':'State correctness separate from final quality;no classifier on requested country/date reply;original question+explicit provenance;new-topic resets;leave first turn no mutation,then trusted decision/fullDB;repeat no mutation. No gold input or test.'}
 path=P/'results.json';s=json.loads(path.read_text()) if path.exists() else {'identity':identity,'status':'not_run','budget':{'used':0,'limit':24},'cases':{},'sessions':[],'end_to_end_metrics':None}
 assert s['identity']==identity,'Frozen clarification smoke identity changed'
 def save():atomic(path,s)
 s['budget']=RequestBudget(s['budget'],save);save()
 if s['status']=='completed':return
 key=active_key();_,keys=credentials();alias=stable_aliases([k for k,_ in keys],ROOT/'.env.credential-aliases.json')[key];pre={'alias':alias,'quota':quota(read_api('key',key))}
 s['sessions'].append(pre);save()
 try:pre['endpoint']=readiness('intent_classifier',key,spec);save()
 except RuntimeBlocked as e:s.update(status='waiting_for_readiness',stop_reason=e.code);save();print(json.dumps({'status':s['status'],'quota':pre['quota']}));return
 print(json.dumps({'alias':alias,'quota':pre['quota'].get('free_model_daily_requests'),'budget':s['budget']}),flush=True)
 for case in plan:
  cid=case['id'];record=s['cases'].setdefault(cid,{'status':'pending','outputs':[]})
  if record['status'] in ['completed','failed']:continue
  store=DemoStore(ROOT/'var/clarification-v4'/cid)
  if 'sid' not in record:
   if cid=='leave-dates':store.tools(r['reference_timestamp'],r['reference_timezone']).load_fixture(r['initial_db']);employee=req['employee_id']
   else:store.initialize();employee='DEMO-UA-01'
   record['sid']=store.create_session(employee);record['initial_db']=store.tools(r['reference_timestamp'],r['reference_timezone']).snapshot();save()
  app=AssistantV4(store,model_path=model,budget=s['budget'])
  for index,text in enumerate(case['turns']):
   if index<len(record['outputs']) and record['outputs'][index]['action']!='error':continue
   result=app.handle(record['sid'],text,cid+'-'+str(index),timestamp=r['reference_timestamp'],resume=True,resume_action_id='clarification-v4-'+cid+'-'+str(index))
   ss=store.load_session(record['sid']);turn=ss['submissions'][cid+'-'+str(index)]
   snapshot=store.tools(r['reference_timestamp'],r['reference_timezone']).snapshot()
   if index<len(record['outputs']):record['outputs'][index]=result
   else:record['outputs'].append(result)
   record.setdefault('turn_checks',{})[str(index)]={'pending':ss.get('pending'),'task':turn['stages'].get('intent'),'intent_source':turn.get('intent_source'),'model_stages':list(turn['calls']),'history_matches_public':all(ss['history'][t['history_index']+1]['text']==t['public']['text'] for t in ss['submissions'].values() if t.get('public')),'db_unchanged_from_initial':snapshot==record['initial_db'],'working_state':turn.get('working_pending')}
   save();print(cid,index,result['action'],s['budget']['used'],flush=True)
   if result['action']=='error':
    record['status']='failed' if result.get('error_code') in ['invalid_json','invalid_schema','incomplete_response'] else 'blocked'
    if record['status']=='blocked':s.update(status='partial',stop_reason=result.get('error_code'));save();return
    break
  else:record['status']='completed'
  if cid=='leave-dates' and record['status']=='completed':
   ss=store.load_session(record['sid']);tools=store.tools(r['reference_timestamp'],r['reference_timezone']);before=tools.snapshot();key_id=ss.get('active_operation')
   if key_id:
    op=json.loads(store.operation_path(key_id).read_text());expected=json.loads(json.dumps(r['expected_final_db']))
    for request in expected['requests']:
     if request['idempotency_key']==req['idempotency_key']:request['request_id']=key_id;request['idempotency_key']=key_id
    with tools.connect() as db:receipts=[dict(v) for v in db.execute('SELECT * FROM mutation_receipts ORDER BY call_id')]
    count=s['budget']['used'];duplicate=app.handle(record['sid'],case['turns'][-1],cid+'-1',resume=True);repeat=app.repeat(record['sid'])
    with tools.connect() as db:after_receipts=[dict(v) for v in db.execute('SELECT * FROM mutation_receipts ORDER BY call_id')]
    record['leave_audit']={'final':op['state']['final'],'full_db_match':canon(before)==canon(expected),'actual_final_db':before,'expected_copy_runtime_id':expected,'receipts':receipts,'duplicate_public_match':duplicate==op['public'] and repeat==op['public'],'duplicate_db_unchanged':before==tools.snapshot(),'duplicate_receipts_unchanged':receipts==after_receipts,'duplicate_model_calls':s['budget']['used']-count,'tool_calls':op['state']['tool_calls']}
  save()
 s['status']='completed';s['stop_reason']=None;save();print(json.dumps({'status':s['status'],'budget':s['budget'],'cases':{k:v['status'] for k,v in s['cases'].items()}}))
if __name__=='__main__':P.mkdir(exist_ok=True);main()
