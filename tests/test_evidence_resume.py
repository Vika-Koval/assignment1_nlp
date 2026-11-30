"""Resume invariants only; never claim model quality from these tests."""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from evals.evidence_resume import Session, Pause, assert_identity, progress


class ResumeTests(unittest.TestCase):
    def session(self, calls=None, remaining=1):
        state = {'calls': calls or {}, 'generation_requests': 0}
        return Session(state, 'test-only-not-a-real-key', 'fixture', remaining, [])

    def test_configuration_mismatch_rejected(self):
        with self.assertRaises(ValueError): assert_identity({'prompt': 'old'}, {'prompt': 'new'})

    def test_valid_stage_not_called_again(self):
        session = self.session({'generator:x': {'status': 'valid', 'output': {'claims': []}}}, 0)
        self.assertEqual(session.perform('generator:x', lambda _: self.fail('Must not resend')), {'claims': []})

    def test_invalid_stage_not_called_again(self):
        for status in ['error', 'in_flight', 'response_received']:
            session = self.session({'generator:x': {'status': status}}, 1)
            with self.assertRaises(Pause): session.perform('generator:x', lambda _: self.fail('Must not resend'))

    def test_no_next_call_without_quota(self):
        session = self.session(remaining=0)
        with self.assertRaises(Pause): session.perform('generator:x', lambda _: self.fail('Must not send'))
        self.assertEqual(session.state['calls'], {})

    def test_local_error_saved_terminal(self):
        with tempfile.TemporaryDirectory() as directory, patch('evals.evidence_resume.FOLDER', Path(directory)):
            session = self.session()
            def fail(_): raise ValueError('Bad response')
            with self.assertRaises(Pause): session.perform('generator:x', fail)
            self.assertEqual(session.state['calls']['generator:x']['status'], 'error')
            self.assertEqual(progress(session.state)['generator']['errors'], 1)


if __name__ == '__main__': unittest.main()

class DurableResponseTests(unittest.TestCase):
    def test_invalid_json_response_is_saved_and_never_resent(self):
        from src.llm import strict_json
        from evals.eval_answer_generator import JUDGE_SCHEMA
        from src.contracts import read_prompt
        response = {'id': 'fixture-response', 'model': 'nvidia/nemotron-3.5-super-vl:free',
                    'provider': 'Nvidia', 'usage': {'cost': 0},
                    'choices': [{'finish_reason': 'stop', 'message': {'content': '{invalid'}}]}
        with tempfile.TemporaryDirectory() as directory, patch('evals.evidence_resume.FOLDER', Path(directory)), \
             patch('evals.evidence_resume.http_transport', return_value=response) as transport:
            session = Session({'calls': {}, 'generation_requests': 0}, 'test-only-not-real', 'fixture', 1, [])
            def execute(client):
                return client.complete(read_prompt('evidence_judge'), {}, JUDGE_SCHEMA, 'evidence_judge')
            with self.assertRaises(Pause): session.perform('control:fixture', execute)
            call = session.state['calls']['control:fixture']
            self.assertEqual(call['status'], 'error')
            self.assertEqual(call['raw_response']['content'], '{invalid')
            self.assertEqual(call['error_code'], 'invalid_json')
            self.assertIn('response_received_at', call)
            with self.assertRaises(Pause): session.perform('control:fixture', execute)
            self.assertEqual(transport.call_count, 1)
            self.assertEqual(session.state['generation_requests'], 1)

class CredentialSelectionTests(unittest.TestCase):
    def test_selected_env_file_key_overrides_inherited_process_key(self):
        with patch.dict('os.environ', {'OPENROUTER_API_KEY': 'old-fixture-only'}):
            session = Session({'calls': {}, 'generation_requests': 0}, 'new-fixture-only', 'fixture', 1, [])
            self.assertEqual(session.client.settings.api_key, 'new-fixture-only')

class StableCredentialAliasTests(unittest.TestCase):
    def test_aliases_survive_row_reordering_without_storing_keys(self):
        from evals.credential_aliases import stable_aliases
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / '.env.credential-aliases.json'
            original = stable_aliases(['fixture-alpha', 'fixture-beta'], path)
            reordered = stable_aliases(['fixture-beta', 'fixture-alpha'], path)
            self.assertEqual(original, reordered)
            self.assertEqual(original['fixture-alpha'], 'key_1')
            self.assertEqual(original['fixture-beta'], 'key_2')
            self.assertNotIn('fixture-alpha', path.read_text())
            self.assertNotIn('fixture-beta', path.read_text())
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
