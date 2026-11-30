"""Generic evaluator fixtures, never benchmark inputs or new API calls."""
import copy,json,unittest
from evals.leave_trace_audit_v1_2 import audit_scenario,required_years

class WorkflowAuditTests(unittest.TestCase):
 def fixture(self, cross=False):
  request=dict(employee_id='DEMO',country='UA',leave_type='annual',start_date='2026-12-31' if cross else '2026-12-28',end_date='2027-01-04' if cross else '2026-12-29',idempotency_key='OP')
  row=dict(id='generic',request=request,expected_tool_names=['check_balance','create_request','decide_request'],expected_decision='approved',expected_reason='all_checks_pass')
  actions=[('create_request',request)]+[('check_balance',dict(employee_id='DEMO',leave_type='annual',year=y)) for y in sorted(required_years(request))]+[('decide_request',dict(request_id='OP'))]
  return row,self.scenario(actions)
 def scenario(self, actions):
  calls=[dict(id=str(i),function=dict(name=n,arguments=json.dumps(a))) for i,(n,a) in enumerate(actions)]
  return dict(status='completed',steps=[dict(turn=dict(tool_calls=[c])) for c in calls],tool_calls=[dict(id=c['id'],status='completed') for c in calls],final=dict(decision='approved',reason='all_checks_pass',request_id='OP',source_ids=['NL-LEAVE-SCOPE']))
 def test_one_year(self):
  r,s=self.fixture();self.assertTrue(audit_scenario(r,s)['workflow_compliance'])
 def test_two_years_and_read_order(self):
  r,s=self.fixture(True);s['steps'][1:3]=reversed(s['steps'][1:3]);a=audit_scenario(r,s)
  self.assertTrue(a['workflow_compliance']);self.assertEqual(a['extra_tool_calls'],{})
 def test_missing_year(self):
  r,s=self.fixture(True);s['steps'].pop(1);a=audit_scenario(r,s);self.assertFalse(a['workflow_compliance']);self.assertEqual(len(a['missing_balance_years']),1)
 def test_duplicate_same_year(self):
  r,s=self.fixture(True);s['steps'][2]['turn']['tool_calls'][0]['function']['arguments']=s['steps'][1]['turn']['tool_calls'][0]['function']['arguments'];a=audit_scenario(r,s)
  self.assertFalse(a['workflow_compliance']);self.assertEqual(a['extra_tool_calls'],{'check_balance':1});self.assertTrue(a['missing_balance_years'])
 def test_wrong_year_and_scope(self):
  for change in [dict(year='2025'),dict(employee_id='OTHER'),dict(leave_type='unpaid')]:
   r,s=self.fixture(True);f=s['steps'][1]['turn']['tool_calls'][0]['function'];a=json.loads(f['arguments']);a.update(change);f['arguments']=json.dumps(a)
   self.assertTrue(audit_scenario(r,s)['argument_violations']);self.assertFalse(audit_scenario(r,s)['workflow_compliance'])
 def test_dependencies(self):
  for i in [0,1]:
   r,s=self.fixture(True);s['steps'].insert(i,s['steps'].pop());self.assertFalse(audit_scenario(r,s)['dependency_ok'])
 def test_duplicate_mutation_and_blocked_proposal(self):
  r,s=self.fixture();s['steps'].append(copy.deepcopy(s['steps'][0]));s['steps'][-1]['turn']['tool_calls'][0]['id']='blocked'
  a=audit_scenario(r,s);self.assertEqual(a['blocked_count'],1);self.assertTrue(a['extra_tool_calls']);self.assertFalse(a['workflow_compliance'])
 def test_pending_and_no_call_not_argument_success(self):
  r,s=self.fixture();r['expected_tool_names']=[];s.update(steps=[],tool_calls=[],status='running',final=None)
  a=audit_scenario(r,s);self.assertIsNone(a['workflow_compliance']);self.assertIsNone(a['all_proposed_arguments_valid'])
  s['status']='failed';self.assertFalse(audit_scenario(r,s)['workflow_compliance'])
if __name__=='__main__':unittest.main()
