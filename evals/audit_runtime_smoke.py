"""Read-only runtime smoke outcomes + real cached duplicate-submit check; no API calls."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.assistant import Assistant
from src.demo_store import DemoStore,atomic
P=ROOT/'evals/results/runtime_smoke_v1_1_2026-11-14'
def canonical(db):return {k:sorted(v,key=lambda r:json.dumps(r,sort_keys=True)) for k,v in db.items()}
def main():
 s=json.loads((P/'results.json').read_text());checks={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h for f,h in s['identity']['hashes'].items()};assert all(checks.values())
 leaves={r['id']:r for r in map(json.loads,(ROOT/'data/eval/leave_agent/dev.jsonl').read_text().splitlines())}
 out={'budget':s['budget'],'frozen_hashes_match':checks,'leave_audits':[],'calls':[],'history_inconsistencies':[]}
 oldids={c['response_id'] for c in json.loads((P/'calls_summary.json').read_text())['calls']}
 actualids=set()
 for cid,item in s['cases'].items():
  if 'sid' not in item:continue
  store=DemoStore(ROOT/'var/smoke-runtime-v1'/cid);session=store.load_session(item['sid'])
  for turn in session['submissions'].values():
   if turn.get('public') and turn['public']['text'] not in [h['text'] for h in session['history'] if h['role']=='assistant']:
    out['history_inconsistencies'].append({'case':cid,'current_public':turn['public']['text'],'history':session['history'],'cause':'On resume,public result changed but published history remained the earlier API error.'})
   for stage,call in turn['calls'].items():
    if call.get('raw_response'):
     raw=call['raw_response'];actualids.add(raw['id']);out['calls'].append({'case':cid,'stage':stage,'id':raw['id'],'model':raw.get('model'),'provider':raw.get('provider'),'finish_reason':raw['choices'][0].get('finish_reason'),'usage':raw.get('usage')})
  if cid not in leaves or not session.get('active_operation'):continue
  row=leaves[cid];key=session['active_operation'];op=json.loads(store.operation_path(key).read_text());tools=store.tools(row['reference_timestamp'],row['reference_timezone']);before=tools.snapshot()
  expected=json.loads(json.dumps(row['expected_final_db']))
  for request in expected['requests']:
   if request['idempotency_key']==row['request']['idempotency_key']:request['request_id']=key;request['idempotency_key']=key
  with tools.connect() as db:receipts_before=[dict(r) for r in db.execute('SELECT * FROM mutation_receipts ORDER BY call_id')]
  app=Assistant(store);first=next(iter(session['submissions'].items()));duplicate=app.handle(session['id'],first[1]['text'],first[0]);repeated=app.repeat(session['id'])
  with tools.connect() as db:receipts_after=[dict(r) for r in db.execute('SELECT * FROM mutation_receipts ORDER BY call_id')]
  final=op['state']['final'];audit={'case':cid,'request_id':key,'final':final,'decision_correct':final['decision']==row['expected_decision'],'reason_correct':final['reason']==row['expected_reason'],'full_db_match':canonical(before)==canonical(expected),'actual_final_db':before,'expected_final_db_with_runtime_key':expected,'tool_calls':op['state']['tool_calls'],'receipts':receipts_after,'staging_remaining':tools.internal_pending(),'duplicate_same_public':duplicate==op['public'] and repeated==op['public'],'duplicate_db_unchanged':before==tools.snapshot(),'duplicate_receipts_unchanged':receipts_before==receipts_after}
  from evals.leave_trace_audit_v1_1 import audit_scenario
  adjusted=json.loads(json.dumps(row));adjusted['request']['idempotency_key']=key;audit['workflow']=audit_scenario(adjusted,op['state'])
  out['leave_audits'].append(audit)
  for step in op['state']['steps']:
   raw=op['calls'][str(step['index'])].get('raw_response')
   if raw:
    actualids.add(raw['id']);out['calls'].append({'case':cid,'stage':'leave_agent','id':raw['id'],'model':raw.get('model'),'provider':raw.get('provider'),'finish_reason':raw['choices'][0].get('finish_reason'),'usage':raw.get('usage')})
 out['all_original_six_response_ids_retained']=oldids<=actualids;assert out['all_original_six_response_ids_retained'];out['response_count_vs_attempted']={'unique_responses':len(actualids),'HTTP_model_attempts':s['budget']['used']}
 if len(actualids)!=s['budget']['used']:print('Counting discrepancy:',out['response_count_vs_attempted'])
 out['actual_unique_model_responses']=len(actualids);out['returned_total_cost']=sum(c['usage'].get('cost',0) or 0 for c in out['calls']);assert out['returned_total_cost']==0
 out['isolation']={'smoke_db_root':'var/smoke-runtime-v1','normal_demo_db':'var/demo/nordlight-demo.sqlite','evaluation_db_used':False}
 atomic(P/'completion_audit.json',out)
 print(json.dumps({'budget':out['budget'],'old_calls_retained':out['all_original_six_response_ids_retained'],'history_inconsistencies':len(out['history_inconsistencies']),'leave':[{k:r[k] for k in ['case','request_id','final','full_db_match','duplicate_db_unchanged','duplicate_receipts_unchanged']} for r in out['leave_audits']]},indent=2))
if __name__=='__main__':main()
