"""Offline package checks; uses saved responses only, never invokes an API evaluator."""
import argparse,ast,hashlib,importlib,json,os,re,shutil,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'evals/results/final_test_rc1_2026-11-14'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def files():
 r=read(ROOT/'releases/nordlight-rc1-2026-11-14/release_manifest.json')
 for n,h in {**r['file_hashes'],**r['test_hashes_before_view']}.items():assert sha(ROOT/n)==h,'Frozen mismatch:'+n
 assert sha(ROOT/'releases/nordlight-rc1-2026-11-14/frozen_source.tar.gz')==r['source_archive_sha256']
 for n in ['config/runtime_manifest_v4_1.json','config/runtime_manifest_v2.json']:
  spec=read(ROOT/n)
  for p,h in spec['hashes'].items():assert sha(ROOT/p)==h,'Manifest mismatch:'+p
  for c in spec['components'].values():
   if c.get('provenance'):assert (ROOT/c['provenance']).is_file()
 for n in ['readiness_amendment_v1.json','workflow_audit_v1_2/amendment.json']:
  for p,h in read(P/n)['files'].items():assert sha(ROOT/p)==h
 assert sha(ROOT/'evals/results/availability_probe_2026-11-14/results.json')==read(P/'readiness_amendment_v1.json')['diagnostic_sha256']
 for n in ['intent_classifier','slot_extractor','shared_qa','leave_agent']:
  for split in ['dev','test']:
   rows=[json.loads(x) for x in (ROOT/'data/eval'/n/(split+'.jsonl')).read_text().splitlines()];assert len(rows)==30 and all(x['split']==split for x in rows)
 for row in map(json.loads,(ROOT/'data/eval/leave_agent/test.jsonl').read_text().splitlines()):assert (P/'dbs'/(row['id']+'.sqlite')).is_file()
 if (ROOT/'COMPACT_MANIFEST.json').exists():
  for entry in read(ROOT/'COMPACT_MANIFEST.json')['files']:assert sha(ROOT/entry['path'])==entry['sha256'],'Packaged file changed:'+entry['path']
 return {'frozen_files':len(r['file_hashes']),'test_hashes':len(r['test_hashes_before_view']),'active_and_default_hashes':True,'amendments':True,'datasets':8,'test_DBs':30}
def references():
 edges=[];links=[]
 for p in list((ROOT/'src').glob('*.py'))+[ROOT/'app_v4_1.py']:
  package=list(p.relative_to(ROOT).parts[:-1])
  for node in ast.walk(ast.parse(p.read_text())):
   if isinstance(node,ast.Import):mods=[x.name for x in node.names]
   elif isinstance(node,ast.ImportFrom):
    base=package[:len(package)-node.level+1] if node.level else [];stem='.'.join(base+([node.module] if node.module else []));mods=[stem] if node.module else [stem+'.'+x.name for x in node.names]
   else:continue
   for name in mods:
    if name.split('.')[0] not in ['src','tests','evals','scripts']:continue
    assert (ROOT/(name.replace('.','/')+'.py')).is_file() or (ROOT/name.replace('.','/')).is_dir(),'Missing local import:'+name
    edges.append([str(p.relative_to(ROOT)),name])
 for n in ['README.md','docs/architecture.md','docs/submission_summary.md','docs/demo_script.md','docs/handover.md','HISTORY_INDEX.md']:
  p=ROOT/n
  for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
   target=target.strip('<>').split('#',1)[0]
   if not target or '://' in target or target.startswith(('mailto:','plugin:','app:')):continue
   assert (p.parent/target).exists(),'Broken current link:'+n+' -> '+target
   links.append([n,target])
 return {'local_runtime_import_edges':len(edges),'current_document_links':len(links),'optional_history':'HISTORY_INDEX.md declares deliberately external historical paths','model_weights':'Intentionally external pinned download'}
def imports():
 names=['src.assistant_v4_1','src.app_cli_v4_1','src.intent_classifier','src.slot_extractor','src.retriever','src.answer_generator','src.escalation_router','src.leave_agent_v1_1','src.db_tools','evals.final_evaluation','evals.final_report','evals.readiness_amendment_v1','evals.leave_trace_audit_v1_2']
 for n in names:importlib.import_module(n)
 return names
def metrics():
 from evals.final_report import write_reports
 from evals.leave_trace_audit_v1_2 import audit_all
 state=read(P/'state.json');before={p:sha(p) for p in P.rglob('*') if p.is_file()};rows={n:[json.loads(x) for x in (ROOT/'data/eval'/n/'test.jsonl').read_text().splitlines()] for n in ['intent_classifier','slot_extractor','shared_qa','leave_agent']};raw=read(P/'summary.json');final=read(P/'final_summary_workflow_v1_2.json')
 with tempfile.TemporaryDirectory(prefix='nordlight-offline-score-') as d:
  out=Path(d);shutil.copytree(P/'dbs',out/'dbs');write_reports(state,rows,out);actual=read(out/'summary.json')
  for n in ['intent_classifier','slot_extractor','answer_generator','escalation_router','leave_agent']:assert actual['component_results'][n]['metrics']==raw['component_results'][n]['metrics'],'Raw metric mismatch:'+n
  assert actual['component_results']['retriever']['full_corpus']['metrics']==raw['component_results']['retriever']['full_corpus']['metrics']
  assert actual['component_results']['answer_generator']['correctness_success_rate_all30']==raw['component_results']['answer_generator']['correctness_success_rate_all30']
 audit=audit_all(rows['leave_agent'],state['leave']);saved=read(P/'workflow_audit_v1_2/audit.json')
 for n in ['N_terminal','proposed','executed','blocked','argument_violating_calls','workflow_compliant','workflow_compliance']:assert audit[n]==saved[n]
 assert audit['workflow_compliance']==final['components']['leave_agent']['metrics']['workflow_compliance']==20/30
 assert audit['argument_violating_calls']==final['components']['leave_agent']['metrics']['argument_violating_calls']==6
 assert final['components']['answer_generator']['N_judged_valid']==29 and all(x is None for x in final['components']['answer_generator']['full_set_judge_means'].values())
 assert final['raw_summary_sha256']==sha(P/'summary.json') and all(sha(p)==h for p,h in before.items()),'Saved results modified'
 return {'raw_metrics_match':True,'corrected_workflow':audit['workflow_compliance'],'workflow_N':30,'judge_coverage':29,'full_judge_means':None,'saved_results_unchanged':True}
def main():
 p=argparse.ArgumentParser();p.add_argument('--imports',action='store_true');p.add_argument('--metrics',action='store_true');args=p.parse_args();sys.path.insert(0,str(ROOT));os.chdir(ROOT);blocked=[]
 def offline(event,values):
  if event in ['socket.connect','socket.connect_ex']:blocked.append(event);raise RuntimeError('Network disabled for compact offline verification')
 sys.addaudithook(offline);result={'files':files(),'references':references(),'model_requests':0}
 if args.imports:result['imports']=imports()
 if args.metrics:result['metrics']=metrics()
 result['network_attempts_blocked']=len(blocked);print(json.dumps(result,indent=2))
if __name__=='__main__':main()
