"""Operational continuation of the SAME v2 smoke;retain nonretryable429,skip to pending cases."""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.assistant import Assistant
from src.demo_store import DemoStore,atomic
from src.runtime_clients import RuntimeClients,RequestBudget,active_key
P=ROOT/'evals/results/runtime_smoke_v2_2026-11-14'
def canon(d):return {k:sorted(v,key=lambda r:json.dumps(r,sort_keys=True)) for k,v in d.items()}
def main():
 path=P/'results.json';s=json.loads(path.read_text());assert all(hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h for f,h in s['identity']['hashes'].items())
 assert s['identity']['manifest']['version']=='nordlight-runtime-v2'
 pre=json.loads((P/'pending_resume_preflight.json').read_text());key=active_key();alias=pre['alias']
 def save():atomic(path,s)
 s['budget']=RequestBudget(s['budget'],save)
 class CurrentSessionClients(RuntimeClients):
  def client(self,component,ledger,checkpoint,budget=None):
   if active_key()!=key:raise ValueError('Active credential changed during session;stop without switching.')
   ledger.setdefault('credential_alias',alias)
   return super().client(component,ledger,checkpoint,budget)
 leaves={r['id']:r for r in map(json.loads,(ROOT/'data/eval/leave_agent/dev.jsonl').read_text().splitlines())}
 disposition=s.setdefault('continuation_dispositions',{})
 for case in s['identity']['plan']:
  cid=case['id'];record=s['cases'].get(cid)
  if record and record['status'] in ['completed','failed']:continue
  if record and record['status']=='blocked':
   store=DemoStore(ROOT/'var/smoke-runtime-v2'/cid);session=store.load_session(record['sid'])
   blocked=[{'turn':tid,'stage':stage} for tid,t in session['submissions'].items() for stage,c in t['calls'].items() if c.get('attempts') and not c.get('raw_response') and not c.get('retryable')]
   if blocked:
    disposition[cid]={'status':'blocked_retained','reason':'No retryable flag;existing prior-attempt guard disallows retransmission. Keep original HTTP429/output/DB.','stages':blocked};save();continue
  store=DemoStore(ROOT/'var/smoke-runtime-v2'/cid);record=s['cases'].setdefault(cid,{'status':'pending','outputs':[]})
  if 'sid' not in record:
   if cid in leaves:
    row=leaves[cid];db=store.tools(row['reference_timestamp'],row['reference_timezone']);db.load_fixture(row['initial_db']);employee=row['request']['employee_id'];record['initial_db']=db.snapshot()
   else:store.initialize();employee='DEMO-UA-01'
   record['sid']=store.create_session(employee);save()
  app=Assistant(store,clients=CurrentSessionClients(),model_path=Path('/tmp/nordlight-potion-base-8M'),budget=s['budget'])
  for index,text in enumerate(case['turns']):
   if index<len(record['outputs']) and record['outputs'][index]['action']!='error':continue
   prior=store.load_session(record['sid'])['submissions'].get('v2-'+str(index),{}).get('public')
   result=app.handle(record['sid'],text,'v2-'+str(index),timestamp=leaves[cid]['reference_timestamp'] if cid in leaves else None,resume=True)
   ss=store.load_session(record['sid']);record['history_match']=all(ss['history'][t['history_index']+1]['text']==t['public']['text'] for t in ss['submissions'].values() if t.get('public'));record['stable_message_ids_unique']=len({h['id'] for h in ss['history']})==len(ss['history'])
   if prior and prior['action']=='error' and result['action']!='error':s['real_error_resume_observed']=True
   if cid in leaves and index==0:record['db_after_first_turn']=store.tools(leaves[cid]['reference_timestamp'],leaves[cid]['reference_timezone']).snapshot()
   if index<len(record['outputs']):record['outputs'][index]=result
   else:record['outputs'].append(result)
   save();print(cid,index,result['action'],s['budget']['used'],flush=True)
   if result['action']=='error':
    if result.get('error_code') in ['incomplete_response','invalid_json','invalid_schema']:
     record.update(status='failed',terminal_response_error=True);save();break
    record['status']='blocked';s.update(status='partial',stop_reason=result.get('error_code'));save();return
  else:record['status']='completed'
  if cid in leaves and record['status']=='completed':
   row=leaves[cid];tools=store.tools(row['reference_timestamp'],row['reference_timezone']);before=tools.snapshot();ss=store.load_session(record['sid']);key_id=ss.get('active_operation')
   if key_id:
    op=json.loads(store.operation_path(key_id).read_text());expected=json.loads(json.dumps(row['expected_final_db']))
    for request in expected['requests']:
     if request['idempotency_key']==row['request']['idempotency_key']:request['request_id']=key_id;request['idempotency_key']=key_id
    with tools.connect() as db:before_receipts=[dict(r) for r in db.execute('SELECT * FROM mutation_receipts ORDER BY call_id')]
    budget_before=s['budget']['used'];last=len(case['turns'])-1
    duplicate=app.handle(record['sid'],case['turns'][last],'v2-'+str(last));cached=app.repeat(record['sid'])
    with tools.connect() as db:receipts=[dict(r) for r in db.execute('SELECT * FROM mutation_receipts ORDER BY call_id')]
    from evals.leave_trace_audit_v1_1 import audit_scenario
    adjusted=json.loads(json.dumps(row));adjusted['request']['idempotency_key']=key_id
    record['leave_audit']={'request_id':key_id,'final':op['state'].get('final'),'full_db_match':canon(before)==canon(expected),'actual_final_db':before,'expected_db_runtime_id':expected,'receipts':receipts,'tool_calls':op['state']['tool_calls'],'duplicate_public_match':duplicate==op['public'] and cached==op['public'],'duplicate_db_unchanged':before==tools.snapshot(),'duplicate_receipts_unchanged':before_receipts==receipts,'duplicate_model_requests':s['budget']['used']-budget_before,'staged_remaining':tools.internal_pending(),'workflow':audit_scenario(adjusted,op['state'])}
  save()
 s.update(status='partial',stop_reason='retained_nonretryable_country_turn');s['available_pending_cases_finished']=True;save();print(json.dumps({'status':s['status'],'budget':s['budget'],'cases':{k:v['status'] for k,v in s['cases'].items()}}))
if __name__=='__main__':main()
