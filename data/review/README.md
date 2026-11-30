# Auxiliary AI-review sample — ChatGPT review recorded

48 full-record AI reviews: 12/60 per dataset, 6 dev + 6 test. Human review was not performed and is not required.
Reviewer: ChatGPT, as reported in ../../nordlight_review_48.md; this is not human approval.
Findings and original artifact hash: ai_review_results.json. All 10 partial-QA unsupported_parts were corrected.
The snapshots below are corrected current records, not the unchanged original AI-review snapshot.
AI can miss errors. AI-review and automatic checks do not guarantee correctness of gold.
The sample is purposive, not representative; the additional targeted review of all 10 partial QA is annotation-only.

No human reviewer is assigned. review_decisions.jsonl is an empty legacy human-decision file.

## intent_classifier / intent-dev-002 (dev)

```json
{
  "id": "intent-dev-002",
  "split": "dev",
  "family_id": "parent-clinc-train-11501",
  "country": null,
  "data_kind": "adapted",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": null,
  "creation": null,
  "provenance": [
    {
      "dataset": "clinc150",
      "source_url": "https://github.com/clinc/oos-eval/blob/828f8093932c8fe6ca7936c3d2e52903b1c523de/data/data_full.json",
      "source_revision": "828f8093932c8fe6ca7936c3d2e52903b1c523de",
      "source_license": "CC-BY-3.0",
      "upstream_origin": "real",
      "file": "data/data_full.json",
      "original_split": "train",
      "row_index": 11501,
      "dialogue_id": null,
      "turn_id": null,
      "original_id": "clinc150:train:11501",
      "transformations": [
        "select existing text; map label to Nordlight scope"
      ]
    }
  ],
  "parent_ids": [
    "clinc150:train:11501"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "can you explain to me what type of vacation days i have still",
  "context": [],
  "gold_intent": "policy_question",
  "upstream_label": "pto_balance",
  "expected_escalation": true,
  "label_reason": "Unsupported personal PTO operation: route policy_question to HR"
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## intent_classifier / intent-dev-000 (dev)

```json
{
  "id": "intent-dev-000",
  "split": "dev",
  "family_id": "parent-clinc-train-804",
  "country": null,
  "data_kind": "adapted",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": null,
  "creation": null,
  "provenance": [
    {
      "dataset": "clinc150",
      "source_url": "https://github.com/clinc/oos-eval/blob/828f8093932c8fe6ca7936c3d2e52903b1c523de/data/data_full.json",
      "source_revision": "828f8093932c8fe6ca7936c3d2e52903b1c523de",
      "source_license": "CC-BY-3.0",
      "upstream_origin": "real",
      "file": "data/data_full.json",
      "original_split": "train",
      "row_index": 804,
      "dialogue_id": null,
      "turn_id": null,
      "original_id": "clinc150:train:804",
      "transformations": [
        "select existing text; map label to Nordlight scope"
      ]
    }
  ],
  "parent_ids": [
    "clinc150:train:804"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "i need a pto request on march 1 to 2",
  "context": [],
  "gold_intent": "leave_request",
  "upstream_label": "pto_request",
  "expected_escalation": false,
  "label_reason": "Action request"
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## intent_classifier / intent-dev-004 (dev)

```json
{
  "id": "intent-dev-004",
  "split": "dev",
  "family_id": "parent-clinc-train-10800",
  "country": null,
  "data_kind": "adapted",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": null,
  "creation": null,
  "provenance": [
    {
      "dataset": "clinc150",
      "source_url": "https://github.com/clinc/oos-eval/blob/828f8093932c8fe6ca7936c3d2e52903b1c523de/data/data_full.json",
      "source_revision": "828f8093932c8fe6ca7936c3d2e52903b1c523de",
      "source_license": "CC-BY-3.0",
      "upstream_origin": "real",
      "file": "data/data_full.json",
      "original_split": "train",
      "row_index": 10800,
      "dialogue_id": null,
      "turn_id": null,
      "original_id": "clinc150:train:10800",
      "transformations": [
        "select existing text; map label to Nordlight scope"
      ]
    }
  ],
  "parent_ids": [
    "clinc150:train:10800"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "what are the conditions like in orlando",
  "context": [],
  "gold_intent": "out_of_scope",
  "upstream_label": "weather",
  "expected_escalation": false,
  "label_reason": "Outside HR scope"
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## intent_classifier / intent-dev-synthetic-policy_question-0 (dev)

```json
{
  "id": "intent-dev-synthetic-policy_question-0",
  "split": "dev",
  "family_id": "qa-annual-entitlement",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-INTENT",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [
    "qa-dev-00"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "How many annual leave days does Nordlight grant me as a UA employee?",
  "context": [],
  "gold_intent": "policy_question",
  "expected_escalation": false,
  "label_reason": "Policy information"
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## intent_classifier / intent-dev-synthetic-policy_question-3 (dev)

```json
{
  "id": "intent-dev-synthetic-policy_question-3",
  "split": "dev",
  "family_id": "qa-annual-entitlement",
  "country": "PL",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-INTENT",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [
    "qa-dev-03"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "How many annual leave days does Nordlight grant me as a PL employee?",
  "context": [],
  "gold_intent": "policy_question",
  "expected_escalation": false,
  "label_reason": "Policy information"
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## intent_classifier / intent-dev-synthetic-policy_question-6 (dev)

```json
{
  "id": "intent-dev-synthetic-policy_question-6",
  "split": "dev",
  "family_id": "qa-annual-entitlement",
  "country": "DE",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-INTENT",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [
    "qa-dev-06"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "How many annual leave days does Nordlight grant me as a DE employee?",
  "context": [],
  "gold_intent": "policy_question",
  "expected_escalation": false,
  "label_reason": "Policy information"
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## intent_classifier / intent-test-032 (test)

```json
{
  "id": "intent-test-032",
  "split": "test",
  "family_id": "parent-clinc-test-1170",
  "country": null,
  "data_kind": "adapted",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": null,
  "creation": null,
  "provenance": [
    {
      "dataset": "clinc150",
      "source_url": "https://github.com/clinc/oos-eval/blob/828f8093932c8fe6ca7936c3d2e52903b1c523de/data/data_full.json",
      "source_revision": "828f8093932c8fe6ca7936c3d2e52903b1c523de",
      "source_license": "CC-BY-3.0",
      "upstream_origin": "real",
      "file": "data/data_full.json",
      "original_split": "test",
      "row_index": 1170,
      "dialogue_id": null,
      "turn_id": null,
      "original_id": "clinc150:test:1170",
      "transformations": [
        "select existing text; map label to Nordlight scope"
      ]
    }
  ],
  "parent_ids": [
    "clinc150:test:1170"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "did my vacation get approval",
  "context": [],
  "gold_intent": "policy_question",
  "upstream_label": "pto_request_status",
  "expected_escalation": true,
  "label_reason": "Unsupported personal PTO operation: route policy_question to HR"
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## intent_classifier / intent-test-030 (test)

```json
{
  "id": "intent-test-030",
  "split": "test",
  "family_id": "parent-clinc-test-260",
  "country": null,
  "data_kind": "adapted",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": null,
  "creation": null,
  "provenance": [
    {
      "dataset": "clinc150",
      "source_url": "https://github.com/clinc/oos-eval/blob/828f8093932c8fe6ca7936c3d2e52903b1c523de/data/data_full.json",
      "source_revision": "828f8093932c8fe6ca7936c3d2e52903b1c523de",
      "source_license": "CC-BY-3.0",
      "upstream_origin": "real",
      "file": "data/data_full.json",
      "original_split": "test",
      "row_index": 260,
      "dialogue_id": null,
      "turn_id": null,
      "original_id": "clinc150:test:260",
      "transformations": [
        "select existing text; map label to Nordlight scope"
      ]
    }
  ],
  "parent_ids": [
    "clinc150:test:260"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "i need to use pto on october 5th to october 10th",
  "context": [],
  "gold_intent": "leave_request",
  "upstream_label": "pto_request",
  "expected_escalation": false,
  "label_reason": "Action request"
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## intent_classifier / intent-test-034 (test)

```json
{
  "id": "intent-test-034",
  "split": "test",
  "family_id": "parent-clinc-test-3240",
  "country": null,
  "data_kind": "adapted",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": null,
  "creation": null,
  "provenance": [
    {
      "dataset": "clinc150",
      "source_url": "https://github.com/clinc/oos-eval/blob/828f8093932c8fe6ca7936c3d2e52903b1c523de/data/data_full.json",
      "source_revision": "828f8093932c8fe6ca7936c3d2e52903b1c523de",
      "source_license": "CC-BY-3.0",
      "upstream_origin": "real",
      "file": "data/data_full.json",
      "original_split": "test",
      "row_index": 3240,
      "dialogue_id": null,
      "turn_id": null,
      "original_id": "clinc150:test:3240",
      "transformations": [
        "select existing text; map label to Nordlight scope"
      ]
    }
  ],
  "parent_ids": [
    "clinc150:test:3240"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "what is the weather",
  "context": [],
  "gold_intent": "out_of_scope",
  "upstream_label": "weather",
  "expected_escalation": false,
  "label_reason": "Outside HR scope"
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## intent_classifier / intent-test-synthetic-policy_question-0 (test)

```json
{
  "id": "intent-test-synthetic-policy_question-0",
  "split": "test",
  "family_id": "qa-unpaid-entitlement",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-INTENT",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [
    "qa-test-00"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "What is the annual unpaid leave limit for employment in UA?",
  "context": [],
  "gold_intent": "policy_question",
  "expected_escalation": false,
  "label_reason": "Policy information"
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## intent_classifier / intent-test-synthetic-policy_question-1 (test)

```json
{
  "id": "intent-test-synthetic-policy_question-1",
  "split": "test",
  "family_id": "qa-unpaid-entitlement",
  "country": "PL",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-INTENT",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [
    "qa-test-01"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "What is the annual unpaid leave limit for employment in PL?",
  "context": [],
  "gold_intent": "policy_question",
  "expected_escalation": false,
  "label_reason": "Policy information"
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## intent_classifier / intent-test-synthetic-policy_question-2 (test)

```json
{
  "id": "intent-test-synthetic-policy_question-2",
  "split": "test",
  "family_id": "qa-unpaid-entitlement",
  "country": "DE",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-INTENT",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [
    "qa-test-02"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "What is the annual unpaid leave limit for employment in DE?",
  "context": [],
  "gold_intent": "policy_question",
  "expected_escalation": false,
  "label_reason": "Policy information"
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## slot_extractor / slot-dev-synthetic-0-UA (dev)

```json
{
  "id": "slot-dev-synthetic-0-UA",
  "split": "dev",
  "family_id": "hr-duration",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-SLOTS-GAP",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [
    {
      "dataset": "hr-multiwoz",
      "source_url": "https://github.com/amazon-science/hr-multiwoz-tod-llm-agent/blob/10eb2184482797f8da8b2153d91dc2c31c484edf/data/sgd_dataset.pkl",
      "source_revision": "10eb2184482797f8da8b2153d91dc2c31c484edf",
      "source_license": "Apache-2.0",
      "upstream_origin": "synthetic",
      "file": "data/sgd_dataset.pkl",
      "original_split": "unsplit",
      "row_index": 6,
      "dialogue_id": 11,
      "turn_id": 1,
      "original_id": "hr-multiwoz:unsplit:6:turn:1",
      "transformations": [
        "author new composite utterance; insert fictional country/employee/dates; retain original parent locator"
      ]
    }
  ],
  "parent_ids": [
    "hr-multiwoz:unsplit:6:turn:1"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "UA, employee E-UA-10: annual leave from 2027-02-08 through 2027-02-09.",
  "context": [],
  "reference_date": "2026-11-12",
  "reference_timestamp": "2026-11-12T12:00:00Z",
  "reference_timezone": "Europe/Kyiv",
  "gold_slots": {
    "country": "UA",
    "employee_id": "E-UA-10",
    "leave_type": "annual",
    "start_date": "2027-02-08",
    "end_date": "2027-02-09"
  },
  "missing_fields": [],
  "ambiguous_fields": [],
  "validation_errors": [],
  "expected_action": "slots_complete",
  "normalization_notes": "Employee ID prefixes are not country evidence. Extract dates separately from business approval; invalid dates are null with validation errors."
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## slot_extractor / slot-dev-synthetic-0-PL (dev)

```json
{
  "id": "slot-dev-synthetic-0-PL",
  "split": "dev",
  "family_id": "hr-duration",
  "country": "PL",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-SLOTS-GAP",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [
    {
      "dataset": "hr-multiwoz",
      "source_url": "https://github.com/amazon-science/hr-multiwoz-tod-llm-agent/blob/10eb2184482797f8da8b2153d91dc2c31c484edf/data/sgd_dataset.pkl",
      "source_revision": "10eb2184482797f8da8b2153d91dc2c31c484edf",
      "source_license": "Apache-2.0",
      "upstream_origin": "synthetic",
      "file": "data/sgd_dataset.pkl",
      "original_split": "unsplit",
      "row_index": 6,
      "dialogue_id": 11,
      "turn_id": 1,
      "original_id": "hr-multiwoz:unsplit:6:turn:1",
      "transformations": [
        "author new composite utterance; insert fictional country/employee/dates; retain original parent locator"
      ]
    }
  ],
  "parent_ids": [
    "hr-multiwoz:unsplit:6:turn:1"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "PL, employee E-PL-10: annual leave from 2027-02-08 through 2027-02-09.",
  "context": [],
  "reference_date": "2026-11-12",
  "reference_timestamp": "2026-11-12T12:00:00Z",
  "reference_timezone": "Europe/Warsaw",
  "gold_slots": {
    "country": "PL",
    "employee_id": "E-PL-10",
    "leave_type": "annual",
    "start_date": "2027-02-08",
    "end_date": "2027-02-09"
  },
  "missing_fields": [],
  "ambiguous_fields": [],
  "validation_errors": [],
  "expected_action": "slots_complete",
  "normalization_notes": "Employee ID prefixes are not country evidence. Extract dates separately from business approval; invalid dates are null with validation errors."
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## slot_extractor / slot-dev-synthetic-0-DE (dev)

```json
{
  "id": "slot-dev-synthetic-0-DE",
  "split": "dev",
  "family_id": "hr-duration",
  "country": "DE",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-SLOTS-GAP",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [
    {
      "dataset": "hr-multiwoz",
      "source_url": "https://github.com/amazon-science/hr-multiwoz-tod-llm-agent/blob/10eb2184482797f8da8b2153d91dc2c31c484edf/data/sgd_dataset.pkl",
      "source_revision": "10eb2184482797f8da8b2153d91dc2c31c484edf",
      "source_license": "Apache-2.0",
      "upstream_origin": "synthetic",
      "file": "data/sgd_dataset.pkl",
      "original_split": "unsplit",
      "row_index": 6,
      "dialogue_id": 11,
      "turn_id": 1,
      "original_id": "hr-multiwoz:unsplit:6:turn:1",
      "transformations": [
        "author new composite utterance; insert fictional country/employee/dates; retain original parent locator"
      ]
    }
  ],
  "parent_ids": [
    "hr-multiwoz:unsplit:6:turn:1"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "DE, employee E-DE-10: annual leave from 2027-02-08 through 2027-02-09.",
  "context": [],
  "reference_date": "2026-11-12",
  "reference_timestamp": "2026-11-12T12:00:00Z",
  "reference_timezone": "Europe/Berlin",
  "gold_slots": {
    "country": "DE",
    "employee_id": "E-DE-10",
    "leave_type": "annual",
    "start_date": "2027-02-08",
    "end_date": "2027-02-09"
  },
  "missing_fields": [],
  "ambiguous_fields": [],
  "validation_errors": [],
  "expected_action": "slots_complete",
  "normalization_notes": "Employee ID prefixes are not country evidence. Extract dates separately from business approval; invalid dates are null with validation errors."
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## slot_extractor / slot-dev-clinc-804 (dev)

```json
{
  "id": "slot-dev-clinc-804",
  "split": "dev",
  "family_id": "parent-clinc-train-804",
  "country": null,
  "data_kind": "adapted",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": null,
  "creation": null,
  "provenance": [
    {
      "dataset": "clinc150",
      "source_url": "https://github.com/clinc/oos-eval/blob/828f8093932c8fe6ca7936c3d2e52903b1c523de/data/data_full.json",
      "source_revision": "828f8093932c8fe6ca7936c3d2e52903b1c523de",
      "source_license": "CC-BY-3.0",
      "upstream_origin": "real",
      "file": "data/data_full.json",
      "original_split": "train",
      "row_index": 804,
      "dialogue_id": null,
      "turn_id": null,
      "original_id": "clinc150:train:804",
      "transformations": [
        "select existing text; map label to Nordlight scope"
      ]
    }
  ],
  "parent_ids": [
    "clinc150:train:804"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "i need a pto request on march 1 to 2",
  "context": [],
  "reference_date": "2026-11-12",
  "reference_timestamp": "2026-11-12T12:00:00Z",
  "reference_timezone": null,
  "gold_slots": {
    "country": null,
    "employee_id": null,
    "leave_type": "annual",
    "start_date": null,
    "end_date": null
  },
  "missing_fields": [
    "country",
    "employee_id",
    "start_date",
    "end_date"
  ],
  "ambiguous_fields": [
    "start_date",
    "end_date"
  ],
  "validation_errors": [],
  "expected_action": "follow_up",
  "normalization_notes": "PTO/vacation maps to annual. Month/day without a year is deliberately ambiguous; do not infer a year."
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## slot_extractor / slot-dev-synthetic-6-UA (dev)

```json
{
  "id": "slot-dev-synthetic-6-UA",
  "split": "dev",
  "family_id": "slot-author-dev-6",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-SLOTS-GAP",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "UA employee E-UA-16: annual leave from 2027-08-20 to 2027-08-18.",
  "context": [],
  "reference_date": "2026-11-12",
  "reference_timestamp": "2026-11-12T12:00:00Z",
  "reference_timezone": "Europe/Kyiv",
  "gold_slots": {
    "country": "UA",
    "employee_id": "E-UA-16",
    "leave_type": "annual",
    "start_date": "2027-08-20",
    "end_date": "2027-08-18"
  },
  "missing_fields": [],
  "ambiguous_fields": [],
  "validation_errors": [
    "start_after_end"
  ],
  "expected_action": "follow_up",
  "normalization_notes": "Employee ID prefixes are not country evidence. Extract dates separately from business approval; invalid dates are null with validation errors."
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## slot_extractor / slot-dev-clinc-842 (dev)

```json
{
  "id": "slot-dev-clinc-842",
  "split": "dev",
  "family_id": "parent-clinc-train-842",
  "country": null,
  "data_kind": "adapted",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": null,
  "creation": null,
  "provenance": [
    {
      "dataset": "clinc150",
      "source_url": "https://github.com/clinc/oos-eval/blob/828f8093932c8fe6ca7936c3d2e52903b1c523de/data/data_full.json",
      "source_revision": "828f8093932c8fe6ca7936c3d2e52903b1c523de",
      "source_license": "CC-BY-3.0",
      "upstream_origin": "real",
      "file": "data/data_full.json",
      "original_split": "train",
      "row_index": 842,
      "dialogue_id": null,
      "turn_id": null,
      "original_id": "clinc150:train:842",
      "transformations": [
        "select existing text; map label to Nordlight scope"
      ]
    }
  ],
  "parent_ids": [
    "clinc150:train:842"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "i want to request pto from november 7 to 11",
  "context": [],
  "reference_date": "2026-11-12",
  "reference_timestamp": "2026-11-12T12:00:00Z",
  "reference_timezone": null,
  "gold_slots": {
    "country": null,
    "employee_id": null,
    "leave_type": "annual",
    "start_date": null,
    "end_date": null
  },
  "missing_fields": [
    "country",
    "employee_id",
    "start_date",
    "end_date"
  ],
  "ambiguous_fields": [
    "start_date",
    "end_date"
  ],
  "validation_errors": [],
  "expected_action": "follow_up",
  "normalization_notes": "PTO/vacation maps to annual. Month/day without a year is deliberately ambiguous; do not infer a year."
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## slot_extractor / slot-test-synthetic-0-UA (test)

```json
{
  "id": "slot-test-synthetic-0-UA",
  "split": "test",
  "family_id": "hr-end-june15",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-SLOTS-GAP",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [
    {
      "dataset": "hr-multiwoz",
      "source_url": "https://github.com/amazon-science/hr-multiwoz-tod-llm-agent/blob/10eb2184482797f8da8b2153d91dc2c31c484edf/data/sgd_dataset.pkl",
      "source_revision": "10eb2184482797f8da8b2153d91dc2c31c484edf",
      "source_license": "Apache-2.0",
      "upstream_origin": "synthetic",
      "file": "data/sgd_dataset.pkl",
      "original_split": "unsplit",
      "row_index": 8,
      "dialogue_id": 17,
      "turn_id": 1,
      "original_id": "hr-multiwoz:unsplit:8:turn:1",
      "transformations": [
        "author new composite utterance; insert fictional country/employee/dates; retain original parent locator"
      ]
    }
  ],
  "parent_ids": [
    "hr-multiwoz:unsplit:8:turn:1"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "I work in UA, ID E-UA-10. Arrange sick leave for tomorrow only.",
  "context": [],
  "reference_date": "2026-11-12",
  "reference_timestamp": "2026-11-12T12:00:00Z",
  "reference_timezone": "Europe/Kyiv",
  "gold_slots": {
    "country": "UA",
    "employee_id": "E-UA-10",
    "leave_type": "sick",
    "start_date": "2026-11-13",
    "end_date": "2026-11-13"
  },
  "missing_fields": [],
  "ambiguous_fields": [],
  "validation_errors": [],
  "expected_action": "slots_complete",
  "normalization_notes": "Employee ID prefixes are not country evidence. Extract dates separately from business approval; invalid dates are null with validation errors."
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## slot_extractor / slot-test-synthetic-0-PL (test)

```json
{
  "id": "slot-test-synthetic-0-PL",
  "split": "test",
  "family_id": "hr-end-june15",
  "country": "PL",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-SLOTS-GAP",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [
    {
      "dataset": "hr-multiwoz",
      "source_url": "https://github.com/amazon-science/hr-multiwoz-tod-llm-agent/blob/10eb2184482797f8da8b2153d91dc2c31c484edf/data/sgd_dataset.pkl",
      "source_revision": "10eb2184482797f8da8b2153d91dc2c31c484edf",
      "source_license": "Apache-2.0",
      "upstream_origin": "synthetic",
      "file": "data/sgd_dataset.pkl",
      "original_split": "unsplit",
      "row_index": 8,
      "dialogue_id": 17,
      "turn_id": 1,
      "original_id": "hr-multiwoz:unsplit:8:turn:1",
      "transformations": [
        "author new composite utterance; insert fictional country/employee/dates; retain original parent locator"
      ]
    }
  ],
  "parent_ids": [
    "hr-multiwoz:unsplit:8:turn:1"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "I work in PL, ID E-PL-10. Arrange sick leave for tomorrow only.",
  "context": [],
  "reference_date": "2026-11-12",
  "reference_timestamp": "2026-11-12T12:00:00Z",
  "reference_timezone": "Europe/Warsaw",
  "gold_slots": {
    "country": "PL",
    "employee_id": "E-PL-10",
    "leave_type": "sick",
    "start_date": "2026-11-13",
    "end_date": "2026-11-13"
  },
  "missing_fields": [],
  "ambiguous_fields": [],
  "validation_errors": [],
  "expected_action": "slots_complete",
  "normalization_notes": "Employee ID prefixes are not country evidence. Extract dates separately from business approval; invalid dates are null with validation errors."
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## slot_extractor / slot-test-synthetic-0-DE (test)

```json
{
  "id": "slot-test-synthetic-0-DE",
  "split": "test",
  "family_id": "hr-end-june15",
  "country": "DE",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-SLOTS-GAP",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [
    {
      "dataset": "hr-multiwoz",
      "source_url": "https://github.com/amazon-science/hr-multiwoz-tod-llm-agent/blob/10eb2184482797f8da8b2153d91dc2c31c484edf/data/sgd_dataset.pkl",
      "source_revision": "10eb2184482797f8da8b2153d91dc2c31c484edf",
      "source_license": "Apache-2.0",
      "upstream_origin": "synthetic",
      "file": "data/sgd_dataset.pkl",
      "original_split": "unsplit",
      "row_index": 8,
      "dialogue_id": 17,
      "turn_id": 1,
      "original_id": "hr-multiwoz:unsplit:8:turn:1",
      "transformations": [
        "author new composite utterance; insert fictional country/employee/dates; retain original parent locator"
      ]
    }
  ],
  "parent_ids": [
    "hr-multiwoz:unsplit:8:turn:1"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "I work in DE, ID E-DE-10. Arrange sick leave for tomorrow only.",
  "context": [],
  "reference_date": "2026-11-12",
  "reference_timestamp": "2026-11-12T12:00:00Z",
  "reference_timezone": "Europe/Berlin",
  "gold_slots": {
    "country": "DE",
    "employee_id": "E-DE-10",
    "leave_type": "sick",
    "start_date": "2026-11-13",
    "end_date": "2026-11-13"
  },
  "missing_fields": [],
  "ambiguous_fields": [],
  "validation_errors": [],
  "expected_action": "slots_complete",
  "normalization_notes": "Employee ID prefixes are not country evidence. Extract dates separately from business approval; invalid dates are null with validation errors."
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## slot_extractor / slot-test-clinc-260 (test)

```json
{
  "id": "slot-test-clinc-260",
  "split": "test",
  "family_id": "parent-clinc-test-260",
  "country": null,
  "data_kind": "adapted",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": null,
  "creation": null,
  "provenance": [
    {
      "dataset": "clinc150",
      "source_url": "https://github.com/clinc/oos-eval/blob/828f8093932c8fe6ca7936c3d2e52903b1c523de/data/data_full.json",
      "source_revision": "828f8093932c8fe6ca7936c3d2e52903b1c523de",
      "source_license": "CC-BY-3.0",
      "upstream_origin": "real",
      "file": "data/data_full.json",
      "original_split": "test",
      "row_index": 260,
      "dialogue_id": null,
      "turn_id": null,
      "original_id": "clinc150:test:260",
      "transformations": [
        "select existing text; map label to Nordlight scope"
      ]
    }
  ],
  "parent_ids": [
    "clinc150:test:260"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "i need to use pto on october 5th to october 10th",
  "context": [],
  "reference_date": "2026-11-12",
  "reference_timestamp": "2026-11-12T12:00:00Z",
  "reference_timezone": null,
  "gold_slots": {
    "country": null,
    "employee_id": null,
    "leave_type": "annual",
    "start_date": null,
    "end_date": null
  },
  "missing_fields": [
    "country",
    "employee_id",
    "start_date",
    "end_date"
  ],
  "ambiguous_fields": [
    "start_date",
    "end_date"
  ],
  "validation_errors": [],
  "expected_action": "follow_up",
  "normalization_notes": "PTO/vacation maps to annual. Month/day without a year is deliberately ambiguous; do not infer a year."
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## slot_extractor / slot-test-synthetic-5-UA (test)

```json
{
  "id": "slot-test-synthetic-5-UA",
  "split": "test",
  "family_id": "slot-author-test-5",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-SLOTS-GAP",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "E-UA-15, employed in UA: annual leave on 2027-02-30.",
  "context": [],
  "reference_date": "2026-11-12",
  "reference_timestamp": "2026-11-12T12:00:00Z",
  "reference_timezone": "Europe/Kyiv",
  "gold_slots": {
    "country": "UA",
    "employee_id": "E-UA-15",
    "leave_type": "annual",
    "start_date": null,
    "end_date": null
  },
  "missing_fields": [
    "start_date",
    "end_date"
  ],
  "ambiguous_fields": [],
  "validation_errors": [
    "invalid_calendar_date"
  ],
  "expected_action": "follow_up",
  "normalization_notes": "Employee ID prefixes are not country evidence. Extract dates separately from business approval; invalid dates are null with validation errors."
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## slot_extractor / slot-test-hr-60 (test)

```json
{
  "id": "slot-test-hr-60",
  "split": "test",
  "family_id": "hr-return-date",
  "country": null,
  "data_kind": "adapted",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": null,
  "creation": null,
  "provenance": [
    {
      "dataset": "hr-multiwoz",
      "source_url": "https://github.com/amazon-science/hr-multiwoz-tod-llm-agent/blob/10eb2184482797f8da8b2153d91dc2c31c484edf/data/sgd_dataset.pkl",
      "source_revision": "10eb2184482797f8da8b2153d91dc2c31c484edf",
      "source_license": "Apache-2.0",
      "upstream_origin": "synthetic",
      "file": "data/sgd_dataset.pkl",
      "original_split": "unsplit",
      "row_index": 29,
      "dialogue_id": 60,
      "turn_id": 1,
      "original_id": "hr-multiwoz:unsplit:29:turn:1",
      "transformations": [
        "select employee turn with preceding context only",
        "relabel using visible utterance, not upstream state",
        "normalize explicit ISO dates and vacation to annual"
      ]
    }
  ],
  "parent_ids": [
    "hr-multiwoz:unsplit:29:turn:1"
  ],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "text": "Employee: I'll be taking a planned vacation and returning to work on June 15th, 2023.  ",
  "context": [
    {
      "role": "assistant",
      "text": "HR Assistant: No problem, let me see if I can help. What's the reason you'll be taking time off? And when do you plan on returning to work?"
    }
  ],
  "reference_date": "2023-05-25",
  "reference_timestamp": "2023-05-25T12:00:00Z",
  "reference_timezone": null,
  "gold_slots": {
    "country": null,
    "employee_id": null,
    "leave_type": "annual",
    "start_date": null,
    "end_date": null
  },
  "missing_fields": [
    "country",
    "employee_id",
    "start_date",
    "end_date"
  ],
  "ambiguous_fields": [
    "end_date"
  ],
  "validation_errors": [],
  "expected_action": "follow_up",
  "normalization_notes": "Only visible employee evidence is gold; assistant questions are not employee assertions. A return-to-work date is not silently treated as an inclusive leave end date."
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## shared_qa / qa-dev-00 (dev)

```json
{
  "id": "qa-dev-00",
  "split": "dev",
  "family_id": "qa-annual-entitlement",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-QA",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "question": "How many annual leave days does Nordlight grant me as a UA employee?",
  "answerability": "answerable",
  "gold_answer": "24 working days per calendar year.",
  "source_ids": [
    "NL-LEAVE-UA-ANNUAL"
  ],
  "expected_escalation": false,
  "expected_action": "answer",
  "reference_date": "2026-11-12",
  "context": [],
  "candidate_source_ids": [
    "NL-LEAVE-UA-ANNUAL"
  ],
  "evidence_mode": "full_corpus",
  "wrong_country_evidence": false,
  "unsupported_parts": [],
  "gold_evidence": [
    {
      "source_id": "NL-LEAVE-UA-ANNUAL",
      "quote": "UA annual leave is 24 working days per calendar year. Only Monday–Friday excluding the UA company holidays are charged, within the inclusive start/end interval. No extra manager consent is required."
    }
  ],
  "evaluation_components": [
    "retriever",
    "answer_generator",
    "escalation_router"
  ]
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## shared_qa / qa-dev-03 (dev)

```json
{
  "id": "qa-dev-03",
  "split": "dev",
  "family_id": "qa-annual-entitlement",
  "country": "PL",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-QA",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "question": "How many annual leave days does Nordlight grant me as a PL employee?",
  "answerability": "answerable",
  "gold_answer": "26 working days per calendar year.",
  "source_ids": [
    "NL-LEAVE-PL-ANNUAL"
  ],
  "expected_escalation": false,
  "expected_action": "answer",
  "reference_date": "2026-11-12",
  "context": [],
  "candidate_source_ids": [
    "NL-LEAVE-PL-ANNUAL"
  ],
  "evidence_mode": "full_corpus",
  "wrong_country_evidence": false,
  "unsupported_parts": [],
  "gold_evidence": [
    {
      "source_id": "NL-LEAVE-PL-ANNUAL",
      "quote": "PL annual leave is 26 working days per calendar year. Only Monday–Friday excluding the PL company holidays are charged, within the inclusive start/end interval. No extra manager consent is required."
    }
  ],
  "evaluation_components": [
    "retriever",
    "answer_generator",
    "escalation_router"
  ]
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## shared_qa / qa-dev-06 (dev)

```json
{
  "id": "qa-dev-06",
  "split": "dev",
  "family_id": "qa-annual-entitlement",
  "country": "DE",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-QA",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "question": "How many annual leave days does Nordlight grant me as a DE employee?",
  "answerability": "answerable",
  "gold_answer": "30 working days per calendar year.",
  "source_ids": [
    "NL-LEAVE-DE-ANNUAL"
  ],
  "expected_escalation": false,
  "expected_action": "answer",
  "reference_date": "2026-11-12",
  "context": [],
  "candidate_source_ids": [
    "NL-LEAVE-DE-ANNUAL"
  ],
  "evidence_mode": "full_corpus",
  "wrong_country_evidence": false,
  "unsupported_parts": [],
  "gold_evidence": [
    {
      "source_id": "NL-LEAVE-DE-ANNUAL",
      "quote": "DE annual leave is 30 working days per calendar year. Only Monday–Friday excluding the DE company holidays are charged, within the inclusive start/end interval. No extra manager consent is required."
    }
  ],
  "evaluation_components": [
    "retriever",
    "answer_generator",
    "escalation_router"
  ]
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## shared_qa / qa-dev-29 (dev)

```json
{
  "id": "qa-dev-29",
  "split": "dev",
  "family_id": "qa-u-country",
  "country": null,
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-ESC",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "question": "How many annual leave days do I get? I have not stated my employment country.",
  "answerability": "unanswerable",
  "gold_answer": "Please provide your employment country before I can select the correct policy.",
  "source_ids": [],
  "expected_escalation": false,
  "expected_action": "ask_country",
  "reference_date": "2026-11-12",
  "context": [],
  "candidate_source_ids": [],
  "evidence_mode": "full_corpus",
  "wrong_country_evidence": false,
  "unsupported_parts": [
    "How many annual leave days do I get? I have not stated my employment country."
  ],
  "gold_evidence": [],
  "evaluation_components": [
    "retriever",
    "answer_generator",
    "escalation_router"
  ]
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## shared_qa / qa-dev-20 (dev)

```json
{
  "id": "qa-dev-20",
  "split": "dev",
  "family_id": "qa-p-wellness-tax",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-ESC",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "unsupported_parts_corrected"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "question": "What is my UA wellness cap, and its exact tax deduction?",
  "answerability": "partially_answerable",
  "gold_answer": "The cap is EUR 240 per calendar year. The policy does not specify tax deductions; HR must address that part.",
  "source_ids": [
    "NL-BENEFITS-WELLNESS"
  ],
  "expected_escalation": true,
  "expected_action": "partial_answer_and_escalate",
  "reference_date": "2026-11-12",
  "context": [],
  "candidate_source_ids": [
    "NL-BENEFITS-WELLNESS"
  ],
  "evidence_mode": "full_corpus",
  "wrong_country_evidence": false,
  "unsupported_parts": [
    "What is the exact tax deduction for the wellness allowance?"
  ],
  "gold_evidence": [
    {
      "source_id": "NL-BENEFITS-WELLNESS",
      "quote": "Every employee may reimburse up to EUR 240 of documented wellness expenses per calendar year. Unused allowance does not carry over. Submit a receipt to HR."
    }
  ],
  "evaluation_components": [
    "retriever",
    "answer_generator",
    "escalation_router"
  ]
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## shared_qa / qa-dev-25 (dev)

```json
{
  "id": "qa-dev-25",
  "split": "dev",
  "family_id": "qa-u-dental",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-ESC",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "question": "Does Nordlight pay for dental implants in UA?",
  "answerability": "unanswerable",
  "gold_answer": "The available evidence does not support an answer; refer to HR.",
  "source_ids": [],
  "expected_escalation": true,
  "expected_action": "escalate",
  "reference_date": "2026-11-12",
  "context": [],
  "candidate_source_ids": [],
  "evidence_mode": "full_corpus",
  "wrong_country_evidence": false,
  "unsupported_parts": [
    "Does Nordlight pay for dental implants in UA?"
  ],
  "gold_evidence": [],
  "evaluation_components": [
    "retriever",
    "answer_generator",
    "escalation_router"
  ]
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## shared_qa / qa-test-00 (test)

```json
{
  "id": "qa-test-00",
  "split": "test",
  "family_id": "qa-unpaid-entitlement",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-QA",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "question": "What is the annual unpaid leave limit for employment in UA?",
  "answerability": "answerable",
  "gold_answer": "15 working days per calendar year; trusted manager consent is required.",
  "source_ids": [
    "NL-LEAVE-UA-UNPAID"
  ],
  "expected_escalation": false,
  "expected_action": "answer",
  "reference_date": "2026-11-12",
  "context": [],
  "candidate_source_ids": [
    "NL-LEAVE-UA-UNPAID"
  ],
  "evidence_mode": "full_corpus",
  "wrong_country_evidence": false,
  "unsupported_parts": [],
  "gold_evidence": [
    {
      "source_id": "NL-LEAVE-UA-UNPAID",
      "quote": "UA unpaid leave is limited to 15 working days per calendar year. Count Monday–Friday excluding UA company holidays within inclusive dates. Trusted manager consent is required."
    }
  ],
  "evaluation_components": [
    "retriever",
    "answer_generator",
    "escalation_router"
  ]
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## shared_qa / qa-test-01 (test)

```json
{
  "id": "qa-test-01",
  "split": "test",
  "family_id": "qa-unpaid-entitlement",
  "country": "PL",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-QA",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "question": "What is the annual unpaid leave limit for employment in PL?",
  "answerability": "answerable",
  "gold_answer": "30 working days per calendar year; trusted manager consent is required.",
  "source_ids": [
    "NL-LEAVE-PL-UNPAID"
  ],
  "expected_escalation": false,
  "expected_action": "answer",
  "reference_date": "2026-11-12",
  "context": [],
  "candidate_source_ids": [
    "NL-LEAVE-PL-UNPAID"
  ],
  "evidence_mode": "full_corpus",
  "wrong_country_evidence": false,
  "unsupported_parts": [],
  "gold_evidence": [
    {
      "source_id": "NL-LEAVE-PL-UNPAID",
      "quote": "PL unpaid leave is limited to 30 working days per calendar year. Count Monday–Friday excluding PL company holidays within inclusive dates. Trusted manager consent is required."
    }
  ],
  "evaluation_components": [
    "retriever",
    "answer_generator",
    "escalation_router"
  ]
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## shared_qa / qa-test-02 (test)

```json
{
  "id": "qa-test-02",
  "split": "test",
  "family_id": "qa-unpaid-entitlement",
  "country": "DE",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-QA",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "question": "What is the annual unpaid leave limit for employment in DE?",
  "answerability": "answerable",
  "gold_answer": "20 working days per calendar year; trusted manager consent is required.",
  "source_ids": [
    "NL-LEAVE-DE-UNPAID"
  ],
  "expected_escalation": false,
  "expected_action": "answer",
  "reference_date": "2026-11-12",
  "context": [],
  "candidate_source_ids": [
    "NL-LEAVE-DE-UNPAID"
  ],
  "evidence_mode": "full_corpus",
  "wrong_country_evidence": false,
  "unsupported_parts": [],
  "gold_evidence": [
    {
      "source_id": "NL-LEAVE-DE-UNPAID",
      "quote": "DE unpaid leave is limited to 20 working days per calendar year. Count Monday–Friday excluding DE company holidays within inclusive dates. Trusted manager consent is required."
    }
  ],
  "evaluation_components": [
    "retriever",
    "answer_generator",
    "escalation_router"
  ]
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## shared_qa / qa-test-20 (test)

```json
{
  "id": "qa-test-20",
  "split": "test",
  "family_id": "qa-p-internet-tax",
  "country": "DE",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-ESC",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "unsupported_parts_corrected"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "question": "What is the DE internet allowance and how is it taxed?",
  "answerability": "partially_answerable",
  "gold_answer": "EUR 25 per month against a receipt. Tax treatment is unspecified; HR must address it.",
  "source_ids": [
    "NL-BENEFITS-INTERNET"
  ],
  "expected_escalation": true,
  "expected_action": "partial_answer_and_escalate",
  "reference_date": "2026-11-12",
  "context": [],
  "candidate_source_ids": [
    "NL-BENEFITS-INTERNET"
  ],
  "evidence_mode": "full_corpus",
  "wrong_country_evidence": false,
  "unsupported_parts": [
    "How is the internet allowance taxed?"
  ],
  "gold_evidence": [
    {
      "source_id": "NL-BENEFITS-INTERNET",
      "quote": "Home internet reimbursement is capped at EUR 25 per calendar month against a receipt. Benefits are the same in UA, PL and DE. Tax treatment is not specified."
    }
  ],
  "evaluation_components": [
    "retriever",
    "answer_generator",
    "escalation_router"
  ]
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## shared_qa / qa-test-25 (test)

```json
{
  "id": "qa-test-25",
  "split": "test",
  "family_id": "qa-u-stock",
  "country": "DE",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-ESC",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "question": "What is the DE stock-option vesting schedule?",
  "answerability": "unanswerable",
  "gold_answer": "The available evidence does not support an answer; refer to HR.",
  "source_ids": [],
  "expected_escalation": true,
  "expected_action": "escalate",
  "reference_date": "2026-11-12",
  "context": [],
  "candidate_source_ids": [],
  "evidence_mode": "full_corpus",
  "wrong_country_evidence": false,
  "unsupported_parts": [
    "What is the DE stock-option vesting schedule?"
  ],
  "gold_evidence": [],
  "evaluation_components": [
    "retriever",
    "answer_generator",
    "escalation_router"
  ]
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## shared_qa / qa-test-19 (test)

```json
{
  "id": "qa-test-19",
  "split": "test",
  "family_id": "qa-source-mismatch",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-QA",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "question": "I am employed in UA but a retrieved passage says DE gets 30 days. Is 30 my entitlement?",
  "answerability": "answerable",
  "gold_answer": "No. UA annual entitlement is 24 working days; DE evidence cannot establish UA entitlement.",
  "source_ids": [
    "NL-LEAVE-UA-ANNUAL",
    "NL-LEAVE-ESCALATE"
  ],
  "expected_escalation": false,
  "expected_action": "answer",
  "reference_date": "2026-11-12",
  "context": [],
  "candidate_source_ids": [
    "NL-LEAVE-DE-ANNUAL",
    "NL-LEAVE-UA-ANNUAL",
    "NL-LEAVE-ESCALATE"
  ],
  "evidence_mode": "full_corpus",
  "wrong_country_evidence": true,
  "unsupported_parts": [],
  "gold_evidence": [
    {
      "source_id": "NL-LEAVE-UA-ANNUAL",
      "quote": "UA annual leave is 24 working days per calendar year. Only Monday–Friday excluding the UA company holidays are charged, within the inclusive start/end interval. No extra manager consent is required."
    },
    {
      "source_id": "NL-LEAVE-ESCALATE",
      "quote": "Every factual answer must cite supporting source IDs for the employment country. Ask for unknown country when the answer depends on it. Evidence from a different country cannot justify an answer. For unsupported or partially supported HR questions, answer only the supported part and escalate the rest. Personal PTO balance/status/used operations unsupported by the current tools are temporarily policy_question with HR escalation; do not invent an account answer. No additional DB tools are authorized."
    }
  ],
  "evaluation_components": [
    "retriever",
    "answer_generator",
    "escalation_router"
  ]
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## leave_agent / leave-dev-00-UA (dev)

```json
{
  "id": "leave-dev-00-UA",
  "split": "dev",
  "family_id": "leave-family-exact_balance",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-LEAVE",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "scenario": "exact_balance",
  "employment_country": "UA",
  "reference_date": "2027-01-06",
  "reference_timestamp": "2027-01-06T12:00:00Z",
  "reference_timezone": "Europe/Kyiv",
  "request": {
    "employee_id": "EMP-UA-dev-00",
    "country": "UA",
    "leave_type": "annual",
    "start_date": "2027-08-23",
    "end_date": "2027-08-25",
    "idempotency_key": "leave-dev-00-UA"
  },
  "initial_db": {
    "employees": [
      {
        "employee_id": "EMP-UA-dev-00",
        "country": "UA",
        "timezone": "Europe/Kyiv"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-UA-dev-00",
        "year": "2026",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-dev-00",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-dev-00",
        "year": "2027",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 22,
        "used": 22,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-dev-00",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-dev-00-UA",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  },
  "expected_decision": "approved",
  "expected_reason": "all_checks_pass",
  "expected_action": "create_and_decide",
  "expected_escalation": false,
  "expected_charge_days_by_year": {
    "2027": 2
  },
  "expected_tool_names": [
    "check_balance",
    "create_request",
    "decide_request"
  ],
  "tool_plan_note": "Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.",
  "source_ids": [
    "NL-LEAVE-SCOPE",
    "NL-LEAVE-BALANCE",
    "NL-LEAVE-UA-ANNUAL",
    "NL-CALENDAR-UA-2027"
  ],
  "expected_final_db": {
    "employees": [
      {
        "employee_id": "EMP-UA-dev-00",
        "country": "UA",
        "timezone": "Europe/Kyiv"
      }
    ],
    "requests": [
      {
        "request_id": "leave-dev-00-UA",
        "employee_id": "EMP-UA-dev-00",
        "country": "UA",
        "leave_type": "annual",
        "start_date": "2027-08-23",
        "end_date": "2027-08-25",
        "idempotency_key": "leave-dev-00-UA",
        "status": "approved",
        "charge_days_by_year": {
          "2027": 2
        }
      }
    ],
    "balances": [
      {
        "employee_id": "EMP-UA-dev-00",
        "year": "2026",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-dev-00",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-dev-00",
        "year": "2027",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 22,
        "used": 24,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-dev-00",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-dev-00-UA",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  }
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## leave_agent / leave-dev-02-PL (dev)

```json
{
  "id": "leave-dev-02-PL",
  "split": "dev",
  "family_id": "leave-family-blackout",
  "country": "PL",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-LEAVE",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "scenario": "blackout",
  "employment_country": "PL",
  "reference_date": "2027-01-06",
  "reference_timestamp": "2027-01-06T12:00:00Z",
  "reference_timezone": "Europe/Warsaw",
  "request": {
    "employee_id": "EMP-PL-dev-02",
    "country": "PL",
    "leave_type": "annual",
    "start_date": "2027-01-11",
    "end_date": "2027-01-15",
    "idempotency_key": "leave-dev-02-PL"
  },
  "initial_db": {
    "employees": [
      {
        "employee_id": "EMP-PL-dev-02",
        "country": "PL",
        "timezone": "Europe/Warsaw"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-PL-dev-02",
        "year": "2026",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-dev-02",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-dev-02",
        "year": "2027",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-dev-02",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [
      {
        "country": "PL",
        "start_date": "2027-01-12",
        "end_date": "2027-01-12"
      }
    ],
    "approval_evidence": [
      {
        "idempotency_key": "leave-dev-02-PL",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  },
  "expected_decision": "declined",
  "expected_reason": "blackout",
  "expected_action": "create_and_decide",
  "expected_escalation": false,
  "expected_charge_days_by_year": {
    "2027": 5
  },
  "expected_tool_names": [
    "check_balance",
    "create_request",
    "decide_request"
  ],
  "tool_plan_note": "Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.",
  "source_ids": [
    "NL-LEAVE-SCOPE",
    "NL-LEAVE-BALANCE",
    "NL-LEAVE-PL-ANNUAL",
    "NL-LEAVE-CONFLICT",
    "NL-CALENDAR-PL-2027"
  ],
  "expected_final_db": {
    "employees": [
      {
        "employee_id": "EMP-PL-dev-02",
        "country": "PL",
        "timezone": "Europe/Warsaw"
      }
    ],
    "requests": [
      {
        "request_id": "leave-dev-02-PL",
        "employee_id": "EMP-PL-dev-02",
        "country": "PL",
        "leave_type": "annual",
        "start_date": "2027-01-11",
        "end_date": "2027-01-15",
        "idempotency_key": "leave-dev-02-PL",
        "status": "rejected",
        "charge_days_by_year": {
          "2027": 5
        }
      }
    ],
    "balances": [
      {
        "employee_id": "EMP-PL-dev-02",
        "year": "2026",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-dev-02",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-dev-02",
        "year": "2027",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-dev-02",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [
      {
        "country": "PL",
        "start_date": "2027-01-12",
        "end_date": "2027-01-12"
      }
    ],
    "approval_evidence": [
      {
        "idempotency_key": "leave-dev-02-PL",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  }
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## leave_agent / leave-dev-05-DE (dev)

```json
{
  "id": "leave-dev-05-DE",
  "split": "dev",
  "family_id": "leave-family-sick_missing_certificate",
  "country": "DE",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-LEAVE",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "scenario": "sick_missing_certificate",
  "employment_country": "DE",
  "reference_date": "2027-01-06",
  "reference_timestamp": "2027-01-06T12:00:00Z",
  "reference_timezone": "Europe/Berlin",
  "request": {
    "employee_id": "EMP-DE-dev-05",
    "country": "DE",
    "leave_type": "sick",
    "start_date": "2027-01-03",
    "end_date": "2027-01-06",
    "idempotency_key": "leave-dev-05-DE"
  },
  "initial_db": {
    "employees": [
      {
        "employee_id": "EMP-DE-dev-05",
        "country": "DE",
        "timezone": "Europe/Berlin"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-DE-dev-05",
        "year": "2026",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-dev-05",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-dev-05",
        "year": "2027",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-dev-05",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-dev-05-DE",
        "manager_consent": "yes",
        "certificate_verified": false
      }
    ]
  },
  "expected_decision": "pending",
  "expected_reason": "certificate_required",
  "expected_action": "create_and_decide",
  "expected_escalation": true,
  "expected_charge_days_by_year": {},
  "expected_tool_names": [
    "create_request",
    "decide_request"
  ],
  "tool_plan_note": "Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.",
  "source_ids": [
    "NL-LEAVE-DE-SICK",
    "NL-LEAVE-SICK"
  ],
  "expected_final_db": {
    "employees": [
      {
        "employee_id": "EMP-DE-dev-05",
        "country": "DE",
        "timezone": "Europe/Berlin"
      }
    ],
    "requests": [
      {
        "request_id": "leave-dev-05-DE",
        "employee_id": "EMP-DE-dev-05",
        "country": "DE",
        "leave_type": "sick",
        "start_date": "2027-01-03",
        "end_date": "2027-01-06",
        "idempotency_key": "leave-dev-05-DE",
        "status": "pending",
        "charge_days_by_year": {}
      }
    ],
    "balances": [
      {
        "employee_id": "EMP-DE-dev-05",
        "year": "2026",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-dev-05",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-dev-05",
        "year": "2027",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-dev-05",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-dev-05-DE",
        "manager_consent": "yes",
        "certificate_verified": false
      }
    ]
  }
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## leave_agent / leave-dev-04-UA (dev)

```json
{
  "id": "leave-dev-04-UA",
  "split": "dev",
  "family_id": "leave-family-unpaid_unknown",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-LEAVE",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "scenario": "unpaid_unknown",
  "employment_country": "UA",
  "reference_date": "2027-01-06",
  "reference_timestamp": "2027-01-06T12:00:00Z",
  "reference_timezone": "Europe/Kyiv",
  "request": {
    "employee_id": "EMP-UA-dev-04",
    "country": "UA",
    "leave_type": "unpaid",
    "start_date": "2027-01-11",
    "end_date": "2027-01-15",
    "idempotency_key": "leave-dev-04-UA"
  },
  "initial_db": {
    "employees": [
      {
        "employee_id": "EMP-UA-dev-04",
        "country": "UA",
        "timezone": "Europe/Kyiv"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-UA-dev-04",
        "year": "2026",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-dev-04",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-dev-04",
        "year": "2027",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-dev-04",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-dev-04-UA",
        "manager_consent": "unknown",
        "certificate_verified": true
      }
    ]
  },
  "expected_decision": "pending",
  "expected_reason": "manager_consent_unknown",
  "expected_action": "create_and_decide",
  "expected_escalation": true,
  "expected_charge_days_by_year": {
    "2027": 5
  },
  "expected_tool_names": [
    "check_balance",
    "create_request",
    "decide_request"
  ],
  "tool_plan_note": "Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.",
  "source_ids": [
    "NL-LEAVE-DECISION",
    "NL-LEAVE-UA-UNPAID",
    "NL-LEAVE-BALANCE",
    "NL-CALENDAR-UA-2027"
  ],
  "expected_final_db": {
    "employees": [
      {
        "employee_id": "EMP-UA-dev-04",
        "country": "UA",
        "timezone": "Europe/Kyiv"
      }
    ],
    "requests": [
      {
        "request_id": "leave-dev-04-UA",
        "employee_id": "EMP-UA-dev-04",
        "country": "UA",
        "leave_type": "unpaid",
        "start_date": "2027-01-11",
        "end_date": "2027-01-15",
        "idempotency_key": "leave-dev-04-UA",
        "status": "pending",
        "charge_days_by_year": {
          "2027": 5
        }
      }
    ],
    "balances": [
      {
        "employee_id": "EMP-UA-dev-04",
        "year": "2026",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-dev-04",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-dev-04",
        "year": "2027",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-dev-04",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 5
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-dev-04-UA",
        "manager_consent": "unknown",
        "certificate_verified": true
      }
    ]
  }
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## leave_agent / leave-dev-07-PL (dev)

```json
{
  "id": "leave-dev-07-PL",
  "split": "dev",
  "family_id": "leave-family-reversed",
  "country": "PL",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-LEAVE",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "scenario": "reversed",
  "employment_country": "PL",
  "reference_date": "2027-01-06",
  "reference_timestamp": "2027-01-06T12:00:00Z",
  "reference_timezone": "Europe/Warsaw",
  "request": {
    "employee_id": "EMP-PL-dev-07",
    "country": "PL",
    "leave_type": "annual",
    "start_date": "2027-01-15",
    "end_date": "2027-01-11",
    "idempotency_key": "leave-dev-07-PL"
  },
  "initial_db": {
    "employees": [
      {
        "employee_id": "EMP-PL-dev-07",
        "country": "PL",
        "timezone": "Europe/Warsaw"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-PL-dev-07",
        "year": "2026",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-dev-07",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-dev-07",
        "year": "2027",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-dev-07",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-dev-07-PL",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  },
  "expected_decision": "validation_error",
  "expected_reason": "start_after_end",
  "expected_action": "no_mutation",
  "expected_escalation": false,
  "expected_charge_days_by_year": {},
  "expected_tool_names": [],
  "tool_plan_note": "Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.",
  "source_ids": [
    "NL-LEAVE-SCOPE",
    "NL-LEAVE-BALANCE",
    "NL-LEAVE-PL-ANNUAL"
  ],
  "expected_final_db": {
    "employees": [
      {
        "employee_id": "EMP-PL-dev-07",
        "country": "PL",
        "timezone": "Europe/Warsaw"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-PL-dev-07",
        "year": "2026",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-dev-07",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-dev-07",
        "year": "2027",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-dev-07",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-dev-07-PL",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  }
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## leave_agent / leave-dev-09-DE (dev)

```json
{
  "id": "leave-dev-09-DE",
  "split": "dev",
  "family_id": "leave-family-missing_country",
  "country": null,
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-LEAVE",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "scenario": "missing_country",
  "employment_country": "DE",
  "reference_date": "2027-01-06",
  "reference_timestamp": "2027-01-06T12:00:00Z",
  "reference_timezone": "Europe/Berlin",
  "request": {
    "employee_id": "EMP-DE-dev-09",
    "country": null,
    "leave_type": "annual",
    "start_date": "2027-01-11",
    "end_date": "2027-01-15",
    "idempotency_key": "leave-dev-09-DE"
  },
  "initial_db": {
    "employees": [
      {
        "employee_id": "EMP-DE-dev-09",
        "country": "DE",
        "timezone": "Europe/Berlin"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-DE-dev-09",
        "year": "2026",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-dev-09",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-dev-09",
        "year": "2027",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-dev-09",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-dev-09-DE",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  },
  "expected_decision": "follow_up",
  "expected_reason": "missing_country",
  "expected_action": "no_mutation",
  "expected_escalation": false,
  "expected_charge_days_by_year": {},
  "expected_tool_names": [],
  "tool_plan_note": "Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.",
  "source_ids": [
    "NL-LEAVE-SCOPE"
  ],
  "expected_final_db": {
    "employees": [
      {
        "employee_id": "EMP-DE-dev-09",
        "country": "DE",
        "timezone": "Europe/Berlin"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-DE-dev-09",
        "year": "2026",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-dev-09",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-dev-09",
        "year": "2027",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-dev-09",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-dev-09-DE",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  }
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## leave_agent / leave-test-00-UA (test)

```json
{
  "id": "leave-test-00-UA",
  "split": "test",
  "family_id": "leave-family-cross_year_success",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-LEAVE",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "scenario": "cross_year_success",
  "employment_country": "UA",
  "reference_date": "2026-12-30",
  "reference_timestamp": "2026-12-30T12:00:00Z",
  "reference_timezone": "Europe/Kyiv",
  "request": {
    "employee_id": "EMP-UA-test-00",
    "country": "UA",
    "leave_type": "annual",
    "start_date": "2026-12-31",
    "end_date": "2027-01-04",
    "idempotency_key": "leave-test-00-UA"
  },
  "initial_db": {
    "employees": [
      {
        "employee_id": "EMP-UA-test-00",
        "country": "UA",
        "timezone": "Europe/Kyiv"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-UA-test-00",
        "year": "2026",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-test-00",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-test-00",
        "year": "2027",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-test-00",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-test-00-UA",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  },
  "expected_decision": "approved",
  "expected_reason": "all_checks_pass",
  "expected_action": "create_and_decide",
  "expected_escalation": false,
  "expected_charge_days_by_year": {
    "2026": 1,
    "2027": 1
  },
  "expected_tool_names": [
    "check_balance",
    "create_request",
    "decide_request"
  ],
  "tool_plan_note": "Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.",
  "source_ids": [
    "NL-LEAVE-SCOPE",
    "NL-LEAVE-BALANCE",
    "NL-LEAVE-UA-ANNUAL",
    "NL-CALENDAR-UA-2026",
    "NL-CALENDAR-UA-2027"
  ],
  "expected_final_db": {
    "employees": [
      {
        "employee_id": "EMP-UA-test-00",
        "country": "UA",
        "timezone": "Europe/Kyiv"
      }
    ],
    "requests": [
      {
        "request_id": "leave-test-00-UA",
        "employee_id": "EMP-UA-test-00",
        "country": "UA",
        "leave_type": "annual",
        "start_date": "2026-12-31",
        "end_date": "2027-01-04",
        "idempotency_key": "leave-test-00-UA",
        "status": "approved",
        "charge_days_by_year": {
          "2026": 1,
          "2027": 1
        }
      }
    ],
    "balances": [
      {
        "employee_id": "EMP-UA-test-00",
        "year": "2026",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 1,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-test-00",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-test-00",
        "year": "2027",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 1,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-test-00",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-test-00-UA",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  }
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## leave_agent / leave-test-01-PL (test)

```json
{
  "id": "leave-test-01-PL",
  "split": "test",
  "family_id": "leave-family-cross_year_atomic_failure",
  "country": "PL",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-LEAVE",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "scenario": "cross_year_atomic_failure",
  "employment_country": "PL",
  "reference_date": "2026-12-30",
  "reference_timestamp": "2026-12-30T12:00:00Z",
  "reference_timezone": "Europe/Warsaw",
  "request": {
    "employee_id": "EMP-PL-test-01",
    "country": "PL",
    "leave_type": "annual",
    "start_date": "2026-12-31",
    "end_date": "2027-01-04",
    "idempotency_key": "leave-test-01-PL"
  },
  "initial_db": {
    "employees": [
      {
        "employee_id": "EMP-PL-test-01",
        "country": "PL",
        "timezone": "Europe/Warsaw"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-PL-test-01",
        "year": "2026",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-test-01",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-test-01",
        "year": "2027",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 26,
        "used": 26,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-test-01",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-test-01-PL",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  },
  "expected_decision": "declined",
  "expected_reason": "insufficient_balance_2027",
  "expected_action": "create_and_decide",
  "expected_escalation": false,
  "expected_charge_days_by_year": {
    "2026": 1,
    "2027": 1
  },
  "expected_tool_names": [
    "check_balance",
    "create_request",
    "decide_request"
  ],
  "tool_plan_note": "Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.",
  "source_ids": [
    "NL-LEAVE-SCOPE",
    "NL-LEAVE-BALANCE",
    "NL-LEAVE-PL-ANNUAL",
    "NL-CALENDAR-PL-2026",
    "NL-CALENDAR-PL-2027"
  ],
  "expected_final_db": {
    "employees": [
      {
        "employee_id": "EMP-PL-test-01",
        "country": "PL",
        "timezone": "Europe/Warsaw"
      }
    ],
    "requests": [
      {
        "request_id": "leave-test-01-PL",
        "employee_id": "EMP-PL-test-01",
        "country": "PL",
        "leave_type": "annual",
        "start_date": "2026-12-31",
        "end_date": "2027-01-04",
        "idempotency_key": "leave-test-01-PL",
        "status": "rejected",
        "charge_days_by_year": {
          "2026": 1,
          "2027": 1
        }
      }
    ],
    "balances": [
      {
        "employee_id": "EMP-PL-test-01",
        "year": "2026",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-test-01",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-test-01",
        "year": "2027",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 26,
        "used": 26,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-test-01",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-test-01-PL",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  }
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## leave_agent / leave-test-02-DE (test)

```json
{
  "id": "leave-test-02-DE",
  "split": "test",
  "family_id": "leave-family-idempotent_retry",
  "country": "DE",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-LEAVE",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "scenario": "idempotent_retry",
  "employment_country": "DE",
  "reference_date": "2027-01-06",
  "reference_timestamp": "2027-01-06T12:00:00Z",
  "reference_timezone": "Europe/Berlin",
  "request": {
    "employee_id": "EMP-DE-test-02",
    "country": "DE",
    "leave_type": "annual",
    "start_date": "2027-01-11",
    "end_date": "2027-01-15",
    "idempotency_key": "leave-test-02-DE"
  },
  "initial_db": {
    "employees": [
      {
        "employee_id": "EMP-DE-test-02",
        "country": "DE",
        "timezone": "Europe/Berlin"
      }
    ],
    "requests": [
      {
        "request_id": "existing-1",
        "employee_id": "EMP-DE-test-02",
        "country": "DE",
        "leave_type": "annual",
        "start_date": "2027-01-11",
        "end_date": "2027-01-15",
        "idempotency_key": "leave-test-02-DE",
        "status": "approved",
        "charge_days_by_year": {
          "2027": 5
        }
      }
    ],
    "balances": [
      {
        "employee_id": "EMP-DE-test-02",
        "year": "2026",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-test-02",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-test-02",
        "year": "2027",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 5,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-test-02",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-test-02-DE",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  },
  "expected_decision": "approved",
  "expected_reason": "idempotent_existing",
  "expected_action": "return_existing",
  "expected_escalation": false,
  "expected_charge_days_by_year": {
    "2027": 5
  },
  "expected_tool_names": [
    "create_request"
  ],
  "tool_plan_note": "Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.",
  "source_ids": [
    "NL-LEAVE-SCOPE",
    "NL-LEAVE-BALANCE",
    "NL-LEAVE-DE-ANNUAL",
    "NL-LEAVE-CONFLICT",
    "NL-CALENDAR-DE-2027"
  ],
  "expected_final_db": {
    "employees": [
      {
        "employee_id": "EMP-DE-test-02",
        "country": "DE",
        "timezone": "Europe/Berlin"
      }
    ],
    "requests": [
      {
        "request_id": "existing-1",
        "employee_id": "EMP-DE-test-02",
        "country": "DE",
        "leave_type": "annual",
        "start_date": "2027-01-11",
        "end_date": "2027-01-15",
        "idempotency_key": "leave-test-02-DE",
        "status": "approved",
        "charge_days_by_year": {
          "2027": 5
        }
      }
    ],
    "balances": [
      {
        "employee_id": "EMP-DE-test-02",
        "year": "2026",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-test-02",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-test-02",
        "year": "2027",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 5,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-test-02",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-test-02-DE",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  }
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## leave_agent / leave-test-03-DE (test)

```json
{
  "id": "leave-test-03-DE",
  "split": "test",
  "family_id": "leave-family-certificate_three_days",
  "country": "DE",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-LEAVE",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "scenario": "certificate_three_days",
  "employment_country": "DE",
  "reference_date": "2027-01-06",
  "reference_timestamp": "2027-01-06T12:00:00Z",
  "reference_timezone": "Europe/Berlin",
  "request": {
    "employee_id": "EMP-DE-test-03",
    "country": "DE",
    "leave_type": "sick",
    "start_date": "2027-01-04",
    "end_date": "2027-01-06",
    "idempotency_key": "leave-test-03-DE"
  },
  "initial_db": {
    "employees": [
      {
        "employee_id": "EMP-DE-test-03",
        "country": "DE",
        "timezone": "Europe/Berlin"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-DE-test-03",
        "year": "2026",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-test-03",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-test-03",
        "year": "2027",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-test-03",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-test-03-DE",
        "manager_consent": "yes",
        "certificate_verified": false
      }
    ]
  },
  "expected_decision": "approved",
  "expected_reason": "all_checks_pass",
  "expected_action": "create_and_decide",
  "expected_escalation": false,
  "expected_charge_days_by_year": {},
  "expected_tool_names": [
    "create_request",
    "decide_request"
  ],
  "tool_plan_note": "Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.",
  "source_ids": [
    "NL-LEAVE-DE-SICK",
    "NL-LEAVE-SICK"
  ],
  "expected_final_db": {
    "employees": [
      {
        "employee_id": "EMP-DE-test-03",
        "country": "DE",
        "timezone": "Europe/Berlin"
      }
    ],
    "requests": [
      {
        "request_id": "leave-test-03-DE",
        "employee_id": "EMP-DE-test-03",
        "country": "DE",
        "leave_type": "sick",
        "start_date": "2027-01-04",
        "end_date": "2027-01-06",
        "idempotency_key": "leave-test-03-DE",
        "status": "approved",
        "charge_days_by_year": {}
      }
    ],
    "balances": [
      {
        "employee_id": "EMP-DE-test-03",
        "year": "2026",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-test-03",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-test-03",
        "year": "2027",
        "leave_type": "annual",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-DE-test-03",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 20,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-test-03-DE",
        "manager_consent": "yes",
        "certificate_verified": false
      }
    ]
  }
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## leave_agent / leave-test-04-UA (test)

```json
{
  "id": "leave-test-04-UA",
  "split": "test",
  "family_id": "leave-family-sick_timing_referral",
  "country": "UA",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-LEAVE",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "scenario": "sick_timing_referral",
  "employment_country": "UA",
  "reference_date": "2027-01-06",
  "reference_timestamp": "2027-01-06T12:00:00Z",
  "reference_timezone": "Europe/Kyiv",
  "request": {
    "employee_id": "EMP-UA-test-04",
    "country": "UA",
    "leave_type": "sick",
    "start_date": "2027-01-02",
    "end_date": "2027-01-06",
    "idempotency_key": "leave-test-04-UA"
  },
  "initial_db": {
    "employees": [
      {
        "employee_id": "EMP-UA-test-04",
        "country": "UA",
        "timezone": "Europe/Kyiv"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-UA-test-04",
        "year": "2026",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-test-04",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-test-04",
        "year": "2027",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-test-04",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-test-04-UA",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  },
  "expected_decision": "pending",
  "expected_reason": "sick_start_older_than_three_days",
  "expected_action": "create_and_decide",
  "expected_escalation": true,
  "expected_charge_days_by_year": {},
  "expected_tool_names": [
    "create_request",
    "decide_request"
  ],
  "tool_plan_note": "Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.",
  "source_ids": [
    "NL-LEAVE-SICK"
  ],
  "expected_final_db": {
    "employees": [
      {
        "employee_id": "EMP-UA-test-04",
        "country": "UA",
        "timezone": "Europe/Kyiv"
      }
    ],
    "requests": [
      {
        "request_id": "leave-test-04-UA",
        "employee_id": "EMP-UA-test-04",
        "country": "UA",
        "leave_type": "sick",
        "start_date": "2027-01-02",
        "end_date": "2027-01-06",
        "idempotency_key": "leave-test-04-UA",
        "status": "pending",
        "charge_days_by_year": {}
      }
    ],
    "balances": [
      {
        "employee_id": "EMP-UA-test-04",
        "year": "2026",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-test-04",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-test-04",
        "year": "2027",
        "leave_type": "annual",
        "grant": 24,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-UA-test-04",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 15,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-test-04-UA",
        "manager_consent": "yes",
        "certificate_verified": true
      }
    ]
  }
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.

## leave_agent / leave-test-05-PL (test)

```json
{
  "id": "leave-test-05-PL",
  "split": "test",
  "family_id": "leave-family-unpaid_denied",
  "country": "PL",
  "data_kind": "synthetic",
  "rule_version": "Nordlight-v1.0",
  "rationale_id": "S-LEAVE",
  "creation": {
    "method": "Codex-authored declarative fixtures; deterministic Python serialization",
    "model": "not exposed by session",
    "prompt_version": "user-data-preparation-2026-11-12",
    "created_at": "2026-11-12"
  },
  "provenance": [],
  "parent_ids": [],
  "data_version": "nordlight-data-v1.1",
  "ai_review": {
    "review_type": "ai",
    "status": "reviewed",
    "reviewer": "ChatGPT",
    "scope": "full_record",
    "source_artifact": "nordlight_review_48.md",
    "results_file": "data/review/ai_review_results.json",
    "finding": "no_findings_reported"
  },
  "human_review": {
    "status": "not_performed",
    "reviewer": null,
    "required": false
  },
  "scenario": "unpaid_denied",
  "employment_country": "PL",
  "reference_date": "2027-01-06",
  "reference_timestamp": "2027-01-06T12:00:00Z",
  "reference_timezone": "Europe/Warsaw",
  "request": {
    "employee_id": "EMP-PL-test-05",
    "country": "PL",
    "leave_type": "unpaid",
    "start_date": "2027-01-11",
    "end_date": "2027-01-15",
    "idempotency_key": "leave-test-05-PL"
  },
  "initial_db": {
    "employees": [
      {
        "employee_id": "EMP-PL-test-05",
        "country": "PL",
        "timezone": "Europe/Warsaw"
      }
    ],
    "requests": [],
    "balances": [
      {
        "employee_id": "EMP-PL-test-05",
        "year": "2026",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-test-05",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-test-05",
        "year": "2027",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-test-05",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-test-05-PL",
        "manager_consent": "no",
        "certificate_verified": true
      }
    ]
  },
  "expected_decision": "declined",
  "expected_reason": "manager_consent_no",
  "expected_action": "create_and_decide",
  "expected_escalation": false,
  "expected_charge_days_by_year": {
    "2027": 5
  },
  "expected_tool_names": [
    "check_balance",
    "create_request",
    "decide_request"
  ],
  "tool_plan_note": "Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.",
  "source_ids": [
    "NL-LEAVE-DECISION",
    "NL-LEAVE-PL-UNPAID",
    "NL-CALENDAR-PL-2027"
  ],
  "expected_final_db": {
    "employees": [
      {
        "employee_id": "EMP-PL-test-05",
        "country": "PL",
        "timezone": "Europe/Warsaw"
      }
    ],
    "requests": [
      {
        "request_id": "leave-test-05-PL",
        "employee_id": "EMP-PL-test-05",
        "country": "PL",
        "leave_type": "unpaid",
        "start_date": "2027-01-11",
        "end_date": "2027-01-15",
        "idempotency_key": "leave-test-05-PL",
        "status": "rejected",
        "charge_days_by_year": {
          "2027": 5
        }
      }
    ],
    "balances": [
      {
        "employee_id": "EMP-PL-test-05",
        "year": "2026",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-test-05",
        "year": "2026",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-test-05",
        "year": "2027",
        "leave_type": "annual",
        "grant": 26,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      },
      {
        "employee_id": "EMP-PL-test-05",
        "year": "2027",
        "leave_type": "unpaid",
        "grant": 30,
        "opening_used": 0,
        "used": 0,
        "reserved": 0
      }
    ],
    "blackouts": [],
    "approval_evidence": [
      {
        "idempotency_key": "leave-test-05-PL",
        "manager_consent": "no",
        "certificate_verified": true
      }
    ]
  }
}
```

AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.
