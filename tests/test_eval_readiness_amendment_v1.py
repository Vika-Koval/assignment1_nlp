"""Pure metadata policy checks,no model calls or test examples."""
import copy,json,unittest
from pathlib import Path
from evals.readiness_amendment_v1 import select_endpoints,evidence
from src.runtime_clients import RuntimeBlocked
class AmendmentTests(unittest.TestCase):
 def setUp(self):
  self.probe=evidence();self.public=copy.deepcopy(self.probe['metadata']);self.conf=json.loads(Path('config/runtime_manifest_v4_1.json').read_text())['components']['intent_classifier']
 def test_observed_negative_status_can_pass_with_provenance(self):self.assertTrue(select_endpoints(self.public,self.conf,'intent_classifier',self.probe))
 def test_status0_still_passes(self):
  self.public['data']['endpoints'][0]['status']=0;self.assertTrue(select_endpoints(self.public,self.conf,'intent_classifier',self.probe))
 def test_unknown_status_never_inferred(self):
  self.public['data']['endpoints'][0]['status']=-999
  with self.assertRaises(RuntimeBlocked):select_endpoints(self.public,self.conf,'intent_classifier',self.probe)
 def test_explicit_denial_blocks_even_observed_status(self):
  self.public['data']['endpoints'][0]['access_denied']=True
  with self.assertRaises(RuntimeBlocked):select_endpoints(self.public,self.conf,'intent_classifier',self.probe)
 def test_missing_provider_blocks(self):
  self.public['data']['endpoints']=[]
  with self.assertRaises(RuntimeBlocked):select_endpoints(self.public,self.conf,'intent_classifier',self.probe)
 def test_paid_or_incompatible_blocks(self):
  for field,value in [('pricing',{'prompt':'1','completion':'0'}),('supported_parameters',[])]:
   public=copy.deepcopy(self.public);public['data']['endpoints'][0][field]=value
   with self.assertRaises(RuntimeBlocked):select_endpoints(public,self.conf,'intent_classifier',self.probe)
if __name__=='__main__':unittest.main()
