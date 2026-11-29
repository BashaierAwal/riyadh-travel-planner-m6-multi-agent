# Revised experiment results

Status: **complete**. Records: 120/120. Evidence: live.

## Hard cases

| Metric | Condition | Mean | SD of repetition means | Pass on all three runs |
|---|---|---:|---:|---:|
| APM | without_feasibility | 70.000 | 5.000 | — |
| APM | without_repair | 58.333 | 5.774 | — |
| RBM | without_feasibility | 70.000 | 5.000 | — |
| RBM | without_repair | 58.333 | 5.774 | — |
| HBM | without_feasibility | 70.000 | 5.000 | — |
| HBM | without_repair | 58.333 | 5.774 | — |
| IFR | without_feasibility | 70.000 | 5.000 | 35.0% |
| IFR | without_repair | 58.333 | 5.774 | 25.0% |
| RTC | without_feasibility | 98.889 | 0.962 | — |
| RTC | without_repair | 97.222 | 0.962 | — |
| constraint_pass | without_feasibility | 70.000 | 5.000 | 35.0% |
| constraint_pass | without_repair | 55.000 | 5.000 | 25.0% |
| violation_count | without_feasibility | 0.300 | 0.050 | — |
| violation_count | without_repair | 0.767 | 0.153 | — |
| repair_rounds | without_feasibility | 0.333 | 0.076 | — |
| repair_rounds | without_repair | 0.000 | 0.000 | — |
| tool_calls | without_feasibility | 10.600 | 0.100 | — |
| tool_calls | without_repair | 11.833 | 1.151 | — |
| system_wall_seconds | without_feasibility | 42.607 | 1.526 | — |
| system_wall_seconds | without_repair | 47.592 | 3.848 | — |

Paired differences use one average per case, keeping its three repetitions together. The JSON report includes 95% bootstrap intervals and paired sign-flip tests. Secondary comparisons are exploratory; a small numerical lead is not automatically evidence of improvement.

## Combined cases

| Metric | Condition | Mean | SD of repetition means | Pass on all three runs |
|---|---|---:|---:|---:|
| APM | without_feasibility | 70.000 | 5.000 | — |
| APM | without_repair | 58.333 | 5.774 | — |
| RBM | without_feasibility | 70.000 | 5.000 | — |
| RBM | without_repair | 58.333 | 5.774 | — |
| HBM | without_feasibility | 70.000 | 5.000 | — |
| HBM | without_repair | 58.333 | 5.774 | — |
| IFR | without_feasibility | 70.000 | 5.000 | 35.0% |
| IFR | without_repair | 58.333 | 5.774 | 25.0% |
| RTC | without_feasibility | 98.889 | 0.962 | — |
| RTC | without_repair | 97.222 | 0.962 | — |
| constraint_pass | without_feasibility | 70.000 | 5.000 | 35.0% |
| constraint_pass | without_repair | 55.000 | 5.000 | 25.0% |
| violation_count | without_feasibility | 0.300 | 0.050 | — |
| violation_count | without_repair | 0.767 | 0.153 | — |
| repair_rounds | without_feasibility | 0.333 | 0.076 | — |
| repair_rounds | without_repair | 0.000 | 0.000 | — |
| tool_calls | without_feasibility | 10.600 | 0.100 | — |
| tool_calls | without_repair | 11.833 | 1.151 | — |
| system_wall_seconds | without_feasibility | 42.607 | 1.526 | — |
| system_wall_seconds | without_repair | 47.592 | 3.848 | — |

Paired differences use one average per case, keeping its three repetitions together. The JSON report includes 95% bootstrap intervals and paired sign-flip tests. Secondary comparisons are exploratory; a small numerical lead is not automatically evidence of improvement.

## Failure analysis

Labels: no output; unknown dataset place; repeated activity; budget; distance; interest quota; structure; missing information; selection not found in searched candidates. All failed records remain in the denominator. A missing plan receives a recorded no-output violation; it is not treated as a plan with zero travel violations.

See SUMMARY.json for counts and real examples. Component-removal results are needed before linking a common failure to a particular design choice.
