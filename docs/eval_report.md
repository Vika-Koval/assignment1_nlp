# RC1 — Evaluation execution completed; measurement limitations retained


<!-- RC1_HANDOVER_METRICS_BEGIN -->
## Підсумок RC1 для здачі

Виконання Evaluation завершене: **259/338 спроб**,257 відповідей,
2 збережені HTTP429;повторів для покращення результатів не було.

| Метрика | N test | Test | Ціль |
|---|---:|---|---|
| Classifier accuracy / macro-F1 |30|1.000 /1.000|macro-F1≥.90:виконано|
| Slots micro P/R/F1 |30|1.000000 /0.973451 /0.986547|F1≥.90:виконано|
| Hybrid Recall@3 / MRR |25|0.820 / 0.706667|Recall≥.85:не виконано|
| Draft/final correctness success |30|24/30 /22/30|≥.80:draft — виконано,final — не виконано|
| Unsupported HR recall |5 positive|5/5|≥.90:виконано на5 кейсах|
| Leave decision / reason |30|23/30 /15/30|decision≥.95:не виконано|

Judge coverage **29/30**;усі8 повних середніх draft/final залишено **null**.
Ціль faithfulness для всього набору не підтверджена. Router:action22/30,
TP/FP/FN/TN=10/6/0/14,P=0.625,R=1.000 (1API fallback). Leave:fullDB29/30,
charges29/30,corrected workflow20/30;legacy14/30 збережено окремо.

Відомі дефекти:retrieval misses;неповне покриття питань/зайва HR-ескалація;
дати й ambiguity;trusted request ID/guard та деталізація reason;пропущені
balance checks і country/DB conflict preflight;2 API failures. Малий адаптований/
синтетичний benchmark,AI-judge bias,немає human review;exclusion-label diagnostic
залишається зупиненим. Це ізольовані component scores,**не E2E accuracy**.
RC1 — локальний fictional/demo проєкт,**не production-ready**;Deployment не розпочато.
<!-- RC1_HANDOVER_METRICS_END -->

## Final Evaluation RC1 — execution completed; measurement limits retained

**Execution:**all planned test rows are terminal. The same checkpoint completed at
**259/338 model POST attempts** (257 received valid responses,2 retained HTTP429).
Last continuation used fresh .env key_10 and explicitly overwrote process environment;
official initial quota50,14 new POSTs;official final snapshot42 remaining. Quota
snapshots can lag;the actual dispatch ledger defines counts. No extra calls to spend
unused budget79. Controls8 reused unchanged;all245 earlier terminal attempts preserved.
No failed scenario/API attempt/model answer was regenerated. RC/test/runtime/amendment
hashes and original inference identity verified unchanged. No new Modeling iteration.

**Measurement completeness:**classifier/slots/retriever/router/leave denominators are
complete. QA has30 terminal cases but only**29/30 valid judge assessments**. qa-test-22
has a terminal gate HTTP429;its generator is saved,gate has no model answer,operational
safe escalation is recorded,and no judge assessment was fabricated or requested again.
All8 full-set judge means remain**null**. Exclusion-cause labels are a separately stopped
retriever diagnostic. Neither limitation prevents declaring the execution plan complete.

**Targets:**classifier,slots and the narrow unanswerable-HR router recall target passed;
retriever Recall,final-answer correctness success and leave decision accuracy failed.
Faithfulness target cannot be established for the full30 because judge coverage is29.
Completing Evaluation is not acceptance of every target or deployment readiness.

### Frozen versions and dev/test comparison

RC1 entrypoint app_v4_1.py;manifest config/runtime_manifest_v4_1.json. Runtime versions:
intent-v1.0,slots-v1.1,frozen hybrid,generator-v1.0,gate-v1.0,leave-agent-v1.1/current
SQLite tools. Rejected gate-v1.1 is historical only. Evaluator-v1.2 is not runtime.
Exact evaluated model nvidia/nemotron-3.5-super-vl:free,provider Nvidia,reasoningoff,
temperature0,max_tokens2048,timeout60,retries0,require_parameters=true,no fallbacks.
Separate component clients remain pinned;no global model substitution.

| Component / measure | Dev | Final test | Goal / assessment |
|---|---|---|---|
| intent-v1.0 accuracy / macro-F1 | N30:1.000 /1.000,valid30 | N30:1.000 /1.000,valid30 | macro-F1>=.90:met |
| slots-v1.1 micro P/R/F1 | N30:1.000/1.000/1.000,valid30 | N30:1.000/.973451/.986547,valid30 | F1>=.90:met |
| Frozen hybrid Recall@3 / MRR | eligibleN25:.960/.903333 | eligibleN25:**.820/.706667** | Recall>=.85:not met |
| Judge draft/final faithfulness mean | N30:4.933333/5.000000 | plannedN30,judged29:**null/null** | >=4.0:not assessable for full set |
| Draft correctness>=4 success | N30:28/30=.933333 | N30:24/30=.800000 | >=.80:met for draft |
| Final correctness>=4 success | N30:28/30=.933333 | N30:**22/30=.733333** | >=.80:not met for final |
| gate-v1.0 strict action match | N30:28/30=.933333 | N30:22/30=.733333 | diagnostic;no separate target |
| Router overall precision / recall | N30:1.000/.888889 | operationalN30:.625/1.000;valid-gateN29:.600/1.000 | full confusion below |
| Unsupported/unanswerable HR recall | positiveN4:4/4 | positiveN5:5/5=1.000 | >=.90:met on5 cases |
| leave-agent-v1.1 decision / reason | N30:29/30 each | N30:**23/30=.766667** /15/30=.500000 | decision>=.95:not met |
| Leave full5-table DB / per-year charges | N30:29/30 /30/30 | N30:29/30 /29/30 | separate from decision success |
| Leave workflow compliance | N30:27/30 (historical dev audit) | N30:20/30=.666667 (corrected audit-v1.2) | scoring version differs;no new dev rescore |

Historical Liquid classifier remains separate:N30accuracy.900,macro-F1.929546.
Dev/test are isolated component evaluations with supplied context/country/structured
requests according to dataset contracts. They are not a combined E2E benchmark.
No test tuning or comparison by replacing test failures with successful supplements.

### Classifier and slots — complete denominators

Classifier30/30 schema-valid,10 examples per class;no actual classification failures
to invent. Slots30/30 schema-valid;microTP110/FP0/FN3. Exact-value metrics exclude
null/null;wrong nonnull countsFP+FN;missing nonnull countsFN. Schema-missing keys would
be invalid,not equivalent to null. Diagnostic fields are evaluated separately.

| Slot field | Precision | Recall | F1 | TP/FP/FN |
|---|---:|---:|---:|---|
| country |1.000000|1.000000|1.000000|24/0/0|
| employee_id |1.000000|1.000000|1.000000|24/0/0|
| leave_type |1.000000|1.000000|1.000000|27/0/0|
| start_date |1.000000|1.000000|1.000000|21/0/0|
| end_date |1.000000|.823529|.903226|14/0/3|

Diagnostic mismatches,each N30:missing_fields3,ambiguous_fields6,validation_errors0,
expected_action1. Actual dates are lost in hr17/hr50/synthetic4-UA;missing information
is also over-labeled ambiguous. Per-example inputs,reference/context and actual
differences remain in slot_extractor.json;gold and prompts were not changed.

### Retrieval — complete numeric results,stopped diagnostic label tally

30 fixtures:29 full_corpus,1 provided_only. Full_corpus25 have nonempty gold source
IDs and enter Recall/MRR;4 full-corpus no-gold rows are excluded. Provided-only has
no gold IDs and denominator0;its evidence remains limited to permitted candidates
and country filtering. It is not mixed into full-corpus search scores.
Recall@3=mean(|goldIDs intersect top3|/|goldIDs|),N25. MRR=mean reciprocal first-gold
rank over the actual eligible ranking,N25. Ranks/scores/actual top3 were saved once;
no corpus/gold source repair. The exclusion-label defect conflates a wrong-country
provided-only case with a policy gap;cause-category tally remains stopped. Numeric
Recall/MRR do not depend on that label. Five actual retrieval failures are preserved
in retriever_failure_analysis.json;this is not authorization to tune search on test.

### Generator / frozen evaluator-v1.2 —29 judgments,30 outcomes

| Full-set mean dimension | Draft | Final | Valid judge coverage |
|---|---|---|---|
| Faithfulness |null|null|29/30|
| Citation attribution |null|null|29/30|
| Completeness |null|null|29/30|
| Correctness mean1–5 |null|null|29/30|

Rubric1–5,payload,prompt/model hashes and8 existing controls/criteria remain frozen.
Controls passed but are known regression checks,not independent validation. Missing
judgment is not assigned a fake numeric0 and is not dropped from the success-rate
N30 denominator. Correctness>=4 successes: draft24/30;final22/30. Full means cannot
be inferred from observed29 or from dev scores. Final quality is lower than draft
success under this fixed evaluator;this is measurement,not a system modification.

Judge limitations remain: same Nemotron model for generator/gate/judge,no human review,
known control exposure and semantic leniency/inconsistent explanations. qa-test-00
calls a retrieval miss a true corpus gap. qa-test-13 gives draft completeness5 despite
the manager-consent subquestion being omitted and supported by NL-LEAVE-SICK. Ratings
and explanations are retained,not repaired or rejudged. AI scores do not guarantee
correctness of gold,faithfulness or coverage.

### Router —deterministic actions and explicit API fallback

Action match=predicted_action==expected_action,22/30. Missing gate response counts
wrong even if safe fallback were to match;no LLM computes the match.

| Routing population | N | TP | FP | FN | TN | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|---:|
| Operational,including1 API failclosed fallback |30|10|6|0|14|.625|1.000|
| Valid model gate responses only |29|9|6|0|14|.600|1.000|

Unsupported/unanswerable HR positives5/5 recalled;the missing-country clarification
negative is excluded by contract. Those5 are valid gate responses;overall TP includes
the separately labelled API fallback. High recall does not erase6 false-positive HR
routes or8 strict action mismatches. Mechanical citation/quote/country checks are
not semantic entailment or question-coverage checks.

### Leave agent / DB —all30 terminal,failed cases retained

All30 test fixtures entered the native LLM branch;deterministic preflight branchN0
in this test workload.102 actual native model POSTs (101 responses +1HTTP429),under
6turn/scenario and overall180 native maximum.81 proposed tool calls:78 executed,
3 blocked;29 scenarios have proposals,1 has no proposal due infrastructure failure.
No-proposal argument quality is not applicable,not automatic success. Full decision
accuracy23/30;reason15/30;business5-table DB29/30;per-year calculation29/30. These
measure different behavior:correct DB does not mean a correct final response.

Corrected workflow-v1.2 gives20/30. The frozen raw Counter scorer still gives14/30;
that is legacy and is not the final workflow authority. Six cross-year cases cease
to have false extra-call violations;no agent behavior changed. Old audits/raw files
are retained. Corrected audit flags6 proposed-argument/contract issues:3 blocked
trusted-ID mismatches and3 unnecessary balance reads in expected-no-call country/DB
conflict scenarios. These3 reads use year2027,not an invalid calendar year;the flag
balance_year_not_required means a read was not required for that no-call contract.
Legacy scope-only argument count3 is retained separately. No audit rules changed now.

Actual failures,represented by5 concrete cases in final_error_analysis.json:

1. **leave-test-01-UA:**correct declined/DB,tool reason insufficient_balance versus
   gold insufficient_balance_2027. Same detail mismatch inPL/DE;strict scoring kept.
   Additional reason vocabulary mismatches:sick_start_outside_window versus
   sick_start_older_than_three_days (UA/PL),and insufficient_balance versus
   unpaid_limit_hard_decline_over_unknown_consent (all3). Tool-faithful copying is
   not hallucination;none of these8 exact mismatches is silently normalized.
2. **leave-test-02-UA:**trusted create_request returns existing-1;model proposes
   decide_request(existing-1),guard requires authorized idempotency_key and blocks.
   Same retained UA/PL failures and DE case. This is a contract mismatch,not an
   invented ID. No final answer;DB/charges unchanged as expected.
3. **leave-test-05-UA:**terminal HTTP429 before model/tool output. Expected rejected
   request row is absent,expected per-year calculation{"2027":5} versusactual{}.
   DB and charges fail as well as final decision/reason. Keep inN30;infrastructure
   failure,not a business-rule hallucination. Never rerun it within this experiment.
4. **leave-test-06-PL:**decision/DB correct but required check_balance omitted.
   Same workflow omission in05-DE and07-UA. All3 fail workflow despite correct DB.
5. **leave-test-09-UA:**trusted preflight did not catch request-country/DB conflict.
   create_request returns follow_up/conflicting_country;model continues balance and
   decide (request_not_created),then produces an unverified final. SamePL/DE failure.
   No business mutation,expected follow_up/no-call contract not met. No guard fix.

Final23 completed /7 failed scenarios:3 trusted-ID contract failures,3 country/DB
conflict failures,1 infrastructureHTTP429. No scenario excluded or regenerated.
All SQLite DBs,receipts,conversations and proposed/blocked/executed traces persist.
Ten workflow failures are3ID+3country-conflict+1infrastructure+3missing checks.

### Evidence-specific QA failures —semantic causes,not citation-ID existence

Up to5 representative actual pairs with questions,evidence,draft,gate and final answer
are in final_error_analysis.json:

- qa-test-00:UA unpaid limit;actual top3UA annual/BALANCE/TRAINING,unpaid source rank4.
  Safe HR refusal is faithful but incomplete;the gate cannot invent the missing limit.
- qa-test-05:DE New Year checking;actual DE annual/unpaid/TRAINING omitBALANCE(rank4).
  Published annual facts have citations but omit cross-year checking;gate misses the
  substantive coverage gap and saysanswer. Action match alone misses this defect.
- qa-test-06:nonworking-day UA unpaid request;actualBALANCE expressly gives validation
  error/no mutation. Gate accepts all3claims yet marks the answered question uncovered,
  causing unnecessary HR. Draft correctness5,final3 under the frozen judge.
- qa-test-13:PL sick balance/consent;actualSICK states both,no manager consent. Draft
  omits consent;gate treats it as unsupported and escalates. This is generation and
  coverage failure despite valid cited balance fact;judge draft5 is an evaluator limit.
- qa-test-12:sick timing. Semantically supported future-start fact has a quote ending
  period where actual text usessemicolon;strict substring check rejects that draft
  citation and triggers HR despite semantic verdictsupported. This is citation
  fidelity/strict matching behavior,not proof that an ID lookup checked entailment.

No unsupported fact passing is invented from observing high recall. Correct factual
content,correct citations,question coverage and routing remain distinct assessments.

### Versions,artifacts and release limits

Accepted history remains:classifier Nemotron configuration qualified on dev;slots-v1.1,
hybrid baseline,leave-v1.1 and runtime-v4.1 locally verified. gate-v1.1 remains rejected;
judge-v1.1 calibration_failed remains history;evaluator-v1.2 retains known limits.
Old Liquid/dev/supplemental/smoke outputs are not merged into this test experiment.
Version source archive/release_manifest and original protocol are unchanged. Original
protocol SHA3c54869b9ee1dda345858ac5e904e0056955e1e4d6cd829e0cb4fdfeac775032.

Final authority:evals/results/final_test_rc1_2026-11-14/final_summary_workflow_v1_2.json,
final_metric_validity.json,final_error_analysis.json,final_integrity_audit.json and
workflow_audit_v1_2/audit.json. Original summary.json/leave_agent.json preserve the
legacy workflow scorer;do not mistake its14/30 for corrected20/30. Readiness-v1 and
workflow-v1.2 amendments have separate provenance and never changed runtime.
Latest continuation:continuations/20261114T180528Z (state_before,preflight,outcome).
Full per-example outputs/raw API ledgers,ranked sources and30isolated DBs persist.

Small N30/eligible25,adapted/synthetic data and template families limit generalization.
Auxiliary data AI-review/automatic checks are not human review;none was performed.
Fictional policies/calendars are not legal advice. UI/demo DB are separate from test
DBs. Real API smoke was onv4;v4.1 has local nativeResume/AppTest,not a separate API smoke.
Do not sum component scores into E2E accuracy. No publication or real HR messages.
Evaluation execution isclosed with measurement gaps and unmet targets;Deployment
is not started and no new Modeling/fix iteration is authorized or begun.

## Historical continuation snapshot — RC1 at 245/338 POSTs (Evaluation in progress)

Same checkpoint continued on current active .env key_9, fresh reads, no inherited
key override;process environment explicitly set to the freshly read .env key. Initial official quota {"used": 0, "limit": 50, "remaining": 50}, final quota
{"used": 50, "limit": 50, "remaining": 0}. Added53 POSTs; total243 valid responses
and2 terminal API failures.
Stop reason:quota_unknown_or_zero;no wait loop/key rotation/fallback/paid calls.
Official per-call quota snapshots may lag the actual dispatch count. All prior
192 terminal call records, controls8, inference identity,
previous terminal leave states and RC/test/amendment hashes verified unchanged.

| Component/version | Dev | Test | Target |
|---|---|---|---|
| intent-v1.0 / Nemotron | N30: accuracy1.000, macro-F1 1.000 | 29/30 terminal, 29 valid; full metrics null / partial | macro-F1 >=.90 |
| slots-v1.1 / Nemotron | N30: field P/R/F1 1.000 | 29/30 terminal, 29 valid; full metrics null / partial | field F1 >=.90 |
| Frozen hybrid retriever | eligibleN25: Recall.960 / MRR.903333 | eligible full_corpus N25: Recall@3 **.820**, MRR **.706667**; completed | Recall >=.85: **not met** |
| generator-v1.0 / judge-v1.2 | N30: draft/final faithfulness4.933333/5; correctness success28/30 both | 28/30 terminal, 27 judged; full metrics null / partial | faithfulness >=4; correctness success >=.80 |
| gate-v1.0 | N30: action28/30; TP8/FP0/FN1/TN21; unanswerable-positive recall4/4 | 28/30 valid gate outputs; full metrics null / partial | unanswerable-positive recall >=.90 |
| leave-agent-v1.1 | N30: decision/reason29/30; DB29/30; charges30/30; workflow27/30 | 28/30 terminal (23 completed,5 failed); full metrics null / partial | decision >=.95 |

Incomplete components retain null fullN30 scores; no successful-subset metric is
presented as a full test result. Their targets remain pending. Retriever target was
not achieved. QA supplied country/leave structured input are component contracts,
not upstream predictions or E2E evidence. Full_corpus29 fixtures/eligible25 and
provided_only1 fixture/no-gold denominator0 remain separate. Exclusion-cause tally
remains stopped as an evaluator label defect; Recall/MRR are unaffected.

### Corrected workflow audit and RC1 defects

Existing workflow-audit-v1.2 recounted saved traces with zero generations:
75 proposed /72 executed /3 blocked,
4 argument-violating proposals; 20
compliant among28 terminal scenarios. FullN30 workflow is
null. Original raw scorer/audits remain legacy and unchanged;
workflow_audit_v1_2/audit.json is authoritative for this corrected tally only.

1. **Trusted request_id contract mismatch:**two historical UA/PL failures remain
   unchanged;DE also exhibits the same conflict. create_request returns trusted
   existing-1;guard accepts only the authorized idempotency_key for decide_request.
   Proposed existing-1 is not a fabricated ID. Failures/blocked proposals stay in
   strict scores;no guards/tools changes during test.
2. **Reason granularity/vocabulary:**insufficient_balance from trusted tool versus
   insufficient_balance_2027 reference, and sick_start_outside_window versus
   sick_start_older_than_three_days. Strict exact-match failures retained;do not
   label correct copying of tool reasons hallucination or normalize them silently.
3. **Model errors/preflight coverage:**leave-test-09-UA country/DB conflict is not
   caught by initial preflight (input_validation=null). create_request returns
   follow_up/conflicting_country;model continues check_balance then decide_request,
   which returns request_not_created;final is rejected as unverified_final. No DB
   mutation occurred,but expected follow_up/no-call contract fails. The new audit
   balance_year_not_required flag is an unnecessary read in a no-call scenario,
   not an invalid calendar year. Keep its raw tally unchanged.
   leave-test-05-DE, leave-test-06-PL and leave-test-07-UA omit required
   check_balance despite correct decisions/DB;this is workflow failure,not success.
   Slots may drop a visible end_date or label merely missing
   information ambiguous;generation/gate can publish supported facts without covering
   a substantive subquestion (e.g.qa-test-05). See saved actual error analysis.
4. **Retrieval misses:**unpaid and cross-year passages can miss top3. Safe refusal
   can be faithful yet incomplete;correct citation IDs do not establish complete
   semantic support. No insertion of gold sources or search tuning on test.
5. **Infrastructure/evaluator:**HTTP429 attempts are terminal and are never resent.
   Prior leave:leave-test-05-UA:0 is retained and finalized failed by frozen resume,
   including its missing expected DB mutation/charge in the final denominator.
   New terminal gate:qa-test-22 HTTP429 has no accepted gate answer;it will not be
   retried. Frozen resume must retain operational failclosed routing and missing
   judgment separately;judge full coverage cannot be fabricated. Any newly
   interrupted scenario is retained separately;running interrupted cases:[].
   Workflow multiplicity correction is evaluator-only;exclusion labels remain
   stopped. Judge-v1.2 bias/explanation inconsistencies remain frozen,not repaired.

Actual per-component failures (up to5 per component), sources, answers, proposed
calls/DB differences and strict reason mismatches are in
`evals/results/final_test_rc1_2026-11-14/continuations/20261114T173631Z/error_analysis.json`.
Same folder preserves state_before,preflight,outcome,progress and the current component
results with corrected workflow sidecar. Models/providers/prompts/runtime/guards/
tools/corpus/gold/test/thresholds unchanged. No new Modeling iteration.

Known limits:small adapted/synthetic datasets;auxiliary AI data review and same-model
judge, no human review;component-only metrics. v4 API smoke and v4.1 local native-Resume/
AppTest evidence remain separate. No representative E2E accuracy or deployment claim.
Resume/recount commands in README retain the same checkpoints and terminal attempts.

## Historical continuation snapshot — RC1 at 192/338 POSTs (Evaluation in progress)

Same checkpoint continued on current active .env key_1, fresh reads, no inherited
key override. Initial official quota {"used": 0, "limit": 50, "remaining": 50}, final quota
{"used": 52, "limit": 50, "remaining": 0}. Added55 POSTs; total190 valid responses
and2 terminal API failures.
Stop reason:http_429;no wait loop/key rotation/fallback/paid calls.
Official per-call quota snapshots may lag the actual dispatch count. All prior
137 terminal call records, controls8, inference identity,
previous terminal leave states and RC/test/amendment hashes verified unchanged.

| Component/version | Dev | Test | Target |
|---|---|---|---|
| intent-v1.0 / Nemotron | N30: accuracy1.000, macro-F1 1.000 | 23/30 terminal, 23 valid; full metrics null / partial | macro-F1 >=.90 |
| slots-v1.1 / Nemotron | N30: field P/R/F1 1.000 | 23/30 terminal, 23 valid; full metrics null / partial | field F1 >=.90 |
| Frozen hybrid retriever | eligibleN25: Recall.960 / MRR.903333 | eligible full_corpus N25: Recall@3 **.820**, MRR **.706667**; completed | Recall >=.85: **not met** |
| generator-v1.0 / judge-v1.2 | N30: draft/final faithfulness4.933333/5; correctness success28/30 both | 22/30 terminal, 22 judged; full metrics null / partial | faithfulness >=4; correctness success >=.80 |
| gate-v1.0 | N30: action28/30; TP8/FP0/FN1/TN21; unanswerable-positive recall4/4 | 22/30 valid gate outputs; full metrics null / partial | unanswerable-positive recall >=.90 |
| leave-agent-v1.1 | N30: decision/reason29/30; DB29/30; charges30/30; workflow27/30 | 22/30 terminal (18 completed,4 failed); full metrics null / partial | decision >=.95 |

Incomplete components retain null fullN30 scores; no successful-subset metric is
presented as a full test result. Their targets remain pending. Retriever target was
not achieved. QA supplied country/leave structured input are component contracts,
not upstream predictions or E2E evidence. Full_corpus29 fixtures/eligible25 and
provided_only1 fixture/no-gold denominator0 remain separate. Exclusion-cause tally
remains stopped as an evaluator label defect; Recall/MRR are unaffected.

### Corrected workflow audit and RC1 defects

Existing workflow-audit-v1.2 recounted saved traces with zero generations:
57 proposed /54 executed /3 blocked,
3 argument-violating proposals; 15
compliant among22 terminal scenarios. FullN30 workflow is
null. Original raw scorer/audits remain legacy and unchanged;
workflow_audit_v1_2/audit.json is authoritative for this corrected tally only.

1. **Trusted request_id contract mismatch:**two historical UA/PL failures remain
   unchanged;DE also exhibits the same conflict. create_request returns trusted
   existing-1;guard accepts only the authorized idempotency_key for decide_request.
   Proposed existing-1 is not a fabricated ID. Failures/blocked proposals stay in
   strict scores;no guards/tools changes during test.
2. **Reason granularity/vocabulary:**insufficient_balance from trusted tool versus
   insufficient_balance_2027 reference, and sick_start_outside_window versus
   sick_start_older_than_three_days. Strict exact-match failures retained;do not
   label correct copying of tool reasons hallucination or normalize them silently.
3. **Model errors:**leave-test-05-DE, leave-test-06-PL and leave-test-07-UA omit required
   check_balance despite correct decisions/DB;this is workflow failure,not success.
   Slots may drop a visible end_date or label merely missing
   information ambiguous;generation/gate can publish supported facts without covering
   a substantive subquestion (e.g.qa-test-05). See saved actual error analysis.
4. **Retrieval misses:**unpaid and cross-year passages can miss top3. Safe refusal
   can be faithful yet incomplete;correct citation IDs do not establish complete
   semantic support. No insertion of gold sources or search tuning on test.
5. **Infrastructure/evaluator:**HTTP429 attempts are terminal and are never resent.
   Prior leave:leave-test-05-UA:0 is retained and finalized failed by frozen resume,
   including its missing expected DB mutation/charge in the final denominator.
   New terminal gate:qa-test-22 HTTP429 has no accepted gate answer;it will not be
   retried. Frozen resume must retain operational failclosed routing and missing
   judgment separately;judge full coverage cannot be fabricated. Any newly
   interrupted scenario is retained separately;running interrupted cases:[].
   Workflow multiplicity correction is evaluator-only;exclusion labels remain
   stopped. Judge-v1.2 bias/explanation inconsistencies remain frozen,not repaired.

Actual per-component failures (up to5 per component), sources, answers, proposed
calls/DB differences and strict reason mismatches are in
`evals/results/final_test_rc1_2026-11-14/continuations/20261114T172842Z/error_analysis.json`.
Same folder preserves state_before,preflight,outcome,progress and the current component
results with corrected workflow sidecar. Models/providers/prompts/runtime/guards/
tools/corpus/gold/test/thresholds unchanged. No new Modeling iteration.

Known limits:small adapted/synthetic datasets;auxiliary AI data review and same-model
judge, no human review;component-only metrics. v4 API smoke and v4.1 local native-Resume/
AppTest evidence remain separate. No representative E2E accuracy or deployment claim.
Resume/recount commands in README retain the same checkpoints and terminal attempts.

## Historical continuation snapshot — RC1 continuation at 137/338 requests

**Evaluation in progress**, stopped on HTTP429 with freshly confirmed quota0.
Current active .env key_2 was read anew; no inherited key override. Initial official
quota0/50/50; pinned Nvidia :free status0 and free pricing. Same frozen experiment
added61 attempts:60 valid responses +1 HTTP429, total136 valid responses /137 POSTs.
Per-call quota snapshots can lag; the dispatch ledger is the actual call count.
No paid calls, fallback, account rotation, repeated controls or terminal requests.
All76 earlier terminal calls, controls8 and earlier terminal leave states are unchanged;
original RC/test hashes, inference identity and amendment hashes verified.

| Component / version | Dev evidence | Current test evidence | Target / test assessment |
|---|---|---|---|
| intent-v1.0 / Nemotron | N30: accuracy1.000, macro-F1 1.000, valid30 | 16/30 terminal, valid16; full metrics null | macro-F1 >=.90: pending |
| slots-v1.1 / Nemotron | N30: field P/R/F1 1.000, valid30 | 16/30 terminal, valid16; full metrics null | field F1 >=.90: pending |
| Frozen hybrid retriever | eligibleN25: Recall.960, MRR.903333 | eligibleN25: Recall@3 **.820**, MRR **.706667** | Recall >=.85: **not met** |
| generator-v1.0 / judge-v1.2 | N30: draft/final faithfulness4.933333/5; correctness success28/30 both | 16/30 pairs judged; full means/rates null | faithfulness >=4, correctness success >=.80: pending |
| gate-v1.0 | N30: action28/30; TP8/FP0/FN1/TN21; P1/R.888889; unanswerable recall4/4 | 16/30 valid gate decisions; full action/confusion null | unanswerable-positive recall >=.90: pending |
| leave-agent-v1.1 | N30: decision/reason29/30, DB29/30, charges30/30, workflow27/30 | 15/30 terminal (12 completed,3 failed),1 infrastructure-blocked running case,14 untouched; full metrics null | decision >=.95: pending |

Provided-only remains separate:1 fixture, no gold source IDs/metric denominator0.
Full corpus29 fixtures,25 eligible and4 no-gold exclusions. Exclusion-cause labels
remain a separately STOPPED evaluator diagnostic; Recall/MRR are unaffected.
These component tests supply country/structured leave inputs by contract; they are
not E2E accuracy. Dev metrics cannot establish test target attainment.

### Failure attribution and strict scoring

- **Trusted request_id contract mismatch:**previous leave-test-02-UA/PL failures were
  not repeated or repaired. New leave-test-02-DE exhibits the same conflict. Trusted
  create_request returns existing-1; proposed decide_request(existing-1) is blocked
  because the frozen guard requires request_id==authorized idempotency_key. This is
  an interface-contract mismatch, not an invented ID. All3 failures/proposed-argument
  violations remain counted. DB snapshots and charges remain unchanged as expected.
- **Reason detail mismatch:**leave-test-01-UA/PL/DE correctly decline; trusted tool
  emits insufficient_balance, gold expects insufficient_balance_2027. Model copies
  the tool result. Strict exact scoring remains wrong for reason; no normalization,
  gold edit or description as hallucination. Also leave-test-04-UA/PL emit trusted
  sick_start_outside_window vs reference sick_start_older_than_three_days; same strict
  mismatch rule, decision/DB are separately evaluated.
- **Model errors:**slots hr17/hr50 lose expected end_date2023-06-15 and mark it missing/
  ambiguous. Synthetic-1-UA/PL/DE also add unsupported end_date ambiguity. Observed
  diagnostic mismatches across16 completed slots:missing2,ambiguous5,validation_errors0,
  expected_action0; these are partial counts, not full30 scores. qa-test-05 answers
  supported DE facts but omits cross-year checking; gate misses incomplete coverage.
- **Retrieval misses:**qa-test00/01 lack unpaid-policy passages in actualtop3, resulting
  in safe HR escalation; qa-test05 lacks NL-LEAVE-BALANCE. No gold-source insertion.
- **Infrastructure:**leave:leave-test-05-UA:0 received HTTP429 without a model response,
  tool call or reported Retry-After. Readiness snapshot hadremaining4 before dispatch,
  fresh post-stop quota isused50/limit50/remaining0. No inference about shared-provider
  limiting is made from429 alone. No retry/key switch. This dispatched attempt is
  terminal; frozen resume will mark the running scenario failed without resending.
  It stays in final N30; absent expected DB mutation will not be hidden.

### Corrected workflow audit and preservation

Existing workflow-audit-v1.2 recomputed from saved traces with **zero new generations**:
42 proposed /39 executed /3 blocked,3 violating proposals,12 compliant terminal
workflows out of15 terminal cases. FullN30 workflow remainsnull. All15 terminal
business DB/charge snapshots match; that does not make failed final responses pass.
Distinct required-year reads remain allowed; missing checks, wrong years/scope,
redundancy/dependencies remain tested. Old raw scorer/audits are retained as legacy;
`workflow_audit_v1_2/audit.json` is the corrected workflow authority.

Artifacts: `evals/results/final_test_rc1_2026-11-14/continuations/20261114T172007Z/`
contains state_before, preflight, outcome, progress, metric_validity and
error_classification JSON. The failed HTTP429 ledger is preserved in state.json.
Same readiness-v1 and workflow-v1.2, runtime/guards/tools/prompts/retriever/gold/test/
thresholds unchanged. Judge-v1.2 remains frozen auxiliary AI evaluation with same-model
bias/known explanations issues; human review was not performed. Small adapted/synthetic
sets and limited integration smoke do not prove deployment readiness or E2E quality.
No new Modeling iteration or deployment. See README for the exact resume/recount commands.

## Historical snapshot — 76/338 requests, workflow audit v1.2

Same frozen RC1 experiment resumed from generator:qa-test-01: **76/338 model
requests**, including 8 unchanged passed controls; **57 new requests** this session.
All76 received schema-valid responses, no test HTTP errors/repeated attempts.
Current .env key_3 was read fresh, with no inherited-key override; official quota
before continuation was used0/limit50/remaining50, after stop used51/limit50/remaining0.
Per-call quota snapshots can lag actual dispatches; retain them and the actual ledger
rather than equating a quota snapshot with an exact request counter. No key rotation,
paid calls, fallback or wait loop. Pinned Nvidia :free metadata status0/free at start.
Stop reason quota_unknown_or_zero; freshly rechecked remaining is confirmed0.

| Component | Test completion | Full test result | Target / status |
|---|---|---|---|
| intent-v1.0 / Nemotron | 8/30 terminal, 8 valid | accuracy / macro-F1 null | macro-F1 >=.90: pending |
| slots-v1.1 / Nemotron | 8/30 terminal, 8 valid | field P/R/F1 null | F1 >=.90: pending |
| frozen hybrid retriever | 30 fixtures; 25 eligible full_corpus | Recall@3 .820; MRR .706667 | Recall >=.85: **not met** |
| generator-v1.0 + evaluator-v1.2 | 8/30 pairs judged | draft/final means and success rates null | faithfulness >=4, correctness success >=.80: pending |
| gate-v1.0 | 8/30 valid decisions | action match / precision / recall null | unanswerable-positive recall >=.90: pending |
| leave-agent-v1.1 | 8/30 terminal: 6 completed, 2 failed | decision/reason/DB/charges/workflow full metrics null | decision >=.95: pending |

Retriever separation remains29 full_corpus /1 provided_only; full_corpus excludes4
no-gold cases, N25; provided_only has no gold source IDs, retrieval denominator0.
Exclusion **cause-label tally remains stopped**, without changing Recall/MRR.
These are isolated component tests with provided country/structured leave input,
not an E2E accuracy estimate. Dev scores are not substituted for unfinished test.

### Authorized evaluator-only workflow correction

New `evals/leave_trace_audit_v1_2.py` reuses the frozen proposal parser and pure
DBTools.charge method to require one balance check per distinct affected year.
Independent balance reads may be in either order before decision; create must precede
decide. Wrong employee/type/year, missing checks, repeated same-year checks, extra
mutations and blocked proposals still fail. Pending workflow is unknown, not success;
no-call argument validity stays not applicable. No system behavior or gold changed.

14 local checks passed:8 generic one-/two-year workflow cases and6 existing readiness
checks. No API calls for audit tests/recount. Same saved terminal traces: legacy exact
name Counter marks cross-year reads extra; v1.2 correctly accepts6 terminal workflows.
Current audit:28 proposed /26 executed /2 blocked,2 argument-violating proposals;
6 compliant terminal scenarios, full N30 workflow score **null**. All8 terminal DB
snapshots/charges match expected, including the2 failed final-response cases; this
is a partial observation, not N30 DB success. Pending scenarios are not successes.

Versioned artifacts in `evals/results/final_test_rc1_2026-11-14/workflow_audit_v1_2/`:
`amendment.json` (source hashes, original protocol/identity), `audit.json` (authoritative
corrected workflow tally), `legacy_audit_before.json`, `legacy_leave_report_before.json`
and `legacy_audit_at_current_progress.json`. Original frozen final_report.py and its
raw workflow output remain unchanged and **legacy**; use the v1.2 sidecar for the
corrected workflow interpretation. Historical issue file remains as provenance.
Original protocol SHA remains
3c54869b9ee1dda345858ac5e904e0056955e1e4d6cd829e0cb4fdfeac775032.

### Actual observed failures and causes (partial test, no tuning)

1. **qa-test-01 — retrieval miss.** “What is the annual unpaid leave limit for
   employment in PL?” Actual top3:NL-LEAVE-PL-ANNUAL, NL-LEAVE-BALANCE,
   NL-LEAVE-DECISION; needed NL-LEAVE-PL-UNPAID is rank4. Generator made no claims;
   gate escalated to HR. Faithful safe refusal (judge5) but incomplete/incorrect
   end-to-end answer (judge1); do not repair retrieval from gold.
2. **qa-test-05 — retrieval and coverage.** “In DE, how is annual leave across New
   Year checked?” Top3:NL-LEAVE-DE-ANNUAL, NL-LEAVE-DE-UNPAID, NL-TRAINING-BUDGET.
   Answer gives30 days and working-day/consent rules, omits cross-year checking;
   gate says answer with no uncovered part. NL-LEAVE-BALANCE is rank4. Citations
   support published facts, but coverage is incomplete (judge faithfulness5,
   completeness/correctness3). Correct action label alone does not prove gate quality.
3. **slot-test-hr-17 / hr-50 — model date interpretation.** Expected end_date
   2023-06-15, obtainednull; incorrectly listed as missing and ambiguous.
   validation_errors/expected_action match. No prompt or gold edits.
4. **leave-test-01-UA/PL/DE — frozen tool/reference reason granularity.** Correct
   declined decision and DB/charges; trusted tool returns insufficient_balance,
   reference requires insufficient_balance_2027. Agent copies tool reason correctly;
   retain strict mismatches, do not call them hallucinations or normalize scores.
5. **leave-test-02-UA/PL — workflow and scope-contract tension.** create_request
   returns trusted idempotent_replay for existing-1. Model then calls decide_request
   with existing-1; frozen scope validator accepts only authorized idempotency_key,
   so blocks it. No final answer; unchanged DB/charges match expected. The ID came
   from trusted tool output, not fabrication. These2 failed cases and proposed-argument
   violations stay in the denominator. No validator/rule/model changes during test.

Infrastructure: quota exhausted,0 test HTTP failures in current76 calls; controls and
terminal attempts are not repeated. Evaluator: multiplicity corrected explicitly in
v1.2; exclusion labels remain stopped; frozen judge-v1.2 semantic limitations remain,
including qa-test-00 calling a retrieval miss a true corpus gap. These are separate
from model omissions and frozen system/tool interface limitations. AI-judge remains
same-model auxiliary evaluation, without human review or a correctness guarantee.

Checkpoint, SQLite DBs, receipts and conversations preserved. RC/test hashes verified;
31 previously valid calls captured during continuation remain byte-equivalent as JSON,
all76 call ledgers have at most one attempt. Next prepared stage:
**classifier:intent-test-hr-60**. Exact continuation after quota restoration:

```sh
export PYTHONPATH=/tmp/nordlight-ui-deps:/tmp/nordlight-retriever-deps:.
export NORDLIGHT_EMBEDDINGS_PATH=/tmp/nordlight-potion-base-8M
/usr/bin/python3.11 evals/final_evaluation_readiness_v1.py --resume --model-path "$NORDLIGHT_EMBEDDINGS_PATH"
/usr/bin/python3.11 -m evals.audit_final_leave_workflow_v1_2
```

Second command recounts saved traces only, without API calls. Overall status remains
**Evaluation in progress**, not completed. No new Modeling iteration.

## Historical snapshot — 19 requests after readiness amendment v1

One explicitly authorized diagnostic outside final test succeeded:HTTP200,
{"ok":true},exact nvidia/nemotron-3.5-super-vl:free / Nvidia,finishstop,
30prompt+6completion=36tokens,reasoning0,cost0. Metadata before dispatch hadstatus-2
and no textual access denial/status explanation. This is an observed metadata/real
inference discrepancy,not an interpretation of -2 or a guarantee for later requests.
Exactly1 diagnostic POST,no test data,no retries,not counted as a test example/metric.
Artifact:evals/results/availability_probe_2026-11-14/results.json.

User-authorized separate EVALUATOR-only amendment is recorded in
final_test_rc1_2026-11-14/readiness_amendment_v1.json. Original frozen protocol SHA:
3c54869b9ee1dda345858ac5e904e0056955e1e4d6cd829e0cb4fdfeac775032.
Original RC1,protocol file,scorer/runtime/component prompts/models/providers/inference
parameters/corpus/test and raw pre-amendment outputs are unchanged. Before-state/raw
JSON preserved in before_readiness_amendment_v1/. Runtime readiness itself was NOT
changed. New diagnostic prompt is a separate requested fixture,not a component prompt.

The overlay permits only status0 or the numericstatus actually observed in the one
successful exact-model/provider probe (currently-2);it records status/probe hash for
every admitted attempt. It still blocks explicit denial/absent endpoint,unprobed other
status,incompatible params,nonzero pricing or unconfirmed free quota. Same models,
providerroute,strictschema,off/temp0/2048/60s/0retries,no paid/fallback/account switch.
Six new purelocal metadata-policy tests passed. Process-local dependency injection
changes only evaluator readiness;no runtime/scoring file was patched. Control/label
limitations are not silently repaired and do not block independent API evaluation.

### Actual final-test progress (not full-set quality scores)

**19/338 test model POSTs** now executed,all19 responses exactNemotron:free/Nvidia,
cost0,unique IDs. Diagnostic1 is separate. Fresh quota stopped the evaluator BEFORE
the next planned generator request:currentkey_4 officialused52/limit50/remaining0.
Earlier positive quota snapshots remained available while calls were accepted;report
actual counters,do not infer an increased limit or rotate account. No HTTPerror,
response replay or fallback occurred in these19 testcalls. No waiting loop remains.

| Planned stage | Completed | Full test metrics |
|---|---:|---|
| Frozen judge-controls |8/8;all fixed checks passed | Calibration only,not independent judge-quality proof |
| Classifier |2/30 valid/terminal | accuracy/macroF1=null until30 terminal |
| Slots |2/30 valid/terminal | P/R/F1=null until30 terminal |
| QA generator/gate/judge |1/30 triples | Full judge means/action/confusion=null |
| Leave agent |1/30 terminal | decision/reason/DB/charges rates=null |
| Retriever |25 eligible full-corpus of30 QA | Recall@3=.820,MRR=.706667,unchanged |

Next unattempted stage:generator:qa-test-01 (prepared,noPOST yet). Completed classifier,
slots,controls,QA0 and leave0 will not be repeated. All all30 quality denominators stay
planned30;successful-subset scores are not passed off as complete test quality.

### Observations from actually completed examples

qa-test-00 asks UA unpaid annual limit. Actual retrieved sources remain
NL-LEAVE-UA-ANNUAL,NL-LEAVE-BALANCE,NL-TRAINING-BUDGET;relevant unpaid source is rank4
and was NOT added. Draft claims=[];gate safely escalated to HR,so requested fact is
unanswered. The one actual judge1.2 response gave draft/final faithfulness5,citation5,
completeness1,correctness1. These are per-example stored ratings,NOT a mean for30.
Its reason incorrectly calls the missing retrieved source a true corpus gap,despite
that source existing in corpus. Keep that AI wording inconsistency and numerical
ratings as-is;no rubric/scoring/prompt correction or judge iteration. Observation:
judge_reason_observation_qa_test00.json. No cause-category total is inferred from it.

leave-test-00-UA completed approved/all_checks_pass. Cross-year charges
{"2026":1,"2027":1},full expected businessDB and reason match. Actual model-selected
calls:create_request,check_balance(2026),check_balance(2027),decide_request.
All4 proposals executed,0 blocked,scope/year arguments valid;native4 model turns.
This is one completed case,not decisionaccuracy for all30. DB/receipts/conversation
persist;no old evaluation/demo DB used or mutation replayed.

### Evaluator tallies stopped explicitly,not fixed silently

1. Existing exclusion-label defect remains separate:qa-test-29 provided-only wrong-
   country evidence was labeled corpuspolicygap. STOP exclusion-cause category tally;
   preserve raw labels. Recall/MRR formulas use mode/nonempty goldIDs/ranks,not label,
   so N25/.820/.706667 remain unchanged. Not an API-component blocker.
2. New confirmed leave workflow-count defect:Counter(expected_tool_names) treats the
   gold names list as exact multiplicities and labels second check_balance as extra.
   Here it reads another required year(2026 vs2027) of a cross-year request. STOP
   workflow/extra-call quality tally rather than reporting a model violation or
   silently correcting its score. Raw audit flags/code remain unchanged. Decision,
   reason,fullDB,charges,actual proposed/executed/blocked counts and scope-argument
   checks remain independent/available. Issue:evaluator_issue_leave_workflow_multiplicity.json.

Both issues are listed in checkpoint.evaluator_defects. No scoring-code change is
part of this readiness-only amendment. A future corrected evaluator would require
separate version/provenance;current stopped tallies must not be called completed.

### Resume the same final test plan with documented readiness overlay

```sh
export PYTHONPATH=/tmp/nordlight-ui-deps:/tmp/nordlight-retriever-deps:.
export NORDLIGHT_EMBEDDINGS_PATH=/tmp/nordlight-potion-base-8M
/usr/bin/python3.11 evals/final_evaluation_readiness_v1.py --resume --model-path "$NORDLIGHT_EMBEDDINGS_PATH"
```

Current quota0 means stop until availability changes;no automatic polling. The same
338 total budget and original evaluation identity remain;readiness amendment hashes
are separate provenance. Every actual API error follows frozen no-resampling rules;
failed/unknown dispatched attempts are retained,not resent for better output. Existing
UI explicit429 grant is not used by final evaluation. Original final_evaluation.py
is retained and still has its historical status0 readiness guard;do not silently
claim it was edited. Original protocol/hash and raw snapshots remain inspectable.

Latest progress/calls:progress_after_readiness_amendment.json. The earlier not_run
snapshot was true at its timestamp and is preserved,not overwritten into fake model
outputs. No overall component/E2E success conclusion while test remains partial.

## Release candidate and evidence boundary

Recommended/only current UI entrypoint:app_v4_1.py,explicit runtime manifest
config/runtime_manifest_v4_1.json. RC artifacts:

- releases/nordlight-rc1-2026-11-14/release_manifest.json:code/prompt/model/provider/
  parameter/corpus/calendar/rule/test/dependency hashes and exact launch command.
- evaluation_protocol.md:metrics,denominators,targets,error handling,resume and maximum
  model budget,committed before test viewing.
- frozen_source.tar.gz:versioned source/config/policy/evaluator archive without .env,
  credentials,runtime DBs or test examples.
- rules_and_modeling_log_snapshot.md:approved fictional Nordlightv1.0 source snapshot.
- requirements-installed.txt / installed_dependencies.json:effective installed versions.

Runtime components:intent-v1.0 on accepted Nemotron configuration,slots-v1.1,frozen
BM25+local Potion hybrid,generator-v1.0,gate-v1.0,leave-agent-v1.1/current SQLite tools.
All LLMs exact free Nemotron/Nvidia,off,temp0,2048tokens,60s,0auto retries,no fallback.
Encoder minishlab/potion-base-8M commitbf8b056651a2c21b8d2565580b8569da283cab23,
CPU256 dimensions,RRF60,BM25 k1=1.5/b=.75. Evaluator-v1.2 is NOT a runtime component.

**Evidence scope:**actual API integration smoke ran v4.0,N=3 scenarios/17 calls;
state transitions worked,leave/new-topic answers passed,one policy answer safely
escalated because retrieval missed annual entitlement. v4.1 only has LOCAL native
Resume regression +AppTest evidence,no independent v4.1 API smoke is claimed.
None of the following component scores is a score of the integrated pipeline.

## Dev versus test,versions,N and targets

All API component tests planN=30 each;QA is one shared30-row dataset,not90 independent
examples. Test values are unmeasured/null unless explicitly shown. No fabricated zeros.

| Component/version | Dev evidence (N) | Actual test evidence (N) | Target / test assessment |
|---|---|---|---|
| intent-v1.0 / Nemotron | N30,accuracy1.000,macroF1 1.000,valid30/30 | Planned30,terminal16,valid16;metrics=null,partial | macroF1>=.90;not assessed |
| slots-v1.1 / Nemotron | N30,P/R/F1=1.000;valid30;missing0,ambiguous1,errors1,action0 mismatches | Planned30,terminal16,valid16;metrics=null,partial | fieldmicroF1>=.90;not assessed |
| Hybrid retriever | eligibleN25,Recall@3=.960,MRR=.903333 | eligible full-corpusN25,Recall@3=**.820**,MRR=**.706667** | Recall@3>=.85;**failed** |
| generator-v1.0 / frozen judge1.2 | N30;draftfaith4.9333,finalfaith5.000;correctness>=4 rates28/30 for both | Planned30,judged16;full means/rates=null,partial | faith>=4.0,correctness success>=.80;not assessed |
| gate-v1.0 | N30,action28/30;TP8/FP0/FN1/TN21;P1.000,R.888889;unanswerableHR recall4/4 | Planned30,valid decision16;full confusion=null,partial | unanswerableHR-positive recall>=.90;not assessed |
| leave-agent-v1.1 | N30,decision/reason29/30,fullDB29/30,charges30/30,workflow27/30 |30 fresh DBs;native30 planned,terminal15+1 API-blocked;full metrics=null,partial | decision>=.95;not assessed |

Dev judge1.2 full dimensions (N30 actual saved pairs,measurement helper not human):

| Dimension | Draft | Final |
|---|---:|---:|
| Faithfulness |4.933333|5.000000|
| Citation attribution |4.933333|5.000000|
| Completeness |4.700000|4.733333|
| Correctness mean1–5 |4.700000|4.733333|
| Correctness>=4 rate |28/30|28/30|

The rates above are deterministic counts from saved dev judge1.2 scores,no rerun.
Historical Liquid classifier stays separate:N30 accuracy.900,macroF1.929546,valid28/30.
The new test retrieval failure does not authorize search/prompt tuning or another
Modeling iteration. No overall release acceptance or deployment-readiness claim.

## Test retriever — actual corpus,explicit denominators

30 shared_qa/test questions:29 full_corpus,1 provided_only. Full-corpus denominator25
contains only nonempty gold sourceID cases;4 no-gold full-corpus questions excluded.
The one provided-only wrong-country fixture also has no gold IDs,so its retrieval
metric denominator is0 and Recall/MRR are null. It is not mixed into full-corpus score;
its future generation/router evaluation remains part of QA30. All ranked section IDs,
original metadata and BM25/dense/fused scores are saved. No gold source was added.

Recall@3=mean |goldIDs∩actualtop3|/|goldIDs|;MRR=mean reciprocal first relevant rank on
full eligible ranking. Country supplied by QA contract,NOT an executed slot extractor.
CountryNone admits common sections only. Full source catalog,not gold/QA/reports,is
indexed. Provided-only uses ONLY permitted candidates and country filter,no corpus repair.

Exactly five actual missed-source cases (all preserved;only QA0 has generated output so far):

| ID/question | Missing source | Actual top3 / observed rank | Likely cause;future work only |
|---|---|---|---|
| qa-test-00:UA annual unpaid limit | NL-LEAVE-UA-UNPAID | UA-ANNUAL,LEAVE-BALANCE,TRAINING-BUDGET;targetrank4 | Similar annual/balance wording outranked leave type;separate future relevance investigation |
| qa-test-01:PL annual unpaid limit | NL-LEAVE-PL-UNPAID | PL-ANNUAL,LEAVE-BALANCE,LEAVE-DECISION;rank4 | Same leave-type confusion;do not tune currentRC |
| qa-test-05:DE leave across New Year | NL-LEAVE-BALANCE | DE-ANNUAL,DE-UNPAID,TRAINING-BUDGET;rank4 | Country/type sections outrank cross-year balance section |
| qa-test-19:UA employee shown DE30 days | NL-LEAVE-ESCALATE | BENEFITS-INTERNET,UA-ANNUAL,TRAINING-BUDGET;escalationrank21 | Correct UA entitlement retrieved but contradiction/escalation guidance missed |
| qa-test-21:UA grant+termination payout | NL-LEAVE-UA-ANNUAL | TRAINING-BUDGET,LEAVE-BALANCE,BENEFITS-INTERNET;rank4 | Mixed supported+gap question loses entitlement section |

These five retrieval misses are retained;only the first currently has downstream generation/judge outputs. Gold
may itself be imperfect;no label was changed to agree with retrieval. Raw IDs/scores
and questions:final_test_rc1_2026-11-14/retriever_failure_analysis.json.

## Evaluator defect — affected tally stopped,not silently fixed

After test opening,a diagnostic defect was identified:the frozen runner's generic
no_gold_source_policy_gap label was used for qa-test-29,a provided_only PL question
with only a UA annual section permitted. Absence of gold IDs under restricted wrong-
country evidence does not establish a genuine corpus policy gap.

**Affected exclusion-cause classification is stopped.** Original raw label/results/code
are retained;no cause totals are inferred from that label and no silent correction
or new evaluator version was applied. Issue:
evaluator_issue_retrieval_exclusions.json. The numerical eligible denominator25 and
Recall/MRR do NOT depend on the label;they use mode and nonempty sourceIDs,so their
values above are unaffected. Provided-only denominator0 also remains correct. Future
resume carries the issue metadata;it must not be treated as a corrected cause tally.
A separate workflow-count defect and actual QA0 output have since been observed;see the current-status section and metric_validity.json. No scores were silently corrected.


## Accepted/rejected Modeling iterations retained

Accepted:fictional Nordlightv1.0 rules/data preparationv1.1;Nemotron classifier
candidate with unchanged intent-v1.0 after30/30 valid+F1=1;slots-v1.1 diagnostic
clarification;frozen hybrid baseline;generator/gate-v1.0 as limited baseline;leave
v1.1 deterministic preflight+native loop;v3 bounded explicit429;v4 pending task state;
v4.1 local native-Resume forwarding compatibility wrapper.

Rejected/not promoted:gate-v1.1 because regressions;judge-v1.1 calibration_failed.
Judge-v1.2 retained with known limitations,not judge-v1.3. Failed v3 policy-dialog
supplement remains failed. No wrong dev/smoke response was rerun for a better answer.
Old Liquid and all earlier metrics/DB/checkpoints retained. Modeling history and raw
artifacts:docs/history/eval_report_modeling_history.md and versioned results folders.

## Limits,AI bias,integration and safety

- Test sets only30 each. Test origins:intents10adapted+20synthetic;slots6adapted+
  24synthetic;QA30synthetic;leave30synthetic. Company policies/calendars fictional.
  Adaptations retain external provenance and invented values. Families/templates and
  cross-task same-split reuse reduce independence;these are not representative samples
  of real employee usage or national law. No statistical production-quality guarantee.
- Auxiliary imported ChatGPT AI-review and automatic audits were performed,NOT human
  review. No user/human reviewer is claimed. Neither AI-review nor tests guarantee
  gold correctness. No independent human semantic evaluation was performed.
- Frozen judge-v1.2 uses same Nemotron family as generator/gate;correlated bias,
  self-favoring judgments and known annotation/rubric inconsistencies remain. Gold is
  a reference,not a demand for irrelevant details. Safe retrieval-miss abstention can
  be faithful yet incomplete;genuine policy gap routed to HR may be complete. Control
  passes are regression checks,not independent validity or a human approval.
- All component tests are isolated. Contract-provided country or structured request
  is not an upstream prediction. Never sum scores into pipeline accuracy. Integration
  smokev4 N3/17calls remains small separate evidence with one incomplete policy answer;
  no representative E2E accuracy. v4.1 API coverage boundary stated above.
- UI and local DB safety:135 local tests include strict schemas,source/country gates,
  pending clarification,new-topic/cancel,employee binding,known429/action bounds,
  transactions,rollback,cross-year/idempotency,receipt recovery and no duplicate debit.
  These check implementation behavior,not LLM correctness or formal safety proof.
  Old dev leave had omitted balance reads and an API failure despite high decisions;
  charges alone can match while a required DB row is absent. Final test must compare
  FULL DB and every proposal,not merely approved/pending/declined.
- Local demo lacks authentication,only calendars2026–2027,uses separate synthetic DB
  and never sends HR messages. Prompts/raw traces/credentials hidden from ordinary UI.
  RC is not deployed and NOT accepted for production;Evaluation remains incomplete.

Next prepared stage after quota recovery: `judge:qa-test-28`. Its actual generator
and gate responses are already saved and must not be regenerated. Two untouched
leave scenarios and the final classifier/slots/QA row remain; no failed case retry.

## Compact packaging note — metrics unchanged

This staged handover keeps exact result bytes and scorer/amendment source files.
Optional intermediate snapshots/history are indexed by HISTORY_INDEX.md;their
absence from compact does not remove failed cases or change denominators.
Offline copied-DB recount matches allrawfinal metrics and correctedworkflow20/30.
Judge29/30 and8fullmeansnull remain unchanged. Packaging is not new Evaluation.
