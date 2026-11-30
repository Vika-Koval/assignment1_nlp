"""Dev-only retrieval comparison. Never runs classifier, slots, or an LLM."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.retriever import Retriever, load_chunks, MODEL_ID, RRF_K


def retrieval_metrics(cases: list[dict]) -> dict:
    """Macro relevant-source recall@3; MRR uses the full ranked eligible corpus."""
    eligible = [c for c in cases if c['gold_source_ids']]
    if not eligible:
        return {'N': 0, 'recall_at_3': None, 'mrr': None}
    recalls, reciprocals = [], []
    for case in eligible:
        gold = set(case['gold_source_ids'])
        ranked = [r['source_id'] for r in case['ranked']]
        recalls.append(len(gold & set(ranked[:3])) / len(gold))
        reciprocals.append(next((1 / i for i, sid in enumerate(ranked, 1) if sid in gold), 0))
    return {'N': len(eligible), 'recall_at_3': sum(recalls) / len(eligible),
            'mrr': sum(reciprocals) / len(eligible)}


def evaluate(retriever: Retriever, rows: list[dict], method: str) -> dict:
    full, provided, excluded = [], [], []
    for row in rows:
        mode = row.get('evidence_mode', 'full_corpus')
        if mode not in ('full_corpus', 'provided_only'):
            raise ValueError('Unknown evidence_mode')
        # Strict inference allowlist; gold is only used after search.
        inputs = {'question': row['question'], 'country': row['country']}
        if mode == 'provided_only':
            inputs['candidate_source_ids'] = row['candidate_source_ids']
        ranked = retriever.search(**inputs, method=method, k=len(retriever.chunks))
        case = {'id': row['id'], 'input': inputs, 'evidence_mode': mode,
                'ranked': ranked, 'gold_source_ids': row['source_ids'],
                'answerability': row['answerability']}
        (provided if mode == 'provided_only' else full).append(case)
        if not row['source_ids']:
            excluded.append({'id': row['id'], 'evidence_mode': mode,
                             'reason': 'missing employment country' if row['country'] is None
                             else 'unsupported HR question; no supporting source'})
    return {'status': 'completed', 'full_corpus': {'metrics': retrieval_metrics(full), 'per_example': full},
            'provided_only': {'metrics': retrieval_metrics(provided), 'per_example': provided},
            'excluded_no_gold': excluded}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--model-path', type=Path, help='Downloaded local model directory')
    parser.add_argument('--revision', required=True, help='Pinned Hugging Face model commit SHA')
    parser.add_argument('--output', type=Path, default=ROOT / 'evals/results/retriever.json')
    args = parser.parse_args()
    manifest = json.loads((ROOT / 'data/eval/dataset_manifest.json').read_text())
    assert manifest['component_mapping']['retriever'] == 'shared_qa'
    dataset = ROOT / 'data/eval/shared_qa/dev.jsonl'
    rows = [json.loads(line) for line in dataset.read_text().splitlines()]
    assert len(rows) == 30 and all(r['split'] == 'dev' for r in rows)
    chunks = load_chunks()
    report = {'timestamp': datetime.now(timezone.utc).isoformat(), 'component': 'retriever',
              'split': 'dev', 'dataset_version': manifest['data_version'], 'N_total': len(rows),
              'dataset_sha256': hashlib.sha256(dataset.read_bytes()).hexdigest(),
              'catalog_sha256': hashlib.sha256((ROOT / 'data/policies/source_catalog.json').read_bytes()).hexdigest(),
              'chunks': len(chunks), 'model': MODEL_ID, 'revision': args.revision,
              'device': 'CPU', 'fusion': f'equal-weight RRF: sum(1/({RRF_K}+rank)), all eligible sections',
              'country_contract': 'Explicit QA input, not output of slot extractor; null admits common only',
              'metrics_contract': 'Mean |gold intersect top3|/|gold|; MRR=mean reciprocal first relevant rank over full eligible ranking; no-gold excluded; provided_only separate',
              'bm25_parameters': {'k1': 1.5, 'b': 0.75},
              'package_versions': {p: version(p) for p in ['rank-bm25', 'numpy']}}
    report['bm25'] = evaluate(Retriever(chunks), rows, 'bm25')
    # Persist real baseline before attempting embeddings; never invent dense outputs.
    args.output.parent.mkdir(parents=True, exist_ok=True)
    report['hybrid'] = {'status': 'not_run', 'metrics': None}
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    try:
        from model2vec import StaticModel
        report['package_versions']['model2vec'] = version('model2vec')
        if args.model_path is None:
            raise ValueError('Supply a pinned, downloaded local model with --model-path')
        download = json.loads((args.model_path / 'download_manifest.json').read_text())
        if download['model'] != MODEL_ID or download['revision'] != args.revision:
            raise ValueError('Local download manifest does not match requested model/revision')
        report['model_files_sha256'] = {name: hashlib.sha256((args.model_path / name).read_bytes()).hexdigest()
                                         for name in download['files']}
        encoder = StaticModel.from_pretrained(str(args.model_path))
        report['embedding_dimension'] = int(encoder.encode(['policy']).shape[1])
        report['hybrid'] = evaluate(Retriever(chunks, encoder), rows, 'hybrid')
        report['status'] = 'completed'
    except (ImportError, OSError, ValueError, RuntimeError) as error:
        report['status'] = 'partial'
        report['hybrid'] = {'status': 'not_run', 'metrics': None,
                            'blocker': f'{type(error).__name__}: {error}'}
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: {'status': report[k]['status'], 'metrics': report[k].get('full_corpus', {}).get('metrics')}
                      for k in ('bm25', 'hybrid')}, indent=2))


if __name__ == '__main__':
    main()
