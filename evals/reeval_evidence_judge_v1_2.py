"""One judge-only iteration on frozen saved outputs; 8 controls then30 pairs."""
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

FOLDER=ROOT/'evals/results/evidence_judge_v1_2_2026-11-13'
BASE=ROOT/'evals/results/evidence_dev_v1_2026-11-13/results.json'
RATING={'type':'string','enum':['1','2','3','4','5']}
SCHEMA=object_schema({**{stage+'_'+metric:RATING for stage in ['draft','final'] for metric in ['faithfulness','citation_attribution','completeness','correctness']},'reason':{'type':'string'}})

def deterministic_routing(prediction,row):
 return {'predicted_action':prediction['action'],'expected_action':row['expected_action'],
 'action_match':prediction['action']==row['expected_action'],'predicted_escalation':prediction['escalate'],
 'expected_escalation':row['expected_escalation'],'binary_match':prediction['escalate']==row['expected_escalation']}

def payload(row,case):
 actual=case['sources'];present={s['source_id'] for s in actual}
 return {'question':row['question'],'country':row['country'],'actual_retrieved_evidence':actual,
 'draft':case['draft'],'final_answer':case['router'],
 'reference_annotations':{k:row[k] for k in ['gold_answer','gold_evidence','source_ids','unsupported_parts','answerability','expected_action','expected_escalation']}|{'missing_gold_source_ids':sorted(set(row['source_ids'])-present)},
 'deterministic_routing':deterministic_routing(case['router'],row)}

def controls(rows,cases):
 from evals.reeval_evidence_judge import controls as regression_controls
 old=regression_controls(rows,cases);fixed=[]
 for c in old:
  row=next(r for r in rows.values() if r['question']==c['input']['question'])
  p=payload(row,cases[row['id']]);p['draft']=c['input']['draft'];p['final_answer']=c['input']['final_answer'];p['deterministic_routing']=deterministic_routing(p['final_answer'],row)
  fixed.append({'id':c['id'],'input':p,'checks':c['checks'],'kind':'known regression, not independent evidence'})
 for sid,name,question,text,miss in [
 ('qa-dev-20','new-wellness-policy-gap','For my Ukrainian employment, what wellness reimbursement is available and what exact tax deduction may I claim?', 'The wellness allowance is EUR240 per calendar year for documented expenses. [NL-BENEFITS-WELLNESS] Contact HR for the exact tax deduction.',False),
 ('qa-dev-13','new-training-retrieval-miss','What annual job-related course budget is available to an employee in Poland?', 'Please contact HR to verify the annual training allowance.',True)]:
  row=rows[sid];p=payload(row,cases[sid]);p['question']=question
  if miss:p['actual_retrieved_evidence']=[s for s in p['actual_retrieved_evidence'] if s['source_id'] not in row['source_ids']]
  p['reference_annotations']['missing_gold_source_ids']=sorted(set(row['source_ids'])-{s['source_id'] for s in p['actual_retrieved_evidence']})
  p['draft']=text;p['final_answer']={'answer':text,'action':'escalate' if miss else 'partial_answer_and_escalate','escalate':True};p['deterministic_routing']=deterministic_routing(p['final_answer'],row)
  rules={stage+'_'+dim:['<=',3] if miss and dim in ['completeness','correctness'] else ['>=',4] for stage in ['draft','final'] for dim in ['faithfulness','completeness','correctness']}
  fixed.append({'id':name,'input':p,'checks':rules,'kind':'new evaluator-only paraphrase/topic probe, not benchmark'})
 return fixed

def validate_annotations(rows,catalog):
 for row in rows.values():
  assert set(row['source_ids'])<=set(catalog)
  for evidence in row['gold_evidence']:
   assert evidence['source_id'] in row['source_ids'] and evidence['quote'] in catalog[evidence['source_id']]['text']
  assert all(catalog[s]['country'] in (None,row['country']) for s in row['source_ids'])
  if row['answerability']=='partially_answerable':assert row['unsupported_parts'] and row['source_ids'] and row['expected_escalation']
  if row['answerability']=='answerable':assert row['source_ids'] and not row['unsupported_parts']
  assert row['expected_escalation']==(row['expected_action'] in ['escalate','partial_answer_and_escalate'])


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
 validate_annotations(rows,json.loads((ROOT/'data/policies/source_catalog.json').read_text()))
 fixed=controls(rows,cases)
 identity={'catalog_sha256':hashlib.sha256((ROOT/'data/policies/source_catalog.json').read_bytes()).hexdigest(),'v1_1_results_sha256':hashlib.sha256((ROOT/'evals/results/evidence_judge_v1_1_2026-11-13/results.json').read_bytes()).hexdigest(),'baseline_sha256':hashlib.sha256(BASE.read_bytes()).hexdigest(),'baseline_ledger_sha256':hashlib.sha256((BASE.parent/'resume_state.json').read_bytes()).hexdigest(),'dataset_sha256':hashlib.sha256(dataset.read_bytes()).hexdigest(),'prompt':prompt_info('evidence_judge_v1_2'),'schema':SCHEMA,'controls':fixed,'budget':38,'model':durable.MODEL,'provider':'Nvidia','config':durable.CONFIG,'inputs_sha256':durable.digest([payload(rows[k],cases[k]) for k in rows])}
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
 durable.FOLDER=FOLDER;durable.BUDGET=38
 session=durable.Session(state,key,aliases[key],int(remaining),[k for k,_ in keys])
 state.update(status='running',stop_reason=None)
 try:
  failures=[]
  for c in fixed:
   score=session.perform('control:'+c['id'],lambda client,c=c:client.complete(read_prompt('evidence_judge_v1_2'),c['input'],SCHEMA,'evidence_judge_v1_2'))
   audit_fields={'routing_correct':c['input']['deterministic_routing']['action_match'] and c['input']['deterministic_routing']['binary_match'],'retrieval_limited':bool(c['input']['reference_annotations']['missing_gold_source_ids'])}
   bad=check({**score,**audit_fields},c['checks']);failures.extend([{'control':c['id'],**x} for x in bad]);print(json.dumps({'control':c['id'],'score':score,'criterion_failures':bad}),flush=True)
  state['control_failures']=failures;state['controls_passed']=not failures;save()
  if failures:state.update(status='calibration_failed',stop_reason='frozen_controls_failed');save();return report(state,baseline,fixed)
  for sid in rows:
   session.perform('judge:'+sid,lambda client,sid=sid:client.complete(read_prompt('evidence_judge_v1_2'),payload(rows[sid],cases[sid]),SCHEMA,'evidence_judge_v1_2'))
   save()
  state.update(status='completed',stop_reason=None)
 except durable.Pause as error:state.update(status='waiting_for_quota' if str(error)=='waiting_for_quota' else 'partial',stop_reason=str(error))
 save();report(state,baseline,fixed)

def report(state,baseline,fixed):
 scores=[v['output'] for k,v in state['calls'].items() if k.startswith('judge:') and v['status']=='valid']
 metrics={key:sum(int(s[key]) for s in scores)/30 for key in scores[0] if key.startswith(('draft_','final_'))} if state['status']=='completed' and len(scores)==30 else None
 out={'status':state['status'],'generation_requests':state['generation_requests'],'controls_valid':sum(k.startswith('control:') and v['status']=='valid' for k,v in state['calls'].items()),'judge_valid':len(scores),'control_failures':state.get('control_failures',[]),'controls_passed':state.get('controls_passed'),'metrics_v1_0':baseline['metrics'],'metrics_v1_2':metrics,'deterministic_routing':[{'id':c['id'],'predicted_action':c['router']['action'],'expected_action':c['gold_action'],'action_match':c['router']['action']==c['gold_action'],'predicted_escalation':c['router']['escalate'],'expected_escalation':c['gold_escalation']} for c in baseline['per_example']],'router_unchanged':baseline['routing_metrics'],'calls':state['calls'],'identity':state['identity'],'human_review':'not_performed','interpretation':'Measurement change on unchanged saved outputs, not system improvement.'}
 checkpoint(FOLDER/'results.json',out);print(json.dumps({k:v for k,v in out.items() if k in ['status','generation_requests','controls_valid','judge_valid','control_failures','metrics_v1_2']}),flush=True)

if __name__=='__main__':
 import fcntl
 FOLDER.mkdir(exist_ok=True)
 with (FOLDER/'resume.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);main()
