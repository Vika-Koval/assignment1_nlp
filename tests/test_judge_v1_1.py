import unittest
from evals.reeval_evidence_judge import check

class JudgeControlTests(unittest.TestCase):
    def test_frozen_completeness_criterion_rejects_three(self):
        self.assertEqual(len(check({'final_completeness':'3'},{'final_completeness':['>=',4]})),1)
    def test_faithfulness_and_attribution_are_separate(self):
        self.assertEqual(check({'draft_faithfulness':'5','draft_citation_attribution':'1'},
            {'draft_faithfulness':['>=',4],'draft_citation_attribution':['<=',2]}),[])
