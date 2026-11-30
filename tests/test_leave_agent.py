import copy,json,tempfile,unittest
from pathlib import Path
from src.db_tools import DBTools
from src.leave_agent import initial_state,consume_turn,recover_tools,TOOLS
from src.llm import ToolCallingClient,Settings,ResponseError
ROW=json.loads(Path('data/eval/leave_agent/dev.jsonl').read_text().splitlines()[0])

class NativeToolAgentTests(unittest.TestCase):
 def test_native_tool_contract_preserves_real_model_selection(self):
  seen=[]
  def transport(request,timeout):
   seen.append(json.loads(request.data))
   return {'id':'fixture','model':'fixture-model','provider':'Nvidia','choices':[{'finish_reason':'tool_calls','message':{'role':'assistant','content':None,'tool_calls':[{'id':'call-1','type':'function','function':{'name':'check_balance','arguments':json.dumps({'employee_id':'E','leave_type':'annual','year':'2027'})}}]}}]}
  client=ToolCallingClient(Settings('not-real','fixture-model',max_retries=0,reasoning='off'),transport=transport)
  result=client.tool_turn([{'role':'user','content':'fixture'}],TOOLS)
  self.assertEqual(result['tool_calls'][0]['function']['name'],'check_balance');self.assertEqual(seen[0]['tool_choice'],'auto');self.assertFalse(seen[0]['provider']['allow_fallbacks']);self.assertNotIn('response_format',seen[0])
 def test_model_cannot_approve_without_receipt(self):
  with tempfile.TemporaryDirectory() as d:
   tools=DBTools(Path(d)/'db.sqlite',ROW['reference_timestamp']);tools.load_fixture(ROW['initial_db']);state=initial_state(ROW['request'],ROW['reference_timestamp'],ROW['reference_timezone'],tools)
   fake={'role':'assistant','content':json.dumps({'decision':'approved','reason':'all_checks_pass','request_id':ROW['request']['idempotency_key'],'source_ids':['NL-LEAVE-SCOPE']})}
   with self.assertRaises(ResponseError):consume_turn(state,fake,tools,lambda:None)
   self.assertEqual(tools.snapshot(),ROW['initial_db'])
 def test_crash_between_commit_and_trace_recovers_without_double_charge(self):
  with tempfile.TemporaryDirectory() as d:
   tools=DBTools(Path(d)/'db.sqlite',ROW['reference_timestamp']);tools.load_fixture(ROW['initial_db']);tools.execute('create_request',ROW['request'],'c')
   result=tools.execute('decide_request',{'request_id':ROW['request']['idempotency_key']},'decision-call');after=tools.snapshot()
   turn={'role':'assistant','content':None,'tool_calls':[{'id':'decision-call','type':'function','function':{'name':'decide_request','arguments':json.dumps({'request_id':ROW['request']['idempotency_key']})}}]}
   state=initial_state(ROW['request'],ROW['reference_timestamp'],ROW['reference_timezone'],tools);state['steps']=[{'turn':turn}];state['tool_calls']=[{'id':'decision-call','name':'decide_request','arguments':{'request_id':ROW['request']['idempotency_key']},'status':'prepared'}]
   recover_tools(state,tools,lambda:None);recover_tools(state,tools,lambda:None)
   self.assertEqual(state['tool_calls'][0]['result'],result);self.assertEqual(after,tools.snapshot());self.assertEqual(len([m for m in state['messages'] if m.get('tool_call_id')=='decision-call']),1)

class NativeMalformedEnvelopeTests(unittest.TestCase):
 def test_bad_choice_or_message_fails_closed(self):
  for envelope in [{'choices':[]},{'choices':[None]},{'choices':[{'message':None}]},{'choices':[{'message':{},'finish_reason':'length'}]}]:
   with self.subTest(envelope=envelope):
    client=ToolCallingClient(Settings('not-real','fixture',max_retries=0),transport=lambda request,timeout,value=envelope:value)
    with self.assertRaises(ResponseError):client.tool_turn([],TOOLS)

class RequestScopeTests(unittest.TestCase):
 def test_model_cannot_silently_change_requested_dates(self):
  with tempfile.TemporaryDirectory() as d:
   tools=DBTools(Path(d)/'db.sqlite',ROW['reference_timestamp']);tools.load_fixture(ROW['initial_db']);state=initial_state(ROW['request'],ROW['reference_timestamp'],ROW['reference_timezone'],tools)
   changed={**ROW['request'],'end_date':'2027-08-26'}
   turn={'role':'assistant','content':None,'tool_calls':[{'id':'changed','type':'function','function':{'name':'create_request','arguments':json.dumps(changed)}}]}
   with self.assertRaises(ResponseError):consume_turn(state,turn,tools,lambda:None)
   self.assertEqual(tools.snapshot(),ROW['initial_db']);self.assertEqual(tools.internal_pending(),0)
