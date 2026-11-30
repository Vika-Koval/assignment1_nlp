"""Independent semantic evidence gate; only this module assembles publishable answers."""
from __future__ import annotations
from typing import Any
from .answer_generator import evidence_input, SCHEMA as DRAFT_SCHEMA
from .contracts import object_schema, read_prompt
from .llm import OpenRouterClient, ResponseError, validate_schema

STRING = {'type': 'string'}
VERDICT = object_schema({'claim_id': STRING, 'supported': {'type': 'boolean'}, 'reason': STRING})
COVERAGE = object_schema({'question_part': STRING, 'status': {'type':'string','enum':['resolved_positive','resolved_negative','unresolved','needs_country']}, 'source_ids': {'type':'array','items':STRING}, 'reason':STRING})
SCHEMA = object_schema({'claim_verdicts': {'type': 'array', 'items': VERDICT},
                        'uncovered_questions': {'type': 'array', 'items': STRING},
                        'country_needed': {'type': 'boolean'}, 'coverage': {'type':'array','items':COVERAGE}})


def safe_failure(reason: str = 'Evidence validation unavailable') -> dict[str, Any]:
    return {'action': 'escalate', 'escalate': True, 'answer': 'Please contact HR for a verified answer.',
            'claims': [], 'source_ids': [], 'uncovered_questions': [], 'reason': reason}


def route(question: str, country: str | None, sources: list[dict[str, Any]], draft: dict[str, Any], *,
          client: OpenRouterClient, context: list[dict[str, str]] | None = None) -> dict[str, Any]:
    payload = evidence_input(question, country, sources, context)
    validate_schema(draft, DRAFT_SCHEMA)
    claims = draft['claims']
    ids = [c['claim_id'] for c in claims]
    if len(ids) != len(set(ids)):
        raise ResponseError('invalid_claim_ids', 'Duplicate draft claim IDs.')
    payload['draft'] = draft
    verdict = client.complete(read_prompt('escalation_router_v1_1'), payload, SCHEMA, 'escalation_router')
    validate_schema(verdict, SCHEMA)
    checked = verdict['claim_verdicts']
    if len(checked) != len(ids) or {v['claim_id'] for v in checked} != set(ids):
        raise ResponseError('invalid_gate_coverage', 'Gate must assess every claim exactly once.')
    semantic = {v['claim_id']: v for v in checked}
    byid = {s['source_id']: s for s in payload['sources']}
    accepted, rejected = [], []
    for claim in claims:
        citations = claim['citations']
        mechanical = bool(claim['text'].strip() and citations)
        for cite in citations:
            source = byid.get(cite['source_id'])
            mechanical = mechanical and bool(source and source['country'] in (None, country)
                and cite['quote'].strip() and cite['quote'] in source['text'])
        if mechanical and semantic[claim['claim_id']]['supported']:
            accepted.append(claim)
        else:
            rejected.append(claim['claim_id'])
    coverage_gaps = []
    if not verdict['coverage']:
        raise ResponseError('invalid_question_coverage', 'Independent question coverage must be nonempty.')
    for part in verdict['coverage']:
        if not part['question_part'].strip():
            raise ResponseError('invalid_question_coverage', 'Empty question part.')
        if part['status'].startswith('resolved_'):
            if not part['source_ids'] or any(sid not in byid or byid[sid]['country'] not in (None,country) for sid in part['source_ids']):
                coverage_gaps.append(part['question_part'])
        elif part['status'] == 'needs_country' and country is None:
            verdict['country_needed'] = True
        else:
            coverage_gaps.append(part['question_part'])
    gaps = list(dict.fromkeys([*draft['unsupported_questions'], *verdict['uncovered_questions'], *coverage_gaps]))
    if country is None and (draft['country_needed'] or verdict['country_needed']):
        return {'action': 'ask_country', 'escalate': False,
                'answer': 'What is your employment country: UA, PL or DE?', 'claims': [],
                'source_ids': [], 'uncovered_questions': gaps, 'verdict': verdict,
                'rejected_claim_ids': rejected}
    escalate = bool(gaps or rejected or not accepted)
    action = 'partial_answer_and_escalate' if accepted and escalate else 'answer' if accepted else 'escalate'
    parts = [c['text'] + ' [' + ', '.join(dict.fromkeys(x['source_id'] for x in c['citations'])) + ']'
             for c in accepted]
    if escalate:
        parts.append('Please contact HR for the unsupported part: ' + '; '.join(gaps) if gaps
                     else 'Please contact HR for a verified answer to the unresolved question.')
    return {'action': action, 'escalate': escalate, 'answer': '\n'.join(parts),
            'claims': accepted, 'source_ids': sorted({x['source_id'] for c in accepted for x in c['citations']}),
            'uncovered_questions': gaps, 'rejected_claim_ids': rejected, 'verdict': verdict}
