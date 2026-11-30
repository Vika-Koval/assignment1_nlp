"""Local fault/transport tests,not model quality or a substitute for supplemental API."""
import io,json,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from src.runtime_clients_v3 import RuntimeClientsV3,ResumeGrant,latest_ledger
from src.runtime_clients import RuntimeBlocked
from src.llm import LLMError,ResponseError
from src.intent_classifier import classify

def spec():return json.loads(Path('config/runtime_manifest_v2.json').read_text())
def response(content='{"intent":"policy_question"}',finish='stop'):
 return {'id':'local-response','model':'nvidia/nemotron-3.5-super-vl:free','provider':'Nvidia','usage':{'cost':0},'choices':[{'finish_reason':finish,'message':{'content':content}}]}
def old429():return {'status':'api_error','attempts':[{'status':'api_error','http_status':429,'finished_at':1}]}
class RetryTests(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)
 def tearDown(self):self.tmp.cleanup()
 def client(self,ledger,action='click-1'):
  grant=ResumeGrant(self.path/(action+'.json'),{'session':'s','submission':'t'},action) if action else None
  return RuntimeClientsV3(spec(),grant).client('intent_classifier',ledger,lambda:None)
 def test_explicit429_success_retains_old_error_and_links_attempt(self):
  ledger=old429()
  with patch('src.runtime_clients_v3.active_key',return_value='local-key'),patch('src.runtime_clients_v3.readiness',return_value={}),patch('src.runtime_clients_v3.http_transport',return_value=response()) as send:
   self.assertEqual(classify('UA',client=self.client(ledger)).intent,'policy_question');self.assertEqual(send.call_count,1)
  self.assertEqual(ledger['attempts'][0]['http_status'],429);self.assertEqual(ledger['attempts'][0]['status'],'api_error')
  branch=ledger['retry_branches'][0];self.assertEqual(branch['previous_attempt_id'],ledger['attempts'][0]['attempt_id'])
  self.assertEqual(branch['ledger']['attempts'][0]['attempt_id'],branch['attempt_id'])
 def test_second429_stops_one_click_cannot_repeat(self):
  ledger=old429()
  def error(*args,**kwargs):raise HTTPError('https://local.test',429,'rate limited',{'Retry-After':'0'},io.BytesIO())
  with patch('src.runtime_clients_v3.active_key',return_value='local-key'),patch('src.runtime_clients_v3.readiness',return_value={}),patch('src.runtime_clients_v3.http_transport',side_effect=error) as send:
   with self.assertRaises(LLMError):classify('UA',client=self.client(ledger))
   with self.assertRaises(RuntimeBlocked):classify('UA',client=self.client(ledger))
   self.assertEqual(send.call_count,1)
  self.assertEqual(latest_ledger(ledger)['attempts'][0]['http_status'],429)
 def test_no_resume_no_retry(self):
  with patch('src.runtime_clients_v3.active_key',return_value='local-key'),patch('src.runtime_clients_v3.http_transport') as send:
   with self.assertRaises(RuntimeBlocked):classify('UA',client=self.client(old429(),None))
   send.assert_not_called()
 def test_unknown_network_and_non429_never_retried(self):
  for status,attempt in [('in_flight',{'status':'in_flight'}),('unknown_outcome',{'status':'unknown_outcome'}),('api_error',{'status':'api_error','http_status':504})]:
   with self.subTest(status=status),patch('src.runtime_clients_v3.active_key',return_value='local-key'),patch('src.runtime_clients_v3.http_transport') as send:
    with self.assertRaises(RuntimeBlocked):classify('UA',client=self.client({'status':status,'attempts':[attempt]}))
    send.assert_not_called()
 def test_known429_with_tool_evidence_cannot_retry(self):
  ledger=old429();ledger['tool_calls']=[{'id':'x'}]
  with patch('src.runtime_clients_v3.active_key',return_value='local-key'),patch('src.runtime_clients_v3.http_transport') as send:
   with self.assertRaises(RuntimeBlocked):classify('UA',client=self.client(ledger))
   send.assert_not_called()
 def test_retry_after_blocks_without_sleep_loop(self):
  ledger=old429();ledger['attempts'][0]['retry_not_before']=time.time()+1000
  with patch('src.runtime_clients_v3.active_key',return_value='local-key'),patch('src.runtime_clients_v3.http_transport') as send:
   with self.assertRaises(RuntimeBlocked):classify('UA',client=self.client(ledger))
   send.assert_not_called()
 def test_no_quota_no_attempt(self):
  ledger=old429()
  with patch('src.runtime_clients_v3.active_key',return_value='local-key'),patch('src.runtime_clients_v3.readiness',side_effect=RuntimeBlocked('quota_unknown_or_zero','no quota')),patch('src.runtime_clients_v3.http_transport') as send:
   with self.assertRaises(RuntimeBlocked):classify('UA',client=self.client(ledger))
   send.assert_not_called();self.assertNotIn('retry_branches',ledger)
 def test_completed_wrong_truncated_invalid_schema_not_regenerated(self):
  for raw in [response(),response('{"intent":"out_of_scope"}'),response('{}','length'),response('{}')]:
   with self.subTest(raw=raw),patch('src.runtime_clients_v3.active_key',return_value='local-key'),patch('src.runtime_clients_v3.http_transport') as send:
    ledger={'status':'received','raw_response':raw,'attempts':[{'status':'received'}]}
    try:classify('UA',client=self.client(ledger))
    except ResponseError:pass
    send.assert_not_called();self.assertNotIn('retry_branches',ledger)
if __name__=='__main__':unittest.main()
