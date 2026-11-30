"""User-authorized supplemental missing-date smoke, same frozen runtime and shared40 budget."""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.assistant import Assistant
from src.demo_store import DemoStore,atomic
from src.runtime_clients import RequestBudget
FOLDER=ROOT/'evals/results/runtime_smoke_v1_1_2026-11-14'

def main():
 parent_path=FOLDER/'results.json';parent=json.loads(parent_path.read_text())
 assert parent['status']=='completed','Complete original plan before supplement'
 assert all(hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h for f,h in parent['identity']['hashes'].items())
 row=next(r for r in map(json.loads,(ROOT/'data/eval/leave_agent/dev.jsonl').read_text().splitlines()) if r['id']=='leave-dev-00-UA')
 r=row['request'];texts=[f"Please request {r['leave_type']} leave for {r['employee_id']} in {r['country']}.",f"From {r['start_date']} through {r['end_date']}."]
 identity={'parent_identity':hashlib.sha256(json.dumps(parent['identity'],sort_keys=True).encode()).hexdigest(),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'texts':texts,'reference_timestamp':row['reference_timestamp'],'fixture_sha256':hashlib.sha256(json.dumps(row['initial_db'],sort_keys=True).encode()).hexdigest(),'budget':'shared parent40,not40new','criteria':['first turn asks for dates without any DB mutation','second turn approved/all_checks_pass with matching full DB and trusted receipts','duplicate same submission does not invoke model/tools or change DB']}
 path=FOLDER/'clarification_supplement.json';state=json.loads(path.read_text()) if path.exists() else {'identity':identity,'outputs':[],'status':'pending'}
 assert state['identity']==identity
 def save():atomic(parent_path,parent);atomic(path,state)
 parent['budget']=RequestBudget(parent['budget'],save)
 store=DemoStore(ROOT/'var/smoke-runtime-v1/leave-date-clarification');tools=store.tools(row['reference_timestamp'],row['reference_timezone'])
 if 'sid' not in state:
  assert not tools.snapshot()['employees'];tools.load_fixture(row['initial_db']);state.update(sid=store.create_session(r['employee_id']),initial_snapshot=tools.snapshot(),initial_requests_used=parent['budget']['used']);save()
 if state['status']=='completed':return
 app=Assistant(store,model_path=Path('/tmp/nordlight-potion-base-8M'),budget=parent['budget'])
 for index,text in enumerate(texts):
  if index<len(state['outputs']) and state['outputs'][index]['action']!='error':continue
  result=app.handle(state['sid'],text,'date-clarification-'+str(index),timestamp=row['reference_timestamp'],resume=True)
  if index<len(state['outputs']):state['outputs'][index]=result
  else:state['outputs'].append(result)
  if index==0:state['after_first_turn']=tools.snapshot()
  save()
  if result['action']=='error':state['status']='blocked';save();return
 state.update(status='completed',actual_final_db=tools.snapshot(),requests_used=parent['budget']['used']-state['initial_requests_used']);save()
 print(json.dumps({'status':state['status'],'total_budget':parent['budget'],'outputs':state['outputs']}))
if __name__=='__main__':main()
