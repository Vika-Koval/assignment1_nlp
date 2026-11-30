---
name: write-eval
description: Create an evaluation set and metric script for one pipeline component (classifier, slot extractor, retriever, generator, escalation router, leave agent). Use whenever a component is added or changed.
---
1. Use the requested component; ask only if unspecified. Read its module in `src/` to learn input/output format.
2. Reuse prepared dev/test datasets described in `data/eval/README.md`. The shared QA set
   serves retriever, answer_generator and escalation_router: preserve ids, splits and families.
   Do not regenerate or overwrite gold to match predictions. Additional data requires explicit
   authorization and the project provenance/synthesis rules.
3. Pick metrics from AGENTS.md for that component type; justify the choice in one line.
4. Write `evals/eval_<component>.py` that runs the component on the set and saves
   `evals/results/<component>.json` (metrics + per-example outputs).
5. For LLM-judge metrics: write the rubric in the file, use scale 1-5, and print 3 examples of
   a high score and 3 of a low score to show the judge can distinguish them.
6. Append up to 5 actual dev failures (cause/fix) to docs/eval_report.md. If fewer exist,
   do not invent more. If API is unconfigured/unavailable, record not_run and metrics=null,
   with no fabricated failures or mock performance metrics.

Current phase: Modeling authorized for architecture, src/llm.py, intent_classifier,
slot_extractor, CLI and dev-only evaluation. Other components and UI are not authorized.

Data review policy (user override, 2026-11-12): mandatory 20% human data review is replaced
by auxiliary AI-review and automatic checks. Import AI results with actual reviewer, source,
case IDs, scope and limitations. Human review was not performed; never record the user as
reviewer or treat AI results as human approval. AI may miss errors and cannot guarantee gold.
Reuse dataset version nordlight-data-v1.1 and document any gold corrections independently
of component outputs. This changes data review only; component metrics and their reporting
requirements in AGENTS.md remain unchanged. The current user instruction authorizes only the two components and dev evaluation.

Modeling scope update (2026-11-12): Data preparation v1.1 accepted. Do not regenerate
data or change gold/splits/test. Evaluate only dev; component inputs must exclude gold and
service metadata. Local transport/schema tests are separate from real API evaluation.
