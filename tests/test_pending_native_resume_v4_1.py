"""Retain accepted v3 native-429 retry guarantees through the new pending-task caller."""
import unittest
from unittest.mock import patch
from src.assistant_v4_1 import AssistantV4_1
from tests import test_429_after_mutation as native_contract
class NativePendingResumeTest(unittest.TestCase):
 def test_pending_orchestrator_forwards_native_resume_grant(self):
  with patch('tests.test_429_after_mutation.AssistantV3',AssistantV4_1):
   native_contract.MutationResumeTest('test_explicit_resume_after_429_does_not_repeat_mutation_and_updates_ui').test_explicit_resume_after_429_does_not_repeat_mutation_and_updates_ui()
if __name__=='__main__':unittest.main()
