"""Isolated gate replay:30 saved drafts, no generation/retrieval/judge calls."""
from __future__ import annotations
import argparse,json,hashlib,os,sys,fcntl
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import evals.evidence_resume as durable
from evals.credential_aliases import stable_aliases
from evals.eval_answer_generator import checkpoint
from scripts.diagnose_free_slots import credentials,get,quota
from src.contracts import prompt_info
from src.escalation_router_v1_1 import route,SCHEMA
FOLDER=ROOT/'evals/results/gate_replay_v1_1_2026-11-13'
BASE=ROOT/'evals/results/evidence_dev_v1_2026-11-13/results.json'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--resume',action='store_true');parser.parse_args()
 baseline=json.loads(BASE.read_text());rows=[json.loads(l) for l in (ROOT/'data/eval/shared_qa/dev.jsonl').read_text().splitlines()];byid={r['id']:r for r in rows};cases=baseline['per_example'];assert len(cases)==30
 inputs=[{'question':c['input']['question'],'country':c['input']['country'],'sources':c['sources'],'draft':c['draft']} for c in cases]
 identity={'baseline_sha256':sha(BASE),'baseline_ledger_sha256':sha(BASE.parent/'resume_state.json'),'dataset_sha256':sha(ROOT/'data/eval/shared_qa/dev.jsonl'),'catalog_sha256':sha(ROOT/'data/policies/source_catalog.json'),'inputs_sha256':durable.digest(inputs),'prompt':prompt_info('escalation_router_v1_1'),'module_sha256':sha(ROOT/'src/escalation_router_v1_1.py'),'schema':SCHEMA,'model':durable.MODEL,'config':durable.CONFIG,'provider':'Nvidia','budget':30,'evaluator_results_sha256':sha(ROOT/'evals/results/evidence_judge_v1_2_2026-11-13/results.json')}
 path=FOLDER/'resume_state.json'
 state=json.loads(path.read_text()) if path.exists() else {'identity':identity,'calls':{},'sessions':[],'generation_requests':0,'status':'partial'}
 durable.assert_identity(state['identity'],identity)
 def save():checkpoint(path,state)
 if state['status']=='completed':return report(state,baseline,byid)
 lines,keys=credentials();aliases=stable_aliases([k for k,_ in keys],ROOT/'.env.credential-aliases.json');active=[k for k,n in keys if not lines[n].lstrip().startswith('#')];assert len(active)==1;key=active[0]
 raw,meta=get('key',key);q=quota(raw) if raw else {};endpoint=durable.endpoint_check();state['sessions'].append({'timestamp':durable.now(),'alias':aliases[key],'quota':{**meta,**q},'endpoint':endpoint,'environment_key_present':bool(os.environ.get('OPENROUTER_API_KEY'))});save()
 left=q.get('confirmed_remaining')
 if not endpoint['compatible'] or type(left) not in [int,float] or left<1:state.update(status='waiting_for_quota',stop_reason='quota_unknown_or_zero_or_endpoint_unavailable');save();return report(state,baseline,byid)
 durable.FOLDER=FOLDER;durable.BUDGET=30;session=durable.Session(state,key,aliases[key],int(left),[k for k,_ in keys]);state.update(status='running',stop_reason=None)
 try:
  for c,inp in zip(cases,inputs):
   session.perform('gate:'+c['id'],lambda client,inp=inp:route(**inp,client=client));save();report(state,baseline,byid,quiet=True)
  state.update(status='completed',stop_reason=None)
 except durable.Pause as error:state.update(status='waiting_for_quota' if str(error)=='waiting_for_quota' else 'partial',stop_reason=str(error))
 save();report(state,baseline,byid)

def report(state,baseline,rows,quiet=False):
 records=[]
 for c in baseline['per_example']:
  call=state['calls'].get('gate:'+c['id'])
  if call:records.append({'id':c['id'],'input':c['input'],'saved_draft':c['draft'],'old_gate':c['router'],'new_gate':call.get('output'),'status':call['status'],'gold_action':rows[c['id']]['expected_action'],'gold_escalation':rows[c['id']]['expected_escalation'],'trace':call.get('trace')})
 def metrics(which):
  tp=fp=fn=tn=match=0
  for c in records:
   pred=c[which];g=c['gold_escalation'];p=pred['escalate'];tp+=g and p;fp+=not g and p;fn+=g and not p;tn+=not g and not p;match+=pred['action']==c['gold_action']
  return {'N':30,'action_match':match,'tp':tp,'fp':fp,'fn':fn,'tn':tn,'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None}
 complete=state['status']=='completed' and len(records)==30 and all(c['status']=='valid' for c in records)
 changes=[{**c,'regression':c['old_gate']['action']==c['gold_action'] and c['new_gate']['action']!=c['gold_action']} for c in records if c['status']=='valid' and c['old_gate']!=c['new_gate']]
 out={'status':state['status'],'generation_requests':state['generation_requests'],'N_valid':sum(c['status']=='valid' for c in records),'N_planned':30,'metrics_old':metrics('old_gate') if complete else None,'metrics_new':metrics('new_gate') if complete else None,'records':records,'changes':changes,'identity':state['identity'],'judge_scores_for_new_answers':None,'interpretation':'Isolated gate replay on frozen drafts/sources, not a new end-to-end run.'}
 checkpoint(FOLDER/'results.json',out)
 if not quiet:print(json.dumps({k:out[k] for k in ['status','generation_requests','N_valid','metrics_old','metrics_new']}),flush=True)
if __name__=='__main__':
 FOLDER.mkdir(exist_ok=True)
 with (FOLDER/'resume.lock').open('a') as lock:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);main()
