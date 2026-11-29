# Revised experiment results

Status: **complete**. Records: 240/240. Evidence: live.

## Original cases

| Metric | Condition | Mean | SD of repetition means | Pass on all three runs |
|---|---|---:|---:|---:|
| APM | baseline | 85.611 | 1.988 | — |
| APM | treatment | 88.556 | 3.966 | — |
| RBM | baseline | 86.667 | 2.887 | — |
| RBM | treatment | 90.000 | 5.000 | — |
| HBM | baseline | 86.667 | 2.887 | — |
| HBM | treatment | 90.000 | 5.000 | — |
| IFR | baseline | 81.667 | 2.887 | 80.0% |
| IFR | treatment | 83.333 | 2.887 | 80.0% |
| RTC | baseline | 97.778 | 2.546 | — |
| RTC | treatment | 96.667 | 5.774 | — |
| constraint_pass | baseline | 81.667 | 2.887 | 80.0% |
| constraint_pass | treatment | 83.333 | 2.887 | 80.0% |
| violation_count | baseline | 0.217 | 0.058 | — |
| violation_count | treatment | 0.200 | 0.050 | — |
| repair_rounds | baseline | 0.167 | 0.176 | — |
| repair_rounds | treatment | 0.267 | 0.153 | — |
| tool_calls | baseline | 6.750 | 0.755 | — |
| tool_calls | treatment | 7.083 | 1.026 | — |
| system_wall_seconds | baseline | 26.740 | 3.890 | — |
| system_wall_seconds | treatment | 38.459 | 5.515 | — |

Paired differences use one average per case, keeping its three repetitions together. The JSON report includes 95% bootstrap intervals and paired sign-flip tests. Secondary comparisons are exploratory; a small numerical lead is not automatically evidence of improvement.

## Hard cases

| Metric | Condition | Mean | SD of repetition means | Pass on all three runs |
|---|---|---:|---:|---:|
| APM | baseline | 81.667 | 7.638 | — |
| APM | treatment | 76.667 | 5.774 | — |
| RBM | baseline | 81.667 | 7.638 | — |
| RBM | treatment | 76.667 | 5.774 | — |
| HBM | baseline | 81.667 | 7.638 | — |
| HBM | treatment | 76.667 | 5.774 | — |
| IFR | baseline | 81.667 | 7.638 | 70.0% |
| IFR | treatment | 76.667 | 5.774 | 55.0% |
| RTC | baseline | 100.000 | 0.000 | — |
| RTC | treatment | 100.000 | 0.000 | — |
| constraint_pass | baseline | 80.000 | 8.660 | 65.0% |
| constraint_pass | treatment | 76.667 | 5.774 | 55.0% |
| violation_count | baseline | 0.200 | 0.087 | — |
| violation_count | treatment | 0.233 | 0.058 | — |
| repair_rounds | baseline | 0.283 | 0.104 | — |
| repair_rounds | treatment | 0.133 | 0.029 | — |
| tool_calls | baseline | 9.483 | 1.298 | — |
| tool_calls | treatment | 12.450 | 0.867 | — |
| system_wall_seconds | baseline | 31.482 | 4.247 | — |
| system_wall_seconds | treatment | 49.795 | 2.965 | — |

Paired differences use one average per case, keeping its three repetitions together. The JSON report includes 95% bootstrap intervals and paired sign-flip tests. Secondary comparisons are exploratory; a small numerical lead is not automatically evidence of improvement.

## Combined cases

| Metric | Condition | Mean | SD of repetition means | Pass on all three runs |
|---|---|---:|---:|---:|
| APM | baseline | 83.639 | 2.961 | — |
| APM | treatment | 82.611 | 1.254 | — |
| RBM | baseline | 84.167 | 2.887 | — |
| RBM | treatment | 83.333 | 1.443 | — |
| HBM | baseline | 84.167 | 2.887 | — |
| HBM | treatment | 83.333 | 1.443 | — |
| IFR | baseline | 81.667 | 3.819 | 75.0% |
| IFR | treatment | 80.000 | 2.500 | 67.5% |
| RTC | baseline | 98.889 | 1.273 | — |
| RTC | treatment | 98.333 | 2.887 | — |
| constraint_pass | baseline | 80.833 | 3.819 | 72.5% |
| constraint_pass | treatment | 80.000 | 2.500 | 67.5% |
| violation_count | baseline | 0.208 | 0.038 | — |
| violation_count | treatment | 0.217 | 0.038 | — |
| repair_rounds | baseline | 0.225 | 0.066 | — |
| repair_rounds | treatment | 0.200 | 0.075 | — |
| tool_calls | baseline | 8.117 | 0.450 | — |
| tool_calls | treatment | 9.767 | 0.703 | — |
| system_wall_seconds | baseline | 29.111 | 0.576 | — |
| system_wall_seconds | treatment | 44.127 | 2.692 | — |

Paired differences use one average per case, keeping its three repetitions together. The JSON report includes 95% bootstrap intervals and paired sign-flip tests. Secondary comparisons are exploratory; a small numerical lead is not automatically evidence of improvement.

## Failure analysis

Labels: no output; unknown dataset place; repeated activity; budget; distance; interest quota; structure; missing information; selection not found in searched candidates. All failed records remain in the denominator. A missing plan receives a recorded no-output violation; it is not treated as a plan with zero travel violations.

See SUMMARY.json for counts and real examples. Component-removal results are needed before linking a common failure to a particular design choice.


[Complete main evidence manifest and archive checksums](evidence/MAIN_EVIDENCE_MANIFEST.json). Extract all four archives together to replay every main attempt. The secondary comparisons remain separate and incomplete.
