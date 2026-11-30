"""Recount saved RC1 traces only; preserve legacy output and frozen experiment identity."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
from evals.final_evaluation import P,ROOT,RELEASE,verify_release
from evals.leave_trace_audit_v1_1 import audit_all as legacy_audit
from evals.leave_trace_audit_v1_2 import audit_all
from src.demo_store import atomic


def main():
 verify_release()
 folder=P/'workflow_audit_v1_2';folder.mkdir(exist_ok=True)
 state_path=P/'state.json';state=json.loads(state_path.read_text())
 rows=[json.loads(line) for line in (ROOT/'data/eval/leave_agent/test.jsonl').read_text().splitlines()]
 def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
 provenance={'version':'workflow-audit-v1.2','scope':'Evaluator-only: distinct required balance years; no system inference or gold changes',
  'original_protocol_sha256':sha(RELEASE/'evaluation_protocol.md'),'original_identity':state['identity'],
  'files':{f:sha(ROOT/f) for f in ['evals/leave_trace_audit_v1_2.py','evals/audit_final_leave_workflow_v1_2.py','tests/test_leave_audit_v1_2.py']},
  'contract':'Annual/unpaid: one balance read per affected charged year using frozen DBTools.charge. Independent reads any order before decide; create before decide. Same-year duplicates, wrong arguments/years, missing checks and extra tools fail. No-case-ID rules. Terminal full metric N=30; pending workflow null.',
  'legacy_results':'Frozen final_report.py continues to produce historical v1.1 workflow tally. This sidecar supersedes ONLY its workflow/extra-call interpretation; raw results and other metrics unchanged.'}
 provenance_path=folder/'amendment.json'
 if provenance_path.exists():assert json.loads(provenance_path.read_text())==provenance,'Amendment fingerprint changed'
 else:
  atomic(folder/'legacy_audit_before.json',legacy_audit(rows,state['leave']))
  atomic(folder/'legacy_leave_report_before.json',json.loads((P/'leave_agent.json').read_text()))
  atomic(provenance_path,provenance)
 old=legacy_audit(rows,state['leave']);new=audit_all(rows,state['leave'])
 changes=[{'id':a['id'],'old_workflow':b['workflow_compliance'],'new_workflow':a['workflow_compliance'],'old_extra_calls':b['extra_tool_calls'],'new_extra_calls':a['extra_tool_calls'],'required_years':a['required_balance_years']} for a,b in zip(new['records'],old['records']) if a['workflow_compliance']!=b['workflow_compliance'] or a['extra_tool_calls']!=b['extra_tool_calls']]
 new.update(updated_at=datetime.now(timezone.utc).isoformat(),source_state_sha256=sha(state_path),amendment_sha256=sha(provenance_path),changes_vs_legacy=changes)
 atomic(folder/'audit.json',new)
 atomic(folder/'legacy_audit_at_current_progress.json',old)
 print(json.dumps({k:new[k] for k in ['version','N_terminal','proposed','executed','blocked','workflow_compliant','workflow_compliance','argument_violating_calls']}))
if __name__=='__main__':main()
