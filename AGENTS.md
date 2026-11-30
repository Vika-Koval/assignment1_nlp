# HR Assistant — project conventions for the coding agent (AGENTS.md)

## Project goal
Multi-component NLP system answering employee HR questions and handling leave requests
for a FICTIONAL company (policies are synthetic). NOT a vanilla RAG: it has intent
classification, slot extraction, hybrid retrieval, grounded generation, HR escalation
and an LLM tool-using leave agent backed by SQLite.

## Pipeline (do not change the order without updating docs/architecture.md)
1. intent_classifier  -> {policy_question | leave_request | out_of_scope}
2. slot_extractor     -> country (UA/PL/DE), leave type, start/end date, employee id; asks follow-up if missing
3. retriever          -> top-k policy chunks (hybrid BM25 + embeddings)
4. answer_generator   -> answer + mandatory source citations
5. escalation_router  -> route to HR if evidence is insufficient
6. leave_agent        -> LLM calls DB tools only (check_balance, create_request, decide_request)

## Approved fictional company rules
- Source of truth: Nordlight v1.0 in `docs/crisp-dm.md`, approved 2026-11-12.
- Annual leave: UA 24 / PL 26 / DE 30 working days per calendar year.
- Annual and unpaid leave use inclusive start/end intervals but charge only Monday–Friday,
  excluding holidays in the employee's employment-country company calendar, in all countries.
- Do not confuse working-day charging with calendar-day sick thresholds or interval overlap checks.
- These are fictional Nordlight rules, not national legal requirements.
- Data preparation is explicitly authorized (2026-11-12): 7 fictional policies, company
  calendars 2026–2027 and four 60-record datasets, each dev/test 30/30, as scoped in
  docs/crisp-dm.md. Synthetic gap filling for intents/slots is authorized with provenance.
- Modeling is authorized (2026-11-12) for architecture, src/llm.py, intent_classifier,
  slot_extractor, CLI and dev-only evaluation; the 2026-11-13 scope extension below
  adds retriever. UI/full integration remain unauthorized; the latest scope update below authorizes leave/DB tools. Keep v1.1 gold/splits/test unchanged; never tune on test.
- Next increment authorized 2026-11-13: retriever BM25 + local embeddings and shared_qa
  dev evaluation only; local dependencies/model download permitted. No OpenRouter calls
  for classifier/slots; slots-v1.1 API evaluation remains pending, without v1.0 metrics.
  Retriever baseline is frozen; components 4–5 are authorized by the next scope update.
- Next increment authorized 2026-11-13: answer_generator and escalation_router plus shared_qa
  dev evaluation, with a pre-publication semantic evidence gate. Frozen real hybrid top3
  supplies full_corpus evidence; no gold input or retrieval repair. Local tests are separate
  from API quality. Resume authorized:96 is total budget, not minimum startup quota. Require confirmed
  quota only for the next planned call; persist each response/status and immutable hashes; no automatic account switching or paid requests; no classifier/slots/retriever changes or reruns.
  User explicitly authorized manual active .env transition key_3->key_4 for the same
  experiment; credential metadata is separate from immutable inference/data identity.
  Owners permission is reported by user; no separate OpenRouter approval is confirmed.
  This was the previous scope; the latest update below authorizes leave/DB, with UI still excluded.
- Data review uses auxiliary AI-review and automatic checks; mandatory 20% human data
  review has been replaced by user decision.

## Workflow: CRISP-DM (mandatory)
Work in phases and record each in `docs/crisp-dm.md` BEFORE moving on:
Business understanding -> Data understanding -> Data preparation -> Modeling ->
Evaluation -> Deployment. If evaluation fails targets, go back to the relevant phase
and log the iteration (what changed, metric before/after).

## Code rules
- Python 3.11, type hints, small functions, one module per pipeline component in `src/`.
- Every LLM call goes through `src/llm.py` (single place for model name, retries, tracing).
- Prompts live in `src/prompts/*.md`, never inline in code.
- No secrets in repo; read `OPENROUTER_API_KEY` from `.env`.
- LLM never touches the DB directly: only through the tool functions in `src/db_tools.py`.
- Every answer must carry source ids; if none supports it -> escalate, never guess.

## Evaluation rules (mandatory for EVERY component)
- Reuse v1.1 `data/eval/<component>/{dev,test}.jsonl` via data/eval/README.md; the three
  evidence components share shared_qa. Use evals/eval_<component>.py and evaluate only dev
  in this increment. Do not change gold, splits or test.
- Report metrics in `evals/results/<component>.json` and summarize in `docs/eval_report.md`.
- Metrics: classifier -> accuracy/macro-F1; slots -> field-level precision/recall/F1; retriever -> recall@k, MRR;
  generator -> faithfulness + correctness (LLM-judge, with a rubric, spot-checked by hand);
  escalation -> precision/recall; leave agent -> decision accuracy on scripted scenarios.
- Analyze up to 5 actual failures with cause and proposed fix; never invent failures
  when fewer exist or API evaluation was not_run.
- Never report a metric without stating the test-set size.

## Data rules
- Search for existing datasets first (skill: find-datasets). Never generate data before showing
  the user what was searched and why it is insufficient.
- Every dataset in the repo is labeled real / adapted / synthetic in `docs/crisp-dm.md`.
- Adapted records retain source URL/revision/license, upstream origin, original record/split/turn locator, parent ids and transformations.
- Record AI-review as AI, with actual model attribution, scope, source artifact and findings.
- Human data review was not performed and is not required; never list the user as reviewer.
- AI may miss errors; AI-review and automatic checks do not guarantee correctness of gold.
- New synthetic examples or invented field values require a separate coverage-gap rationale and approval; adaptation approval alone does not authorize synthesis.

## Context management
- Read `docs/architecture.md` and `docs/crisp-dm.md` at the start of a session.
- Do not paste whole policy files into prompts; use retrieved chunks only.
- Ask me before: changing the pipeline, adding dependencies, changing the metric set.

## Skills
See `.codex/skills/`: find-datasets, gen-synthetic-data, write-eval, crisp-dm-report.


## Latest scope update
User rejected gate-v1.1; retain it as failed history. Normal gate remains v1.0.
Leave agent,SQLite check_balance/create_request/decide_request and dev-only evaluation
are now authorized. No UI/full pipeline integration. Frozen component1–5 and evaluator
baselines, gold/test stay unchanged. Shared src/llm.py may gain a separate native-tool
client without changing existing structured-inference behavior.


## Latest accepted scope — pre-integration checks completed 2026-11-14

Supersedes historical slots-v1.1 pending restrictions above: user authorized and
completed30 slots-v1.1 dev calls and one separate fresh-DB leave05-UA supplement
(3 calls),33/36 total. New versioned artifacts:evals/results/preintegration_checks_v1_2026-11-14.
Slots-v1.1 fieldF1=1.000,N30;ambiguous/error mismatches1/1,no regressions.
Leave supplement pending/certificate_required,full DB/workflow correct,N1;never
merge into primary leave N30 or replace its HTTP429 failed case. Primary results
remain decision29/30,workflow27/30,fullDB29/30. Normal gate remains v1.0;rejected
gate-v1.1 and frozen evaluator-v1.2 retained. No further API experiments,UI or full
integration authorized by this completion;all prompts,gold,test and rules frozen.


## Latest scope — local integration/UI authorized 2026-11-14

User accepted pre-integration checks and explicitly authorized six-component local
orchestration plus Streamlit UI,separate demo DB,local tests and bounded real dev
smoke. This supersedes earlier no-UI/no-integration restrictions. Runtime versions
are pinned in config/runtime_manifest.json;separate Liquid classifier and Nemotron
clients,never global model replacement or automatic fallback. Evaluator is not runtime;
normal gate remains v1.0. Policy1→2→3→4→5;leave1→2→6 as now authorized and documented.
Prompts/rules/gold/test and historical metrics/raw results stay frozen. No publication
or real HR messages. Smoke ceiling40 HTTP model requests including retries;6 used,
partial due quota0,next stage slots:qa-dev-25. Preserve completed cases/checkpoints.
Local tests are not real API performance;old metrics are component-only.


Latest runtime smoke continuation:original7-case plan terminal,22/40 HTTP requests,
21 responses +1 HTTP504. Overall requested coverage partial:separate missing-date
and unresolved-HR clarification supplements blocked by exact Liquid endpoint status-5.
Do not replay finished/failed responses;18 shared-budget calls remain. Resume only
evals/smoke_runtime_clarification.py and evals/smoke_runtime_policy_followup.py after
endpoint recovery. Preserve identified model failures and resume-history code bug;
no runtime/prompt/model/provider or gold/test changes in frozen experiment.


## Latest targeted blocker iteration 2026-11-14
User authorized separate Nemotron classifier candidate,intent-v1.0 unchanged,
and history synchronization fix. Candidate fulldevN30 accuracy1.0/macroF1 1.0,
valid30/30 passed promotion criteria. Explicit active selector points to
config/runtime_manifest_v2.json;old Liquid manifest/source/22-call smoke archived
and must not be resumed with changed code. Stable message IDs update history in
place;old errors retained privately. qa25 wire payload correct:model country error,
no slots prompt/inference patch. New smoke budget40,13 attempts/12 responses+HTTP429,
partial/quota0;gate/slots behavior failures retained,leave cases not reached.
No automatic model/account fallback,no further prompt/model iteration;respect
known prior-attempt guard rather than deleting ledgers or rewriting frozen hashes.


Latest SAME runtime-v2 continuation:26/40 total requests,25 responses+retained429,
all runnable pending leave cases finished. key_4 currentquota37 after13 new calls.
Approved/pending fullDB/receipt/workflow and duplicate-submit checks pass. Original
qa24 gate and qa25 slots failures unchanged. qa29 UA request remainsblocked with
api_error/no raw response/no retryable flag;do not retransmit or silently relabel.
Current public/history/UI consistent;successful real429 resume not verified.
No runtime/model/prompt/manifest changes or new experiments authorized by this run.


## Latest targeted known429 Resume scope (2026-11-14)
User explicitly authorized separate orchestration-v3 knownHTTP429/no-response retry,
once per explicitResume after quota/Retry-After,never timeout/unknown/received model
response. Original v2 code/manifest/smoke26 unchanged;v3 is app_v3.py and
config/runtime_manifest_v3.json,not a model/prompt change. Local125 tests passed.
Separate COPY qa29 supplemental2/6 calls:retry succeeded,history/UI/DB preserved;
classifier wrongly returnedleave_request,so semantic policy task failed. Preserve
that result,no better-answer retry or new model iteration. Old primary blocked turn
remains historical;do not merge supplemental outcomes into its metrics/checkpoint.


## Latest authorized clarification-state iteration (2026-11-14)
New versioned pending task/country/date continuation authorized;models/prompts/gate/
retriever/rules/gold/test unchanged. src/clarification.py and assistant_v4.py retain
task/original input/fields/known values/provenance;explicit requested-country parser
only,never ID/DB/language/gold. No classifier on clarification replies;explicit
new-topic/cancel exits. App_v4_1 +manifest_v4_1 recommended;small local wrapper
forwards accepted v3 native Resume grant,without changing frozen v4 API smoke.
Local135 tests passed;actual v4 smoke17/24 calls,three state transitions passed,
leave/fullDB/repeat and new-topic QA passed. Policy→UA safely escalated due actual
retrieval miss,final answer incomplete;do not rerun to improve. Historical v3 failed
supplement unchanged,not repeated. No further model/prompt iteration/deployment.


## Latest scope — final Evaluation2026-11-14
User closes Modeling and authorizes prepared test evaluation only. RC1+protocol
frozen BEFORE test records viewed:releases/nordlight-rc1-2026-11-14. Entryapp_v4_1.py;
system/prompts/models/providers/rules/corpus/thresholds immutable after test opening.
Maximum338 model POSTs,checkpoint/resume,current.env key,no paid calls/account
rotation/response resampling. Isolated components,not E2E scores. Evaluator defects
stop affected tally;no silent fixes. Keep v4API/v4.1local evidence boundaries and
all historical results. No new Modeling,publishing or real HR delivery.


Final Evaluation status:RC1/protocol pre-test freeze verified;test retrievalN25
Recall@3 .820/MRR .706667 (Recall targetfailed). API0/338,waiting exactNvidia endpoint
status-2 despite keyquota18;no model test scores yet. Exclusion-reason label defect
forprovided-only wrong-country fixture documented;STOP cause tally,retainrawcode/
results;numeric recall/MRR unaffected. No post-test system/prompt/rule/search fixes.
Continue only existing final_evaluation.py --resume when exact endpointavailable,
preserve failedattempts/DBs/metrics and do not tune on test. Recommendedapp_v4_1.py.


Latest Evaluation availability check:official Nvidia:free status=-2 without any
textual explanation;do not infer status semantics. Frozen readiness requires0.
Current.env key_4 freequota18,no inheritedkey. All independentlocal stages already
complete;not repeated.0/338 modelPOSTs;Evaluation inprogress,APIcomponentsnot_run.
Separate diagnostic_labels_issue_2026-11-14.json records affected/stopped reason
category tally;rawscores/checkpoints/30DBs unchanged,no newModeling/fallback.


## Latest user-authorized readiness diagnostic/amendment2026-11-14
One separate no-test probe succeededHTTP200/strictoktrue/exactfreeNvidia despite
metadata-2. No numericstatus meaning inferred. User authorizes evaluator-readiness
ONLY overlay,originalRC/protocol/scoring/runtime/prompts/test unchanged. Separate
evals/final_evaluation_readiness_v1.py preserves originalidentity/checkpoint338.
6local readiness tests passed;19testcalls nowvalid (controls8,classifier2,slots2,
QA1,leave1);quota0 stops nextgenerator:qa-test-01. No subset/fullquality confusion.
Labelcausetally staysSTOPPED;new cross-year expectedtoolnamesCounter workflow defect
STOPSwf/extra-call tally,raw code/scores retained. Do not fixscoring under this scope.
No paid/fallback/keyrotation/response resampling,newmodeliteration or deployment.

## Authorized RC1 evaluator-only workflow amendment (2026-11-14)
User permits audit-v1.2 distinct required balance-year multiplicity correction,
with generic local checks and saved-trace recount. Legacy audit/raw RC1 output and
all frozen runtime/prompts/data remain unchanged. New authoritative workflow tally:
final_test_rc1_2026-11-14/workflow_audit_v1_2/audit.json; frozen original scorer still
emits legacy tally. Continue same final test checkpoint with existing readiness-v1
overlay, no repeated controls/completed attempts, no account rotation or paid calls.

Latest SAME RC1 continuation:76/338 test model requests,57 new,all76 valid responses;
controls8 unchanged. Classifier8,slots8,QA8/30;leave8 terminal(6 completed,2 failed).
Currentkey_3 freshquota0;no inherited override/account rotation/fallback. Next prepared
classifier:intent-test-hr-60. Workflow-audit-v1.2 is evaluator-only authority:28 proposed,
26 executed,2 blocked/argument violations,6 terminal compliant;fullN30 metrics null.
Legacy scorer/audit/raw history frozen;retrieverN25 .820/.706667 unchanged,goal unmet.
Exclusion-cause labels still stopped. RC1/system/prompts/gold/test unchanged;
Evaluation remains in progress. See latest eval_report and workflow sidecar provenance.

Latest SAME RC1 continuation (no system change):137/338 POSTs,136 valid responses,
1 retained terminal HTTP429 at leave:leave-test-05-UA:0. Current freshkey_2 quota0;
controls8 and all76 earlier terminal calls unchanged. Classifier16,slots16,QA16/30;
leave15 terminal(12completed,3contract-ID failures),1 API-blocked running,14 untouched.
Never resend HTTP429 attempt;frozen resume finalizes its scenariofailure then advances
independent cases. Next unattempted classifier:intent-test-synthetic-policy_question-6.
Workflow auditv1.2 updated API-free:42proposed/39executed/3blocked,12terminalcompliant;
fullN30metricsnull. Trusted-ID guard mismatch and strict reason-detail differences
are documented separately from model errors/retrieval misses/infrastructure. See
continuations/20261114T172007Z and latest eval_report. RC1/prompts/tools/guards/gold/test
and both evaluator amendments unchanged. No new Modeling or account rotation.

Latest SAME RC1 continuation:192/338POSTs,190valid;stop:http_429,currentkey_1quota0.
Classifier23,slots23,QA22/30;leave22terminal/4failed.
Prior terminal calls/controls/failed scenarios unchanged. Never resend HTTP429;
readiness-v1/workflow-v1.2 unchanged, audit recounted without API. No system/prompt/
tool/guard/gold/test changes. Latest dev/test table/defects in eval_report.

Latest SAME RC1 continuation:245/338POSTs,243valid;stop:quota_unknown_or_zero,currentkey_9quota0.
Classifier29,slots29,QA28/30;leave28terminal/5failed.
Prior terminal calls/controls/failed scenarios unchanged. Never resend HTTP429;
readiness-v1/workflow-v1.2 unchanged, audit recounted without API. No system/prompt/
tool/guard/gold/test changes. Latest dev/test table/defects in eval_report.

## Final RC1 Evaluation execution completed (2026-11-14)
Same checkpoint completed259/338POSTs;257responses+2retainedHTTP429;controls8 unchanged.
All30 rows/component terminal. Classifieracc/F1=1;slotsF1=.986547;retrieverN25
Recall.820/MRR.706667 (goalfailed). Judgecoverage29/30,all8full meansnull;draft/final
correctness success24/30,22/30. Routeraction22/30;TP10FP6FN0TN14;unsupportedHR recall5/5.
Leave decision23/30,reason15/30,DB29/30,charges29/30,corrected workflow20/30;raw legacy14/30
retained. Existing audit-v1.2:81proposed78executed3blocked,6contractargumentflags.
Final authority final_summary_workflow_v1_2.json +final_metric_validity/error_analysis/
integrity artifacts. Executioncomplete does not imply full measurement or all goals.
No repeated API attempts to fill gaps;all245 previous terminal calls retained.
Runtime/prompts/guards/tools/data/scoring unchanged. No new Modeling or Deployment.

## Submission preparation accepted scope
User accepts Final Evaluation closed. No new API runs, Modeling iterations or system
fixes. Documentation and offline allowlisted handover only. Current summary blocks
in README/eval_report/CRISP derive from final_summary_workflow_v1_2.json. Demo script
is prospective/conditional,not a performed API smoke or guaranteed behavior.
Public package excludes .env/credential registry/var private runtime/caches/dependencies;
evaluation fixtures,DBs,traces and RC source/protocol remain. See docs/handover.md,
submission_summary.md and demo_script.md. Never call RC1 production-ready or describe
isolated component metrics as E2E accuracy. Packaging checks make zero API calls.

Latest user-authorized demo rehearsal completed (separate from final Evaluation):
21/30 actual model requests,real Chrome/Streamlit v4.1 on fresh unpacked copy;5planned
workflows passed,6native tool calls. No source/prompt/rule/model/test changes or retries.
Allnew private data in var/demo-rehearsal-20261114T191614Z;do not add to submission.
Archive/final test hashes unchanged;temporary copied .env removed. See private report.md.
No remaining-budget generation is authorized just to spend unused9 requests.
This is bounded rehearsal evidence,not E2E accuracy/production readiness.

Compact handover scope:recommended app_v4_1.py and src.app_cli_v4_1;do not remove
versioned files covered by RC1/active manifest hashes. No system/prompt/data/scoring
changes. Optional experiments/snapshots are in separate research-history archive;
see HISTORY_INDEX.md. Offline verifier is scripts/verify_compact_submission.py.
No API calls in packaging checks;no new Modeling/Evaluation run authorized.
