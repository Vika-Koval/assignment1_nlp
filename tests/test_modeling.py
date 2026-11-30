"""Offline correctness tests. Stubs here are never used by dev API evaluation."""
import copy
import json
import io
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError, URLError
from unittest.mock import patch

from src.llm import OpenRouterClient, Settings, ConfigurationError, LLMError, ResponseError, strict_json, validate_schema, provider_schema
from src.intent_classifier import classify, SCHEMA as INTENT_SCHEMA
from src.slot_extractor import extract, normalize, reference_input, SCHEMA as SLOT_SCHEMA
from src.contracts import FIELDS
from evals.common import component_input, select_failures
from evals.metrics import classification, slots


def envelope(content, **kwargs):
    return {'id':'local-transport-test','model':'local-stub','choices':[{'finish_reason':'stop','message':{'content':json.dumps(content)}}], **kwargs}


def blank_response(**slots):
    return {'slots':dict.fromkeys(FIELDS) | slots, 'country_required':False,'ambiguous_fields':[],'validation_errors':[]}


class ClientTests(unittest.TestCase):
    def client(self, transport, retries=0, trace=None):
        return OpenRouterClient(Settings('private-test-secret','configured/model',1,retries,1200,trace),transport,lambda _:None)

    def test_missing_config(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ConfigurationError) as exc:
                Settings.from_env(Path(directory)/'absent',{})
            self.assertEqual(exc.exception.code,'missing_configuration')

    def test_env_quoting_and_precedence(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'.env';p.write_text('export OPENROUTER_API_KEY="file-key" # comment\nOPENROUTER_MODEL=file/model\n')
            settings=Settings.from_env(p,{'OPENROUTER_MODEL':'env/model'})
            self.assertEqual(settings.model,'env/model');self.assertEqual(settings.api_key,'file-key')
            self.assertNotIn('file-key',repr(settings))

    def test_invalid_settings(self):
        for name,value in [('OPENROUTER_TIMEOUT_SECONDS','nan'),('OPENROUTER_MAX_RETRIES','9'),('OPENROUTER_MAX_TOKENS','0')]:
            with self.subTest(name=name),self.assertRaises(ConfigurationError):
                Settings.from_env(Path('/tmp/absent-nordlight-env'),{'OPENROUTER_API_KEY':'x','OPENROUTER_MODEL':'m',name:value})

    def test_strict_json(self):
        for text in ['{"intent":"a","intent":"b"}','{"x":NaN}','```json\n{}\n```']:
            with self.subTest(text=text),self.assertRaises(ResponseError):strict_json(text)

    def test_schema_rejects_missing_extra_enum_and_wrong_type(self):
        for value in [{},{'intent':'leave_request','gold':'x'},{'intent':'answer'},{'intent':False}]:
            with self.subTest(value=value),self.assertRaises(ResponseError):validate_schema(value,INTENT_SCHEMA)

    def test_retry_budget(self):
        calls=[]
        def transport(*args,**kwargs):
            calls.append(1);raise URLError('private-test-secret')
        client=self.client(transport,2)
        with self.assertRaises(LLMError) as exc:classify('message',client=client)
        self.assertEqual(len(calls),3);self.assertNotIn('private-test-secret',str(exc.exception))
        self.assertEqual(client.last_trace['attempts'],3)

    def test_http_transient_retries_then_success(self):
        calls=[]
        def transport(*args,**kwargs):
            calls.append(1)
            if len(calls)<2:raise HTTPError('https://openrouter.ai',429,'rate limit',{},None)
            return envelope({'intent':'policy_question'})
        self.assertEqual(classify('question',client=self.client(transport,1)).intent,'policy_question')
        self.assertEqual(len(calls),2)

    def test_auth_not_retried(self):
        calls=[]
        def transport(*args,**kwargs):
            calls.append(1);raise HTTPError('https://openrouter.ai',401,'private-test-secret',{},None)
        with self.assertRaises(LLMError) as exc:classify('hello',client=self.client(transport,3))
        self.assertEqual(len(calls),1);self.assertEqual(exc.exception.code,'http_401')
        self.assertNotIn('private-test-secret',str(exc.exception))

    def test_no_free_text_fallback(self):
        response=envelope({'intent':'leave_request'});response['choices'][0]['message']['content']='Probably leave'
        with self.assertRaises(ResponseError):classify('hello',client=self.client(lambda *a,**k:response))

    def test_malformed_envelopes_have_sanitized_errors(self):
        for response in [{'choices': ['bad']}, {'choices': [{'message': 'bad'}]}, {'choices': None}]:
            with self.subTest(response=response),self.assertRaises(ResponseError):
                classify('hello',client=self.client(lambda *a,**k:response))

    def test_provider_schema_removes_uniqueness_but_local_validation_keeps_it(self):
        transmitted=provider_schema(SLOT_SCHEMA)
        self.assertNotIn('uniqueItems',transmitted['properties']['ambiguous_fields'])
        self.assertTrue(SLOT_SCHEMA['properties']['ambiguous_fields']['uniqueItems'])
        self.assertFalse(transmitted['additionalProperties'])

    def test_auto_reasoning_omits_parameter(self):
        captured=[]
        def transport(request,timeout):
            captured.append(json.loads(request.data));return envelope({'intent':'out_of_scope'})
        classify('weather',client=self.client(transport))
        self.assertNotIn('reasoning',captured[0])

    def test_provider_detail_redacts_key_and_preserves_schema_diagnostic(self):
        body={'error':{'message':'Provider returned error','metadata':{'raw':json.dumps({'error':{'message':'uniqueItems rejected private-test-secret'}})}}}
        def transport(*args,**kwargs):
            raise HTTPError('https://openrouter.ai',400,'bad',{},io.BytesIO(json.dumps(body).encode()))
        with self.assertRaises(LLMError) as exc:classify('hello',client=self.client(transport))
        self.assertIn('uniqueItems',str(exc.exception));self.assertNotIn('private-test-secret',str(exc.exception))

    def test_truncation_trace_records_metadata_without_content(self):
        response=envelope({'intent':'leave_request'},usage={'completion_tokens':1200})
        response['choices'][0]['finish_reason']='length'
        client=self.client(lambda *a,**k:response)
        with self.assertRaises(ResponseError):classify('sensitive text',client=client)
        self.assertEqual(client.last_trace['finish_reason'],'length')
        self.assertEqual(client.last_trace['tokens'],{'completion_tokens':1200})
        self.assertNotIn('sensitive text',json.dumps(client.last_trace))

    def test_truncation_rejected(self):
        response=envelope({'intent':'leave_request'});response['choices'][0]['finish_reason']='length'
        with self.assertRaises(ResponseError):classify('hello',client=self.client(lambda *a,**k:response))

    def test_provider_error_rejected(self):
        with self.assertRaises(LLMError):classify('hello',client=self.client(lambda *a,**k:{'error':{'message':'private-test-secret'}}))

    def test_schema_sent_and_trace_has_no_text(self):
        captured=[]
        def transport(request,timeout):
            captured.append(json.loads(request.data));return envelope({'intent':'out_of_scope'})
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'trace.jsonl';client=self.client(transport,trace=path)
            classify('sensitive employee message',client=client)
            body=captured[0]
            self.assertEqual(body['response_format']['json_schema']['strict'],True)
            self.assertEqual(body['provider'],{'require_parameters':True})
            self.assertNotIn('sensitive employee message',path.read_text())
            self.assertNotIn('private-test-secret',path.read_text())


class SlotTests(unittest.TestCase):
    def test_policy_global_requires_no_employee_or_dates(self):
        result=normalize(blank_response(), 'policy_question')
        self.assertEqual(result.required_fields,[]);self.assertEqual(result.missing_fields,[])
        self.assertEqual(result.expected_action,'slots_complete')

    def test_policy_country_only(self):
        response=blank_response();response['country_required']=True
        result=normalize(response,'policy_question')
        self.assertEqual(result.required_fields,['country']);self.assertEqual(result.missing_fields,['country'])

    def test_leave_requires_five_fields(self):
        result=normalize(blank_response(),'leave_request')
        self.assertEqual(set(result.missing_fields),set(FIELDS));self.assertEqual(result.expected_action,'follow_up')

    def test_invalid_date_is_null_and_error(self):
        result=normalize(blank_response(start_date='2027-02-30'),'leave_request')
        self.assertIsNone(result.slots['start_date']);self.assertIn('invalid_calendar_date',result.validation_errors)

    def test_reversed_dates_preserved(self):
        result=normalize(blank_response(start_date='2027-01-15',end_date='2027-01-11'),'leave_request')
        self.assertEqual(result.slots['start_date'],'2027-01-15');self.assertIn('start_after_end',result.validation_errors)

    def test_ambiguity_nulls_guess(self):
        response=blank_response(start_date='2027-03-04');response['ambiguous_fields']=['start_date']
        self.assertIsNone(normalize(response,'leave_request').slots['start_date'])

    def test_extraction_never_approves(self):
        result=normalize(blank_response(country='UA',employee_id='E1',leave_type='sick',start_date='2027-01-01',end_date='2027-01-01'),'leave_request')
        self.assertEqual(result.expected_action,'slots_complete');self.assertNotIn('approved',result.to_dict())

    def test_irrelevant_policy_date_error_does_not_require_leave_data(self):
        response=blank_response();response['validation_errors']=['invalid_calendar_date']
        result=normalize(response,'policy_question')
        self.assertEqual(result.missing_fields,[]);self.assertEqual(result.expected_action,'slots_complete')

    def test_reference_timezone_conversion(self):
        result=reference_input('2026-11-12T23:30:00Z','Europe/Kyiv')
        self.assertEqual(result['reference_local_date'],'2026-11-13')
        self.assertIsNone(reference_input('2026-11-12T23:30:00Z',None)['reference_local_date'])

    def test_invalid_reference_rejected(self):
        for timestamp,zone in [('2026-11-12',None),('2026-11-12T12:00:00Z','Not/AZone')]:
            with self.subTest(timestamp=timestamp,zone=zone),self.assertRaises(ValueError):reference_input(timestamp,zone)

    def test_out_of_scope_skips_llm(self):
        result=extract('weather',client=None,task='out_of_scope',reference_timestamp='irrelevant',reference_timezone=None)
        self.assertEqual(result.expected_action,'skipped')

    def test_visible_context_reference_and_schema_forwarded(self):
        seen=[]
        def transport(request,timeout):
            body=json.loads(request.data);seen.append(json.loads(body['messages'][1]['content']))
            return envelope(blank_response())
        client=OpenRouterClient(Settings('x','m'),transport)
        context=[{'role':'employee','text':'I work in UA.'}]
        extract('tomorrow',client=client,task='leave_request',reference_timestamp='2026-11-12T23:30:00Z',reference_timezone='Europe/Kyiv',context=context)
        self.assertEqual(seen[0]['context'],context);self.assertEqual(seen[0]['reference_local_date'],'2026-11-13')
        self.assertNotIn('gold_slots',seen[0])

    def test_duplicate_ambiguous_field_rejected(self):
        response=blank_response();response['ambiguous_fields']=['country','country']
        with self.assertRaises(ResponseError):validate_schema(response,SLOT_SCHEMA)


class EvaluationTests(unittest.TestCase):
    def test_classifier_fixed_class_macro(self):
        result=classification(['policy_question','leave_request','out_of_scope'],['policy_question',None,'leave_request'])
        self.assertAlmostEqual(result['accuracy'],1/3);self.assertAlmostEqual(result['macro_f1'],1/3)

    def test_nulls_do_not_inflate_slot_scores(self):
        gold=dict.fromkeys(FIELDS);predicted=gold.copy()
        result=slots([gold],[predicted]);self.assertEqual(result['micro_counts'],{'tp':0,'fp':0,'fn':0})
        self.assertEqual(result['field_f1'],0)

    def test_wrong_nonnull_counts_fp_and_fn(self):
        gold=dict.fromkeys(FIELDS);gold['country']='UA';predicted=gold|{'country':'PL','employee_id':'invented'}
        result=slots([gold],[predicted]);self.assertEqual(result['micro_counts'],{'tp':0,'fp':2,'fn':1})

    def test_absent_prediction_counts_fn(self):
        gold=dict.fromkeys(FIELDS);gold['start_date']='2027-01-11'
        self.assertEqual(slots([gold],[None])['micro_counts'],{'tp':0,'fp':0,'fn':1})

    def test_failure_selection_retains_transport_and_semantic_failures(self):
        failures=[{'cause':'incomplete_response','evidence':{'finish_reason':'length'}} for _ in range(6)]
        failures += [{'cause':'http_429','evidence':'unavailable'}, {'cause':'intent_mismatch','evidence':{'actual':'policy_question'}}]
        chosen=select_failures(failures)
        self.assertEqual(len(chosen),5)
        self.assertEqual(chosen[0]['cause'],'http_429');self.assertEqual(chosen[1]['cause'],'intent_mismatch')

    def test_gold_metadata_never_in_component_payload(self):
        row={'text':'message','context':[], 'reference_timestamp':'2026-11-12T12:00:00Z','reference_timezone':None,
             'gold_slots':{'country':'UA'},'country':'UA','gold_intent':'leave_request','normalization_notes':'secret hint','family_id':'hint'}
        self.assertEqual(set(component_input(row,'intent_classifier')),{'text','context'})
        self.assertEqual(set(component_input(row,'slot_extractor')),{'text','context','task','reference_timestamp','reference_timezone'})


if __name__=='__main__':unittest.main()
