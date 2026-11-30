"""User-authorized evaluator-only readiness amendment;RC/runtime/scoring stay frozen."""
from __future__ import annotations
import hashlib,json,re
from decimal import Decimal
from pathlib import Path
from src.llm import ROOT
from src.runtime_clients import RuntimeBlocked,read_api
PROBE=ROOT/'evals/results/availability_probe_2026-11-14/results.json'

def evidence():
 p=json.loads(PROBE.read_text())
 if not (p['status']=='succeeded' and p['inference_attempts']==1 and p['http_status']==200 and p['output']=={'ok':True} and p['json_schema_valid'] and p['actual_model']=='nvidia/nemotron-3.5-super-vl:free' and p['actual_provider']=='Nvidia' and p['finish_reason']=='stop' and p['returned_cost']==0):
  raise RuntimeBlocked('probe_evidence_invalid','A single successful pinned free probe is required.')
 return p

def select_endpoints(public: dict,conf: dict,component: str,probe: dict) -> list:
 if public.get('error'):raise RuntimeBlocked('explicit_metadata_denial','Official metadata.error present;no dispatch.')
 old_statuses={e.get('status') for e in probe['metadata'].get('data',{}).get('endpoints',[]) if e.get('tag')=='nvidia' and e.get('model_id',probe['actual_model'])==probe['actual_model']}
 allowed={0}|{s for s in old_statuses if s is not None}
 required={'max_tokens','temperature','structured_outputs','response_format'}
 if conf['reasoning']!='auto':required.add('reasoning')
 if component=='leave_agent':required|={'tools','tool_choice'}
 matches=[]
 for e in public.get('data',{}).get('endpoints',[]):
  if e.get('tag') not in conf['provider']['order'] or e.get('model_id',conf['model'])!=conf['model']:continue
  for k in ['access_denied','forbidden','blocked','disabled']:
   if e.get(k) is True:raise RuntimeBlocked('explicit_metadata_denial','Official endpoint field '+k+'=true;no dispatch.')
  if e.get('enabled') is False:raise RuntimeBlocked('explicit_metadata_denial','Official endpoint enabled=false;no dispatch.')
  for k,v in e.items():
   if isinstance(v,str) and re.search(r'access denied|not authorized|forbidden|permission denied|endpoint removed',v,re.I):raise RuntimeBlocked('explicit_metadata_denial','Official endpoint text field '+k+' denies access;no dispatch.')
  prices=e.get('pricing',{});zero=all(Decimal(str(prices.get(k,-1)))==0 for k in ['prompt','completion']) and all(Decimal(str(v))==0 for k,v in prices.items() if k!='discount' and v is not None)
  if e.get('status') in allowed and zero and required<=set(e.get('supported_parameters',[])):
   matches.append({k:e.get(k) for k in ['tag','provider_name','status','pricing','supported_parameters']})
 if not matches:raise RuntimeBlocked('endpoint_unavailable','No pinned free compatible endpoint under explicitly evidenced status set.')
 return matches

def amended_readiness(component,key,spec):
 p=evidence();conf=spec['components'][component]
 if conf['model']!=p['actual_model'] or conf['expected_provider']!=p['actual_provider'] or conf['provider']!=p['provider']:
  raise RuntimeBlocked('amendment_scope','Probe evidence cannot authorize a different model/provider/route.')
 public=read_api('models/'+conf['model']+'/endpoints');matches=select_endpoints(public,conf,component,p)
 quota_raw=read_api('key',key);q=quota_raw.get('data',{}).get('free_model_daily_requests',quota_raw.get('free_model_daily_requests'));remaining=q.get('remaining') if isinstance(q,dict) else None
 if type(remaining) not in (int,float) or remaining<1:raise RuntimeBlocked('quota_unknown_or_zero','Confirmed free quota unavailable/exhausted.')
 return {'endpoint':matches,'free_model_daily_requests':q,'readiness_amendment':'v1-status-observation-not-guarantee','probe_sha256':hashlib.sha256(PROBE.read_bytes()).hexdigest(),'observed_metadata_statuses':[e['status'] for e in matches],'request_success_guaranteed':False}
