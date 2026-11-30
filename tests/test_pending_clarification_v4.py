"""State-machine tests with labelled fake transport,not model evaluation."""
import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from src.assistant_v4 import AssistantV4
from src.clarification import country_reply,new_pending
from src.demo_store import DemoStore
from src.llm import LLMError
from tests.test_runtime_integration import FakeClients,FakeRetriever,slots

class PendingTests(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.store=DemoStore(Path(self.tmp.name));self.store.initialize();self.sid=self.store.create_session('DEMO-UA-01')
 def tearDown(self):self.tmp.cleanup()
 def app(self,fake):return AssistantV4(self.store,clients=fake,retriever=FakeRetriever())
 def begin_policy(self,fake):return self.app(fake).handle(self.sid,'How many annual leave days do I get?','question')
 def test_supported_country_replies_keep_task_question_and_provenance(self):
  for country in ['UA','PL','DE']:
   sid=self.store.create_session('DEMO-UA-01');fake=FakeClients(['policy_question'],[slots(None,policy=True)]);app=self.app(fake)
   app.handle(sid,'Annual leave entitlement?','q');app.handle(sid,country,'reply')
   self.assertEqual(sum(n=='intent_classifier' for n,_ in fake.inputs),1);self.assertEqual(sum(n=='slot_extractor' for n,_ in fake.inputs),1)
   payload=next(p for n,p in fake.inputs if n=='answer_generator');self.assertEqual(payload['question'],'Annual leave entitlement?');self.assertEqual(payload['country'],country)
   self.assertIn({'role':'employee','text':country},payload['context'])
   turn=self.store.load_session(sid)['submissions']['reply'];self.assertEqual(turn['working_pending']['task'],'policy_question');self.assertEqual(turn['working_pending']['provenance']['country']['method'],'explicit_country_reply')
   self.assertFalse(self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot()['requests'])
 def test_dates_preserve_leave_task_and_known_values(self):
  f=FakeClients(['leave_request'],[slots(kind='annual'),slots(None,start='2027-08-23',end='2027-08-25')]);app=self.app(f)
  app.handle(self.sid,'Request annual leave in UA','q',timestamp='2027-01-06T12:00:00Z');pending=self.store.load_session(self.sid)['pending']
  self.assertEqual(pending['requested_fields'],['start_date','end_date']);self.assertEqual(pending['known_values']['country'],'UA')
  r=app.handle(self.sid,'2027-08-23 through 2027-08-25','d',timestamp='2027-01-06T12:00:00Z');self.assertEqual(r['leave_status'],'approved');self.assertEqual(len(f.intents),0)
  self.assertEqual(sum(n=='intent_classifier' for n,_ in f.inputs),1);self.assertEqual(f.inputs[2][1]['task'],'leave_request')
  snap=self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot();count=f.count
  self.assertEqual(app.handle(self.sid,'2027-08-23 through 2027-08-25','d',resume=True),r);self.assertEqual(count,f.count);self.assertEqual(snap,self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot())
 def test_invalid_ambiguous_negated_country_do_not_guess(self):
  f=FakeClients(['policy_question'],[slots(None,policy=True)]);app=self.app(f);self.begin_policy(f);count=f.count
  for index,text in enumerate(['FR','UA or PL','not UA','Ukraine and Germany']):
   r=app.handle(self.sid,text,'bad'+str(index));self.assertEqual(r['action'],'follow_up');self.assertIsNone(self.store.load_session(self.sid)['pending']['known_values']['country']);self.assertEqual(f.count,count)
 def test_explicit_country_correction_preserves_old_provenance(self):
  f=FakeClients(['policy_question'],[slots(None,policy=True)]);app=self.app(f);self.begin_policy(f)
  session=self.store.load_session(self.sid);session['pending']['known_values']['country']='UA';session['pending']['provenance']['country']={'method':'old_explicit_user'};self.store.save_session(session)
  conflict=app.handle(self.sid,'PL','conflict');self.assertEqual(conflict['action'],'follow_up')
  app.handle(self.sid,'Correction: DE','correct');state=self.store.load_session(self.sid)['submissions']['correct']['working_pending'];self.assertEqual(state['known_values']['country'],'DE');self.assertEqual(state['value_history'][0]['value'],'UA')
 def test_cancel_exits_pending_without_mutation(self):
  f=FakeClients(['policy_question','out_of_scope'],[slots(None,policy=True)]);app=self.app(f);self.begin_policy(f);r=app.handle(self.sid,'cancel','cancel')
  self.assertEqual(r['action'],'cancelled');self.assertIsNone(self.store.load_session(self.sid)['pending']);self.assertEqual(len(self.store.load_session(self.sid)['pending_archive']),1)
  app.handle(self.sid,'Unrelated new work','new');self.assertEqual(sum(n=='intent_classifier' for n,_ in f.inputs),2)
 def test_explicit_new_topic_clears_old_context(self):
  f=FakeClients(['policy_question','out_of_scope'],[slots(None,policy=True)]);app=self.app(f);self.begin_policy(f);r=app.handle(self.sid,'New question: explain rainbows','new')
  self.assertEqual(r['action'],'out_of_scope');self.assertEqual(f.inputs[-1][1]['context'],[]);self.assertIsNone(self.store.load_session(self.sid)['pending'])
 def test_no_country_parser_without_pending(self):
  f=FakeClients(['out_of_scope'],[]);app=self.app(f);app.handle(self.sid,'UA','standalone');self.assertEqual(f.inputs[0][0],'intent_classifier')
 def test_trusted_employee_binding_survives_continuation(self):
  raw=slots(kind='annual',start='2027-08-23',end='2027-08-25');raw['slots']['employee_id']='DEMO-PL-01'
  f=FakeClients(['leave_request'],[slots(kind='annual'),raw]);app=self.app(f);app.handle(self.sid,'UA annual leave','q');r=app.handle(self.sid,'2027-08-23 through 2027-08-25','d')
  self.assertEqual(r['action'],'validation_error');self.assertEqual(f.native_count,0)
 def test_resume_after_commit_does_not_repeat_mutation(self):
  from src.assistant import consume_turn as original
  f=FakeClients(['leave_request'],[slots(kind='annual'),slots(None,start='2027-08-23',end='2027-08-25')]);app=self.app(f);app.handle(self.sid,'UA annual leave','q',timestamp='2027-01-06T12:00:00Z')
  def interrupt(state,turn,tools,save):
   original(state,turn,tools,save)
   if any(c['function']['name']=='decide_request' for c in turn.get('tool_calls',[])):raise OSError('local interrupted commit')
  with patch('src.assistant.consume_turn',side_effect=interrupt):r=app.handle(self.sid,'2027-08-23 through 2027-08-25','d',timestamp='2027-01-06T12:00:00Z')
  self.assertEqual(r['action'],'error');snap=self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot();r=app.handle(self.sid,'2027-08-23 through 2027-08-25','d',resume=True)
  self.assertEqual(r['action'],'approved');self.assertEqual(snap,self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot());ss=self.store.load_session(self.sid);self.assertEqual(len(ss['history']),4);self.assertEqual(ss['history'][3]['text'],r['text'])
if __name__=='__main__':unittest.main()
