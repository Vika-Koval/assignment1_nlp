"""Real Streamlit rendering, no API; not a model-quality/smoke substitute."""
import importlib.util,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from src.demo_store import DemoStore

@unittest.skipUnless(importlib.util.find_spec('streamlit'),'Streamlit not installed')
class StreamlitUITests(unittest.TestCase):
    def test_chat_renders_only_public_fields_and_citations(self):
        from streamlit.testing.v1 import AppTest
        with tempfile.TemporaryDirectory() as d:
            store=DemoStore(Path(d));store.initialize();sid=store.create_session('DEMO-UA-01')
            session=store.load_session(sid)
            result={'text':'Verified public text','action':'partial_answer_and_escalate','hr_required':True,'request_id':'demo-request','sources':[{'source_id':'NL-LEAVE-SCOPE','text':'Fictional policy section'}],'draft':'PRIVATE-DRAFT','prompt':'PRIVATE-PROMPT','trace':'PRIVATE-TRACE'}
            session['submissions']['one']={'text':'My question','public':result};store.save_session(session)
            with patch('src.demo_store.DemoStore',return_value=store):
                app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=20);app.query_params['session']=sid;app.run()
            self.assertEqual(len(app.exception),0)
            visible=' '.join(str(x.value) for x in app.markdown)
            self.assertIn('Verified public text',visible)
            for word in ['PRIVATE-DRAFT','PRIVATE-PROMPT','PRIVATE-TRACE']:self.assertNotIn(word,visible)
            self.assertEqual(app.expander[0].label,'NL-LEAVE-SCOPE');self.assertTrue(app.info)
    def test_initial_ui_has_chat_and_employee_selector(self):
        from streamlit.testing.v1 import AppTest
        with tempfile.TemporaryDirectory() as d:
            store=DemoStore(Path(d));store.initialize()
            with patch('src.demo_store.DemoStore',return_value=store):app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=20).run()
            self.assertEqual(len(app.exception),0);self.assertEqual(len(app.chat_input),1)
            self.assertEqual(app.selectbox[0].value,'DEMO-UA-01')
    def test_manifest_blocker_is_readable_not_a_stacktrace(self):
        from streamlit.testing.v1 import AppTest
        from src.runtime_clients import RuntimeBlocked
        with tempfile.TemporaryDirectory() as d:
            store=DemoStore(Path(d));store.initialize()
            with patch('src.demo_store.DemoStore',return_value=store),patch('src.assistant.Assistant',side_effect=RuntimeBlocked('changed','private machine path')):
                app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=20).run()
            self.assertEqual(len(app.exception),0);self.assertTrue(app.error)
            self.assertNotIn('private machine path',app.error[0].value)
    def test_resumed_success_ui_contains_one_current_answer_not_old_api_error(self):
        from streamlit.testing.v1 import AppTest
        from src.assistant import Assistant
        from src.llm import LLMError
        from tests.test_runtime_integration import FakeClients
        with tempfile.TemporaryDirectory() as d:
            store=DemoStore(Path(d));store.initialize();sid=store.create_session('DEMO-UA-01')
            app=Assistant(store,clients=FakeClients());text='UA annual leave 2027-08-23 through 2027-08-25'
            with patch('src.intent_classifier.classify',side_effect=LLMError('http_429','Local API failure')):
                app.handle(sid,text,'one-turn',timestamp='2027-01-06T12:00:00Z')
            result=app.handle(sid,text,'one-turn',resume=True)
            with patch('src.demo_store.DemoStore',return_value=store):
                ui=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=20)
                ui.query_params['session']=sid;ui.run()
            self.assertEqual(len(ui.exception),0);self.assertEqual(len(ui.chat_message),2)
            visible=' '.join(str(x.value) for x in ui.markdown)
            self.assertIn(result['text'],visible);self.assertNotIn('could not complete',visible)
if __name__=='__main__':unittest.main()
