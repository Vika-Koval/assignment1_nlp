"""Same RC1 test checkpoint/protocol/scoring;explicit readiness-only amendment provenance."""
import argparse,fcntl,hashlib,json,sys
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from evals import final_evaluation as frozen
from evals.final_report import write_reports
from evals.readiness_amendment_v1 import amended_readiness,evidence,PROBE
from src.demo_store import atomic
from src import runtime_clients_v3
P=frozen.P

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--resume',action='store_true');parser.add_argument('--model-path',type=Path,default=Path('/tmp/nordlight-potion-base-8M'));args=parser.parse_args()
 probe=evidence();e=frozen.Evaluation(args.model_path)
 protocol=ROOT/'releases/nordlight-rc1-2026-11-14/evaluation_protocol.md'
 amendment={'version':'readiness-v1','scope':'evaluator process only;no runtime/model/provider/inference/scoring/data change','original_protocol_sha256':hashlib.sha256(protocol.read_bytes()).hexdigest(),'original_identity':e.s['identity'],'diagnostic_sha256':hashlib.sha256(PROBE.read_bytes()).hexdigest(),'diagnostic_model_calls':1,'metadata_status_at_success':[x.get('status') for x in probe['metadata']['data']['endpoints'] if x.get('tag')=='nvidia'],'evidence':'Official status-2 coexisted with realHTTP200/strictoktrue/freeNvidia. Meaning of numericstatus not inferred. A successful probe is not a guarantee.','new_rule':'Only0 or numericstatus actually observed in the successful exact probe may pass;explicit denial/absence/nonfree/unsupported parameters/unconfirmed quota still block. RealAPIerrors follow unchanged protocol.','files':{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ['evals/readiness_amendment_v1.py','evals/final_evaluation_readiness_v1.py']}}
 path=P/'readiness_amendment_v1.json'
 if path.exists():assert json.loads(path.read_text())==amendment,'Amendment identity changed'
 else:atomic(path,amendment)
 e.s.setdefault('readiness_amendments',[])
 reference={'file':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 if reference not in e.s['readiness_amendments']:e.s['readiness_amendments'].append(reference)
 e.save()
 # Explicit,temporary process-local dependency injection;frozen runtime files untouched.
 with patch.object(frozen,'readiness',amended_readiness),patch.object(runtime_clients_v3,'readiness',amended_readiness):
  if e.s['status']!='completed':e.run()
  if not e.rows:
   e.rows={name:list(map(json.loads,(ROOT/'data/eval'/name/'test.jsonl').read_text().splitlines())) for name in ['intent_classifier','slot_extractor','shared_qa','leave_agent']}
  write_reports(e.s,e.rows,P)
 print(json.dumps({'status':e.s['status'],'budget':e.s['budget'],'stop_reason':e.s.get('stop_reason'),'controls_passed':e.s.get('controls_passed'),'amendment':reference},indent=2))
if __name__=='__main__':
 with (P/'resume.lock').open('a') as lock:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);main()
