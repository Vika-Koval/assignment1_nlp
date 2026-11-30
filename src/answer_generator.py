"""Internal evidence-grounded drafts; never publish a draft directly."""
from __future__ import annotations
from typing import Any
from .contracts import input_context, object_schema, read_prompt
from .llm import OpenRouterClient, ResponseError, validate_schema

STRING = {'type': 'string'}
CITATION = object_schema({'source_id': STRING, 'quote': STRING})
CLAIM = object_schema({'claim_id': STRING, 'text': STRING,
                       'citations': {'type': 'array', 'items': CITATION}})
SCHEMA = object_schema({'claims': {'type': 'array', 'items': CLAIM},
                        'unsupported_questions': {'type': 'array', 'items': STRING},
                        'country_needed': {'type': 'boolean'}})


def evidence_input(question: str, country: str | None, sources: list[dict[str, Any]],
                   context: list[dict[str, str]] | None = None) -> dict[str, Any]:
    if country not in (None, 'UA', 'PL', 'DE'):
        raise ValueError('Invalid employment country')
    visible = input_context(question, context)
    clean = []
    ids = set()
    for source in sources:
        sid, text, nation = source['source_id'], source['text'], source['country']
        if not isinstance(sid, str) or not isinstance(text, str) or not text.strip() or sid in ids:
            raise ValueError('Invalid or duplicate source')
        if nation not in (None, 'UA', 'PL', 'DE'):
            raise ValueError('Invalid source country')
        ids.add(sid)
        # Wrong-country fixtures remain visible but explicitly cannot support claims.
        clean.append({'source_id': sid, 'text': text, 'country': nation})
    return {'question': visible['text'], 'context': visible['context'],
            'country': country, 'sources': clean}


def generate(question: str, country: str | None, sources: list[dict[str, Any]], *,
             client: OpenRouterClient, context: list[dict[str, str]] | None = None) -> dict[str, Any]:
    payload = evidence_input(question, country, sources, context)
    result = client.complete(read_prompt('answer_generator'), payload, SCHEMA, 'answer_generator')
    validate_schema(result, SCHEMA)
    ids = [c['claim_id'] for c in result['claims']]
    if len(ids) != len(set(ids)) or any(not i.strip() for i in ids):
        raise ResponseError('invalid_claim_ids', 'Claim identifiers must be unique and nonempty.')
    return result
