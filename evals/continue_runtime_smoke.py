"""Continue independent pending cases after a durable terminal response error; no retries."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.demo_store import DemoStore,atomic
from src.assistant import Assistant
from src.runtime_clients import RequestBudget
FOLDER=ROOT/'evals/results/runtime_smoke_v1_1_2026-11-14'
def main():
 path=FOLDER/'results.json';s=json.loads(path.read_text())
 assert all(hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h for f,h in s['identity']['hashes'].items())
 def save():atomic(path,s)
 s['budget']=RequestBudget(s['budget'],save)
 leaves={r['id']:r for r in map(json.loads,(ROOT/'data/eval/leave_agent/dev.jsonl').read_text().splitlines())}
 for case in s['identity']['plan']:
  cid=case['id'];saved=s['cases'].get(cid)
  if saved and saved['status'] in ['completed','failed']:continue
  if saved and saved.get('outputs') and saved['outputs'][-1].get('error_code') in ['incomplete_response','invalid_json','invalid_schema']:
   saved.update(status='failed',terminal_response_retained=True);save();continue
  if cid=='repeat-leave':
   prior=s['cases']['leave-dev-05-UA'];store=DemoStore(ROOT/'var/smoke-runtime-v1/leave-dev-05-UA');app=Assistant(store)
   s['cases'][cid]={'status':'completed','public':app.repeat(prior['sid'])};save();continue
  store=DemoStore(ROOT/'var/smoke-runtime-v1'/cid)
  saved=s['cases'].setdefault(cid,{'status':'pending','outputs':[]})
  if 'sid' not in saved:
   if cid in leaves:
    row=leaves[cid];store.tools(row['reference_timestamp'],row['reference_timezone']).load_fixture(row['initial_db']);employee=row['request']['employee_id']
   else:store.initialize();employee='DEMO-UA-01'
   saved['sid']=store.create_session(employee);save()
  app=Assistant(store,model_path=Path('/tmp/nordlight-potion-base-8M'),budget=s['budget'])
  for index,text in enumerate(case['turns']):
   if index<len(saved['outputs']) and saved['outputs'][index]['action']!='error':continue
   result=app.handle(saved['sid'],text,'smoke-'+str(index),timestamp=leaves[cid]['reference_timestamp'] if cid in leaves else None,resume=True)
   if index<len(saved['outputs']):saved['outputs'][index]=result
   else:saved['outputs'].append(result)
   save();print(cid,result['action'],s['budget']['used'],flush=True)
   if result['action']=='error':
    if result.get('error_code') in ['incomplete_response','invalid_json','invalid_schema']:
     saved.update(status='failed',terminal_response_retained=True);save();break
    saved['status']='blocked';s['status']='partial';save();return
  else:saved['status']='completed'
  save()
 s['status']='completed';s['stop_reason']=None;s['continuation_driver']='evals/continue_runtime_smoke.py';save()
 print(json.dumps({'status':s['status'],'budget':s['budget'],'cases':{k:v['status'] for k,v in s['cases'].items()}}))
if __name__=='__main__':main()
