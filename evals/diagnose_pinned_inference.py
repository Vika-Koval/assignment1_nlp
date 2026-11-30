"""One user-authorized,non-test probe. Does NOT use status==0 readiness or retry."""
import hashlib,json,re,sys
from pathlib import Path
from datetime import datetime,timezone
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import src.llm as llm
from src.runtime_clients import active_key,read_api,manifest
from src.demo_store import atomic
from scripts.diagnose_free_slots import credentials,quota
from evals.credential_aliases import stable_aliases
P=ROOT/'evals/results/availability_probe_2026-11-14'
SCHEMA={'type':'object','properties':{'ok':{'type':'boolean','enum':[True]}},'required':['ok'],'additionalProperties':False}
def now():return datetime.now(timezone.utc).isoformat()
def main():
 path=P/'results.json'
 if path.exists() and json.loads(path.read_text()).get('inference_attempts',0):raise SystemExit('One diagnostic attempt already consumed;no second generation allowed.')
 conf=manifest(ROOT/'config/runtime_manifest_v4_1.json')['components']['intent_classifier'];key=active_key();_,keys=credentials();alias=stable_aliases([k for k,_ in keys],ROOT/'.env.credential-aliases.json')[key]
 def clean(x):
  if isinstance(x,dict):return {k:('[REDACTED]' if any(s in k.lower() for s in ['authorization','api_key','access_token']) else clean(v)) for k,v in x.items()}
  if isinstance(x,list):return [clean(v) for v in x]
  if isinstance(x,str):
   for secret,_ in keys:x=x.replace(secret,'[REDACTED]')
   return re.sub(r'sk-or-[A-Za-z0-9_-]+','[REDACTED]',x)
  return x
 r={'kind':'separate availability diagnostic,NOT test or metric','timestamp':now(),'alias':alias,'model':conf['model'],'provider':conf['provider'],'parameters':{k:conf[k] for k in ['reasoning','temperature','max_tokens','timeout','max_retries']},'inference_attempts':0,'status':'preflight','test_data_in_payload':False}
 def save():atomic(path,clean(r))
 save()
 try:r['metadata']=read_api('models/'+conf['model']+'/endpoints');r['quota']=quota(read_api('key',key))
 except Exception as e:r.update(status='blocked_preflight',error={'code':getattr(e,'code',type(e).__name__),'message':str(e)});save();return
 endpoints=r['metadata'].get('data',{}).get('endpoints',[]);matched=[e for e in endpoints if e.get('tag')=='nvidia' and e.get('model_id',conf['model'])==conf['model']]
 blocked=[]
 if r['metadata'].get('error'):blocked.append({'field':'metadata.error','value':r['metadata']['error']})
 if not matched:blocked.append({'field':'data.endpoints','value':'Pinned nvidia endpoint absent'})
 for e in matched:
  for k in ['access_denied','forbidden','blocked','disabled']:
   if e.get(k) is True:blocked.append({'field':k,'value':True})
  if e.get('enabled') is False:blocked.append({'field':'enabled','value':False})
  for k,v in e.items():
   if isinstance(v,str) and re.search(r'access denied|not authorized|forbidden|permission denied|endpoint removed',v,re.I):blocked.append({'field':k,'value':v})
  if any(float(e.get('pricing',{}).get(k,-1))!=0 for k in ['prompt','completion']):blocked.append({'field':'pricing','value':'Not confirmed zero-price'})
  if not {'reasoning','temperature','max_tokens','structured_outputs','response_format'}<=set(e.get('supported_parameters',[])):blocked.append({'field':'supported_parameters','value':'Required parameters absent'})
 r['explicit_metadata_blocks']=blocked;r['status_code_interpretation']='No semantic meaning inferred;numeric status alone is not a probe access denial.'
 if blocked or (r['quota'].get('confirmed_remaining') or 0)<1:r.update(status='blocked_preflight',stop_reason='explicit_metadata_block_or_unconfirmed_quota');save();print(json.dumps({'status':r['status'],'blocks':blocked,'quota':r['quota']}));return
 save()
 settings=llm.Settings(api_key=key,model=conf['model'],timeout=conf['timeout'],max_retries=0,max_tokens=conf['max_tokens'],reasoning=conf['reasoning'])
 def transport(request,timeout):
  body=json.loads(request.data);body['provider']=conf['provider'];request.data=json.dumps(body).encode()
  assert body['model']=='nvidia/nemotron-3.5-super-vl:free' and body['reasoning']=={'enabled':False} and body['temperature']==0 and body['response_format']['json_schema']['strict']
  if r['inference_attempts']>=1:raise RuntimeError('No second diagnostic request')
  r.update(inference_attempts=1,status='in_flight',sent_at=now(),request_sha256=hashlib.sha256(request.data).hexdigest());save()
  try:
   with llm.urlopen(request,timeout=timeout) as response:
    r.update(http_status=response.status,received_at=now());r['raw_response']=llm.strict_json(response.read().decode('utf-8'));save();return r['raw_response']
  except HTTPError as e:
   r.update(http_status=e.code,received_at=now(),response_headers={k:e.headers.get(k) for k in ['Retry-After','X-RateLimit-Reset'] if e.headers and e.headers.get(k)})
   try:r['api_error']=clean(json.loads(e.read(16384)))
   except Exception:r['api_error']={'message':'No parseable sanitized JSON error'}
   save();raise
 client=llm.OpenRouterClient(settings,transport=transport)
 try:
  r['output']=client.complete((ROOT/'src/prompts/availability_probe.md').read_text(),{},SCHEMA,'availability_probe')
  raw=r['raw_response'];r.update(actual_model=raw.get('model'),actual_provider=raw.get('provider'),finish_reason=raw['choices'][0].get('finish_reason'),usage=raw.get('usage'),json_schema_valid=True)
  route=raw.get('model')==conf['model'] and raw.get('provider')=='Nvidia';cost=raw.get('usage',{}).get('cost')
  r.update(status='succeeded' if route and (cost is None or float(cost)==0) else 'failed_route_or_cost',returned_cost=cost)
 except Exception as e:r.update(status='failed',error={'code':getattr(e,'code',type(e).__name__),'message':str(e)})
 r['trace']=client.last_trace;r['finished_at']=now();save()
 print(json.dumps({k:r.get(k) for k in ['status','inference_attempts','http_status','output','actual_model','actual_provider','finish_reason','usage','returned_cost','error','api_error']},indent=2))
if __name__=='__main__':P.mkdir(exist_ok=True);main()
