"""Exact-value metrics. Missing predictions do not become invented labels."""
from __future__ import annotations
from typing import Any
from src.contracts import FIELDS, INTENTS


def ratios(tp: int, fp: int, fn: int) -> dict[str, float | int]:
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {'precision': precision, 'recall': recall,
            'f1': 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0,
            'tp': tp, 'fp': fp, 'fn': fn}


def classification(gold: list[str], predicted: list[str | None]) -> dict[str, Any]:
    per_class = {}
    for label in INTENTS:
        tp = sum(g == p == label for g, p in zip(gold, predicted))
        fp = sum(p == label and g != label for g, p in zip(gold, predicted))
        fn = sum(g == label and p != label for g, p in zip(gold, predicted))
        per_class[label] = ratios(tp, fp, fn)
    return {'accuracy': sum(g == p for g, p in zip(gold, predicted)) / len(gold) if gold else 0.0,
            'macro_f1': sum(m['f1'] for m in per_class.values()) / len(INTENTS), 'per_class': per_class}


def slots(gold: list[dict[str, Any]], predicted: list[dict[str, Any] | None]) -> dict[str, Any]:
    per_field = {}
    for field in FIELDS:
        tp = fp = fn = 0
        for expected, actual in zip(gold, predicted):
            g, p = expected[field], actual.get(field) if actual else None
            if g is not None and p == g:
                tp += 1
            else:
                fp += int(p is not None)
                fn += int(g is not None)
        per_field[field] = ratios(tp, fp, fn)
    total = ratios(sum(v['tp'] for v in per_field.values()), sum(v['fp'] for v in per_field.values()),
                   sum(v['fn'] for v in per_field.values()))
    return {'field_precision': total['precision'], 'field_recall': total['recall'], 'field_f1': total['f1'],
            'micro_counts': {k: total[k] for k in ['tp', 'fp', 'fn']}, 'per_field': per_field}
