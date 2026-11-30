import copy,json,tempfile,hashlib,unittest
from pathlib import Path
from unittest.mock import Mock,patch
from src.db_tools import DBTools
from src.leave_agent_v1_1 import initial_state,advance
from evals.leave_trace_audit_v1_1 import audit_all
ROWS=[json.loads(l) for l in Path('data/eval/leave_agent/dev.jsonl').read_text().splitlines()]
class TerminalPreflightTests(unittest.TestCase):
 def test_all_terminal_cases_no_model_tools_or_sql_and_no_db_changes(self):
  for row in ROWS:
   with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'db.sqlite';tools=DBTools(path,row['reference_timestamp'],row['reference_timezone']);tools.load_fixture(row['initial_db'])
    validation=tools.preflight(row['request'])
    if validation is None:continue
    before=hashlib.sha256(path.read_bytes()).hexdigest();client=Mock();client.tool_turn.side_effect=AssertionError('LLM forbidden')
    with patch.object(tools,'execute',side_effect=AssertionError('Tool forbidden')),patch.object(tools,'connect',side_effect=AssertionError('SQL forbidden')):
     state=initial_state(row['request'],row['reference_timestamp'],row['reference_timezone'],tools);advance(state,client,tools,lambda:None)
    self.assertEqual(state['status'],'completed');self.assertEqual(state['final']['decision'],row['expected_decision']);self.assertEqual(state['final']['reason'],row['expected_reason']);client.tool_turn.assert_not_called();self.assertEqual(state['tool_calls'],[]);self.assertEqual(state['steps'],[]);self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),before)
    if state['final']['decision']=='follow_up':self.assertIn('employment country',state['clarification']['question']);self.assertEqual(state['clarification']['fields'],['country'])
 def test_eligible_request_reaches_native_loop(self):
  row=ROWS[0]
  with tempfile.TemporaryDirectory() as d:
   tools=DBTools(Path(d)/'db.sqlite',row['reference_timestamp']);tools.load_fixture(row['initial_db']);state=initial_state(row['request'],row['reference_timestamp'],row['reference_timezone'],tools)
   turn={'role':'assistant','content':None,'tool_calls':[{'id':'native-choice','type':'function','function':{'name':'check_balance','arguments':json.dumps({'employee_id':row['request']['employee_id'],'leave_type':'annual','year':'2027'})}}]}
   client=Mock();client.tool_turn.return_value=turn;advance(state,client,tools,lambda:None);client.tool_turn.assert_called_once();self.assertEqual(state['branch'],'llm_tool_calling');self.assertEqual(state['tool_calls'][0]['name'],'check_balance')
 def test_baseline_audit_includes_blocked_and_extra_proposals(self):
  s=json.loads(Path('evals/results/leave_agent_dev_v1_2026-11-13/resume_state.json').read_text());a=audit_all(ROWS,s['scenarios'])
  self.assertEqual((a['proposed'],a['executed'],a['blocked'],a['argument_violations'] if 'argument_violations' in a else a['argument_violating_calls']),(66,63,3,3));self.assertEqual(a['workflow_compliant'],21);self.assertEqual(len(a['scenarios_with_extra_calls']),9)
 def test_absent_proposals_are_not_automatic_argument_success(self):
  sc={'steps':[],'tool_calls':[],'status':'failed','final':None};a=audit_all([ROWS[0]],{ROWS[0]['id']:sc})['records'][0];self.assertIsNone(a['all_proposed_arguments_valid']);self.assertFalse(a['workflow_compliance']);self.assertFalse(a['decision_correct'])
