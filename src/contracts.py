"""Shared input and prompt contracts, not an additional pipeline component."""
from __future__ import annotations
import hashlib
from pathlib import Path
from typing import Any

PROMPTS = Path(__file__).parent / 'prompts'
INTENTS = ('policy_question', 'leave_request', 'out_of_scope')
FIELDS = ('country', 'employee_id', 'leave_type', 'start_date', 'end_date')


def object_schema(properties: dict[str, Any]) -> dict[str, Any]:
    return {'type': 'object', 'properties': properties, 'required': list(properties), 'additionalProperties': False}


def prompt_info(component: str) -> dict[str, str]:
    text = (PROMPTS / f'{component}.md').read_text()
    return {'version': text.splitlines()[0].removeprefix('Version: '),
            'sha256': hashlib.sha256(text.encode()).hexdigest()}


def read_prompt(component: str) -> str:
    return (PROMPTS / f'{component}.md').read_text()


def input_context(text: str, context: list[dict[str, str]] | None = None) -> dict[str, Any]:
    if not isinstance(text, str) or not text.strip():
        raise ValueError('Message text must be nonempty.')
    clean = []
    for item in context or []:
        if not isinstance(item, dict) or set(item) != {'role', 'text'} or item['role'] not in ['employee', 'assistant'] or not isinstance(item['text'], str):
            raise ValueError('Context entries require only role (employee/assistant) and text.')
        clean.append({'role': item['role'], 'text': item['text']})
    return {'text': text, 'context': clean}
