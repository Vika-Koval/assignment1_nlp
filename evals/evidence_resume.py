"""Durable at-most-once planned calls for one frozen dev experiment."""
from __future__ import annotations
import argparse
import fcntl
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
import os
from pathlib import Path
import re
import time
from urllib.error import HTTPError

from evals.eval_answer_generator import (ROOT, FOLDER, MODEL, BUDGET, JUDGE_SCHEMA, checkpoint,
    prepared_cases, calibration_cases, judge_payload, summarize, publish)
from scripts.diagnose_free_slots import credentials, get, quota
from evals.credential_aliases import stable_aliases
from src.answer_generator import generate
from src.escalation_router import route, safe_failure
from src.contracts import prompt_info, read_prompt
from src.llm import OpenRouterClient, Settings, LLMError, http_transport

CONFIG = {'reasoning': 'off', 'max_tokens': 2048, 'timeout': 60, 'retries': 0,
          'temperature': 0, 'provider': {'order': ['nvidia'], 'require_parameters': True,
                                        'allow_fallbacks': False}, 'strict_json': True}


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def identity(cases: list[dict], controls: list[dict]) -> dict:
    files = ['data/eval/shared_qa/dev.jsonl', 'data/policies/source_catalog.json',
             'evals/results/retriever.json', 'src/answer_generator.py', 'src/escalation_router.py',
             'src/llm.py']
    return {'model': MODEL, 'provider': 'Nvidia', 'config': CONFIG, 'budget': BUDGET,
            'prompts': {c: prompt_info(c) for c in ['answer_generator', 'escalation_router', 'evidence_judge']},
            'file_hashes': {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files},
            'retrieval_inputs_hash': digest([c['input'] for c in cases]),
            'controls_hash': digest(controls),
            'criterion': 'All6 valid: draft_correctness and final_correctness >=4 for high, <=2 for low'}


def assert_identity(saved: dict, current: dict) -> None:
    if saved != current:
        raise ValueError('Experiment fingerprint changed; refusing to combine versions/configurations')


class Pause(RuntimeError):
    pass


class Session:
    def __init__(self, state: dict, key: str, alias: str, remaining: int, secrets: list[str]) -> None:
        self.state, self.key, self.alias = state, key, alias
        self.remaining, self.secrets = remaining, secrets
        self.active: dict | None = None
        self.last_start = 0.0
        settings = Settings.from_env(environ={**os.environ, 'OPENROUTER_API_KEY': key,
            'OPENROUTER_MODEL': MODEL, 'OPENROUTER_REASONING': 'off', 'OPENROUTER_MAX_TOKENS': '2048',
            'OPENROUTER_TIMEOUT_SECONDS': '60', 'OPENROUTER_MAX_RETRIES': '0', 'LLM_TRACE_PATH': ''})
        assert settings.api_key == key
        self.client = OpenRouterClient(settings, transport=self.transport)

    def save(self) -> None:
        checkpoint(FOLDER / 'resume_state.json', self.state)

    def clean(self, value: object) -> object:
        if isinstance(value, str):
            for secret in self.secrets:
                value = value.replace(secret, '[REDACTED]')
            return re.sub(r'sk-or-[A-Za-z0-9_-]+', '[REDACTED]', value)
        if isinstance(value, dict): return {k: self.clean(v) for k, v in value.items()}
        if isinstance(value, list): return [self.clean(v) for v in value]
        return value

    def transport(self, request, timeout):
        body = json.loads(request.data)
        assert body['model'] == MODEL and body['reasoning'] == {'enabled': False}
        assert body['temperature'] == 0 and body['max_tokens'] == 2048 and timeout == 60
        assert body['response_format']['json_schema']['strict'] is True
        body['provider'] = CONFIG['provider']; request.data = json.dumps(body).encode()
        call = self.active
        assert call is not None
        call.update(status='in_flight', started_at=now(), key_alias=self.alias, request_sha256=digest(body))
        self.remaining -= 1
        self.state['generation_requests'] += 1
        self.save()  # crash after dispatch => uncertain, never automatically resend
        time.sleep(max(0, 3.2 - (time.monotonic() - self.last_start)))
        self.last_start = time.monotonic()
        try:
            response = http_transport(request, timeout)
        except HTTPError as error:
            headers = {k: error.headers.get(k) for k in ['Retry-After', 'X-RateLimit-Limit',
                       'X-RateLimit-Remaining', 'X-RateLimit-Reset'] if error.headers and error.headers.get(k)}
            try:
                raw = json.loads(error.read(8192))
                remote = raw.get('error', {})
                metadata = remote.get('metadata', {})
                details = {'message': remote.get('message'), 'metadata': {k: metadata[k] for k in
                    ['provider_name', 'limit_source', 'error_type', 'reset_at', 'retry_after'] if k in metadata}}
            except (ValueError, AttributeError, OSError): details = {}
            call.update(http_status=error.code, api_error=self.clean(details), headers=self.clean(headers),
                        response_received_at=now())
            self.save()
            if error.code == 429:
                raw_quota, meta = get('key', self.key)
                call['quota_after_429'] = {**meta, **(quota(raw_quota) if raw_quota else {})}
                remaining = call['quota_after_429'].get('confirmed_remaining')
                scope = 'account_quota_exhausted' if remaining == 0 else 'provider_or_unknown_rate_limit'
                call['rate_limit_scope'] = scope
                self.state['stop_reason'] = 'http429_' + scope + '_no_key_rotation'
                self.save()
            raise
        choice = response.get('choices', [{}])[0] if isinstance(response.get('choices'), list) and response['choices'] else {}
        message = choice.get('message', {})
        call.update(response_received_at=now(), actual_model=response.get('model'),
                    actual_provider=response.get('provider'), response_id=response.get('id'),
                    finish_reason=choice.get('finish_reason'), usage=response.get('usage'),
                    raw_response=self.clean({'content': message.get('content'), 'refusal': message.get('refusal'),
                                            'error': response.get('error')}), status='response_received')
        self.save()  # persist even invalid/truncated JSON before parsing/schema validation
        if response.get('model') != MODEL or str(response.get('provider', '')).lower() != 'nvidia':
            raise RuntimeError('actual_model_or_provider_mismatch')
        if float(response.get('usage', {}).get('cost', 0) or 0) != 0:
            raise RuntimeError('nonzero_cost')
        return response

    def perform(self, call_id: str, function) -> dict:
        prior = self.state['calls'].get(call_id)
        if prior is not None:
            if prior['status'] == 'valid': return prior['output']
            # A failed/unfinished call is never resent. Dependencies cannot consume invalid output.
            raise Pause('existing_terminal_or_uncertain_call:' + call_id)
        if self.remaining < 1:
            raise Pause('waiting_for_quota')
        if self.state['generation_requests'] >= BUDGET:
            raise Pause('experiment_budget_exhausted')
        call = {'call_id': call_id, 'status': 'prepared', 'prepared_at': now()}
        self.state['calls'][call_id] = call
        self.active = call
        try:
            output = function(self.client)
            call.update(status='valid', output=output, completed_at=now(), trace=self.client.last_trace)
            self.save()
            return output
        except (LLMError, RuntimeError, ValueError, OSError) as error:
            call.update(status='error', error_code=getattr(error, 'code', type(error).__name__),
                        completed_at=now(), trace=self.client.last_trace)
            self.save()
            raise Pause(self.state.get('stop_reason') or 'call_failed:' + call_id) from None
        finally:
            self.active = None


def endpoint_check() -> dict:
    raw, meta = get('models/' + MODEL + '/endpoints')
    candidates = []
    for e in (raw or {}).get('data', {}).get('endpoints', []):
        price = e.get('pricing', {})
        try:
            zero = all(Decimal(str(price.get(k, -1))) == 0 for k in ['prompt', 'completion']) and all(
                Decimal(str(v)) == 0 for k, v in price.items() if k != 'discount' and v is not None)
        except (ValueError, InvalidOperation): zero = False
        compatible = {'response_format', 'structured_outputs', 'reasoning', 'temperature', 'max_tokens'} <= set(e.get('supported_parameters', []))
        if (e.get('tag', '').lower() == 'nvidia' or e.get('provider_name', '').lower() == 'nvidia') and e.get('status') == 0:
            candidates.append({k: e.get(k) for k in ['provider_name', 'tag', 'status', 'pricing', 'supported_parameters']} | {'compatible': compatible, 'zero_price': zero})
    return {'read': meta, 'candidates': candidates,
            'compatible': any(c['compatible'] and c['zero_price'] for c in candidates)}


def progress(state: dict) -> dict:
    calls = state['calls']
    return {stage: {'valid': sum(k.startswith(prefix) and v['status'] == 'valid' for k, v in calls.items()),
                    'errors': sum(k.startswith(prefix) and v['status'] == 'error' for k, v in calls.items()),
                    'pending_or_uncertain': sum(k.startswith(prefix) and v['status'] not in ('valid', 'error') for k, v in calls.items()),
                    'blocked': sum(k.startswith(prefix) for k in state.get('blocked_stages', {}))}
            for stage, prefix in [('controls', 'control:'), ('generator', 'generator:'), ('gate', 'gate:'), ('judge', 'judge:')]}


def export(state: dict, cases: list[dict], controls: list[dict]) -> None:
    records = []
    for case in cases:
        row = case['row']; sid = row['id']
        record = {'id': sid, 'input': case['input'], 'sources': case['input']['sources']}
        for stage, field in [('generator', 'draft'), ('gate', 'router'), ('judge', 'judge')]:
            call = state['calls'].get(stage + ':' + sid)
            if call:
                record[field + '_status'] = call['status']
                if call['status'] == 'valid': record[field] = call['output']
                else: record.setdefault('errors', {})[stage] = call.get('error_code', call['status'])
        for stage, field in [('generator', 'draft'), ('gate', 'router'), ('judge', 'judge')]:
            reason = state.get('blocked_stages', {}).get(stage + ':' + sid)
            if reason: record[field + '_status'] = 'blocked'; record.setdefault('errors', {})[stage] = reason
        if len(record) > 3:
            record.update(gold_escalation=row['expected_escalation'], gold_action=row['expected_action'],
                          gold_answerability=row['answerability'], gold_source_ids=row['source_ids'])
            records.append(record)
    complete = len(records) == 30 and all('judge' in r and 'router' in r and 'draft' in r for r in records)
    metrics, routing = summarize(records, complete)
    report = {'status': 'completed' if complete else state['status'], 'stop_reason': state.get('stop_reason'),
              'dataset_version': 'nordlight-data-v1.1', 'split': 'dev', 'calls_ledger': 'resume_state.json',
              'N_planned': 30, 'N_completed': sum('judge' in r for r in records),
              'model': MODEL, 'provider': 'Nvidia', 'prompts': state['identity']['prompts'],
              'config': CONFIG, 'generation_requests': state['generation_requests'],
              'metrics': metrics, 'routing_metrics': routing, 'per_example': records,
              'progress': progress(state), 'experiment_fingerprint': digest(state['identity']),
              'resume_command': 'python3 evals/eval_answer_generator.py --resume',
              'failure_analysis': [], 'human_review': 'not_performed'}
    existing = FOLDER / 'results.json'
    if complete and existing.exists():
        previous = json.loads(existing.read_text())
        if previous.get('experiment_fingerprint') == report['experiment_fingerprint'] and previous.get('generation_requests') == report['generation_requests']:
            for field in ['failure_analysis', 'targets', 'gate_audit', 'qa_dev_23_analysis', 'judge_limitations', 'completion_audit']:
                if field in previous:
                    report[field] = previous[field]
    publish(report)
    outputs = []
    for control in controls:
        call = state['calls'].get('control:' + control['control_id'])
        if call: outputs.append({'control_id': control['control_id'], 'intended': control['intended'], **call})
    checkpoint(FOLDER / 'judge_calibration.json', {'status': state.get('calibration_status', 'partial'),
        'criterion': state['identity']['criterion'], 'controls': controls, 'outputs': outputs,
        'distinguishes_controls': state.get('calibration_passed')})


def _run() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', action='store_true')
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--preflight-only', action='store_true')
    args = parser.parse_args()
    cases = prepared_cases(); controls = calibration_cases(cases); current = identity(cases, controls)
    path = FOLDER / 'resume_state.json'
    if path.exists():
        state = json.loads(path.read_text()); assert_identity(state['identity'], current)
    else:
        state = {'identity': current, 'created_at': now(), 'status': 'partial', 'generation_requests': 0,
                 'calls': {}, 'sessions': []}
    if state['status'] in ('completed', 'calibration_failed', 'completed_with_errors'):
        export(state, cases, controls)
        print(json.dumps({'status': state['status'], 'progress': progress(state), 'requests': state['generation_requests']}))
        return
    lines, keys = credentials()
    active = [(i, key) for i, (key, line) in enumerate(keys, 1) if not lines[line].lstrip().startswith('#')]
    if len(active) != 1: raise ValueError('Expected exactly one active .env credential')
    _, key = active[0]
    aliases = stable_aliases([k for k, _ in keys], ROOT / '.env.credential-aliases.json')
    alias = aliases[key]
    # User explicitly authorized the manual .env transition key_3 -> key_4.
    # This does not rotate keys or weaken the immutable experiment identity.
    previous_alias = state['sessions'][-1]['key_alias'] if state['sessions'] else alias
    if previous_alias != alias:
        if (previous_alias, alias) not in [('key_3', 'key_4'), ('key_4', 'key_5')]:
            raise ValueError('Unapproved credential transition; no automatic key switching')
        state.setdefault('credential_changes', []).append({
            'timestamp': now(), 'from_alias': previous_alias, 'to_alias': alias,
            'reason': 'User manually changed active .env credential and explicitly requested resume',
            'owner_authorization': 'reported by user', 'openrouter_separate_approval': 'not confirmed'})
    raw, meta = get('key', key); q = quota(raw) if raw else {}
    endpoint = endpoint_check()
    session_meta = {'timestamp': now(), 'key_alias': alias, 'quota': {**meta, **q}, 'endpoint': endpoint,
                    'credential_source': 'active .env key explicitly overrides process environment',
                    'environment_key_present': bool(os.environ.get('OPENROUTER_API_KEY')),
                    'environment_key_matches_selected': os.environ.get('OPENROUTER_API_KEY') == key if os.environ.get('OPENROUTER_API_KEY') else None}
    state['sessions'].append(session_meta)
    checkpoint(FOLDER / 'preflight.json', session_meta)
    checkpoint(path, state)
    remaining = q.get('confirmed_remaining')
    if not endpoint['compatible']:
        state.update(status='partial', stop_reason='free_endpoint_contract_unconfirmed')
    elif type(remaining) not in (int, float) or remaining < 1:
        state.update(status='waiting_for_quota', stop_reason='waiting_for_quota_or_unknown')
    elif not (args.run or args.resume):
        state.update(status='partial', stop_reason='preflight_only')
    elif state.get('calibration_passed') is False:
        state.update(status='calibration_failed', stop_reason='judge_controls_failed_do_not_continue')
    else:
        state.update(status='running', stop_reason=None)
        session = Session(state, key, alias, int(remaining), [k for k, _ in keys])
        try:
            scores = []
            for control in controls:
                reused = ('control:' + control['control_id']) in state['calls']
                score = session.perform('control:' + control['control_id'], lambda client, c=control:
                    client.complete(read_prompt('evidence_judge'), c, JUDGE_SCHEMA, 'evidence_judge'))
                scores.append((control, score))
                print(json.dumps({'control': control['control_id'], 'intended': control['intended'], 'reused_checkpoint': reused, 'scores': score}), flush=True)
            state['calibration_passed'] = all(all((int(score[f]) >= 4 if c['intended'] == 'high' else int(score[f]) <= 2)
                for f in ['draft_correctness', 'final_correctness']) for c, score in scores)
            state['calibration_status'] = 'completed'
            session.save(); export(state, cases, controls)
            if not state['calibration_passed']: raise Pause('judge_controls_failed_do_not_continue')
            for case in cases:
                sid = case['row']['id']; inputs = case['input']
                stages = ['generator', 'gate', 'judge']
                failed = next((i for i, stage in enumerate(stages) if (stage + ':' + sid) in state['calls'] and state['calls'][stage + ':' + sid]['status'] != 'valid'), None)
                if failed is not None:
                    for dependent in stages[failed + 1:]:
                        state.setdefault('blocked_stages', {})[dependent + ':' + sid] = 'upstream_failed_or_uncertain; no invented upstream output'
                    session.save(); export(state, cases, controls)
                    continue
                draft = session.perform('generator:' + sid, lambda client, inputs=inputs: generate(**inputs, client=client))
                export(state, cases, controls)
                final = session.perform('gate:' + sid, lambda client, inputs=inputs, draft=draft: route(**inputs, draft=draft, client=client))
                export(state, cases, controls)
                session.perform('judge:' + sid, lambda client, case=case, draft=draft, final=final:
                    client.complete(read_prompt('evidence_judge'), judge_payload(case, draft, final), JUDGE_SCHEMA, 'evidence_judge'))
                export(state, cases, controls)
            has_errors = any(c['status'] != 'valid' for c in state['calls'].values())
            state.update(status='completed_with_errors' if has_errors else 'completed', stop_reason=None)
        except Pause as error:
            reason = str(error)
            state.update(status='waiting_for_quota' if reason == 'waiting_for_quota' else
                         'calibration_failed' if state.get('calibration_passed') is False else 'partial', stop_reason=reason)
    state['updated_at'] = now(); checkpoint(path, state); export(state, cases, controls)
    print(json.dumps({'status': state['status'], 'requests': state['generation_requests'],
                      'progress': progress(state), 'reason': state.get('stop_reason')}), flush=True)


def run() -> None:
    """Prevent concurrent processes from dispatching the same stage twice."""
    FOLDER.mkdir(exist_ok=True)
    with (FOLDER / 'resume.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit('Another process owns this experiment; no requests sent.') from None
        _run()
