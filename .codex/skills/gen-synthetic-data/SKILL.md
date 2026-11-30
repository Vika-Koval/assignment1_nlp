---
name: gen-synthetic-data
description: Generate synthetic HR policies and labeled examples ONLY for separately justified and approved needs marked "synthesize" by find-datasets. Use in the Data preparation phase.
---
Preconditions: find-datasets has been run; its table, per-need decisions and source audit
exist in docs/crisp-dm.md. Synthetic scope and fictional business rules must be approved
by the user, and Data preparation authorized. Otherwise complete authorized research and
ask only for unresolved decisions; do not generate.

1. For every synthetic subset document separately: uncovered need, searched external options
   and why insufficient, intended fields/cases/count, approved rule version and approval.
   An "adapt" decision alone never authorizes synthesis. Invented utterances or inserted
   country/employee/date values are synthetic derivatives with parent provenance and their
   own synthetic rationale; human relabeling of existing text is adaptation.
2. Preserve external originals. Adapted records retain source URL/revision/license,
   upstream origin (real/adapted/synthetic), original record/split/turn locator, parent ids
   and transformations; retain attribution and license notices. External synthetic data is
   not real employee data. Missing slots stay missing unless synthetic filling is approved.
3. Policies: write 6-8 explicitly fictional Nordlight files in data/policies/*.md from approved
   company rules (leave, onboarding, benefits, remote work, expenses, training), with stable
   ids and numbered sections. Public handbooks may inform structure; copying/adapting text
   requires provenance and license compliance and must not transfer another company's rules.
4. Leave documented topic gaps for escalation. Generate only approved labeled subsets:
   answerable/partially answerable/unanswerable/OOS questions and complete/incomplete leave
   requests, with gold labels and gold source ids where evidence exists. Keep adapted public
   examples identifiable; review CLINC labels against Nordlight scope. Keep parents, dialogue
   turns, paraphrases and derivatives within one split to prevent leakage.
5. Synthetic records carry a rationale id, rule version, creation method/model/prompt version
   (if applicable), parent ids if any and review status. Record real/adapted/synthetic origins
   and justification in docs/crisp-dm.md.
6. Use auxiliary AI-review and automatic validation; the user's current instruction replaces
   mandatory 20% human data review. Record actual AI reviewer, source artifact, reviewed case
   IDs, full-record versus targeted scope, findings and corrections. Never report AI-review
   as human review. No human review was performed; do not name the user as reviewer.
   AI can miss errors; AI-review and automatic checks do not guarantee gold correctness.
   Keep the existing 48-case sample as review evidence, not a mandatory human approval gate.
   For partially answerable QA, unsupported_parts contains only unsupported subquestions,
   never the entire mixed supported/unsupported question. Fix templates and derived copies.

Project rule reference: Nordlight v1.0 in docs/crisp-dm.md is approved (2026-11-12).
Annual leave limits are UA 24 / PL 26 / DE 30 working days/year. For annual and unpaid,
start/end are inclusive but only Monday–Friday excluding the employment-country company
holidays are charged, including UA. Calendar-day sick thresholds and overlap checks remain
separate. Do not reintroduce calendar-day annual leave for UA. Follow the complete approved
rules in the log. Approval of rules alone does not authorize generation or Modeling;
Data preparation is now explicitly authorized (2026-11-12) for the scoped policies,
calendars and four 60-record dev/test datasets in docs/crisp-dm.md, including synthetic
intent/slot gap filling with provenance. Modeling is now authorized only for architecture, shared LLM client, intent_classifier,
slot_extractor, CLI and their dev-only evaluation. Other components/UI remain unauthorized. Auxiliary AI-review + automatic checks replace mandatory
human data review; human_review is not_performed, reviewer=null, required=false.

Modeling scope update (2026-11-12): Data preparation v1.1 accepted. Do not regenerate
data or change gold/splits/test. Evaluate only dev; component inputs must exclude gold and
service metadata. Local transport/schema tests are separate from real API evaluation.
