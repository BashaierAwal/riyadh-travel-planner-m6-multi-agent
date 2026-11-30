# Changes after the review

The approved datasets and original twenty requests have been kept. The original sixty M5 V3 records remain the baseline evidence; their scores have not been replaced by new runs.

| Review point | Change and evidence |
|---|---|
| Make the test cases more challenging | Added H01–H20 with daily distance, hotel-cost and balanced-interest rules. Each has a separately checked feasible example. See [case files](revision/cases/). |
| Make the feasibility role check a whole plan | The specialist builds a complete draft and can call the common checker. The saved journals show which tools it actually uses. See [workflow](revision/workflow.py). |
| Add a bounded repair loop | Both systems receive the same checker feedback and may make up to three repairs. Initial plans, later plans and rule changes are logged. |
| Clarify the original baseline | The sixty original V3 records were independently rechecked. Mean scores, variability, pass³ and real failures remain in the [baseline recheck](revision/reports/M5_V3_RECHECK.md). |
| Add comparisons and uncertainty | All 540 attempts are complete and replayed: the matched forty-case main comparison, two component removals, second model and alternate coordinator. Means, SD, paired intervals and pass³ are in the [completed results](reports/openai_review/M6_REVISED_RESULTS.md). |
| Check repetition and resource use | A separate G01 check returned two readable, identical OpenAI plans under the same configuration. No API seed was sent. The study logs tokens, time, repairs and failures; estimates remain separate from invoices. |
| Cite data and clarify permissions | Sources and licence labels are documented in [dataset references](revision/DATA_SOURCES.md). Restaurant sharing permission and the mall terms are still awaiting group evidence. |

The original Gemini revision stopped repeatedly at daily service limits. The active OpenAI comparison is a separate cohort; it does not pool historical Gemini results. The provider change and development-only adjustments are dated in the protocol. The new experiments and final comparisons are complete. On H01–H20, constraint success was 80.00% for the generalist and 76.67% for the full team. The paired difference was −3.33 percentage points (95% interval −15.00 to 8.33), so the study does not establish a clear advantage for either system.
