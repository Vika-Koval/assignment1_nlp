"""Single Nemotron classifier candidate;30 dev,strict responses,durable no-repeat resume."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.runtime_clients import RuntimeClients,manifest,RequestBudget
from src.intent_classifier import classify
from src.contracts import prompt_info
from src.llm import LLMError,ResponseError
from src.demo_store import atomic
from evals.metrics import classification
from evals.common import component_input
from evals.credential_aliases import stable_aliases
from scripts.diagnose_free_slots import credentials
from src.runtime_clients import active_key
P=ROOT/'evals/results/intent_nemotron_v1_2026-11-14'

def main():
 argparse.ArgumentParser().parse_args()
 spec=manifest();spec['components']['intent_classifier']={**spec['components']['slot_extractor'],'version':'intent-v1.0','prompt':prompt_info('intent_classifier')}
 files=['src/llm.py','src/runtime_clients.py','src/intent_classifier.py','src/contracts.py','src/prompts/intent_classifier.md','data/eval/intent_classifier/dev.jsonl','evals/metrics.py','evals/eval_intent_nemotron.py']
 identity={'hashes':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files},'configuration':spec['components']['intent_classifier'],'N':30,'budget':30}
 path=P/'results.json';s=json.loads(path.read_text()) if path.exists() else {'identity':identity,'status':'not_run','budget':{'used':0,'limit':30},'cases':{},'sessions':[],'metrics':None}
 assert s['identity']==identity,'Candidate identity changed'
 def save():atomic(path,s)
 s['budget']=RequestBudget(s['budget'],save)
 if s['status']=='completed':return
 key=active_key();_,keys=credentials();s['sessions'].append({'alias':stable_aliases([v for v,_ in keys],ROOT/'.env.credential-aliases.json')[key]});save()
 rows=list(map(json.loads,(ROOT/'data/eval/intent_classifier/dev.jsonl').read_text().splitlines()));assert len(rows)==30
 clients=RuntimeClients();clients.spec=spec;s['status']='running'
 for row in rows:
  c=s['cases'].setdefault(row['id'],{'status':'pending','calls':{},'prediction':None})
  if c['status'] in ['valid','invalid','failed']:continue
  client=clients.client('intent_classifier',c['calls'],save,s['budget'])
  try:
   c['prediction']=classify(client=client,**component_input(row,'intent_classifier')).intent;c['status']='valid'
  except LLMError as e:
   c['error']={'code':e.code,'message':str(e)}
   if isinstance(e,ResponseError):c['status']='invalid'
   else:
    c['status']='failed' if c['calls'].get('attempts') else 'pending';s['status']='partial';save();break
  save();print('classifier',sum(c['status'] in ['valid','invalid','failed'] for c in s['cases'].values()),'/30',c['status'],flush=True)
 if len(s['cases'])==30 and all(c['status'] in ['valid','invalid','failed'] for c in s['cases'].values()):
  s['status']='completed';s['valid_outputs']=sum(c['status']=='valid' for c in s['cases'].values());s['metrics']=classification([r['gold_intent'] for r in rows],[s['cases'][r['id']]['prediction'] for r in rows]);s['accepted']=s['valid_outputs']==30 and s['metrics']['macro_f1']>=.90
  s['failures']=[{'id':r['id'],'text':r['text'],'expected':r['gold_intent'],'received':s['cases'][r['id']]['prediction'],'error':s['cases'][r['id']].get('error')} for r in rows if s['cases'][r['id']]['prediction']!=r['gold_intent']]
 save();print(json.dumps({k:s.get(k) for k in ['status','budget','valid_outputs','metrics','accepted']}),flush=True)
if __name__=='__main__':P.mkdir(exist_ok=True);main()
