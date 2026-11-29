# Review update — 29 November 2026

The active comparison now uses OpenAI after the Gemini service repeatedly reached daily limits. This is a new 540-attempt study; saved Gemini records remain separate historical evidence. The [provider amendment](../openai_study/PROTOCOL.md) records the models, repetitions, common tools, repair limits and analysis plan. The [earlier status](reports/STATUS_GEMINI_2026-11-29.md) is retained as history; its Gemini reset schedule is no longer active.

The approved CSVs, G01–G20 and original sixty-record M5 V3 baseline remain unchanged. H01–H20 and all twenty feasible examples remain fixed. The checking tools and three-repair limit are implemented. All 23 revision tests and five new provider checks passed. Development results are in the [pilot review](../openai_study/PILOT_REVIEW.json); they are excluded from formal results.

The new worker started on 29 November from frozen M5 source commit `b1847286cadf7d64c4003619fae54841da2e2297`. It saves every completed attempt and failure, records raw tool/API journals, and uses a shared conservative spending guard. An initial same-configuration repeatability check is separate from the 540 attempts. OpenAI repetition labels are not transmitted as API seeds. The Mac is kept awake while the worker runs.

## Completed M5 work

The [M5 report](https://github.com/BashaierAwal/riyadh-travel-planner-m5-final/blob/main/reports/M5_REPORT.md) contains the original V3 scores, variation, pass³, failed-run examples, usage-based cost estimates, added-case rules, the checking and repair method, related work and dataset references. All sixty baseline records were rechecked. The original test suite passed 53 tests with no skips in the prior final verification; no baseline generation or scoring code was changed by this provider migration.

## Work in progress

All 540 new attempts are required: main G20/H20 comparison (240), H20 component removals (120), H20 second-model comparison (120), and H20 alternate coordinator (60). No complete comparative result is claimed yet. After generation, replay all journals, compute paired case-level intervals and pass³, insert real failure examples and resource use into the M6 report, and check both project links.

## Remaining group evidence

Restaurant redistribution permission and clarification of the mall dataset terms are still needed from the group. These points remain visible in [dataset sources](DATA_SOURCES.md); completing the experiments does not resolve them.
