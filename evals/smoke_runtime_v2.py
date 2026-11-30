"""Separate bounded real v2 runtime smoke;fresh DBs,no gold downstream,no replays."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.assistant import Assistant
from src.demo_store import DemoStore,atomic
from src.runtime_clients import RuntimeClients,RequestBudget,manifest
P=ROOT/'evals/results/runtime_smoke_v2_2026-11-14'
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--resume',action='store_true');parser.add_argument('--model-path',type=Path,default=Path('/tmp/nordlight-potion-base-8M'));args=parser.parse_args()
 spec=manifest();assert spec['version']=='nordlight-runtime-v2'
 for f,h in spec['components']['retriever']['model_files_sha256'].items():assert hashlib.sha256((args.model_path/f).read_bytes()).hexdigest()==h
 qa={r['id']:r for r in map(json.loads,(ROOT/'data/eval/shared_qa/dev.jsonl').read_text().splitlines())};leave={r['id']:r for r in map(json.loads,(ROOT/'data/eval/leave_agent/dev.jsonl').read_text().splitlines())}
 plan=[{'id':k,'turns':[qa[k]['question']]+(['UA'] if k=='qa-dev-29' else [])} for k in ['qa-dev-00','qa-dev-24','qa-dev-25','qa-dev-29']]
 r=leave['leave-dev-00-UA']['request'];plan.append({'id':'leave-dev-00-UA','turns':[f"Please request {r['leave_type']} leave for {r['employee_id']} in {r['country']}.",f"From {r['start_date']} through {r['end_date']}."]})
 r=leave['leave-dev-05-UA']['request'];plan.append({'id':'leave-dev-05-UA','turns':[f"Please request {r['leave_type']} leave for {r['employee_id']} in {r['country']} from {r['start_date']} through {r['end_date']}."]})
 files=['config/runtime_manifest_v2.json','config/runtime_selection.json','src/assistant.py','src/runtime_clients.py','src/demo_store.py','evals/smoke_runtime_v2.py','data/eval/shared_qa/dev.jsonl','data/eval/leave_agent/dev.jsonl']
 identity={'hashes':{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in files},'manifest':spec,'plan':plan,'budget':40,'criteria':'Supported policy answer;partial HR with HR;unsupported HR no invented answer;country follow-up+UA;leave missing dates no mutation then approved;pending;cached duplicate unchanged DB/receipts;stable history/public and audit if a real interrupted turn resumes.'}
 path=P/'results.json';s=json.loads(path.read_text()) if path.exists() else {'identity':identity,'status':'not_run','budget':{'used':0,'limit':40},'cases':{},'end_to_end_metrics':None,'real_error_resume_observed':False}
 assert s['identity']==identity,'Frozen v2 identity changed'
 def save():atomic(path,s)
 s['budget']=RequestBudget(s['budget'],save);save()
 if s['status']=='completed':return
 s['status']='running'
 for case in plan:
  cid=case['id'];record=s['cases'].setdefault(cid,{'status':'pending','outputs':[]})
  if record['status'] in ['completed','failed']:continue
  store=DemoStore(ROOT/'var/smoke-runtime-v2'/cid)
  if 'sid' not in record:
   if cid in leave:
    row=leave[cid];db=store.tools(row['reference_timestamp'],row['reference_timezone']);db.load_fixture(row['initial_db']);employee=row['request']['employee_id'];record['initial_db']=db.snapshot()
   else:store.initialize();employee='DEMO-UA-01'
   record['sid']=store.create_session(employee);save()
  app=Assistant(store,model_path=args.model_path,budget=s['budget'])
  for index,text in enumerate(case['turns']):
   if index<len(record['outputs']) and record['outputs'][index]['action']!='error':continue
   prior=store.load_session(record['sid'])['submissions'].get('v2-'+str(index),{}).get('public')
   result=app.handle(record['sid'],text,'v2-'+str(index),timestamp=leave[cid]['reference_timestamp'] if cid in leave else None,resume=True)
   session=store.load_session(record['sid']);turn=session['submissions']['v2-'+str(index)];history=session['history'];record['history_match']=all(history[t['history_index']+1]['text']==t['public']['text'] for t in session['submissions'].values() if t.get('public'))
   record['stable_message_ids_unique']=len({h['id'] for h in history})==len(history)
   if prior and prior['action']=='error' and result['action']!='error':s['real_error_resume_observed']=True
   if cid in leave and index==0:record['db_after_first_turn']=store.tools(leave[cid]['reference_timestamp'],leave[cid]['reference_timezone']).snapshot()
   if index<len(record['outputs']):record['outputs'][index]=result
   else:record['outputs'].append(result)
   save();print(cid,index,result['action'],s['budget']['used'],flush=True)
   if result['action']=='error':
    if result.get('error_code') in ['incomplete_response','invalid_json','invalid_schema']:
     record.update(status='failed',terminal_response_error=True);save();break
    record['status']='blocked';s['status']='partial';s['stop_reason']=result.get('error_code');save();return
  else:record['status']='completed'
  if cid in leave and record['status']=='completed':
   row=leave[cid];tools=store.tools(row['reference_timestamp'],row['reference_timezone']);before=tools.snapshot();session=store.load_session(record['sid']);key=session.get('active_operation')
   if key:
    op=json.loads(store.operation_path(key).read_text());final=op['state'].get('final');expected=json.loads(json.dumps(row['expected_final_db']))
    for request in expected['requests']:
     if request['idempotency_key']==row['request']['idempotency_key']:request['request_id']=key;request['idempotency_key']=key
    def canon(d):return {k:sorted(v,key=lambda r:json.dumps(r,sort_keys=True)) for k,v in d.items()}
    with tools.connect() as db:receipts_before=[dict(r) for r in db.execute('SELECT * FROM mutation_receipts ORDER BY call_id')]
    last=len(case['turns'])-1;duplicate=app.handle(record['sid'],case['turns'][last],'v2-'+str(last));cached=app.repeat(record['sid'])
    with tools.connect() as db:receipts_after=[dict(r) for r in db.execute('SELECT * FROM mutation_receipts ORDER BY call_id')]
    record['leave_audit']={'request_id':key,'final':final,'full_db_match':canon(before)==canon(expected),'actual_final_db':before,'expected_db_runtime_id':expected,'receipts':receipts_after,'tool_calls':op['state']['tool_calls'],'duplicate_public_match':duplicate==op['public'] and cached==op['public'],'duplicate_db_unchanged':before==tools.snapshot(),'duplicate_receipts_unchanged':receipts_before==receipts_after,'staged_remaining':tools.internal_pending()}
  save()
 s['status']='completed';s['stop_reason']=None;save();print(json.dumps({'status':s['status'],'budget':s['budget'],'cases':{k:v['status'] for k,v in s['cases'].items()}}))
if __name__=='__main__':P.mkdir(exist_ok=True);main()
