"""Read-only scoring/comparison of frozen pre-integration outputs; no API calls."""
import json,hashlib
from pathlib import Path
from evals.eval_answer_generator import checkpoint
ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'evals/results/preintegration_checks_v1_2026-11-14'
def main():
 state=json.loads((FOLDER/'resume_state.json').read_text())
 old=json.loads((ROOT/'evals/results/slot_nemotron_full_dev_v1_2026-11-13/results.json').read_text())
 new=json.loads((FOLDER/'slots_results.json').read_text())
 checks={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in state['identity']['hashes'].items()};assert all(checks.values())
 oldby={c['id']:c for c in old['per_example']};rows={r['id']:r for r in map(json.loads,(ROOT/'data/eval/slot_extractor/dev.jsonl').read_text().splitlines())}
 changes=[];regressions=[]
 for c in new['per_example']:
  prev=oldby[c['id']];gold=rows[c['id']];before=prev.get('output');after=c.get('output')
  for key in ['slots','missing_fields','ambiguous_fields','validation_errors','expected_action']:
   expected=gold['gold_slots'] if key=='slots' else gold[key]
   a=before.get(key) if before else None;b=after.get(key) if after else None
   def equal(x,y):return set(x)==set(y) if isinstance(x,list) and isinstance(y,list) else x==y
   if equal(a,b):continue
   entry={'id':c['id'],'field':key,'expected':expected,'v1_0':a,'v1_1':b,'previously_correct':equal(a,expected),'now_correct':equal(b,expected)}
   changes.append(entry)
   if entry['previously_correct'] and not entry['now_correct']:regressions.append(entry)
 comparison={'kind':'same_model_same_dev_prompt_comparison','N':30,'status':new['status'],'v1_0':{k:old[k] for k in ['metrics','N_valid','diagnostic_discrepancies']},'v1_1':{k:new[k] for k in ['metrics','N_valid','diagnostic_discrepancies']},'all_changed_outputs':changes,'exact_field_or_diagnostic_regressions':regressions,'protected_hashes_all_match':all(checks.values()),'protected_hash_count':len(checks),'note':'Regression means a previously correct field/diagnostic becomes incorrect; changed-but-still-wrong outputs are changes, not automatically regressions.'}
 checkpoint(FOLDER/'comparison.json',comparison)
 supplement=json.loads((FOLDER/'leave_supplemental.json').read_text()) if (FOLDER/'leave_supplemental.json').exists() else None
 print(json.dumps({'requests':state['requests'],'status':state['status'],'slots_metrics':new['metrics'],'diagnostics':new['diagnostic_discrepancies'],'regressions':regressions,'supplemental':{k:supplement[k] for k in ['status','final','full_db_match','charges_match','model_requests','proposal_audit']} if supplement else None},indent=2))
if __name__=='__main__':main()
