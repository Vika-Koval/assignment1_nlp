"""One authorized retry on COPIED qa-dev-29 turn;new supplemental budget6,never v2 mutation."""
from __future__ import annotations
import argparse,hashlib,json,os,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.assistant_v3 import AssistantV3
from src.demo_store import DemoStore,atomic
from src.runtime_clients_v3 import latest_ledger
from src.runtime_clients import active_key,read_api,readiness,manifest,RequestBudget,RuntimeBlocked
from scripts.diagnose_free_slots import credentials,quota
from evals.credential_aliases import stable_aliases
P=ROOT/'evals/results/runtime_429_supplement_v3_2026-11-14'
DEST=ROOT/'var/runtime_429_supplement_v3'
SOURCE=ROOT/'var/smoke-runtime-v2/qa-dev-29'
ACTION='user-authorized-supplemental-resume-1'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--resume',action='store_true');parser.parse_args()
 spec=manifest(ROOT/'config/runtime_manifest_v3.json')
 model=Path(os.environ.get('NORDLIGHT_EMBEDDINGS_PATH','/tmp/nordlight-potion-base-8M'))
 for f,h in spec['components']['retriever']['model_files_sha256'].items():assert digest(model/f)==h
 parent=json.loads((ROOT/'evals/results/runtime_smoke_v2_2026-11-14/results.json').read_text());sid=parent['cases']['qa-dev-29']['sid']
 protected=json.loads((ROOT/'config/archive/runtime_v2/historical_hashes.json').read_text());assert all(digest(ROOT/f)==h for f,h in protected.items())
 files=['config/runtime_manifest_v3.json','src/runtime_clients_v3.py','src/assistant_v3.py','evals/supplemental_runtime_429_v3.py']
 identity={'hashes':{f:digest(ROOT/f) for f in files},'source_files':{str(p.relative_to(ROOT)):digest(p) for p in SOURCE.rglob('*') if p.is_file()},'source_case':'qa-dev-29','submission':'v2-1','resume_action_id':ACTION,'budget':6,'criteria':'One known429 retry,no response/tool evidence;short UA ->correct country/citations/final;public/history/UI aligned;old429 and original smoke preserved;stop on new429 or model error.'}
 path=P/'results.json';s=json.loads(path.read_text()) if path.exists() else {'identity':identity,'status':'not_run','budget':{'used':0,'limit':6},'sessions':[],'result':None}
 assert s['identity']==identity,'Supplemental identity changed'
 def save():atomic(path,s)
 s['budget']=RequestBudget(s['budget'],save);save()
 if s['status'] in ['completed','model_failed','blocked_after_dispatch']:return
 if not DEST.exists():shutil.copytree(SOURCE,DEST,ignore=shutil.ignore_patterns('runtime.lock'))
 store=DemoStore(DEST);session=store.load_session(sid);turn=session['submissions']['v2-1']
 if 'initial_business_db' not in s:
  s['initial_business_db']=store.tools(turn['timestamp'],'Europe/Kyiv').snapshot();s['initial_history']=session['history'];save()
 key=active_key();_,keys=credentials();alias=stable_aliases([k for k,_ in keys],ROOT/'.env.credential-aliases.json')[key]
 raw=read_api('key',key);pre={'alias':alias,'quota':quota(raw),'explicit_fresh_dotenv':True,'inherited_key_present':bool(os.environ.get('OPENROUTER_API_KEY'))}
 s['sessions'].append(pre);save()
 try:pre['readiness']=readiness('intent_classifier',key,spec);save()
 except RuntimeBlocked as e:s.update(status='waiting_for_readiness',stop_reason=e.code);save();print(json.dumps({'status':s['status'],'alias':alias,'quota':pre['quota']}));return
 print(json.dumps({'alias':alias,'quota':pre['quota'].get('free_model_daily_requests'),'budget':s['budget'],'model':spec['components']['intent_classifier']['model']}),flush=True)
 app=AssistantV3(store,model_path=model,budget=s['budget']);s['status']='running';save()
 s['result']=app.handle(sid,turn['text'],'v2-1',resume=True,resume_action_id=ACTION)
 session=store.load_session(sid);turn=session['submissions']['v2-1'];ledger=turn['calls']['intent'];last=latest_ledger(ledger)
 s['final_business_db']=store.tools(turn['timestamp'],'Europe/Kyiv').snapshot();s['db_unchanged']=s['final_business_db']==s['initial_business_db']
 s['history_matches_public']=all(session['history'][t['history_index']+1]['text']==t['public']['text'] for t in session['submissions'].values() if t.get('public'))
 s['history_count_unchanged']=len(session['history'])==len(s['initial_history']);s['stable_message_ids_unchanged']=[h['id'] for h in session['history']]==[h['id'] for h in s['initial_history']]
 s['old_error_retained']=ledger['status']=='api_error' and ledger['attempts'][0]['http_status']==429 and any(e.get('previous_public',{}).get('error_code')=='http_429' for e in turn['audit_trail'] if e.get('previous_public'))
 s['attempt_audit']={'original':ledger['attempts'],'new_retry_branches':ledger.get('retry_branches',[])}
 stages=turn['stages'];s['observed_country']=stages.get('slots',{}).get('slots',{}).get('country');s['actual_sources']=stages.get('sources',[]);s['gate']=stages.get('gate')
 s['original_history_and_files_unchanged']=all(digest(ROOT/f)==h for f,h in protected.items())
 if s['result']['action']=='error':s['status']='blocked_after_dispatch' if s['budget']['used'] else 'waiting_for_readiness';s['stop_reason']=s['result'].get('error_code')
 else:s['status']='completed'
 save();print(json.dumps({k:s.get(k) for k in ['status','budget','result','observed_country','history_matches_public','history_count_unchanged','old_error_retained','db_unchanged','stop_reason']},indent=2))
if __name__=='__main__':P.mkdir(exist_ok=True);main()
