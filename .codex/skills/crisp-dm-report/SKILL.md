---
name: crisp-dm-report
description: Update docs/crisp-dm.md and the final report after finishing a project phase or an evaluation iteration.
---
1. Add a section for the finished phase: what was done, decisions, why, artifacts (file paths).
2. For evaluation iterations: table with metric before/after and the change that caused it.
3. Keep it short and factual; no claims without a file or metric to back them.

For data review, distinguish automatic audit, auxiliary AI-review and actual human review.
Current user decision replaces mandatory 20% human data review with AI-review + automatic
checks. State reviewed case counts and scope, source artifact, actual AI reviewer, fixes,
version and limitations. Human review was not performed; never attribute it to the user.
AI may miss errors and does not guarantee gold correctness. Do not report data audit counts
as component performance or infer authorization to begin Modeling.

Modeling scope update (2026-11-12): Data preparation v1.1 accepted. Do not regenerate
data or change gold/splits/test. Evaluate only dev; component inputs must exclude gold and
service metadata. Local transport/schema tests are separate from real API evaluation.
