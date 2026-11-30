# Prepared evaluation data — automatic audit passed; auxiliary AI-review recorded

These are FICTIONAL Nordlight v1.0 fixtures and adapted external utterances, not real
employee records. This records prepared data contracts. Subsequent authorization covers Modeling and
dev evaluation for intent_classifier/slot_extractor and, from 2026-11-13, retriever; components4–5 are subsequently authorized for shared_qa dev.
English text; Python tooling uses only the standard library and is compatible with 3.11.

| Dataset | Files | Count | Intended component |
|---|---|---:|---|
| Intents | `intent_classifier/dev.jsonl`, `test.jsonl` | 30 + 30 | intent_classifier |
| Slots | `slot_extractor/dev.jsonl`, `test.jsonl` | 30 + 30 | slot_extractor |
| Shared QA | `shared_qa/dev.jsonl`, `test.jsonl` | 30 + 30 | retriever, answer_generator, escalation_router |
| Leave scenarios | `leave_agent/dev.jsonl`, `test.jsonl` | 30 + 30 | leave_agent |

`dataset_manifest.json` defines the component mapping. Future write-eval must read these
files without regenerating examples or changing gold to agree with outputs. Never merge
dev and test or tune on test. Group on family_id, external dialogue_id / original record
and internal parent_ids. The common policy corpus is available in both splits. Country
variants of authored templates stay together. 16 policy-intent inputs intentionally reuse
same-split QA questions; 12 external inputs intentionally serve both intents and slots.
These are cross-task reuse, not duplicate records within a dataset. No shared input or
parent crosses dev/test. Grouping is explicit; semantic-paraphrase checks remain limited; AI may miss errors.

## Common schema and provenance

Each record has id, split, family_id, country (nullable), data_kind, rule_version,
rationale_id (for synthetic), creation, provenance, parent_ids, data_version, human_review, ai_review.
Dataset version: nordlight-data-v1.1; company rules remain Nordlight v1.0.
Human review is not_performed, reviewer=null, required=false. AI review has independent
status/reviewer/scope/source metadata; it is never human approval.
Adapted provenance records the commit URL, license, upstream origin, original split and
zero-based row locator, and HR dialogue/turn locator where applicable. External originals
remain in `data/external/`; LICENSE / NOTICE are preserved there. Synthetic derivatives
retain external parent locators and explicitly record invented fields. `model` metadata
is `not exposed by session`; no model name has been guessed. There were no API calls.

Intents: text + context, gold_intent. Policy information and unsupported personal PTO
operations are policy_question; request creation is leave_request. `expected_escalation`
is routing annotation, not an evaluated metric. Out-of-scope is distinct from unsupported HR.

Slots: text, preceding context only, reference_date, reference_timestamp, reference_timezone,
gold_slots (country, employee_id, leave_type, start_date, end_date), missing_fields,
ambiguous_fields, validation_errors, expected_action. Gold slots use only visible employee
evidence, not assistant suggestions or hidden future turns. IDs do not encode trusted
country evidence. A return-to-work date does not automatically become inclusive leave end.
Month/day without a year remains ambiguous. Invalid dates are null plus validation error;
reversed but individually valid dates remain extracted plus start_after_end error. Extracting
past/future dates does not itself approve a request. The external 2023 dialogue references
are preserved; those are extraction fixtures and do not authorize new 2023 leave requests.

QA: question, country, gold_answer, source_ids (section-level stable IDs), gold_evidence,
answerability, expected_action, expected_escalation. Partial answers must cite the supported
part and escalate the unsupported part. unsupported_parts lists only the unsupported
subquestions, never the full mixed question; all 10 partial QA annotations were corrected
from the supplied AI-review before any component evaluation. Unanswerable HR cases carry no fabricated supporting
source. The missing-country case asks a follow-up first (expected_escalation=false), rather
than immediately handing over to HR. It is unanswerable under its current context.
`candidate_source_ids` are evidence-test fixtures, not predictions or retrieval output.
`evidence_mode=full_corpus` allows normal retrieval and correction of a wrong-country
passage; `provided_only` deliberately restricts evidence to those candidates and tests
escalation when only the wrong country's passage is available. Exclude no-gold cases from
retrieval recall/MRR denominators; report their escalation separately in future evaluation.
The QA content is stored once; never make independent train/test copies per component.

Leave: request, employment_country, reference date/timezone, initial_db, expected_decision,
expected_reason, expected_action, expected_escalation, source_ids, expected tool names,
expected_charge_days_by_year and expected_final_db. These are declarative JSON DB fixtures,
not an implemented SQLite schema or a running leave agent. Snapshot tables are employees,
requests, balances, blackouts and trusted approval_evidence. balances opening_used is a
historical ledger amount outside the listed recent requests; used includes that opening
amount and active approved requests; reserved includes pending requests. Rejected/cancelled
requests charge nothing. Pending sick has no annual/unpaid reservations. Consent and
certificate flags are trusted DB fixture facts, never derived from the employee's assertion.
Scenario decisions use approved/pending/declined/follow_up/validation_error; persisted request
statuses use approved/pending/rejected. Validation and follow-up do not mutate DB. Retry
returns the original request unchanged. Tool names describe expected use of existing tools,
not a new API or implemented tool workflow. There are no added leave types.

## Reproduction and review

Run from the project root:

```sh
python3 scripts/prepare_data.py
python3 scripts/validate_prepared_data.py
```

The first command reproduces authored fixtures; it does not call a model. It refuses to run
when nonempty human review decisions exist, to protect review work. The second is a read-only
data audit apart from `data/validation/report.json`; it never evaluates system components.
Fixture assertions are separate from the authoring script's gold-decision declarations.
QA checks cover citations, country, evidence quotes and numeric grounding; they are not a
semantic truth judge. AI-review is supplementary and may miss semantic errors; it does not guarantee gold correctness.

Auxiliary AI-review replaces mandatory 20% human data review by user decision (2026-11-12).
`data/review/README.md` and `sample_20_percent.json` contain the same 48 selected records
with current corrected annotations. Source report: `nordlight_review_48.md` at project root,
reviewer ChatGPT. `ai_review_results.json` records its hash, full-review IDs and ten targeted
partial-QA findings (two overlap with the 48). This is imported evidence, not a claim that
this agent reran that external AI review. Entries outside that scope remain not_reviewed.
No human review was performed; the user is not a reviewer. The empty legacy
`review_decisions.jsonl` does not indicate a pending mandatory approval gate.

AI may miss errors. Neither its conclusions nor a passing automatic audit guarantee gold
correctness. The purposive sample is not representative (including no HR-MultiWOZ intent
cases); there is no claim of full semantic review of all 240. Architecture, components 1–5, shared LLM client/CLI and dev evaluation are authorized.
Test and leave agent/DB/UI remain outside this increment.
Retriever evaluation uses question+country only (plus candidates for provided_only),
with country supplied as QA input rather than obtained from a running slot extractor.
Full-corpus no-gold cases and provided-only cases are reported separately; neither
is silently mixed into the full-corpus recall/MRR denominator.

Generator/gate evaluation uses the same30 shared dev questions, including no-gold cases,
and the real frozen hybrid top3 (provided_only restricted to permitted candidates). Gold
answers/source IDs/answerability/actions are never component inputs. Judge alone may
use gold after inference. Existing retrieval errors remain visible. Slots-v1.1 API
evaluation is pending; no classifier/slots/retriever reevaluation is authorized here.


Leave-agent increment is now authorized. Reuse leave_agent/dev.jsonl only; never
regenerate fixtures. Each scenario gets its own isolated SQLite DB seeded from initial_db.
Agent sees six request fields,visible assertions,reference timestamp/timezone and input
validation; only tools access trusted DB facts. Expected decisions/tool names/charge
maps/final DB/source annotations remain evaluator-only. API accuracy denominator is30
only after all30 scenarios terminal; partial/API-unavailable aggregate metrics=null.
Native tool traces and full DB snapshots are retained; fixtures/unit tests are NOT agent
performance. Evaluate logical tool dependencies,not arbitrary ordering of independent reads.
