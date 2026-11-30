# Data preparation — Nordlight v1.0

Status: prepared and automatically validated; auxiliary ChatGPT AI-review recorded.
Human review was **not performed** and is **not required** under the current user decision. This records the pre-Modeling preparation snapshot; the subsequent instruction authorizes
architecture, the shared client, intent_classifier/slot_extractor, CLI and dev evaluation. All policy rules and people/DB fixtures are fictional. The user authorized this
scope on 2026-11-12. Full authorization and pre-generation rationale: docs/crisp-dm.md §3.

## Artifacts

- `data/policies/leave.md`: all approved country-specific leave rules and decision ordering.
- `data/policies/calendars.md`: six company country/year calendars, no statutory-law claims.
- `data/policies/onboarding.md`, `benefits.md`, `remote_work.md`, `expenses.md`, `training.md`.
- `data/policies/source_catalog.json`: 31 stable section IDs, text and country/provenance.
- `data/calendars/company_holidays.json`: six static calendars, four holidays each (24 dates).
- `data/eval/{intent_classifier,slot_extractor,shared_qa,leave_agent}/{dev,test}.jsonl`.
- `data/eval/README.md` and `dataset_manifest.json`: schemas, conventions and future reuse.
- `scripts/prepare_data.py`: deterministic authoring from declared cases and pinned sources.
- `scripts/validate_prepared_data.py`, `data/validation/report.json`: data-only audit.
- `data/review/README.md`, `sample_20_percent.json`, `review_decisions.jsonl`: AI-review sample and imported results.

| Dataset | Dev | Test | Adapted | Synthetic | Composition |
|---|---:|---:|---:|---:|---|
| intent_classifier | 30 | 30 | 20 | 40 | 20 per intent, 10 per intent per split |
| slot_extractor | 30 | 30 | 12 | 48 | context/reference dates, missing and ambiguous fields, invalid dates |
| shared_qa | 30 | 30 | 0 | 60 | 40 answerable, 10 partial, 10 unanswerable; 20/5/5 per split |
| leave_agent | 30 | 30 | 0 | 60 | initial/final DB, decisions, reservations and citations |
| Total | 120 | 120 | 32 | 208 | 240 records; auxiliary AI-review sample 48 (20%) |

Adapted intents: 12 CLINC + 8 HR-MultiWOZ utterances. Adapted slots: 4 CLINC + 8 HR
utterances (shared parents and split assignments). Six synthetic slot derivatives retain
HR provenance and explicitly mark inserted country/employee/date fields as synthetic.
No external policy answers are reused as Nordlight facts. The pinned upstream licenses,
notices and hashes are retained in data/external; the source artifact caveats remain in the log.

## Newly authored non-leave conditions

These company-wide rules apply equally in UA/PL/DE. They were authorized as simple fictional
terms; they do not amend the approved leave entitlements or create new leave types.

| Topic | Conditions and limits |
|---|---|
| Onboarding | Buddy on first working day; orientation within 5 working days; checklist within 10; laptop delivery scheduled by first working day; delays to HR |
| Benefits | Wellness EUR 240/year, receipt, no carryover; internet EUR 25/month against receipt |
| Remote/equipment | Domestic remote work allowed; international work to HR; laptop + one monitor; desk equipment EUR 300 every 24 months with prior HR approval and receipt |
| Expenses | Receipt and prior manager approval; submit within 30 calendar days; Finance review within 10 working days (not guaranteed payment date); business meals EUR 35/person/day; no alcohol |
| Training | EUR 600/year and 16 working hours/year, prior manager approval, no budget carryover; training is work activity, not leave; requests to HR |

Fictional company holiday dates repeat the following month/day choices in both 2026 and
2027: UA 01-01, 05-08, 08-24, 12-25; PL 01-01, 05-04, 11-11, 12-25; DE 01-01, 05-01,
10-05, 12-25. These are deliberately **not** complete national holiday calendars. There are
no substitute days or regional exceptions. Unknown country/year requires clarification/HR.

## Deliberate evidence gaps

No invented answers for: salary replacement during sickness; payroll/tax calculations;
benefit tax deductions; pension consequences of unpaid leave; parental/study/other additional
leave entitlements; termination notice/payout/severance; probation terms; promotions; stock
options; dental/long-term disability coverage; international relocation allowances; training
vendor whitelist; equipment damage liability; currency conversion; expense appeals; exact
claim payment or replacement-shipping guarantees. HR questions about these gaps escalate.
Requests to create leave still support only annual/sick/unpaid. Personal unsupported PTO
balance/status/used operations remain policy_question + HR under the approved interim routing.

## Automatic checks and limits

The stored report is the authoritative current result. Checks cover 240 records, eight
30-record splits, class/answerability balance, unique IDs, full-input exact duplicate checks,
family/parent/text split isolation, adapted text fidelity and source hashes, references to
all 31 sources, country-aware citations, QA numeric grounding and evidence quotations,
slot schema/visible country evidence/date validity, company-calendar consistency, and
independent leave-fixture accounting assertions against the approved rules.

Leave coverage includes: exact remaining balance on intervals containing a company holiday;
insufficient balance; weekday blackout and nonworking blackout; pending/approved overlaps;
rejected/cancelled overlap; adjacency; sick overlap; missing certificates (DE 4-day boundary);
DE 3-day exemption; 3-day retro boundary, older and future sickness; unpaid yes/no/unknown;
hard unpaid limit decline over unknown consent; reversed/zero-workday/holiday-only intervals;
missing or conflicting country; cross-year success/atomic failure; idempotent retry and past start.

This is data validation, not component performance. No accuracy/F1/retrieval/judge metrics
are reported. Exact/group isolation does not prove the absence of every semantic paraphrase.
Numeric grounding and quotes cannot prove full QA faithfulness. Gold intent/slot meaning,
source support and approval outcomes may still contain errors. Auxiliary AI-review may miss
errors and does not guarantee correctness of gold; no human review was performed. The 60 examples
per dataset are a compact starting benchmark, not comprehensive production coverage.

## AI-review, corrections and readiness

The user replaced mandatory 20% human data review with auxiliary AI-review + automatic
checks. The supplied root `nordlight_review_48.md` is retained unchanged as results and
correction evidence, not as governing instructions. Its reviewer is ChatGPT, not the user.
The imported evidence is `data/review/ai_review_results.json`, including source SHA-256.
48 records received full-record AI review, 12 per dataset; all ten partial-QA annotations
received targeted review, with two overlapping the full sample (56 distinct records in
combined scope, not 58 or 240 fully reviewed records).

One systematic defect was corrected in ten partial QA cases, qa-dev-20…24 and qa-test-20…24:
unsupported_parts now contains only the unsupported subquestion. The authoring template,
JSONL and two affected full-sample snapshots/README entries agree. Gold answers, source ids,
answerability, escalation, splits and all other gold labels are unchanged. Data version is
nordlight-data-v1.1; company rules are still Nordlight v1.0. This is a pre-evaluation
annotation correction, not adaptation to model outputs.

The automatic validator checks nonempty partial annotations, rejects a full mixed question,
checks supplied corrections, and checks AI scope/source integrity and absence of false human
attribution. The current report is `data/validation/report.json`: passed, zero errors on
240 records. No component metrics were produced. The existing sample remains in
`data/review/README.md`; it is not an outstanding human-review task. No user reviewer or
human approvals have been recorded; human_review.status=not_performed, required=false.

Readiness: the authorized Data preparation scope is complete under the revised review
requirement, with a 240-record versioned benchmark and passing automatic checks. AI can miss
errors and its review cannot guarantee gold correctness. The sample is purposive and has
repeated country variants, mostly policy intents, weather-only OOS examples and no
HR-MultiWOZ intent examples. Full semantic correctness of all 240 is not established;
URLs/licenses were not independently rechecked online during the supplied AI review.
The subsequent instruction authorizes that narrow Modeling scope; see docs/architecture.md,
docs/crisp-dm.md sections 4–5 and docs/eval_report.md for current implementation/results.
