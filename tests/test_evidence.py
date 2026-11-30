"""Contract/guard tests with stubs; these are not real model quality measurements."""
from copy import deepcopy
import unittest
from src.answer_generator import evidence_input, generate
from src.escalation_router import route, safe_failure
from src.llm import ResponseError
from evals.eval_answer_generator import prepared_cases, summarize

SOURCE = {'source_id': 'S', 'text': 'Annual allowance is 24 working days.', 'country': 'UA'}
CLAIM = {'claim_id': 'c1', 'text': 'Annual allowance is 24 working days.',
         'citations': [{'source_id': 'S', 'quote': '24 working days'}]}


class Client:
    def __init__(self, response): self.response, self.inputs = response, []
    def complete(self, prompt, payload, schema, name):
        self.inputs.append(payload)
        return deepcopy(self.response)


def draft(claim=CLAIM):
    return {'claims': [deepcopy(claim)], 'unsupported_questions': [], 'country_needed': False}


def gate(supported=True, gaps=None, country_needed=False):
    return {'claim_verdicts': [{'claim_id': 'c1', 'supported': supported, 'reason': 'Fixture verdict'}],
            'uncovered_questions': gaps or [], 'country_needed': country_needed}


class EvidenceTests(unittest.TestCase):
    def test_payload_removes_scores_and_gold_metadata(self):
        source = {**SOURCE, 'score': 100, 'gold_answer': 'not input'}
        payload = evidence_input('question', 'UA', [source])
        self.assertEqual(set(payload), {'question', 'country', 'context', 'sources'})
        self.assertEqual(set(payload['sources'][0]), {'source_id', 'text', 'country'})

    def test_valid_claim_published_only_by_gate(self):
        result = route('allowance?', 'UA', [SOURCE], draft(), client=Client(gate()))
        self.assertEqual(result['action'], 'answer'); self.assertIn('[S]', result['answer'])

    def test_real_quote_does_not_prove_entailment(self):
        claim = {**CLAIM, 'text': 'Annual allowance is 99 days.'}
        result = route('allowance?', 'UA', [SOURCE], draft(claim), client=Client(gate(False)))
        self.assertEqual(result['claims'], []); self.assertNotIn('99', result['answer'])

    def test_wrong_country_rejected_even_if_ai_accepts(self):
        result = route('allowance?', 'PL', [SOURCE], draft(), client=Client(gate()))
        self.assertTrue(result['escalate']); self.assertFalse(result['claims'])

    def test_unknown_citation_or_invented_quote_rejected(self):
        for citation in [{'source_id': 'missing', 'quote': '24 working days'},
                         {'source_id': 'S', 'quote': '999 days'}, {'source_id': 'S', 'quote': ''}]:
            claim = {**CLAIM, 'citations': [citation]}
            self.assertFalse(route('allowance?', 'UA', [SOURCE], draft(claim), client=Client(gate()))['claims'])

    def test_common_source_and_partial_gap(self):
        result = route('allowance and tax?', 'PL', [{**SOURCE, 'country': None}], draft(),
                       client=Client(gate(gaps=['What is the tax deduction?'])))
        self.assertEqual(result['action'], 'partial_answer_and_escalate')
        self.assertEqual(len(result['claims']), 1); self.assertTrue(result['escalate'])

    def test_missing_country_clarifies_without_publishing_draft(self):
        result = route('allowance?', None, [SOURCE], draft(), client=Client(gate(country_needed=True)))
        self.assertEqual(result['action'], 'ask_country'); self.assertFalse(result['escalate'])
        self.assertEqual(result['source_ids'], []); self.assertEqual(result['claims'], [])

    def test_no_evidence_does_not_publish(self):
        result = route('allowance?', 'UA', [], draft(), client=Client(gate()))
        self.assertTrue(result['escalate']); self.assertFalse(result['claims'])

    def test_incomplete_gate_verdict_is_error(self):
        with self.assertRaises(ResponseError):
            route('allowance?', 'UA', [SOURCE], draft(), client=Client({**gate(), 'claim_verdicts': []}))

    def test_generator_duplicate_claims_rejected(self):
        with self.assertRaises(ResponseError):
            generate('allowance?', 'UA', [SOURCE], client=Client({**draft(), 'claims': [CLAIM, CLAIM]}))

    def test_frozen_inputs_do_not_repair_retrieval_miss(self):
        cases = prepared_cases(); self.assertEqual(len(cases), 30)
        meal = next(c for c in cases if c['row']['id'] == 'qa-dev-23')
        self.assertNotIn('NL-EXPENSES-MEALS', [s['source_id'] for s in meal['input']['sources']])
        self.assertEqual(set(meal['input']), {'question', 'country', 'sources'})

    def test_partial_has_no_full_metrics_and_safe_failure(self):
        self.assertEqual(summarize([], False), (None, None))
        self.assertTrue(safe_failure()['escalate']); self.assertFalse(safe_failure()['claims'])

    def test_routing_denominators(self):
        j = dict.fromkeys(['draft_faithfulness', 'draft_correctness', 'final_faithfulness', 'final_correctness'], '5')
        rows = [{'judge': j, 'gold_escalation': gold, 'router': {'escalate': pred}}
                for gold, pred in [(True, True), (False, True), (True, False)]]
        generation, routing = summarize(rows, True)
        self.assertEqual(generation['N'], 3)
        self.assertEqual((routing['precision'], routing['recall']), (.5, .5))


if __name__ == '__main__': unittest.main()
