"""Component 2: extraction/clarification only; never approves leave or accesses a DB."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from datetime import date, datetime
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from .contracts import FIELDS, INTENTS, input_context, object_schema, read_prompt
from .llm import OpenRouterClient

ERRORS = ['invalid_calendar_date', 'start_after_end', 'conflicting_country', 'conflicting_employee_id',
          'unsupported_leave_type', 'ambiguous_reference']
SLOTS_SCHEMA = object_schema({
    'country': {'type': ['string', 'null'], 'enum': ['UA', 'PL', 'DE', None]},
    'employee_id': {'type': ['string', 'null']},
    'leave_type': {'type': ['string', 'null'], 'enum': ['annual', 'sick', 'unpaid', None]},
    'start_date': {'type': ['string', 'null']}, 'end_date': {'type': ['string', 'null']}})
SCHEMA = object_schema({'slots': SLOTS_SCHEMA, 'country_required': {'type': 'boolean'},
    'ambiguous_fields': {'type': 'array', 'items': {'type': 'string', 'enum': list(FIELDS)}, 'uniqueItems': True},
    'validation_errors': {'type': 'array', 'items': {'type': 'string', 'enum': ERRORS}, 'uniqueItems': True}})


@dataclass(frozen=True)
class SlotResult:
    slots: dict[str, str | None]
    required_fields: list[str]
    missing_fields: list[str]
    ambiguous_fields: list[str]
    validation_errors: list[str]
    expected_action: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def reference_input(timestamp: str, timezone: str | None) -> dict[str, str | None]:
    try:
        parsed = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        if parsed.tzinfo is None:
            raise ValueError
        zone = ZoneInfo(timezone) if timezone else None
    except (ValueError, ZoneInfoNotFoundError):
        raise ValueError('Reference timestamp must be ISO with offset; timezone must be a valid IANA zone or null.') from None
    return {'reference_timestamp': parsed.isoformat(), 'reference_timezone': timezone,
            'reference_local_date': parsed.astimezone(zone).date().isoformat() if zone else None}


def normalize(response: dict[str, Any], task: str) -> SlotResult:
    slots = dict(response['slots'])
    errors = set(response['validation_errors'])
    ambiguous = set(response['ambiguous_fields'])
    for field, value in slots.items():
        if isinstance(value, str):
            slots[field] = value.strip() or None
    for field in ambiguous:
        slots[field] = None
    for field in ['start_date', 'end_date']:
        value = slots[field]
        if value is not None:
            try:
                parsed = date.fromisoformat(value)
                if parsed.isoformat() != value:
                    raise ValueError
            except ValueError:
                slots[field] = None
                errors.add('invalid_calendar_date')
    if slots['start_date'] and slots['end_date'] and slots['start_date'] > slots['end_date']:
        errors.add('start_after_end')
    required = list(FIELDS) if task == 'leave_request' else ['country'] if task == 'policy_question' and response['country_required'] else []
    missing = [field for field in required if slots[field] is None]
    relevant_errors = set()
    if 'start_date' in required:
        relevant_errors |= errors.intersection({'invalid_calendar_date', 'start_after_end', 'ambiguous_reference'})
    if 'country' in required:
        relevant_errors |= errors.intersection({'conflicting_country'})
    if 'employee_id' in required:
        relevant_errors |= errors.intersection({'conflicting_employee_id'})
    if 'leave_type' in required:
        relevant_errors |= errors.intersection({'unsupported_leave_type'})
    needs_followup = bool(missing or ambiguous.intersection(required) or relevant_errors)
    return SlotResult(slots, required, missing, sorted(ambiguous), sorted(errors), 'follow_up' if needs_followup else 'slots_complete')


def extract(text: str, *, client: OpenRouterClient, task: str, reference_timestamp: str,
            reference_timezone: str | None, context: list[dict[str, str]] | None = None) -> SlotResult:
    if task not in INTENTS:
        raise ValueError('Task must be one of the three intent classes.')
    if task == 'out_of_scope':
        return SlotResult(dict.fromkeys(FIELDS), [], [], [], [], 'skipped')
    payload = input_context(text, context)
    payload.update(task=task, **reference_input(reference_timestamp, reference_timezone))
    response = client.complete(read_prompt('slot_extractor'), payload, SCHEMA, 'slot_extractor')
    return normalize(response, task)
