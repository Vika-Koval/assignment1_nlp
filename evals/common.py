"""Only dev is executable here. Gold is used after inference, never passed to components."""
from __future__ import annotations
import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from src.contracts import prompt_info
from src.intent_classifier import classify
from src.slot_extractor import extract
from src.llm import ConfigurationError, LLMError, OpenRouterClient, Settings
from .metrics import classification, slots

ROOT = Path(__file__).resolve().parents[1]


def component_input(row: dict[str, Any], component: str) -> dict[str, Any]:
    # Explicit allowlist: no row id, country, gold labels, notes, source ids or other metadata.
    payload = {'text': row['text'], 'context': row['context']}
    if component == 'slot_extractor':
        payload.update(task='leave_request', reference_timestamp=row['reference_timestamp'],
                       reference_timezone=row['reference_timezone'])
    return payload


def failure_record(component: str, item: dict[str, Any], row: dict[str, Any]) -> dict[str, Any] | None:
    output = item['output']
    if item['status'] == 'error':
        return {'id': row['id'], 'cause': item['error']['code'],
                'evidence': 'No valid component output.', 'proposed_fix': 'Resolve the recorded API/response-contract error and rerun dev.'}
    if component == 'intent_classifier':
        if output['intent'] != row['gold_intent']:
            return {'id': row['id'], 'cause': 'intent_mismatch',
                    'evidence': {'expected': row['gold_intent'], 'actual': output['intent']},
                    'proposed_fix': 'Inspect the visible action-versus-policy context; clarify the intent prompt on dev only.'}
    else:
        differences = {field: {'expected': gold, 'actual': output['slots'][field]}
                       for field, gold in row['gold_slots'].items() if gold != output['slots'][field]}
        for field in ['missing_fields', 'ambiguous_fields', 'validation_errors']:
            if set(output[field]) != set(row[field]):
                differences[field] = {'expected': row[field], 'actual': output[field]}
        if differences:
            return {'id': row['id'], 'cause': 'extraction_or_validation_mismatch', 'evidence': differences,
                    'proposed_fix': 'Check visible employee evidence/reference time and date normalization; revise only the relevant dev prompt/validation rule.'}
    return None


def select_failures(failures: list[dict[str, Any]]) -> list[dict[str, Any]]:
    def priority(item: dict[str, Any]) -> tuple[int, int]:
        return (3 if item['cause'].startswith('http_') else 2 if 'mismatch' in item['cause'] else 1,
                len(item['evidence']))
    return sorted(failures, key=priority, reverse=True)[:5]


def run(component: str) -> dict[str, Any]:
    path = ROOT / 'data/eval' / component / 'dev.jsonl'
    raw = path.read_bytes()
    rows = [json.loads(line) for line in raw.decode().splitlines()]
    report: dict[str, Any] = {'component': component, 'status': 'not_run', 'split': 'dev', 'N': len(rows),
        'N_attempted': 0, 'N_valid_outputs': 0, 'N_scored': 0, 'dataset_version': 'nordlight-data-v1.1',
        'dataset_sha256': hashlib.sha256(raw).hexdigest(), 'model': None, 'prompt': prompt_info(component),
        'python_version': platform.python_version(), 'timestamp': datetime.now(timezone.utc).isoformat(),
        'metrics': None, 'failure_analysis': [], 'per_example': [], 'notes': []}
    client: OpenRouterClient | None = None
    stop_reason = None
    try:
        client = OpenRouterClient(Settings.from_env())
        report['model'] = client.settings.model
        report['inference_config'] = {'temperature':0,'max_tokens':client.settings.max_tokens,
                                      'reasoning':client.settings.reasoning,'timeout':client.settings.timeout,
                                      'max_retries':client.settings.max_retries,'client_version':'openrouter-v1.1'}
    except ConfigurationError as exc:
        stop_reason = {'code': exc.code, 'message': str(exc)}
    failures = []
    for row in rows:
        item: dict[str, Any] = {'id': row['id'], 'status': 'not_run', 'output': None, 'error': None, 'trace': None}
        if stop_reason:
            item['error'] = stop_reason
        else:
            report['N_attempted'] += 1
            try:
                payload = component_input(row, component)
                output = classify(client=client, **payload) if component == 'intent_classifier' else extract(client=client, **payload)
                item.update(status='ok', output=output.to_dict())
                report['N_valid_outputs'] += 1
            except LLMError as exc:
                item.update(status='error', error={'code': exc.code, 'message': str(exc)})
                if not exc.code.startswith(('invalid_', 'incomplete_')):
                    stop_reason = item['error']
            item['trace'] = client.last_trace
            failure = failure_record(component, item, row)
            if failure:
                failures.append(failure)
        report['per_example'].append(item)
        if item['status'] != 'not_run':
            print(f"{component} dev {len(report['per_example'])}/{len(rows)}: {item['status']}", flush=True)
    if stop_reason:
        report['status'] = 'partial' if report['N_valid_outputs'] else 'not_run'
        report['not_run_reason'] = stop_reason
        report['notes'].append('API/configuration unavailable; no aggregate performance inferred from incomplete execution.')
    else:
        report.update(status='completed', N_scored=len(rows))
        outputs = [x['output'] for x in report['per_example']]
        report['metrics'] = classification([r['gold_intent'] for r in rows], [o['intent'] if o else None for o in outputs]) if component == 'intent_classifier' else slots([r['gold_slots'] for r in rows], [o['slots'] if o else None for o in outputs])
    report['failure_analysis'] = select_failures(failures)
    report['notes'].extend(['No test data read or evaluated; no mock metrics.',
        'Slots: exact values, null/null excluded; wrong nonnull is FP+FN; missing a nonnull gold is FN.' if component == 'slot_extractor' else 'Macro-F1 averages the three fixed classes; a missing output is incorrect.',
        'Missing/ambiguous/error arrays are diagnosed per case, not included in field-value F1.' if component == 'slot_extractor' else 'Only text and preceding context were passed as component input.'])
    destination = ROOT / 'evals/results' / f'{component}.json'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    write_summary()
    return report


def write_summary() -> None:
    text = ['# Development evaluation', '', 'Only prepared v1.1 dev sets are used. Test is untouched. No mock performance metrics.', '',
            '| Component | Status | N dev | Attempted / valid | Model | Metrics |', '|---|---|---:|---|---|---|']
    reports = []
    for component in ['intent_classifier', 'slot_extractor']:
        path = ROOT / 'evals/results' / f'{component}.json'
        if path.exists():
            r = json.loads(path.read_text()); reports.append(r)
            text.append(f"| {component} | {r['status']} | {r['N']} | {r['N_attempted']} / {r['N_valid_outputs']} | {r['model'] or 'not configured'} | {json.dumps(r['metrics']) if r['metrics'] else 'not measured'} |")
    for r in reports:
        text += ['', f"## {r['component']}", '', f"Prompt: {r['prompt']['version']}; SHA-256: {r['prompt']['sha256']}.",
                 f"Dataset SHA-256: {r['dataset_sha256']}.", '']
        baseline_path = ROOT / 'evals/results' / f"{r['component']}.baseline-2026-11-13.json"
        if baseline_path.exists():
            baseline = json.loads(baseline_path.read_text())
            text += [f"Completed baseline: status={baseline['status']}, N={baseline['N']}, metrics={json.dumps(baseline['metrics'])}.",
                     'Baseline is a separate full run; it is not the result of the current partial run.', '']
        if r.get('inference_config'):
            text += ['Inference configuration: ' + json.dumps(r['inference_config']) + '.', '']
        if r.get('not_run_reason'):
            text += [f"Reason: {r['not_run_reason']['message']}", 'Targets are not assessed; there are no fabricated model failures.', '']
        if r['failure_analysis']:
            text += ['Up to five observed failures (not hypothetical):', '', '```json', json.dumps(r['failure_analysis'], indent=2), '```']
        elif r['status'] == 'completed':
            text += ['No mismatches observed on this dev run; this is not proof of generalization.']
        else:
            text += ['Failure analysis: not available without actual component outputs.']
    text += ['', 'Classifier metrics: accuracy and macro-F1 over policy_question, leave_request, out_of_scope.',
        'Slot metrics: exact-value micro precision/recall/F1 across the five fields, plus per-field counts.',
        'Gold null + prediction null contributes nothing (true negative); a spurious nonnull is FP; missing nonnull is FN;',
        'a wrong nonnull value contributes FP and FN. A missing schema key is a response error, not a valid null.',
        'On a completed run, response-error outputs count as no prediction; transport-unavailable partial runs have metrics=null.',
        'Required/missing/ambiguous/errors are per-example diagnostics, outside field-value F1.',
        'Slot dev workload is leave extraction (all five fields required); task is fixed by benchmark scope, not inferred from gold.',
        'Policy workload behavior is checked locally, separately from API performance.',
        'Auxiliary AI data review may miss gold errors. No human data review is claimed.', '']
    (ROOT / 'docs/eval_report.md').write_text('\n'.join(text))
