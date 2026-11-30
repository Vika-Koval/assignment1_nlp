import unittest,json
from pathlib import Path
from evals.reeval_evidence_judge_v1_2 import payload,deterministic_routing,validate_annotations

class EvaluatorV12Tests(unittest.TestCase):
 def setUp(self):
  self.rows={r['id']:r for r in [json.loads(l) for l in Path('data/eval/shared_qa/dev.jsonl').read_text().splitlines()]}
  self.cases={r['id']:r for r in json.loads(Path('evals/results/evidence_dev_v1_2026-11-13/results.json').read_text())['per_example']}
 def test_annotations_consistent(self):
  validate_annotations(self.rows,json.loads(Path('data/policies/source_catalog.json').read_text()))
 def test_policy_gap_distinct_from_missed_support(self):
  gap=payload(self.rows['qa-dev-22'],self.cases['qa-dev-22'])['reference_annotations']
  miss=payload(self.rows['qa-dev-23'],self.cases['qa-dev-23'])['reference_annotations']
  self.assertTrue(gap['unsupported_parts']);self.assertEqual(gap['missing_gold_source_ids'],[])
  self.assertTrue(miss['unsupported_parts']);self.assertEqual(miss['missing_gold_source_ids'],['NL-EXPENSES-MEALS'])
 def test_action_not_replaced_by_binary_match(self):
  route=deterministic_routing(self.cases['qa-dev-23']['router'],self.rows['qa-dev-23'])
  self.assertFalse(route['action_match']);self.assertTrue(route['binary_match'])
