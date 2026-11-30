"""Deterministic retrieval contract tests; no fake embedding performance scores."""
import unittest
from src.retriever import Chunk, Retriever, load_chunks
from evals.eval_retriever import evaluate, retrieval_metrics


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.chunks = [Chunk('common', 'company wellness allowance receipt', None, '', 1),
                       Chunk('ua', 'annual leave Ukraine entitlement', 'UA', '', 2),
                       Chunk('de', 'annual leave Germany entitlement', 'DE', '', 3)]
        self.retriever = Retriever(self.chunks)

    def test_country_filter_and_missing_country(self):
        self.assertEqual({x['source_id'] for x in self.retriever.search('leave', 'UA', method='bm25')}, {'common', 'ua'})
        self.assertEqual([x['source_id'] for x in self.retriever.search('leave', None, method='bm25')], ['common'])
        with self.assertRaises(ValueError): self.retriever.search('leave', 'FR', method='bm25')

    def test_provided_only_never_recovers_other_sources(self):
        self.assertEqual(self.retriever.search('leave', 'UA', method='bm25', candidate_source_ids=['de']), [])
        self.assertEqual(self.retriever.search('leave', 'UA', method='bm25', candidate_source_ids=[]), [])
        with self.assertRaises(ValueError): self.retriever.search('leave', 'UA', method='bm25', candidate_source_ids=['unknown'])

    def test_no_silent_dense_fallback(self):
        with self.assertRaises(RuntimeError): self.retriever.search('allowance', 'UA')

    def test_real_policy_sections(self):
        chunks = load_chunks()
        self.assertEqual(len(chunks), 31)
        self.assertEqual(len({c.source_id for c in chunks}), len(chunks))

    def test_metrics_multiple_sources_and_no_gold(self):
        cases = [{'gold_source_ids': ['a', 'b'], 'ranked': [{'source_id': i} for i in ['x', 'a', 'y', 'b']]},
                 {'gold_source_ids': [], 'ranked': []}]
        self.assertEqual(retrieval_metrics(cases), {'N': 1, 'recall_at_3': .5, 'mrr': .5})

    def test_modes_and_input_allowlist(self):
        rows = [{'id': 'one', 'question': 'leave', 'country': 'UA', 'source_ids': ['ua'],
                 'answerability': 'answerable', 'gold_answer': 'never input', 'candidate_source_ids': ['de'],
                 'evidence_mode': 'full_corpus'},
                {'id': 'two', 'question': 'leave', 'country': 'UA', 'source_ids': [],
                 'answerability': 'unanswerable', 'candidate_source_ids': ['de'], 'evidence_mode': 'provided_only'}]
        result = evaluate(self.retriever, rows, 'bm25')
        self.assertEqual(result['full_corpus']['metrics']['N'], 1)
        self.assertEqual(result['provided_only']['metrics']['N'], 0)
        self.assertEqual(result['provided_only']['per_example'][0]['ranked'], [])
        self.assertEqual(set(result['full_corpus']['per_example'][0]['input']), {'question', 'country'})


if __name__ == '__main__': unittest.main()
