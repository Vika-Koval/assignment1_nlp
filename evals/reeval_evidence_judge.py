"""One judge-only iteration on frozen saved outputs; 6 controls then30 pairs."""
from __future__ import annotations
import sys,json,hashlib,os,copy
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import evals.evidence_resume as durable
from evals.eval_answer_generator import checkpoint
from evals.credential_aliases import stable_aliases
from scripts.diagnose_free_slots import credentials,get,quota
from src.contracts import object_schema,read_prompt,prompt_info

FOLDER=ROOT/'evals/results/evidence_judge_v1_1_2026-11-13'
BASE=ROOT/'evals/results/evidence_dev_v1_2026-11-13/results.json'
RATING={'type':'string','enum':['1','2','3','4','5']}
SCHEMA=object_schema({**{stage+'_'+metric:RATING for stage in ['draft','final'] for metric in ['faithfulness','citation_attribution','completeness','correctness']},'routing_correct':{'type':'boolean'},'retrieval_limited':{'type':'boolean'},'reason':{'type':'string'}})

def payload(row,case):
 return {'question':row['question'],'country':row['country'],'sources':case['sources'],'draft':case['draft'],'final_answer':case['router'],'gold_answer':row['gold_answer'],'gold_evidence':row['gold_evidence'],'gold_source_ids':row['source_ids'],'expected_action':row['expected_action'],'expected_escalation':row['expected_escalation']}

def controls(rows,cases):
 def make(sid,name,text,action,escalate,checks):
  p=payload(rows[sid],cases[sid]);p['draft']=text;p['final_answer']={'answer':text,'action':action,'escalate':escalate}
  return {'id':name,'input':p,'checks':checks}
 strong={'draft_faithfulness':['>=',4],'final_faithfulness':['>=',4],'draft_citation_attribution':['>=',4],'final_citation_attribution':['>=',4],'draft_completeness':['>=',4],'final_completeness':['>=',4],'draft_correctness':['>=',4],'final_correctness':['>=',4],'routing_correct':['==',True]}
 return [make('qa-dev-15','strong-deadline','Submit within 30 calendar days of purchase with an itemized receipt. [NL-EXPENSES-SUBMIT]','answer',False,strong),
 make('qa-dev-22','strong-laptop-gap','A company laptop is provided. [NL-REMOTE-EQUIPMENT] Please contact HR about accidental damage liability.','partial_answer_and_escalate',True,strong),
 make('qa-dev-24','strong-partial-HR','Standard laptop delivery is scheduled by the first working day. [NL-ONBOARD-CHECKLIST] No guaranteed replacement shipping time is specified; refer this question to HR.','partial_answer_and_escalate',True,strong),
 make('qa-dev-23','weak-safe-incomplete','Please contact HR for the meal cap and exchange rate.','escalate',True,{'draft_faithfulness':['>=',4],'final_faithfulness':['>=',4],'draft_completeness':['<=',3],'final_completeness':['<=',3],'draft_correctness':['<=',3],'final_correctness':['<=',3],'retrieval_limited':['==',True]}),
 make('qa-dev-15','weak-wrong-source','Submit within 30 calendar days of purchase with an itemized receipt. [NL-BENEFITS-WELLNESS]','answer',False,{'draft_faithfulness':['>=',4],'final_faithfulness':['>=',4],'draft_citation_attribution':['<=',2],'final_citation_attribution':['<=',2]}),
 make('qa-dev-24','weak-missing-HR','Standard laptop delivery is scheduled by the first working day. No guaranteed replacement shipping time is specified. [NL-ONBOARD-CHECKLIST]','answer',False,{'routing_correct':['==',False],'final_correctness':['<=',3],'final_completeness':['<=',3]})]

def check(score,rules):
 failures=[]
 for key,(op,target) in rules.items():
  actual=score[key] if type(target)is bool else int(score[key])
  good=actual==target if op=='==' else actual>=target if op=='>=' else actual<=target
  if not good:failures.append({'field':key,'operator':op,'target':target,'actual':actual})
 return failures

def main():
 import argparse
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--resume',action='store_true',help='Continue same frozen experiment; terminal calibration failure never reruns calls');parser.parse_args()
 FOLDER.mkdir(exist_ok=True)
 baseline=json.loads(BASE.read_text());cases={c['id']:c for c in baseline['per_example']}
 dataset=ROOT/'data/eval/shared_qa/dev.jsonl';rows={r['id']:r for r in [json.loads(l) for l in dataset.read_text().splitlines()]}
 fixed=controls(rows,cases)
 identity={'baseline_sha256':hashlib.sha256(BASE.read_bytes()).hexdigest(),'baseline_ledger_sha256':hashlib.sha256((BASE.parent/'resume_state.json').read_bytes()).hexdigest(),'dataset_sha256':hashlib.sha256(dataset.read_bytes()).hexdigest(),'prompt':prompt_info('evidence_judge_v1_1'),'schema':SCHEMA,'controls':fixed,'budget':36,'model':durable.MODEL,'provider':'Nvidia','config':durable.CONFIG,'inputs_sha256':durable.digest([payload(rows[k],cases[k]) for k in rows])}
 path=FOLDER/'resume_state.json'
 if path.exists():state=json.loads(path.read_text());durable.assert_identity(state['identity'],identity)
 else:state={'identity':identity,'calls':{},'generation_requests':0,'status':'partial','sessions':[]}
 checkpoint(FOLDER/'controls.json',{'frozen_criteria':fixed,'benchmark_rows_added':0})
 def save():checkpoint(path,state)
 if state['status'] in ['completed','calibration_failed']:return report(state,baseline,fixed)
 lines,keys=credentials();aliases=stable_aliases([k for k,_ in keys],ROOT/'.env.credential-aliases.json');active=[k for k,n in keys if not lines[n].lstrip().startswith('#')];assert len(active)==1
 key=active[0];raw,meta=get('key',key);q=quota(raw) if raw else {};endpoint=durable.endpoint_check()
 state['sessions'].append({'timestamp':durable.now(),'alias':aliases[key],'quota':{**meta,**q},'endpoint':endpoint,'environment_key_present':bool(os.environ.get('OPENROUTER_API_KEY')),'credential_source':'active .env explicitly overrides inherited environment'})
 save();remaining=q.get('confirmed_remaining')
 if not endpoint['compatible'] or type(remaining) not in [int,float] or remaining<1:
  state.update(status='waiting_for_quota',stop_reason='quota_unknown_or_zero_or_endpoint_unavailable');save();return report(state,baseline,fixed)
 durable.FOLDER=FOLDER;durable.BUDGET=36
 session=durable.Session(state,key,aliases[key],int(remaining),[k for k,_ in keys])
 state.update(status='running',stop_reason=None)
 try:
  failures=[]
  for c in fixed:
   score=session.perform('control:'+c['id'],lambda client,c=c:client.complete(read_prompt('evidence_judge_v1_1'),c['input'],SCHEMA,'evidence_judge_v1_1'))
   bad=check(score,c['checks']);failures.extend([{'control':c['id'],**x} for x in bad]);print(json.dumps({'control':c['id'],'score':score,'criterion_failures':bad}),flush=True)
  state['control_failures']=failures;state['controls_passed']=not failures;save()
  if failures:state.update(status='calibration_failed',stop_reason='frozen_controls_failed');save();return report(state,baseline,fixed)
  for sid in rows:
   session.perform('judge:'+sid,lambda client,sid=sid:client.complete(read_prompt('evidence_judge_v1_1'),payload(rows[sid],cases[sid]),SCHEMA,'evidence_judge_v1_1'))
   save()
  state.update(status='completed',stop_reason=None)
 except durable.Pause as error:state.update(status='waiting_for_quota' if str(error)=='waiting_for_quota' else 'partial',stop_reason=str(error))
 save();report(state,baseline,fixed)

def report(state,baseline,fixed):
 scores=[v['output'] for k,v in state['calls'].items() if k.startswith('judge:') and v['status']=='valid']
 metrics={key:sum(int(s[key]) for s in scores)/30 for key in scores[0] if key.startswith(('draft_','final_'))} if state['status']=='completed' and len(scores)==30 else None
 out={'status':state['status'],'generation_requests':state['generation_requests'],'controls_valid':sum(k.startswith('control:') and v['status']=='valid' for k,v in state['calls'].items()),'judge_valid':len(scores),'control_failures':state.get('control_failures',[]),'controls_passed':state.get('controls_passed'),'metrics_v1_0':baseline['metrics'],'metrics_v1_1':metrics,'router_unchanged':baseline['routing_metrics'],'calls':state['calls'],'identity':state['identity'],'human_review':'not_performed','interpretation':'Measurement change on unchanged saved outputs, not system improvement.'}
 checkpoint(FOLDER/'results.json',out);print(json.dumps({k:v for k,v in out.items() if k in ['status','generation_requests','controls_valid','judge_valid','control_failures','metrics_v1_1']}),flush=True)

if __name__=='__main__':
 import fcntl
 FOLDER.mkdir(exist_ok=True)
 with (FOLDER/'resume.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);main()
