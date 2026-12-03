# OpenAI study amendment — 29 November 2026

The Gemini runs were interrupted by daily service limits. The revised comparison uses a new provider and starts a separate cohort. Gemini attempts remain historical evidence and do not fill any cells in this comparison. This change was made after seeing partial Gemini outcomes; it is not an outcome-blind preregistration.

The approved datasets, G01–G20, H01–H20, scorer, search tools, final constraints, role order and three-repair limit are retained. No witness plan is supplied to a model. The original M5 V3 sixty-run baseline is retained separately.

| Comparison | Cases | Repetitions | Conditions | Attempts |
|---|---:|---:|---:|---:|
| Main | 40 | 3 | Generalist and full team | 240 |
| Component removals | 20 hard | 3 | Without feasibility; without repair | 120 |
| Second model | 20 hard | 3 | Generalist and full team | 120 |
| Coordinator model | 20 hard | 3 | Full team with different coordinator | 60 |

The main model is `gpt-4.1-mini-2025-04-14`. The second model is `gpt-4o-mini-2024-07-18`; the alternate coordinator is `gpt-4.1-2025-04-14`. These choices were fixed after development pilots: the smaller model repeated searches until its stage limit, so it was retained as a secondary comparison rather than the main model. A more capable coordinator is a hypothesis to test, not an assumed improvement. These snapshots are available for this study but have announced retirement on 14 January 2027; later reproduction requires checking availability.

Calls use the Responses API, temperature 0, 8,192 output-token limit, no automatic retry, no server-side response storage, a 60-second timeout and at least three seconds between request starts. Each stage has at most 12 requests; each attempt has at most 60. Tools run serially with optional arguments preserved. Every role receives the same added stage-boundary instruction: finish the current role's message using the tools offered, rather than repeating searches to complete other roles. This provider-specific prompt addition was developed only on the separate P00 pilot.

Responses does not expose the old seed setting. Labels 11, 22 and 33 identify repetitions and are not transmitted as seeds. Report variability across repetition means and across runs; do not claim seed control or guaranteed determinism. G01 is also repeated twice with the same configuration as a limited repeatability check. No pilot or repeatability record enters the 540-attempt comparison.

Freeze the source before formal generation. Manifests record the actual source commit, file hashes, dataset hashes, models, settings and case grid. Each request, response, tool result, repair and final outcome is retained. A completed failure is never replaced. Interrupted records require inspection before recovery. One worker holds an exclusive lock; the shared ledger covers development and formal calls. A conservative $4.50 guard leaves a buffer within the $5 credit. Unknown usage retains its reservation; the original guard ignored caching discounts. A later [accounting appendix](CASH_GUARD.md) recognises only discounts reported by the provider initially keeping the same $4.50 cash cap. A dated final funding-buffer update in that appendix raises the global guard to $4.90 within the same approved $5; per-stage and per-attempt request limits remain fixed. The guard is a local estimate, not a billing invoice.

The P00 pilot is operational validation, not evidence that the team always succeeds. Its first version produced one successful generalist and one team stage-limit failure; both remain saved. A second pilot checks the explicit stage boundary. A third pilot checks the more capable main model on the same P00 case. No prompt is tuned on formal cases.

Analysis keeps each case's three repetitions together. Report G20, H20 and combined main results separately, mean and SD, paired case-level bootstrap intervals with 20,000 draws, exploratory sign-flip tests, and success on all three attempts. Compare component removals and the alternate coordinator against the matched H20 full-team subset. All failures remain in denominators. Do not report comparative conclusions until the relevant grid is complete and replay-verified.

At the time of this amendment, dataset permission questions remained open for the restaurant data and the mall dataset terms.

**Subsequent dataset permission update:** Written permission was obtained from the Riyadh Mall dataset owner to redistribute the processed dataset in a public GitHub research repository with proper attribution. The Riyadh Restaurants 20K dataset owner was contacted to clarify redistribution permissions, and confirmation remains pending. See [dataset references and licence checks](../revision/DATA_SOURCES.md). Test completion does not establish redistribution rights.

Sources: [function calling](https://developers.openai.com/api/docs/guides/function-calling), [model retirement dates](https://developers.openai.com/api/docs/deprecations), [4o mini](https://developers.openai.com/api/docs/models/gpt-4o-mini), [4.1 mini](https://developers.openai.com/api/docs/models/gpt-4.1-mini).

## Listed token prices

Prices checked on 29 November 2026, in USD per one million tokens:

| Snapshot | Input | Output |
|---|---:|---:|
| gpt-4.1-mini-2025-04-14 | 0.40 | 1.60 |
| gpt-4o-mini-2024-07-18 | 0.15 | 0.60 |
| gpt-4.1-2025-04-14 | 2.00 | 8.00 |

Estimates ignore caching discounts and retain missing usage as unknown. These are usage-based estimates, not invoices. The [connection recovery appendix](CONNECTION_RECOVERY.md) records the operational continuation policy; it does not change generation settings.
