"""Real orchestration/SQLite with explicit fake HTTP responses;NOT real model quality."""
import io,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from src.assistant_v3 import AssistantV3
from src.demo_store import DemoStore
from src.runtime_clients_v3 import RuntimeClientsV3,latest_ledger

class MutationResumeTest(unittest.TestCase):
 def test_explicit_resume_after_429_does_not_repeat_mutation_and_updates_ui(self):
  with tempfile.TemporaryDirectory() as d:
   store=DemoStore(Path(d));store.initialize();sid=store.create_session('DEMO-UA-01');calls=[];failed=[False]
   def send(request,timeout):
    body=json.loads(request.data);calls.append(body);name=body.get('response_format',{}).get('json_schema',{}).get('name')
    reason='stop'
    if name=='intent_classifier':message={'content':json.dumps({'intent':'leave_request'})}
    elif name=='slot_extractor':message={'content':json.dumps({'slots':{'country':'UA','employee_id':None,'leave_type':'annual','start_date':'2027-08-23','end_date':'2027-08-25'},'country_required':True,'ambiguous_fields':[],'validation_errors':[]})}
    else:
     messages=body['messages'];request_fields=json.loads(messages[1]['content'])['request'];names=[c['function']['name'] for m in messages for c in m.get('tool_calls',[])];results=[json.loads(m['content']) for m in messages if m['role']=='tool']
     if 'check_balance' not in names:tool='check_balance';args={'employee_id':request_fields['employee_id'],'leave_type':'annual','year':'2027'}
     elif 'create_request' not in names:tool='create_request';args=request_fields
     elif 'decide_request' not in names:tool='decide_request';args={'request_id':request_fields['idempotency_key']}
     else:
      if not failed[0]:failed[0]=True;raise HTTPError('https://local.test',429,'limited',{'Retry-After':'0'},io.BytesIO())
      return {'id':'fake-final','model':body['model'],'provider':'Nvidia','usage':{'cost':0},'choices':[{'finish_reason':'stop','message':{'content':json.dumps({k:results[-1][k] for k in ['decision','reason','request_id','source_ids']})}}]}
     message={'content':None,'tool_calls':[{'id':'local-call-'+str(len(calls)),'type':'function','function':{'name':tool,'arguments':json.dumps(args)}}]};reason='tool_calls'
    return {'id':'fake-'+str(len(calls)),'model':body['model'],'provider':'Nvidia','usage':{'cost':0},'choices':[{'finish_reason':reason,'message':message}]}
   with patch('src.runtime_clients_v3.active_key',return_value='local-key'),patch('src.runtime_clients_v3.readiness',return_value={}),patch('src.runtime_clients_v3.http_transport',side_effect=send),patch('src.runtime_clients_v3.time.sleep'):
    app=AssistantV3(store);text='UA annual2027-08-23 through2027-08-25';first=app.handle(sid,text,'same-turn',timestamp='2027-01-06T12:00:00Z');self.assertEqual(first['error_code'],'http_429')
    tools=store.tools('2027-01-06T12:00:00Z','Europe/Kyiv');before=tools.snapshot();self.assertEqual(len(before['requests']),1)
    with tools.connect() as db:receipts=[dict(r) for r in db.execute('SELECT * FROM mutation_receipts ORDER BY call_id')]
    count=len(calls);final=app.handle(sid,text,'same-turn',resume=True,resume_action_id='explicit-click');self.assertEqual(final['leave_status'],'approved');self.assertEqual(len(calls),count+1)
    self.assertEqual(before,tools.snapshot())
    with tools.connect() as db:self.assertEqual(receipts,[dict(r) for r in db.execute('SELECT * FROM mutation_receipts ORDER BY call_id')])
    session=store.load_session(sid);self.assertEqual(len(session['history']),2);self.assertEqual(session['history'][1]['text'],final['text']);self.assertEqual(session['history'][1]['id'],'same-turn:assistant')
    self.assertTrue(any(e['event']=='error' for e in session['submissions']['same-turn']['audit_trail']))
    app.handle(sid,text,'same-turn',resume=True,resume_action_id='explicit-click');self.assertEqual(len(calls),count+1)
   from streamlit.testing.v1 import AppTest
   with patch('src.demo_store.DemoStore',return_value=store):
    ui=AppTest.from_file(str(Path('app_v3.py').resolve()),default_timeout=20);ui.query_params['session']=sid;ui.run()
   self.assertFalse(ui.exception);self.assertEqual(len(ui.chat_message),2)
   visible=' '.join(str(x.value) for x in ui.markdown);self.assertIn(final['text'],visible);self.assertNotIn('could not complete',visible)
if __name__=='__main__':unittest.main()
