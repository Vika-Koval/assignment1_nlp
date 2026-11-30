import unittest
from copy import deepcopy
from src.escalation_router_v1_1 import route
from src.llm import ResponseError

class Client:
 def __init__(self,coverage,country=False):self.coverage=coverage;self.country=country;self.payload=None
 def complete(self,prompt,payload,schema,name):
  self.payload=payload
  return {'claim_verdicts':[{'claim_id':'a','supported':True,'reason':'fixture'}],'uncovered_questions':[],'country_needed':self.country,'coverage':deepcopy(self.coverage)}

class CoverageGateTests(unittest.TestCase):
 def setUp(self):
  self.sources=[{'source_id':'S','country':None,'text':'Personal purchases are not reimbursed.'}]
  self.draft={'claims':[{'claim_id':'a','text':'Personal purchases are not reimbursed.','citations':[{'source_id':'S','quote':'Personal purchases are not reimbursed.'}]}],'unsupported_questions':[],'country_needed':False}
 def part(self,status,question='Are personal purchases reimbursed?',ids=None):return {'question_part':question,'status':status,'source_ids':['S'] if ids is None else ids,'reason':'fixture'}
 def test_supported_negative_fully_resolves_without_hr(self):
  c=Client([self.part('resolved_negative')]);r=route('Are personal purchases reimbursed?', 'UA',self.sources,self.draft,client=c);self.assertEqual(r['action'],'answer');self.assertFalse(r['escalate'])
 def test_entailed_claim_does_not_resolve_another_subquestion(self):
  c=Client([self.part('resolved_negative'),self.part('unresolved','What approval deadline applies?',[])])
  r=route('Are personal purchases reimbursed and what approval deadline applies?', 'UA',self.sources,self.draft,client=c);self.assertEqual(r['action'],'partial_answer_and_escalate');self.assertIn('What approval deadline applies?',r['uncovered_questions']);self.assertEqual(len(r['claims']),1)
 def test_country_followup_not_hr(self):
  c=Client([self.part('needs_country',ids=[])]);r=route('What local entitlement applies?',None,self.sources,self.draft,client=c);self.assertEqual(r['action'],'ask_country');self.assertFalse(r['escalate'])
 def test_wrong_country_still_blocks_claim(self):
  c=Client([self.part('resolved_negative')]);r=route('Question','UA',[{**self.sources[0],'country':'DE'}],self.draft,client=c);self.assertFalse(r['claims']);self.assertTrue(r['escalate'])
 def test_empty_coverage_rejected_and_payload_no_gold(self):
  c=Client([])
  with self.assertRaises(ResponseError):route('Question','UA',self.sources,self.draft,client=c)
  self.assertEqual(set(c.payload),{'question','country','context','sources','draft'})
