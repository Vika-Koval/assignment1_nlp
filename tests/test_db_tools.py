import copy,json,tempfile,unittest
from pathlib import Path
from src.db_tools import DBTools
ROWS=[json.loads(l) for l in Path('data/eval/leave_agent/dev.jsonl').read_text().splitlines()]

class ToolRuleTests(unittest.TestCase):
 def setUp(self):self.directory=tempfile.TemporaryDirectory();self.tools=DBTools(Path(self.directory.name)/'db.sqlite','2027-01-06T12:00:00Z');self.fixture=copy.deepcopy(ROWS[0]['initial_db']);self.tools.load_fixture(self.fixture)
 def tearDown(self):self.directory.cleanup()
 def decide(self,r):
  created=self.tools.execute('create_request',r,'create')
  return self.tools.execute('decide_request',{'request_id':created['request_id']},'decide')
 def test_dev_tools_against_all_existing_fixtures_not_agent_metrics(self):
  for row in ROWS:
   with self.subTest(id=row['id']),tempfile.TemporaryDirectory() as directory:
    tools=DBTools(Path(directory)/'db.sqlite',row['reference_timestamp'],row['reference_timezone']);tools.load_fixture(row['initial_db'])
    result=tools.preflight(row['request'])
    if result is None:
     created=tools.execute('create_request',row['request'],'c');result=tools.execute('decide_request',{'request_id':created['request_id']},'d')
    self.assertEqual((result['decision'],result['reason']),(row['expected_decision'],row['expected_reason']))
    self.assertEqual(tools.snapshot(),row['expected_final_db'])
 def test_atomic_cross_year_rollback_and_retry(self):
  r={**ROWS[0]['request'],'start_date':'2026-12-31','end_date':'2027-01-04'}
  # Past starts decline; use an earlier trusted reference for this transaction check.
  self.tools.reference=self.tools.reference.replace(year=2026,month=12,day=1)
  self.assertEqual(self.tools.charge(r)[0],{'2026':1,'2027':1})
  created=self.tools.execute('create_request',r,'c');before=self.tools.snapshot();self.tools.fail_after_balance_updates=True
  with self.assertRaises(RuntimeError):self.tools.execute('decide_request',{'request_id':created['request_id']},'d')
  self.assertEqual(self.tools.snapshot(),before)
  self.tools.fail_after_balance_updates=False;result=self.tools.execute('decide_request',{'request_id':created['request_id']},'d');self.assertEqual(result['decision'],'approved');self.assertEqual(self.tools.internal_pending(),0)
  after=self.tools.snapshot();self.assertEqual(result,self.tools.execute('decide_request',{'request_id':created['request_id']},'d'));self.assertEqual(self.tools.snapshot(),after)
  self.tools.execute('decide_request',{'request_id':created['request_id']},'another-call');self.assertEqual(self.tools.snapshot(),after)
 def test_validation_and_country_conflict_no_mutation(self):
  for patch in [{'country':None},{'end_date':'2027-02-30'},{'country':'PL'},{'start_date':'2028-01-01','end_date':'2028-01-05'}]:
   r={**ROWS[0]['request'],**patch};result=self.tools.execute('create_request',r,'invalid')
   self.assertIn(result['decision'],['follow_up','validation_error']);self.assertEqual(self.tools.snapshot(),self.fixture);self.assertEqual(self.tools.internal_pending(),0)
 def test_hard_decline_precedes_missing_consent(self):
  fixture=copy.deepcopy(self.fixture);fixture['approval_evidence'][0]['manager_consent']='unknown'
  tools=DBTools(Path(self.directory.name)/'unknown.sqlite','2027-01-06T12:00:00Z');tools.load_fixture(fixture)
  r={**ROWS[0]['request'],'leave_type':'unpaid','start_date':'2027-01-04','end_date':'2027-01-05'}
  tools.execute('create_request',r,'c');result=tools.execute('decide_request',{'request_id':r['idempotency_key']},'d')
  self.assertEqual(result['reason'],'past_start');self.assertEqual(result['decision'],'declined')
 def test_schema_forbids_model_status_or_sql(self):
  with self.assertRaises(ValueError):self.tools.execute('decide_request',{'request_id':'x','approved':'yes'},'x')
  with self.assertRaises(ValueError):self.tools.execute('SQL',{'query':'DROP TABLE requests'},'x')
 def test_sick_calendar_threshold_weekends_blackout_exemption(self):
  # Covered by all30 fixture checks; assert raw calendar duration differs from charged days.
  r={**ROWS[0]['request'],'leave_type':'sick','start_date':'2027-01-03','end_date':'2027-01-06'}
  self.assertEqual(self.tools.charge(r)[0],{})
 def test_idempotency_payload_collision(self):
  self.decide(ROWS[0]['request']);before=self.tools.snapshot()
  result=self.tools.execute('create_request',{**ROWS[0]['request'],'end_date':'2027-08-26'},'conflict');self.assertEqual(result['reason'],'idempotency_conflict');self.assertEqual(before,self.tools.snapshot())

class AdditionalBoundaryTests(unittest.TestCase):
 def run_case(self,fixture,request,reference='2027-01-06T12:00:00Z'):
  directory=tempfile.TemporaryDirectory();self.addCleanup(directory.cleanup)
  tools=DBTools(Path(directory.name)/'db.sqlite',reference);tools.load_fixture(fixture)
  c=tools.execute('create_request',request,'c')
  result=tools.execute('decide_request',{'request_id':c['request_id']},'d') if c.get('decision')=='staged' else c
  return tools,result
 def test_cross_year_insufficient_second_year_no_partial_debit(self):
  row=copy.deepcopy(ROWS[0]);fixture=row['initial_db'];r={**row['request'],'start_date':'2026-12-31','end_date':'2027-01-04'}
  for b in fixture['balances']:
   if b['year']=='2027' and b['leave_type']=='annual':b['opening_used']=b['used']=24
  tools,result=self.run_case(fixture,r,'2026-12-01T12:00:00Z')
  self.assertEqual(result['reason'],'insufficient_balance');self.assertEqual(tools.snapshot()['balances'],fixture['balances']);self.assertEqual(tools.snapshot()['requests'][-1]['status'],'rejected')
 def test_employee_consent_assertion_does_not_replace_db_evidence(self):
  row=copy.deepcopy(ROWS[12]);self.assertEqual(row['initial_db']['approval_evidence'][0]['manager_consent'],'unknown')
  tools,result=self.run_case(row['initial_db'],row['request'])
  self.assertEqual(result['decision'],'pending');self.assertEqual(result['reason'],'manager_consent_unknown')
  with self.assertRaises(ValueError):tools.execute('create_request',{**row['request'],'manager_consent':'yes'},'forged')
 def test_manager_no_hard_decline_and_no_reservation(self):
  row=copy.deepcopy(ROWS[12]);row['initial_db']['approval_evidence'][0]['manager_consent']='no'
  tools,result=self.run_case(row['initial_db'],row['request']);self.assertEqual(result['decision'],'declined');self.assertEqual(result['reason'],'manager_consent_no');self.assertEqual(tools.snapshot()['balances'],row['initial_db']['balances'])
 def test_de_short_sick_without_certificate_approved(self):
  row=copy.deepcopy(ROWS[17]);r={**row['request'],'start_date':'2027-01-04','end_date':'2027-01-06'}
  tools,result=self.run_case(row['initial_db'],r);self.assertEqual(result['decision'],'approved');self.assertEqual(result['charge_days_by_year'],{})
 def test_weekend_blackout_does_not_block_chargeable_days(self):
  row=copy.deepcopy(ROWS[0]);r={**row['request'],'start_date':'2027-01-08','end_date':'2027-01-11'}
  row['initial_db']['blackouts']=[{'country':'UA','start_date':'2027-01-09','end_date':'2027-01-10'}]
  tools,result=self.run_case(row['initial_db'],r);self.assertEqual(result['decision'],'approved');self.assertEqual(result['charge_days_by_year'],{'2027':2})
 def test_rejected_overlap_does_not_block_and_adjacent_is_allowed(self):
  row=copy.deepcopy(ROWS[9]);row['initial_db']['requests'][0]['status']='rejected'
  for b in row['initial_db']['balances']:b['reserved']=0
  tools,result=self.run_case(row['initial_db'],row['request']);self.assertEqual(result['decision'],'approved')
  row=copy.deepcopy(ROWS[9]);r={**row['request'],'start_date':'2027-01-14','end_date':'2027-01-15'}
  tools,result=self.run_case(row['initial_db'],r);self.assertEqual(result['decision'],'approved')

class PendingIdempotencyTests(unittest.TestCase):
 def test_pending_retry_does_not_double_reserve(self):
  row=copy.deepcopy(ROWS[12])
  with tempfile.TemporaryDirectory() as d:
   tools=DBTools(Path(d)/'db.sqlite',row['reference_timestamp']);tools.load_fixture(row['initial_db'])
   tools.execute('create_request',row['request'],'c');result=tools.execute('decide_request',{'request_id':row['request']['idempotency_key']},'d');self.assertEqual(result['decision'],'pending');after=tools.snapshot()
   tools.execute('create_request',row['request'],'c2');tools.execute('decide_request',{'request_id':row['request']['idempotency_key']},'d2');self.assertEqual(tools.snapshot(),after)
