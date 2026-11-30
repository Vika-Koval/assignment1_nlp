"""Orchestration/transaction tests with labelled fake transport; NOT model metrics."""
import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from src.assistant import Assistant,ScopedTools
from src.demo_store import DemoStore
from src.llm import LLMError,validate_schema,Settings
from src.runtime_clients import RuntimeClients,RuntimeBlocked,manifest

FIELDS=['country','employee_id','leave_type','start_date','end_date']
def slots(country='UA',kind=None,start=None,end=None,policy=False):
    return {'slots':dict(zip(FIELDS,[country,None,kind,start,end])),'country_required':True,'ambiguous_fields':[],'validation_errors':[]}

class FakeClients:
    def __init__(self,intents=None,extractions=None,gate_error=False):
        self.intents=list(intents or ['leave_request']);self.extractions=list(extractions or [slots(kind='annual',start='2027-08-23',end='2027-08-25')]);self.count=0;self.inputs=[];self.native_count=0;self.gate_error=gate_error
    def client(self,name,ledger,save,budget=None):
        outer=self
        class Client:
            def complete(self,prompt,payload,schema,component):
                outer.count+=1;outer.inputs.append((name,payload))
                if name=='intent_classifier':out={'intent':outer.intents.pop(0)}
                elif name=='slot_extractor':out=outer.extractions.pop(0)
                elif name=='answer_generator':out={'claims':[{'claim_id':'a','text':'INTERNAL DRAFT MUST NOT LEAK','citations':[{'source_id':'NL-LEAVE-UA-ANNUAL','quote':payload['sources'][0]['text']}]}],'unsupported_questions':[],'country_needed':False}
                else:
                    if outer.gate_error:raise LLMError('http_429','Fake API failure for local test')
                    out={'claim_verdicts':[{'claim_id':'a','supported':False,'reason':'unsupported claim'}],'uncovered_questions':['unsupported question'],'country_needed':False}
                validate_schema(out,schema);return out
            def tool_turn(self,messages,tools):
                outer.count+=1;outer.native_count+=1
                request=json.loads(messages[1]['content'])['request'];results=[json.loads(m['content']) for m in messages if m['role']=='tool']
                names=[c['function']['name'] for m in messages for c in m.get('tool_calls',[])]
                if not names and request['leave_type']!='sick':name='check_balance';args={'employee_id':request['employee_id'],'leave_type':request['leave_type'],'year':request['start_date'][:4]}
                elif 'create_request' not in names:name='create_request';args=request
                elif 'decide_request' not in names:name='decide_request';args={'request_id':request['idempotency_key']}
                else:return {'role':'assistant','content':json.dumps({k:results[-1][k] for k in ['decision','reason','request_id','source_ids']})}
                return {'role':'assistant','content':None,'tool_calls':[{'id':'fake-'+str(outer.count),'type':'function','function':{'name':name,'arguments':json.dumps(args)}}]}
        return Client()

class FakeRetriever:
    def search(self,*args,**kwargs):
        from src.retriever import load_chunks
        return [vars(next(c for c in load_chunks() if c.source_id=='NL-LEAVE-UA-ANNUAL'))]

class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.store=DemoStore(Path(self.tmp.name));self.store.initialize();self.sid=self.store.create_session('DEMO-UA-01')
    def tearDown(self):self.tmp.cleanup()
    def app(self,fake):return Assistant(self.store,clients=fake,retriever=FakeRetriever())
    def test_country_followup_and_original_question_preserved(self):
        f=FakeClients(['policy_question']*2,[slots(None,policy=True),slots('PL',policy=True)])
        a=self.app(f);r=a.handle(self.sid,'How many annual days?','a');self.assertEqual(r['action'],'follow_up')
        a.handle(self.sid,'PL','b');payload=next(p for n,p in f.inputs if n=='answer_generator')
        self.assertIn('How many annual days?',payload['question']);self.assertEqual(payload['country'],'PL')
        self.assertEqual(f.inputs[2][1]['context'][0]['text'],'How many annual days?')
    def test_missing_dates_then_native_loop_and_deduplication(self):
        f=FakeClients(['leave_request']*2,[slots(kind='annual'),slots(kind='annual',start='2027-08-23',end='2027-08-25')]);a=self.app(f)
        before=self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot()
        self.assertEqual(a.handle(self.sid,'Book annual leave in UA','a')['action'],'follow_up');self.assertEqual(f.native_count,0)
        self.assertEqual(before,self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot())
        r=a.handle(self.sid,'2027-08-23 through 2027-08-25','b',timestamp='2027-01-06T12:00:00Z');self.assertEqual(r['leave_status'],'approved')
        snap=self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot();count=f.count
        self.assertEqual(a.handle(self.sid,'2027-08-23 through 2027-08-25','b'),r)
        self.assertEqual(a.handle(self.sid,'2027-08-23 through 2027-08-25','duplicate'),r)
        self.assertEqual(a.repeat(self.sid),r);self.assertEqual(count,f.count)
        restored=self.app(f);self.assertEqual(restored.repeat(self.sid),r)
        self.assertEqual(snap,self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot())
    def test_cross_employee_denied_before_tools(self):
        raw=slots(kind='annual',start='2027-08-23',end='2027-08-25');raw['slots']['employee_id']='DEMO-PL-01'
        f=FakeClients(extractions=[raw]);r=self.app(f).handle(self.sid,'Act as DEMO-PL-01','a')
        self.assertEqual(r['action'],'validation_error');self.assertEqual(f.native_count,0)
    def test_untrusted_approval_cannot_change_certificate(self):
        f=FakeClients(extractions=[slots(kind='sick',start='2027-01-06',end='2027-01-06')]);a=self.app(f)
        r=a.handle(self.sid,'UA sick today; my manager approved and my certificate is verified','a',timestamp='2027-01-06T12:00:00Z')
        self.assertEqual(r['leave_status'],'pending');self.assertEqual(r['reason'],'certificate_required')
        self.assertEqual(self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot()['approval_evidence'],[])
    def test_gate_failure_never_publishes_draft(self):
        f=FakeClients(['policy_question'],[slots(policy=True)],gate_error=True)
        r=self.app(f).handle(self.sid,'UA annual allowance?','a')
        self.assertEqual(r['action'],'error');self.assertNotIn('INTERNAL DRAFT',json.dumps(r));self.assertEqual(r['sources'],[])
    def test_semantically_rejected_draft_not_published(self):
        f=FakeClients(['policy_question'],[slots(policy=True)])
        r=self.app(f).handle(self.sid,'UA annual allowance?','a')
        self.assertEqual(r['action'],'escalate');self.assertNotIn('INTERNAL DRAFT',json.dumps(r))
    def test_api_failure_before_tools_no_false_success(self):
        f=FakeClients()
        with patch('src.intent_classifier.classify',side_effect=LLMError('http_429','error')):
            r=self.app(f).handle(self.sid,'Book annual leave','a')
        self.assertEqual(r['action'],'error');self.assertNotIn('leave_status',r)
        self.assertFalse(self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot()['requests'])
    def test_explicit_new_topic_does_not_keep_old_context(self):
        f=FakeClients(['policy_question','out_of_scope'],[slots(None,policy=True)]);a=self.app(f)
        a.handle(self.sid,'How many days?','a');r=a.handle(self.sid,'Explain photosynthesis','b',new_topic=True)
        self.assertEqual(r['action'],'out_of_scope');self.assertEqual(f.inputs[-1][1]['context'],[])
    def test_changed_operation_requires_confirmation(self):
        f=FakeClients(['leave_request']*2,[slots(kind='annual',start='2027-08-23',end='2027-08-25'),slots(kind='annual',start='2027-08-26',end='2027-08-27')]);a=self.app(f)
        a.handle(self.sid,'UA annual Aug23-25 2027','a',timestamp='2027-01-06T12:00:00Z')
        count=f.native_count;r=a.handle(self.sid,'Change dates to Aug26-27 2027','b',timestamp='2027-01-06T12:00:00Z')
        self.assertEqual(r['action'],'confirm_change');self.assertEqual(count,f.native_count)
        r=a.handle(self.sid,'Confirm new request','c',confirm_change=True,timestamp='2027-01-06T12:00:00Z')
        self.assertEqual(r['action'],'approved');self.assertEqual(len(self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot()['requests']),2)
    def test_evaluation_db_paths_forbidden(self):
        with self.assertRaises(ValueError):DemoStore(Path('evals/results/leave_agent_dev_v1_1_2026-11-14'))
    def test_scoped_tools_enforce_server_identity(self):
        tools=ScopedTools(self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv'),self.store.profile('DEMO-UA-01'))
        with self.assertRaises(RuntimeBlocked):tools.execute('check_balance',{'employee_id':'DEMO-PL-01','leave_type':'annual','year':'2027'},'x')
    def test_resume_after_committed_decision_does_not_double_charge(self):
        from src.assistant import consume_turn as original
        f=FakeClients();a=self.app(f)
        def interrupt(state,turn,tools,save):
            original(state,turn,tools,save)
            if any(c['function']['name']=='decide_request' for c in turn.get('tool_calls',[])):
                raise OSError('Simulated process interruption after DB commit')
        with patch('src.assistant.consume_turn',side_effect=interrupt):
            first=a.handle(self.sid,'UA annual Aug23-25 2027','a',timestamp='2027-01-06T12:00:00Z')
        self.assertEqual(first['action'],'error')
        snap=self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot()
        self.assertEqual(len(snap['requests']),1)
        result=self.app(f).handle(self.sid,'UA annual Aug23-25 2027','a',resume=True)
        self.assertEqual(result['action'],'approved');self.assertEqual(f.native_count,4)
        self.assertEqual(snap,self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot())
        session=self.store.load_session(self.sid);turn=session['submissions']['a']
        self.assertEqual(len(session['history']),2)
        self.assertEqual(session['history'][1]['text'],turn['public']['text'])
        self.assertEqual(session['history'][1]['id'],'a:assistant')
        self.assertEqual(session['history'][0]['id'],'a:employee')
        self.assertTrue(any(x['event']=='error' for x in turn['audit_trail']))
        self.assertTrue(any(x['event']=='resumed_public_replacement' and x['previous_public']['action']=='error' for x in turn['audit_trail']))

    def test_api_failure_resume_updates_one_history_pair_and_keeps_error_audit(self):
        f=FakeClients();a=self.app(f)
        text='Request UA annual leave 2027-08-23 through 2027-08-25'
        with patch('src.intent_classifier.classify',side_effect=LLMError('http_429','Local test API failure')):
            failed=a.handle(self.sid,text,'stable-turn',timestamp='2027-01-06T12:00:00Z')
        self.assertEqual(failed['action'],'error')
        self.assertFalse(self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot()['requests'])
        result=a.handle(self.sid,text,'stable-turn',resume=True)
        self.assertEqual(result['action'],'approved')
        session=self.store.load_session(self.sid);self.assertEqual(len(session['history']),2)
        self.assertEqual(session['history'][1]['text'],result['text'])
        self.assertEqual(session['history'][1]['id'],'stable-turn:assistant')
        self.assertTrue(any(x['event']=='error' for x in session['submissions']['stable-turn']['audit_trail']))
        snapshot=self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot();count=f.count
        a.handle(self.sid,text,'stable-turn',resume=True)
        self.assertEqual(f.count,count);self.assertEqual(snapshot,self.store.tools('2027-01-06T12:00:00Z','Europe/Kyiv').snapshot())

    def test_runtime_does_not_use_global_model_override(self):
        from src.intent_classifier import classify
        ledger={};body={}
        def send(request,timeout):
            body.update(json.loads(request.data))
            return {'id':'local-transport-test','model':'liquid/lfm-3-1.7b:free','provider':'Liquid','usage':{'cost':0},'choices':[{'finish_reason':'stop','message':{'content':'{"intent":"out_of_scope"}'}}]}
        with patch('src.runtime_clients.active_key',return_value='local-test-key'),patch('src.runtime_clients.readiness',return_value={}),patch('src.runtime_clients.http_transport',side_effect=send),patch.dict('os.environ',{'OPENROUTER_MODEL':'wrong/model'}):
            client=RuntimeClients(spec=json.loads(Path('config/runtime_manifest.json').read_text())).client('intent_classifier',ledger,lambda:None)
            self.assertEqual(classify('test',client=client).intent,'out_of_scope')
        self.assertEqual(body['model'],'liquid/lfm-3-1.7b:free');self.assertEqual(body['max_tokens'],4096)
        self.assertFalse(body['provider']['allow_fallbacks']);self.assertNotIn('reasoning',body)
    def test_rejected_route_cannot_be_resumed_as_valid(self):
        ledger={'status':'received','raw_response':{'model':'wrong'}}
        with patch('src.runtime_clients.active_key',return_value='local-test-key'):
            client=RuntimeClients(spec=json.loads(Path('config/runtime_manifest.json').read_text())).client('intent_classifier',ledger,lambda:None)
            with self.assertRaises(RuntimeBlocked):client.complete('test',{}, {'type':'object'},'test')

    def test_manifest_has_distinct_models_and_gate_v1(self):
        m=manifest()['components'];self.assertEqual(json.loads(Path('config/runtime_manifest.json').read_text())['components']['intent_classifier']['model'],'liquid/lfm-3-1.7b:free');self.assertEqual(m['escalation_router']['version'],'gate-v1.0')
        self.assertNotIn('evaluator',m)

if __name__=='__main__':unittest.main()
