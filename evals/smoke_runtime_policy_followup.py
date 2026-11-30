"""Finish the still-unresolved qa-dev-25 dialog with explicit visible country; no old-call replay."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.assistant import Assistant
from src.demo_store import DemoStore,atomic
from src.runtime_clients import RequestBudget
P=ROOT/'evals/results/runtime_smoke_v1_1_2026-11-14'
def main():
 path=P/'results.json';parent=json.loads(path.read_text());assert parent['status']=='completed'
 assert all(hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h for f,h in parent['identity']['hashes'].items())
 out=P/'unsupported_followup.json';s=json.loads(out.read_text()) if out.exists() else {'status':'pending','text':'UA','criteria':'Retain incorrect first country follow-up;new explicit UA turn should finish with HR/no invented dental coverage','parent_original_outputs':parent['cases']['qa-dev-25']['outputs']}
 def save():atomic(path,parent);atomic(out,s)
 parent['budget']=RequestBudget(parent['budget'],save);save()
 if s['status']=='completed':return
 store=DemoStore(ROOT/'var/smoke-runtime-v1/qa-dev-25');app=Assistant(store,model_path=Path('/tmp/nordlight-potion-base-8M'),budget=parent['budget'])
 s['public']=app.handle(parent['cases']['qa-dev-25']['sid'],'UA','unsupported-country-followup',resume=True)
 s['status']='failed' if s['public'].get('error_code') in ['incomplete_response','invalid_json','invalid_schema'] else 'blocked' if s['public']['action']=='error' else 'completed';save();print(json.dumps(s))
if __name__=='__main__':main()
