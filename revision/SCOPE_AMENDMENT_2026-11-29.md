# Study scope amendment — 29 November 2026

## Reason and timing

The study owner approved a smaller Gemini study after free-tier quota and service interruptions. This is a change to the earlier 840-attempt plan, made after partial outcomes had been saved. It is not a new preregistration and is not described as an outcome-blind decision. All saved failures remain included. Cases are selected by the existing original/hard groups, never by their scores.

## Required comparisons

| Comparison | Cases | Repeats | Conditions | Required attempts |
|---|---|---|---|---|
| Main baseline versus full team | G01–G20 and H01–H20 | 3 | 2 | 240 |
| Without feasibility and without repair | H01–H20 | 3 | 2 | 120 |
| Second-model baseline versus full team | H01–H20 | 3 | 2 | 120 |
| Alternative coordinator | H01–H20 | 3 | 1 | 60 |
| Total | | | | 540 |

The original V3 baseline remains separate. The approved CSVs, G01–G20, H01–H20, source commit 797621176f2148d804d111437713a7c1c3d899b8, prompts, models, tool access, scoring, repair ceilings, requested seeds and per-attempt limits stay unchanged. Gemini remains the provider. No provider migration is part of this amendment.

The component-removal, second-model and coordinator conclusions apply only to H01–H20. The main comparison reports original and hard groups separately. Their matched full-team reference comes from the main grid. Every selected case retains all three requested seeds. Complete predefined groups are required for comparative statistics. No completed failure is retried or replaced.

## Existing evidence and honest progress

At amendment preparation, the latest independently verified archives contain 103 main attempts and 97 second-model attempts. The latter comprise 79 hard-case and 18 original-case attempts. Thus 182 saved attempts count toward this 540-attempt design, leaving 358. The 18 second-model original-case attempts remain available as historical supplementary evidence; they are not erased and are not counted toward the 540. These counts include failures and do not establish the number of successful plans. Any later live records require verification before these counts change.

The earlier 840-entry manifests and source snapshots remain intact as the record of the original plan. An intentionally incomplete full manifest for a secondary experiment does not prevent reporting its complete predefined H01–H20 group using scripts/Report_Study_Group.py. The amendment and a group-completion checklist must accompany those reports. The whole revised study is complete only when all four selected groups above are complete and audited.

## Execution

Use the existing frozen controller with --stage main --target-group all for the 240-attempt main grid. For ablation, second_model and strong_coordinator, use --target-group hard. Preserve the registered within-case ordering and queue receipts. Inspect active workers and unfinished journals before resuming. Do not start competing controllers. Readiness checks and bounded temporary-error continuations remain separate from study outcomes. Stop at daily quota, an inspection condition, or the explicit resource cap. Existing controller status may still show the historical full-manifest totals; the table above defines the amended completion target.

## Limits

The revision reduces required attempts by 300; it does not remove Gemini availability limits. Service failures remain reported, so the study measures this recorded execution setting as well as plan quality. Do not claim provider-independent superiority or retrospectively call the amended scope prespecified. Dataset permission questions remain open.
