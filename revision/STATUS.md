# Final review status — 3 December 2026

All 540 new OpenAI attempts are complete and replay-verified: the main G20/H20 comparison (240), component removals (120), second model (120) and alternate coordinator (60). Raw journals, model settings, source and data hashes, complete case grids and final scores were checked. Every completed failure remains in the results.

On H01–H20, constraint success was 80.00% for the generalist and 76.67% for the full team. The paired difference was −3.33 percentage points (95% interval −15.00 to 8.33), so the study does not establish a clear advantage for either system.

The approved CSVs, G01–G20 and original sixty-record M5 V3 baseline remain unchanged. The added H01–H20 and their twenty separately checked feasible examples also remain fixed. Partial Gemini results and the earlier M6 experiment are historical evidence, outside this comparison. The [provider amendment](../openai_study/PROTOCOL.md) records the change and fixed settings.

## Completed work

- [Original M5 V3 recheck](reports/M5_V3_RECHECK.md): all sixty records, original scores, variability, pass³ and failure examples.
- [Revised comparison](../reports/openai_review/M6_REVISED_RESULTS.md): complete matched results, component/model checks, uncertainty, failures and resource use.
- [Per-attempt costs and repairs](../reports/openai_review/COSTS_AND_REPAIRS.csv).
- [Complete raw evidence and checksums](../openai_study/evidence/complete/EVIDENCE_MANIFEST.json).
- Shared whole-plan checking and at most three outer repairs; twenty-three revision tests and five provider tests passed before generation. The original baseline suite previously passed fifty-three tests with no skips.

The frozen generation source is M5 commit `b1847286cadf7d64c4003619fae54841da2e2297`. Later reporting changes do not replace that source. OpenAI labels 11/22/33 are repetitions, not API seeds. Two G16 repetition-22 local setup failures remain identified in the denominator; a separate whole-G16 sensitivity is clearly marked post-hoc. See the [connection appendix](../openai_study/CONNECTION_RECOVERY.md).

## Dataset permission status

Written permission was obtained from the Riyadh Mall dataset owner to redistribute the processed dataset in a public GitHub research repository with proper attribution. The Riyadh Restaurants 20K dataset owner was contacted, and redistribution permission remains pending.

The current permission status is documented in [dataset sources](DATA_SOURCES.md). Completing the experiments does not establish redistribution rights. No claim of complete redistribution clearance is made.
