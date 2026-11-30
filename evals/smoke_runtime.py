"""Bounded real integration smoke; no judge/benchmark metrics or component replacements."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.assistant import Assistant
from src.demo_store import DemoStore,atomic
from src.runtime_clients import RuntimeClients,active_key,read_api,readiness,RuntimeBlocked,RequestBudget
from evals.credential_aliases import stable_aliases
from scripts.diagnose_free_slots import credentials,quota
FOLDER=ROOT/'evals/results/runtime_smoke_v1_1_2026-11-14'
BUDGET=40

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--resume',action='store_true');parser.add_argument('--model-path',type=Path,default=Path('/tmp/nordlight-potion-base-8M'));args=parser.parse_args()
 qa={r['id']:r for r in map(json.loads,(ROOT/'data/eval/shared_qa/dev.jsonl').read_text().splitlines())}
 leaves={r['id']:r for r in map(json.loads,(ROOT/'data/eval/leave_agent/dev.jsonl').read_text().splitlines())}
 plan=[{'id':k,'source_dataset':'shared_qa/dev.jsonl','turns':[qa[k]['question']]+(['UA'] if k=='qa-dev-29' else [])} for k in ['qa-dev-00','qa-dev-24','qa-dev-25','qa-dev-29']]
 for k in ['leave-dev-00-UA','leave-dev-05-UA']:
  r=leaves[k]['request'];plan.append({'id':k,'source_dataset':'leave_agent/dev.jsonl','turns':[f"Please request {r['leave_type']} leave for {r['employee_id']} in {r['country']} from {r['start_date']} through {r['end_date']}."]})
 plan.append({'id':'repeat-leave','turns':[],'source':'Repeat completed leave-dev-05-UA operation, zero API calls'})
 files=['config/runtime_manifest.json','src/runtime_clients.py','src/assistant.py','src/demo_store.py','evals/smoke_runtime.py','data/eval/shared_qa/dev.jsonl','data/eval/leave_agent/dev.jsonl']
 identity={'hashes':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files},'plan':plan,'budget':BUDGET,'notes':'Existing dev inputs, explicit UA follow-up; leave request rendered from allowed request fields, never expected/gold input. Fresh fixture DB per leave; no evaluation DB opened.'}
 path=FOLDER/'results.json';state=json.loads(path.read_text()) if path.exists() else {'identity':identity,'budget':{'used':0,'limit':BUDGET},'sessions':[],'cases':{},'status':'not_run','end_to_end_metrics':None}
 if state['identity']!=identity:raise ValueError('Frozen smoke identity changed')
 def save():atomic(path,state)
 state['budget']=RequestBudget(state['budget'],save)
 if state['status']=='completed':return
 # Persist the plan BEFORE any official API read or model dispatch.
 save();key=active_key();_,keys=credentials();aliases=stable_aliases([k for k,_ in keys],ROOT/'.env.credential-aliases.json')
 raw=read_api('key',key);session={'alias':aliases[key],'quota':quota(raw),'checks':{}}
 state['sessions'].append(session);save()
 for name in ['intent_classifier','slot_extractor','leave_agent']:
  try:session['checks'][name]={'status':'available',**readiness(name,key,RuntimeClients().spec)}
  except RuntimeBlocked as e:session['checks'][name]={'status':'blocked','code':e.code,'reason':str(e)}
  save()
 # Always exercise the real public orchestration boundary for the first pending case.
 last=None
 for case in plan:
  cid=case['id']
  if state['cases'].get(cid,{}).get('status')=='completed':continue
  if cid=='repeat-leave':
   if last:
    assistant,sid=last;state['cases'][cid]={'status':'completed','public':assistant.repeat(sid)};save()
   continue
  store=DemoStore(ROOT/'var/smoke-runtime-v1'/cid)
  saved=state['cases'].setdefault(cid,{'status':'pending','outputs':[]})
  if 'sid' not in saved:
   if cid in leaves:
    row=leaves[cid];tools=store.tools(row['reference_timestamp'],row['reference_timezone']);tools.load_fixture(row['initial_db']);employee=row['request']['employee_id']
   else:store.initialize();employee='DEMO-UA-01'
   saved['sid']=store.create_session(employee);save()
  assistant=Assistant(store,model_path=args.model_path,budget=state['budget']);sid=saved['sid'];last=(assistant,sid)
  for index,text in enumerate(case['turns']):
   if index<len(saved['outputs']) and saved['outputs'][index]['action']!='error':continue
   result=assistant.handle(sid,text,'smoke-'+str(index),timestamp=leaves[cid]['reference_timestamp'] if cid in leaves else None,resume=True)
   if index<len(saved['outputs']):saved['outputs'][index]=result
   else:saved['outputs'].append(result)
   save()
   if result['action']=='error':
    saved['status']='blocked';state.update(status='blocked' if not state['budget']['used'] else 'partial',stop_reason=result['error_code']);save();print(json.dumps({'status':state['status'],'requests':state['budget']['used'],'reason':state['stop_reason'],'checks':session['checks']}));return
  saved['status']='completed';save()
 state['status']='completed';save();print(json.dumps({'status':state['status'],'requests':state['budget']['used'],'N_cases':len(state['cases']),'benchmark':False}))
if __name__=='__main__':FOLDER.mkdir(exist_ok=True);main()
