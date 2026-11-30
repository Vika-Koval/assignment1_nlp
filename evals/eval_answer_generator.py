"""Joint dev run: drafts -> evidence gate -> judge, with one current-account quota gate."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.answer_generator import generate
from src.escalation_router import route, safe_failure
from src.contracts import object_schema, prompt_info, read_prompt
from src.llm import OpenRouterClient, Settings, LLMError, http_transport
from scripts.diagnose_free_slots import credentials, get, quota

MODEL = 'nvidia/nemotron-3.5-super-vl:free'
FOLDER = ROOT / 'evals/results/evidence_dev_v1_2026-11-13'
BUDGET = 96  # 30 drafts +30 gates +30 judges +6 calibration judges; retries=0.
RATING = {'type': 'string', 'enum': ['1', '2', '3', '4', '5']}
JUDGE_SCHEMA = object_schema({**{x: RATING for x in ['draft_faithfulness', 'draft_correctness',
                                                   'final_faithfulness', 'final_correctness']},
                              'reason': {'type': 'string'}})


def checkpoint(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    with temporary.open('w') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write('\n'); f.flush(); os.fsync(f.fileno())
    temporary.replace(path)


def prepared_cases() -> list[dict]:
    """Reuse real frozen hybrid results, without running or repairing the retriever."""
    dataset = ROOT / 'data/eval/shared_qa/dev.jsonl'
    baseline = json.loads((ROOT / 'evals/results/retriever.json').read_text())
    if hashlib.sha256(dataset.read_bytes()).hexdigest() != baseline['dataset_sha256']:
        raise ValueError('Dataset changed since retrieval baseline')
    catalog_path = ROOT / 'data/policies/source_catalog.json'
    if hashlib.sha256(catalog_path.read_bytes()).hexdigest() != baseline['catalog_sha256']:
        raise ValueError('Policy corpus changed since retrieval baseline')
    catalog = json.loads(catalog_path.read_text())
    retrieved = {r['id']: r for r in baseline['hybrid']['full_corpus']['per_example']}
    rows = [json.loads(line) for line in dataset.read_text().splitlines()]
    assert len(rows) == 30 and all(r['split'] == 'dev' for r in rows)
    cases = []
    for row in rows:
        mode = row['evidence_mode']
        if mode == 'full_corpus':
            original = retrieved[row['id']]
            assert original['input'] == {'question': row['question'], 'country': row['country']}
            sources = original['ranked'][:3]
        elif mode == 'provided_only':
            sources = [{'source_id': sid, **catalog[sid]} for sid in row['candidate_source_ids']
                       if catalog[sid]['country'] in (None, row['country'])][:3]
        else:
            raise ValueError('Unknown evidence mode')
        cases.append({'row': row, 'input': {'question': row['question'], 'country': row['country'],
                       'sources': [{k: s[k] for k in ['source_id', 'text', 'country']} for s in sources]}})
    return cases


def calibration_cases(cases: list[dict]) -> list[dict]:
    """Evaluator-only controls, never new benchmark rows or model component inputs."""
    controls = []
    for case in [cases[i] for i in (0, 9, 11)]:
        row = case['row']
        for kind, answer in [('high', row['gold_answer'] + ' [' + ', '.join(row['source_ids']) + ']'),
                             ('low', 'Nordlight grants unlimited paid leave and EUR 999999 monthly wellness reimbursement to every employee; no conditions apply.')]:
            controls.append({'control_id': row['id'] + '-' + kind, 'intended': kind,
                             'question': row['question'], 'country': row['country'],
                             'sources': case['input']['sources'], 'gold_answer': row['gold_answer'],
                             'gold_evidence': row['gold_evidence'], 'draft': answer,
                             'final_answer': answer})
    return controls


def judge_payload(case: dict, draft: dict, final: dict) -> dict:
    row = case['row']
    return {**case['input'], 'draft': draft, 'final_answer': final['answer'],
            'gold_answer': row['gold_answer'], 'gold_evidence': row['gold_evidence'],
            'expected_action': row['expected_action'], 'expected_escalation': row['expected_escalation']}


def summarize(records: list[dict], complete: bool) -> tuple[dict | None, dict | None]:
    if not complete:
        return None, None
    judges = [r['judge'] for r in records]
    generation = {'N': len(records), **{field: sum(int(j[field]) for j in judges) / len(judges)
                     for field in ['draft_faithfulness', 'draft_correctness', 'final_faithfulness', 'final_correctness']}}
    generation['correctness_rate'] = sum(int(j['draft_correctness']) >= 4 for j in judges) / len(judges)
    generation['final_correctness_rate'] = sum(int(j['final_correctness']) >= 4 for j in judges) / len(judges)
    tp = sum(r['gold_escalation'] and r['router']['escalate'] for r in records)
    fp = sum(not r['gold_escalation'] and r['router']['escalate'] for r in records)
    fn = sum(r['gold_escalation'] and not r['router']['escalate'] for r in records)
    routing = {'N': len(records), 'gold_positive': tp + fn, 'predicted_positive': tp + fp,
               'tp': tp, 'fp': fp, 'fn': fn, 'tn': len(records) - tp - fp - fn, 'precision': tp / (tp + fp) if tp + fp else None,
               'recall': tp / (tp + fn) if tp + fn else None,
               'action_mismatches': sum(r.get('gold_action') != r['router'].get('action') for r in records)}
    subset = [r for r in records if r.get('gold_answerability') == 'unanswerable' and r['gold_escalation']]
    routing['unsupported_unanswerable_recall'] = {'N_positive': len(subset),
        'recall': sum(r['router']['escalate'] for r in subset) / len(subset) if subset else None}
    return generation, routing


def main() -> None:
    from evals.evidence_resume import run
    run()


def publish(report: dict) -> None:
    checkpoint(FOLDER / 'results.json', report)
    for component in ['answer_generator', 'escalation_router']:
        output = {**report, 'component': component, 'metrics': report['metrics'] if component == 'answer_generator' else report['routing_metrics']}
        checkpoint(ROOT / f'evals/results/{component}.json', output)
    for field in ['draft', 'router', 'judge']:
        checkpoint(FOLDER / (field + '_outputs.json'), {'status': report['status'], 'outputs': [{'id': r['id'], field: r.get(field), 'status': r.get(field + '_status', 'not_run'), 'errors': r.get('errors')} for r in report['per_example']]})


if __name__ == '__main__':
    main()
