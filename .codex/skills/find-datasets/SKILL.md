---
name: find-datasets
description: Search for existing public datasets before generating any data. Use at the start of the Data understanding phase, always BEFORE gen-synthetic-data.
---
1. For each data need (policies/documents, intent classification incl. out-of-scope,
   labeled QA for retrieval/generation, leave-request examples) search for existing options:
   Hugging Face datasets, Kaggle, GitHub, public handbooks (e.g. GitLab Handbook), CLINC150, Banking77.
2. For each candidate record: name, link, license, size, what it covers, fit (good / partial / no) and why.
3. Write the table to `docs/crisp-dm.md` under "Data understanding".
4. Decide per need: use as is / adapt / synthesize. Verify availability, pinned revision,
   license/NOTICE and actual schema before importing selected files. Download only required
   artifacts, preserve originals, record hashes and dataset origin in docs/crisp-dm.md.
5. Adapted records require source URL/revision/license, upstream origin (real/adapted/synthetic),
   original id (or file + split + row/turn locator), original split, parent ids and transformations.
   Preserve attribution and license notices. Missing fields stay missing: do not infer country,
   employee or date labels from unrelated source fields.
6. Only needs marked "synthesize" go to gen-synthetic-data. For mixed needs, separate adaptation
   from synthetic gap-filling with its own gap, rationale, scope and approval. Invented utterances,
   scenarios or field values are synthetic even with external parents; retain parent provenance.
   Human relabeling of existing text is adaptation.
7. Show findings and unresolved decisions to the user; wait for approval of synthetic scope
   and fictional rules before generation. Adaptation approval alone does not authorize synthesis.
   Stay in Data understanding until authorized to move on.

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
