"""Diagnostic command for the two implemented components; not a policy-answering UI."""
from __future__ import annotations
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from .intent_classifier import classify
from .slot_extractor import extract
from .llm import LLMError, OpenRouterClient, Settings


def main() -> int:
    parser = argparse.ArgumentParser(description='Inspect intent and slots; no policy answer or DB mutation.')
    parser.add_argument('message')
    parser.add_argument('--context', type=Path, help='JSON array of earlier role/text entries (employee/assistant).')
    parser.add_argument('--reference-timestamp', default=None, help='ISO timestamp with UTC offset (default: current UTC).')
    parser.add_argument('--timezone', default=None, help='Trusted reference IANA timezone, e.g. Europe/Kyiv.')
    args = parser.parse_args()
    try:
        context = json.loads(args.context.read_text()) if args.context else []
        if not isinstance(context, list):
            raise ValueError('Context file must contain a JSON array.')
        client = OpenRouterClient(Settings.from_env())
        intent = classify(args.message, context=context, client=client)
        timestamp = args.reference_timestamp or datetime.now(timezone.utc).isoformat()
        slots = extract(args.message, context=context, client=client, task=intent.intent,
                        reference_timestamp=timestamp, reference_timezone=args.timezone)
        print(json.dumps({'intent': intent.to_dict(), 'extraction': slots.to_dict(),
                          'reference_timestamp': timestamp, 'model': client.settings.model}, indent=2))
        return 0
    except LLMError as exc:
        print(json.dumps({'status': 'error', 'code': exc.code, 'message': str(exc)}), file=sys.stderr)
        return 2
    except (ValueError, OSError) as exc:
        print(json.dumps({'status': 'error', 'code': 'invalid_input', 'message': str(exc)}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
