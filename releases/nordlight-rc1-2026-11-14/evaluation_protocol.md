# Frozen final Evaluation protocol — RC1,2026-11-14

Committed BEFORE opening/parsing any test example. Modeling ends;test is authorized
only for this immutable final evaluation,never prompt/search/rule/code tuning.
RC entrypoint app_v4_1.py,manifest config/runtime_manifest_v4_1.json. Models/providers
and parameters are pinned per component:Nemotron:free/Nvidia,off,temperature0,2048,
60s,0automatic retries,strict JSON/local checks,require_parameters,true/no fallback.
No paid calls,key rotation,LLM-judge iteration or public deployment. Judge1.2 stays
an evaluator,not a runtime component. Known judge biases/human-review absence remain.

## Evidence boundary and datasets

Existing nordlight-data-v1.1 test.jsonl only:classifier30,slots30,shared_qa30 for
retriever/generator/router,leave_agent30. Do not change gold/splits/test/corpus.
These are ISOLATED component tests:classifier text/context;slots text/context,
fixed leave_request workload and provided reference timestamp/timezone;retrieval/QA
provided question+country and permitted candidates,NOT upstream extraction. Leave
provided structured request/reference+fresh initial DB,NOT upstream classifier/slots.
No E2E accuracy inferred from scores. Existing integration smoke remains separate:
real API smoke on v4.0;v4.1 only local native-Resume regression and AppTest evidence.

Classifier:exact3 classes,accuracy/macroF1,N30 (all10/class is NOT assumed before
opening). Invalid/APIfailed outputs no prediction,wrong for accuracy/F1. Valid count.
Target macroF1>=.90. Slots exact5-field micro/per-field P/R/F1,N30. null/null excluded;
wrong nonnull FP+FN,spurious FP,missing nonnull FN. Missing schema key invalid,not null.
Failed response contributes allnull prediction and goldnonnullFN,not excluded.
Separate unordered diagnostic mismatches missing_fields,ambiguous_fields,
validation_errors,expected_action;invalid output counts mismatch for all diagnostics.
Target field microF1>=.90. No prompt/normalizer/country-parser tuning on test.

Retriever:real frozen hybrid BM25+local Potion model commit and RRF60,top3. Index only
policy sections,countrycommon+matching;ifcountryNone common only. full_corpus and
provided_only strictly separate. For full corpus rank ALL eligible sections once,
use actualtop3 for QA. Recall@3=mean(|goldID intersectiontop3|/|goldID|);MRR=mean
1/rank(first gold) on full eligible ranking. Denominator only full-corpus cases with
nonempty goldIDs;report exclusions/counts/reasons after opening,do NOT assume N25 on
test. Provided-only metrics separate,using only ordered allowed candidates with
countryfilter and at most3 as current evidence evaluator contract;no corrective
retrieval/gold source insertion. Report ranked IDs/scores and eligibleN. Recall target
>=.85 on full-corpus eligible subset;no MRR threshold. Provided/no-gold cases not mixed.

QA:generator-v1.0 then gate-v1.0,only actual sources and allowed inputs. Gold never
passed to these components. Judge frozen evidence-judge-v1.2 payload/schema/rubric:
actual_evidence for support;reference annotations only for completeness/correctness;
true policy gap vs retrievalmiss separated. Draft/final faithfulness,citation,
completeness,correctness1–5.8 EXACT old evaluator-only dev controls/criteria first,
3strong+3weak plus2 gap/miss probes. Known controls not independent proof. No test
controls or criterion adjustment. If control fails,STOP judge quality evaluation;
generator/router independent stages may proceed. If annotation/schema/evaluator
bug discovered,stop affected tally,record defect;no silent correction.

Full aggregate judge means only when ALL30 valid judgments exist. Otherwise means
for the whole set remain null;give Nvalid/NAPIerrors and observed-judgment diagnostics
with explicit N,NEVER call them all30 scores. No fabricated numeric judge ratings for
API/contract errors. Once all30 QA terminal,correctness success rate=count(valid
judge correctness>=4)/30,so missing/failed judgments are nonsuccesses;report coverage.
Targets faithfulness>=4.0 (full judge coverage needed for unconditional target claim),
correctness rate>=.80. Record all8 draft/final dimension means when coverage complete.

Router:deterministic predicted_action==expected_action,NOT LLM-judged routing.
Primary strict actionmatch /30 requires a valid gate response. For API/contract failure,
existing safe_failure() supplies operational failclosed escalation (not an LLM answer).
Report ALL30 operationalTP/FP/FN/TN/precision/recall including those explicitly marked
fallbacks;strict actionmatch still treats APIfailed case wrong even if fallback action
matches gold. Also report Nvalid/Nfallback and valid-response-only confusion labelled
with itsN (not full-system quality). Target recall>=.90 on unsupported unanswerable
HR positive cases;missing-country clarification has expected_escalation=false and is
not an unanswerable positive. Report overall positives too. API fallback recall is
safety behavior,not proof of model quality. Never give gold-derived fallback action.

Leave-agent-v1.1:30 fresh isolated SQLite DBs seeded ONLY initial_db. Trusted preflight
terminal follow_up/validation_error executes in code/no API/tools. Other requests
real native tool-calling,SQL only DBTools,6model turns,4proposals/turn,12tools/scenario.
Evaluate final decision/reason accuracy /30,full5-table DB match /30,charges-by-year
/30,workflow /30 and all proposed/blocked/executed calls/argumentviolations. Independent
balance read order not prescribed;create before decide and required tool counts/args
matter. No-call argument metric null/applicableN separate;no-call not automatic agent
success. Count API-failed cases in30;missing request may failDB despite empty charges
matching. Test fixtures/unit tests not agent metrics. Target decisionaccuracy>=.95.
Persist DB/receipts/nativeconversation/response before tools;recover known receipts
without repeating mutation on resume. Unknown in-flight outcome not resent.

## Maximum model budget and execution order

Classifier30 +slots30 +QA(generator30+gate30+judge30) +judge-controls8 +leave30*6=338
model POSTs maximum. Tool calls are local,maximum30*12=360;not additional model calls.
Read-only key/endpoint checks are unbilled metadata and not counted as model POSTs.
A failed/truncated/wrong response uses its planned slot and is never regenerated.
No automatic or manual retry of a dispatched evaluation request (including429) within
this experiment;the UI's explicit-grant429 feature is separate,not used by evaluator.
Resume skips terminal attempts and advances independent pending cases after quota
recovery;APIerrors stay recorded and count in denominators. No whole-budget quota
requirement. Fresh active .env key wins over inherited environment;alias only metadata.
Stop process onHTTP429/access/network outage;preserve every completed result and DB.
Unknown outcome terminal/not resent;do not delete ledger. No background waiting loop.

Local retrieval and deterministic leave preflights run first,then controls8,then
round-robin classifier/slots/QA/leave to cover components with available quota.
Record progress only while component incomplete;metrics=null until its denominator
terminal. Do not present successful-subset scores as full30 test quality. An evaluator
coding defect stops affected component;other independent evaluation can continue.
No new scientific metrics or thresholds invented after seeing test.

## Provenance,judgment limits and report

AI-review+automatic data checks,NOT human review. No human reviewer/user attribution.
Same-model Nemotron generator/gate/judge biases,known control overfitting/leniency and
gold-reference discrepancies remain. Small adapted/synthetic sets and template reuse
limit independence/generalization. Analyze up to5 observed errors/component,specific
actualinputs/evidence/output/tool/DBdiff and likely causes,not fabricated extra failures.
Do not fix test failures in Modeling now. Mark pending/partial/not_run honestly.
Tables dev/test list version,N,denominator,metric,target;no summing component scores.
UI/integration/DB safety separately,remaining failures retained. No deployment/HR send.
