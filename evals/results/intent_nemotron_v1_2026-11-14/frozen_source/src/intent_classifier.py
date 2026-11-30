"""Component 1: three-way intent classification using visible conversation only."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from .contracts import INTENTS, input_context, object_schema, read_prompt
from .llm import OpenRouterClient

SCHEMA = object_schema({'intent': {'type': 'string', 'enum': list(INTENTS)}})


@dataclass(frozen=True)
class IntentResult:
    intent: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def classify(text: str, *, client: OpenRouterClient, context: list[dict[str, str]] | None = None) -> IntentResult:
    payload = input_context(text, context)
    response = client.complete(read_prompt('intent_classifier'), payload, SCHEMA, 'intent_classifier')
    return IntentResult(response['intent'])
