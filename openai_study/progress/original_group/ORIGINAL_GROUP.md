# Completed original-case comparison

This is the complete predefined G01–G20 group: twenty cases, three repetitions and two systems, giving 120 attempts. The harder cases and secondary comparisons are still running. This report does not claim completion of the full 540-attempt study. The historical M5 V3 baseline remains separate.

| Metric | Generalist mean ± SD | Full team mean ± SD | Team minus generalist, 95% paired interval |
|---|---:|---:|---|
| APM | 85.611 ± 1.988 | 88.556 ± 3.966 | 2.945 [-2.500, 8.556] |
| RBM | 86.667 ± 2.887 | 90.000 ± 5.000 | 3.333 [-3.333, 10.000] |
| HBM | 86.667 ± 2.887 | 90.000 ± 5.000 | 3.333 [-3.333, 10.000] |
| IFR | 81.667 ± 2.887 | 83.333 ± 2.887 | 1.667 [0.000, 5.000] |
| RTC | 97.778 ± 2.546 | 96.667 ± 5.774 | -1.111 [-5.000, 1.667] |
| constraint_pass | 81.667 ± 2.887 | 83.333 ± 2.887 | 1.667 [0.000, 5.000] |
| violation_count | 0.217 ± 0.058 | 0.200 ± 0.050 | -0.017 [-0.083, 0.033] |
| repair_rounds | 0.167 ± 0.176 | 0.267 ± 0.153 | 0.100 [-0.033, 0.283] |
| tool_calls | 6.750 ± 0.755 | 7.083 ± 1.026 | 0.333 [-0.233, 0.867] |
| http_requests | 7.817 ± 0.978 | 11.450 ± 1.226 | 3.633 [3.233, 4.017] |
| system_wall_seconds | 26.740 ± 3.890 | 38.459 ± 5.515 | 11.719 [8.292, 14.804] |

SD is across the three repetition means. No API seed was sent. Intervals resample paired case averages while keeping all three repetitions together. Binary scores are percentages; time is seconds; other counts retain their natural units.

## Success on all three repetitions

| Outcome | Generalist | Full team |
|---|---:|---:|
| IFR | 80.00% | 80.00% |
| constraint_pass | 80.00% | 80.00% |

## Known setup incident and sensitivity check

Two G16 repetition-22 attempts failed immediately when the recovery process lacked internet access. Both remain in the primary table. To check their influence, this explicitly post-hoc sensitivity analysis excludes G16 entirely: all three repetitions from both systems, six attempts. It does not delete data or replace the primary results. G16 also contains a separate connection timeout in the generalist repetition 11. This whole-case sensitivity removes those transport effects together; it does not isolate the effect of the two setup failures alone.

| Outcome without G16 | Generalist | Full team | Difference and 95% interval |
|---|---:|---:|---|
| IFR | 84.211% | 84.211% | 0.000 [0.000, 0.000] |
| constraint_pass | 84.211% | 84.211% | 0.000 [0.000, 0.000] |

The interval includes zero, so the original group does not establish a clear success advantage. These original requests have no new distance, hotel-cost or balanced-interest limits. The harder-case group is needed to address those questions. No result here is used to tune the held-out hard-case prompts.


[Complete original-group records and source snapshots](original-G20-120.tar.xz) · [Archive checksum](ORIGINAL_EVIDENCE_MANIFEST.json). Verification uses the approved datasets in the repository.
