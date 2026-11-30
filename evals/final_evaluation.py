"""RC1 frozen final TEST evaluation. No system changes or response resampling."""
from __future__ import annotations
import argparse,hashlib,json,sys,fcntl
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.demo_store import atomic
from src.runtime_clients import manifest,active_key,read_api,readiness,RequestBudget,RuntimeBlocked
from src.runtime_clients_v3 import RuntimeClientsV3,latest_ledger
from src.intent_classifier import classify
from src.slot_extractor import extract
from src.answer_generator import generate
from src.escalation_router import route,safe_failure
from src.assistant import load_retriever
from src.contracts import read_prompt
from src.db_tools import DBTools
from src.leave_agent_v1_1 import initial_state,consume_turn,recover_tools,TOOLS,MAX_STEPS
from evals.common import component_input
from evals.reeval_evidence_judge_v1_2 import (SCHEMA as JUDGE_SCHEMA,payload as judge_payload,check as control_check,validate_annotations)
from evals.credential_aliases import stable_aliases
from scripts.diagnose_free_slots import credentials,quota
P=ROOT/'evals/results/final_test_rc1_2026-11-14'
RELEASE=ROOT/'releases/nordlight-rc1-2026-11-14'
class Pause(RuntimeError):pass
class Terminal(RuntimeError):pass

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()

def verify_release():
 r=json.loads((RELEASE/'release_manifest.json').read_text())
 for f,h in r['file_hashes'].items():
  if sha(ROOT/f)!=h:raise RuntimeError('Frozen release changed: '+f)
 for f,h in r['test_hashes_before_view'].items():
  if sha(ROOT/f)!=h:raise RuntimeError('Frozen test changed: '+f)
 return r

class Evaluation:
 def __init__(self,model_path):
  self.release=verify_release();self.spec=manifest(ROOT/'config/runtime_manifest_v4_1.json');self.model_path=model_path
  identity={'release_manifest_sha256':sha(RELEASE/'release_manifest.json'),'protocol_sha256':sha(RELEASE/'evaluation_protocol.md'),'runner_sha256':sha(Path(__file__)),'scoring_sha256':sha(ROOT/'evals/final_report.py'),'budget':338}
  self.path=P/'state.json';self.s=json.loads(self.path.read_text()) if self.path.exists() else {'identity':identity,'status':'not_run','budget':{'used':0,'limit':338},'calls':{},'classifier':{},'slots':{},'qa':{},'leave':{},'controls':{},'sessions':[],'evaluator_defects':{}}
  if self.s['identity']!=identity:raise RuntimeError('Final evaluation identity mismatch;no mixed resume')
  self.s['budget']=RequestBudget(self.s['budget'],self.save)
  self.clients=RuntimeClientsV3(self.spec);self.rows={}
 def save(self):atomic(self.path,self.s)
 def initialize(self):
  if not self.s.get('test_opened_at'):
   # Persist opening marker AFTER verified pre-test RC/protocol exist,before parsing.
   self.s['test_opened_at']=now();self.s['protocol_before_test']=True;self.save()
  for name in ['intent_classifier','slot_extractor','shared_qa','leave_agent']:
   rows=list(map(json.loads,(ROOT/'data/eval'/name/'test.jsonl').read_text().splitlines()))
   assert len(rows)==30 and all(r['split']=='test' for r in rows)
   self.rows[name]=rows
  catalog=json.loads((ROOT/'data/policies/source_catalog.json').read_text())
  try:validate_annotations({r['id']:r for r in self.rows['shared_qa']},catalog)
  except (AssertionError,KeyError,TypeError,ValueError):self.s['evaluator_defects']['qa_annotations']='Reference annotations violate frozen v1.2 contract;affected QA scoring stopped,no correction.';self.save()
  if 'retrieval' not in self.s and 'qa_annotations' not in self.s['evaluator_defects']:
   retriever=load_retriever(self.model_path);retrieval=[]
   for row in self.rows['shared_qa']:
    mode=row['evidence_mode']
    if mode=='full_corpus':ranked=retriever.search(row['question'],row['country'],method='hybrid',k=len(retriever.chunks))
    elif mode=='provided_only':ranked=[{'source_id':sid,**catalog[sid],'score':None} for sid in row['candidate_source_ids'] if catalog[sid]['country'] in (None,row['country'])][:3]
    else:raise ValueError('Unknown evidence mode')
    sources=[{k:x[k] for k in ['source_id','text','country']} for x in ranked[:3]]
    self.s['qa'].setdefault(row['id'],{'status':'pending','mode':mode,'input':{'question':row['question'],'country':row['country']},'sources':sources,'ranked':ranked})
    retrieval.append({'id':row['id'],'input':{'question':row['question'],'country':row['country']},'evidence_mode':mode,'ranked':ranked,'gold_source_ids':row['source_ids'],'answerability':row['answerability'],'excluded_reason':None if row['source_ids'] else 'missing_country' if row['country'] is None else 'no_gold_source_policy_gap'})
   self.s['retrieval']=retrieval;self.save()
  # ALL fresh DBs/preflight initialized before API quota work. Gold stays outside initial_state.
  for row in self.rows['leave_agent']:
   sid=row['id'];db=DBTools(P/'dbs'/f'{sid}.sqlite',row['reference_timestamp'],row['reference_timezone'])
   if sid not in self.s['leave']:
    if db.snapshot()['employees']:raise RuntimeError('Untracked nonempty DB;do not overwrite')
    db.load_fixture(row['initial_db']);self.s['leave'][sid]=initial_state(row['request'],row['reference_timestamp'],row['reference_timezone'],db);self.save()
 def preflight(self):
  key=active_key();_,keys=credentials();alias=stable_aliases([k for k,_ in keys],ROOT/'.env.credential-aliases.json')[key]
  session={'at':now(),'alias':alias,'fresh_dotenv_key':True,'quota':quota(read_api('key',key))}
  self.s['sessions'].append(session);self.save();session['endpoint']=readiness('intent_classifier',key,self.spec);self.save()
  self.alias=alias
 def stage(self,callid,component,handler):
  c=self.s['calls'].setdefault(callid,{'status':'prepared','ledger':{}})
  if c['status']=='valid':return c['output']
  if c['status'] in ['invalid','api_error','unknown_outcome']:raise Terminal(c.get('error',{}).get('code',c['status']))
  ledger=c['ledger']
  if ledger.get('attempts') and not ledger.get('raw_response'):
   c.update(status='unknown_outcome',error={'code':'attempt_not_replayed'});self.save();raise Terminal('attempt_not_replayed')
  ledger.setdefault('credential_alias',self.alias)
  client=self.clients.client(component,ledger,self.save,self.s['budget'])
  try:output=handler(client)
  except (LLMError,ValueError,KeyError,TypeError,RuntimeError) as e:
   # Imports below intentionally local:runtime types unchanged.
   code=getattr(e,'code',type(e).__name__)
   if not ledger.get('attempts') and code in ['quota_unknown_or_zero','endpoint_unavailable','read_unavailable','read_http_429','smoke_budget']:
    self.s.update(status='waiting_for_availability',stop_reason=code);self.save();raise Pause(code)
   if ledger.get('raw_response'):
    c.update(status='invalid',error={'code':code,'message':'Actual response failed frozen local contract;not regenerated.'});self.save();raise Terminal(code)
   c.update(status='api_error' if ledger.get('status')=='api_error' else 'unknown_outcome',error={'code':code,'message':'No accepted model output;no resend.'});self.save()
   self.s.update(status='partial',stop_reason=code);self.save();raise Pause(code)
  c.update(status='valid',output=output,trace=client.last_trace,finished_at=now());self.save();return output
 def classify_one(self,row):
  c=self.s['classifier'].setdefault(row['id'],{'status':'pending','input':component_input(row,'intent_classifier'),'prediction':None})
  if c['status']=='completed':return
  try:c['prediction']=self.stage('classifier:'+row['id'],'intent_classifier',lambda client:classify(client=client,**c['input']).intent)
  except Terminal as e:c['error']=str(e)
  c['status']='completed';self.save()
 def slots_one(self,row):
  c=self.s['slots'].setdefault(row['id'],{'status':'pending','input':component_input(row,'slot_extractor'),'output':None})
  if c['status']=='completed':return
  try:c['output']=self.stage('slots:'+row['id'],'slot_extractor',lambda client:extract(client=client,**c['input']).to_dict())
  except Terminal as e:c['error']=str(e)
  c['status']='completed';self.save()
 def controls(self):
  if self.s.get('controls_terminal'):return
  fixed=json.loads((ROOT/'evals/results/evidence_judge_v1_2_2026-11-13/controls.json').read_text())['frozen_criteria'];assert len(fixed)==8
  for c in fixed:
   record=self.s['controls'].setdefault(c['id'],{})
   if record.get('terminal'):continue
   try:
    score=self.stage('control:'+c['id'],'answer_generator',lambda client,c=c:client.complete(read_prompt('evidence_judge_v1_2'),c['input'],JUDGE_SCHEMA,'evidence_judge_v1_2'))
    fields={'routing_correct':c['input']['deterministic_routing']['action_match'] and c['input']['deterministic_routing']['binary_match'],'retrieval_limited':bool(c['input']['reference_annotations']['missing_gold_source_ids'])}
    record.update(score=score,failures=control_check({**score,**fields},c['checks']),terminal=True)
   except Terminal as e:record.update(terminal=True,failures=[{'API_or_contract':str(e)}])
   self.save()
  self.s['controls_terminal']=True;self.s['controls_passed']=all(not c['failures'] for c in self.s['controls'].values());self.save()
 def qa_one(self,row):
  if 'qa_annotations' in self.s['evaluator_defects']:return
  c=self.s['qa'][row['id']]
  if c['status']=='completed':return
  inp=c['input'];sources=c['sources']
  try:
   if not c.get('generation_failed'):
    try:c['draft']=self.stage('generator:'+row['id'],'answer_generator',lambda client:generate(inp['question'],inp['country'],sources,client=client))
    except Terminal as e:c.update(generation_failed=True,error=str(e))
   if c.get('generation_failed'):
    c['router']=safe_failure('Generator/API contract failed');c['router_fallback']=True
   elif not c.get('gate_failed'):
    try:c['router']=self.stage('gate:'+row['id'],'escalation_router',lambda client:route(inp['question'],inp['country'],sources,c['draft'],client=client))
    except Terminal as e:c.update(gate_failed=True,router=safe_failure('Gate/API contract failed'),router_fallback=True,error=str(e))
   if self.s.get('controls_passed') and not (c.get('generation_failed') or c.get('gate_failed')):
    payload=judge_payload(row,{'sources':sources,'draft':c['draft'],'router':c['router']})
    try:c['judge']=self.stage('judge:'+row['id'],'answer_generator',lambda client:client.complete(read_prompt('evidence_judge_v1_2'),payload,JUDGE_SCHEMA,'evidence_judge_v1_2'))
    except Terminal as e:c['judge_error']=str(e)
   c['status']='completed';self.save()
  except Pause:raise
 def leave_one(self,row):
  sid=row['id'];sc=self.s['leave'][sid]
  if sc['status'] in ['completed','failed','blocked']:return
  db=DBTools(P/'dbs'/f'{sid}.sqlite',row['reference_timestamp'],row['reference_timezone'])
  try:
   for step in sc['steps']:
    if step.get('processed'):continue
    if not step.get('turn'):
     step['turn']=self.stage('leave:'+sid+':'+str(step['index']),'leave_agent',lambda client:client.tool_turn(sc['messages'],TOOLS));self.save()
    if step['turn'].get('tool_calls'):recover_tools(sc,db,self.save)
    else:consume_turn(sc,step['turn'],db,self.save)
    step['processed']=True;self.save()
   while sc['status']=='running':
    if len(sc['steps'])>=MAX_STEPS:raise Terminal('six_model_turn_ceiling')
    step={'index':len(sc['steps']),'processed':False};sc['steps'].append(step);self.save()
    step['turn']=self.stage('leave:'+sid+':'+str(step['index']),'leave_agent',lambda client:client.tool_turn(sc['messages'],TOOLS));self.save()
    consume_turn(sc,step['turn'],db,self.save);step['processed']=True;self.save()
  except Terminal as e:sc.update(status='failed',error={'code':str(e)});self.save()
  except (LLMError,RuntimeError,ValueError,KeyError,TypeError) as e:
   if isinstance(e,Pause):raise
   sc.update(status='failed',error={'code':getattr(e,'code',type(e).__name__)});self.save()
  finally:
   # Expose actual raw proposals to the ALL-proposal audit even if native parsing failed.
   for step in sc['steps']:
    call=self.s['calls'].get('leave:'+sid+':'+str(step['index']),{})
    if call.get('ledger',{}).get('raw_response'):step['raw_response']=call['ledger']['raw_response']
   self.save()
 def run(self):
  self.initialize()
  try:self.preflight()
  except RuntimeBlocked as e:self.s.update(status='waiting_for_availability',stop_reason=e.code);self.save();return
  try:
   self.controls();self.s.update(status='running',stop_reason=None);self.save()
   for index in range(30):
    for component,func in [('intent_classifier',self.classify_one),('slot_extractor',self.slots_one),('shared_qa',self.qa_one),('leave_agent',self.leave_one)]:
     func(self.rows[component][index]);print(component,index+1,'budget',self.s['budget']['used'],flush=True)
   self.s.update(status='completed',stop_reason=None)
  except Pause:pass
  self.save()

from src.llm import LLMError

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--resume',action='store_true');parser.add_argument('--model-path',type=Path,default=Path('/tmp/nordlight-potion-base-8M'));parser.add_argument('--preflight-only',action='store_true');args=parser.parse_args()
 e=Evaluation(args.model_path)
 if args.preflight_only:
  e.preflight();print(json.dumps({'sessions':e.s['sessions'][-1:]}));return
 if e.s['status']!='completed':e.run()
 from evals.final_report import write_reports
 write_reports(e.s,e.rows or {name:list(map(json.loads,(ROOT/'data/eval'/name/'test.jsonl').read_text().splitlines())) for name in ['intent_classifier','slot_extractor','shared_qa','leave_agent']},P)
 print(json.dumps({'status':e.s['status'],'budget':e.s['budget'],'stop_reason':e.s.get('stop_reason'),'evaluator_defects':e.s['evaluator_defects']},indent=2))
if __name__=='__main__':
 P.mkdir(exist_ok=True);(P/'dbs').mkdir(exist_ok=True)
 with (P/'resume.lock').open('a') as lock:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);main()
