# Revised M6 comparison

All 540 registered OpenAI attempts are complete and independently replayed. Completed failures remain in every denominator. The original M5 V3 baseline and partial Gemini experiments are separate historical evidence.

## Main comparison

| Cases | Metric | Generalist | Full team | Team minus generalist, 95% interval |
|---|---|---:|---:|---|
| original | APM | 85.61 ± 1.99 | 88.56 ± 3.97 | 2.94 [-2.50, 8.56] |
| original | RBM | 86.67 ± 2.89 | 90.00 ± 5.00 | 3.33 [-3.33, 10.00] |
| original | HBM | 86.67 ± 2.89 | 90.00 ± 5.00 | 3.33 [-3.33, 10.00] |
| original | IFR | 81.67 ± 2.89 | 83.33 ± 2.89 | 1.67 [0.00, 5.00] |
| original | RTC | 97.78 ± 2.55 | 96.67 ± 5.77 | -1.11 [-5.00, 1.67] |
| original | constraint_pass | 81.67 ± 2.89 | 83.33 ± 2.89 | 1.67 [0.00, 5.00] |
| hard | APM | 81.67 ± 7.64 | 76.67 ± 5.77 | -5.00 [-15.00, 5.00] |
| hard | RBM | 81.67 ± 7.64 | 76.67 ± 5.77 | -5.00 [-15.00, 5.00] |
| hard | HBM | 81.67 ± 7.64 | 76.67 ± 5.77 | -5.00 [-15.00, 5.00] |
| hard | IFR | 81.67 ± 7.64 | 76.67 ± 5.77 | -5.00 [-15.00, 5.00] |
| hard | RTC | 100.00 ± 0.00 | 100.00 ± 0.00 | 0.00 [0.00, 0.00] |
| hard | constraint_pass | 80.00 ± 8.66 | 76.67 ± 5.77 | -3.33 [-15.00, 8.33] |
| combined | APM | 83.64 ± 2.96 | 82.61 ± 1.25 | -1.03 [-7.22, 5.00] |
| combined | RBM | 84.17 ± 2.89 | 83.33 ± 1.44 | -0.83 [-7.50, 5.83] |
| combined | HBM | 84.17 ± 2.89 | 83.33 ± 1.44 | -0.83 [-7.50, 5.83] |
| combined | IFR | 81.67 ± 3.82 | 80.00 ± 2.50 | -1.67 [-7.50, 4.17] |
| combined | RTC | 98.89 ± 1.27 | 98.33 ± 2.89 | -0.56 [-2.50, 0.83] |
| combined | constraint_pass | 80.83 ± 3.82 | 80.00 ± 2.50 | -0.83 [-6.67, 5.00] |

On H01–H20, the full-team difference was -3.33 percentage points (95% paired interval -15.00 to 8.33). The interval includes zero, so these cases do not establish a clear advantage for either system. This conclusion concerns the complete final-plan checks on this fixed dataset; it does not establish booking feasibility.


Values are percentages except where indicated. ± is the sample SD of the three repetition means. The OpenAI Responses API did not support a seed parameter in our experimental setup. Therefore, three repetitions were conducted for each test case under identical settings within each configuration. Labels 11, 22 and 33 identify repetitions rather than fixed generation seeds. Intervals resample paired case averages, keeping all three repetitions together. SD across individual runs and exploratory sign-flip tests are in the JSON.

## Success on all three repetitions

| Cases | Generalist | Full team |
|---|---:|---:|
| original | 80.0% | 80.0% |
| hard | 65.0% | 55.0% |
| combined | 72.5% | 67.5% |

## Component and coordinator comparisons

Matched H01–H20 only. Differences below are variant minus full team. They are exploratory; numerical differences alone do not establish a cause.

| Variant | Constraint pass difference | 95% interval |
|---|---:|---|
| without_feasibility | -6.67 | [-20.00, 6.67] |
| without_repair | -21.67 | [-33.33, -8.33] |
| strong_coordinator | 0.00 | [-13.33, 11.67] |

## Second model

The second-model grid uses the same twenty hard cases, three repetitions and both conditions. It is reported separately from the main model.

| Model | Generalist constraint pass | Full-team constraint pass |
|---|---:|---:|
| gpt-4.1-mini-2025-04-14 | 80.00% | 76.67% |
| gpt-4o-mini-2024-07-18 | 43.33% | 8.33% |

## Resource use

| Grid | HTTP requests | Conservative usage cost, USD | Requests missing usage |
|---|---:|---:|---:|
| main-v1 | 2768 | 2.7361 | 4 |
| ablation-v1 | 1728 | 1.8235 | 1 |
| second-model-v1 | 1627 | 0.4845 | 1 |
| coordinator-v1 | 903 | 2.0668 | 0 |

| Main H20 system | Mean seconds per attempt | Mean priced usage, USD | Mean repair rounds |
|---|---:|---:|---:|
| baseline | 31.48 | 0.01145 | 0.28 |
| treatment | 49.79 | 0.01797 | 0.13 |

Costs use the published snapshot prices and observed token counts, ignoring caching discounts. They exclude development pilots and are not invoices. Requests without usage may still incur cost. Latency includes sequential model work and the fixed pacing; per-attempt wall times are saved.

## Failures and limitations

Each grid summary includes exclusive failure counts, all overlapping rule violations, real saved examples and service or request-limit errors. A no-output failure is counted as a failed attempt. Constraint labels describe observed outcomes; component comparisons are needed before attributing them to a design choice.

Checks use straight-line distances and historical hotel medians. They do not verify road travel, opening hours, live prices or bookings. Only twenty hard cases and three repetitions were tested. Written permission was obtained for redistribution of the processed Riyadh Mall dataset in a public GitHub research repository with proper attribution. Redistribution permission for Riyadh Restaurants 20K remains pending. See [dataset references and licence checks](../../revision/DATA_SOURCES.md).

## Observed main failures

Each failed attempt has one primary label. The table uses all 240 main attempts, including the original and hard requests. Complete example plans and overlapping violations are retained under `failure_examples` in `STUDY_SUMMARY.json`.

| System | Label | Count | Real example |
|---|---|---:|---|
| Generalist | no output | 19 | `baseline_G05_seed11_repeat1`: Model stage request limit reached during generalist |
| Generalist | repeated place | 3 | `baseline_G05_seed22_repeat1`: ACT_00290 appears on days 2, 5 |
| Generalist | budget | 1 | `baseline_H01_seed33_repeat1`: Hotel HOT_00015: 401.250 SAR exceeds 350 SAR |
| Full team | no output | 20 | `treatment_G05_seed11_repeat1`: Model stage request limit reached during feasibility |
| Full team | repeated place | 4 | `treatment_G05_seed22_repeat1`: ACT_00813 appears on days 1, 5 |

A stage request-limit error means that the role used its allowed model requests without completing the required response. It is distinct from a hotel budget violation or an exhausted API credit balance. The saved code calls this type `BudgetError`; the recorded message identifies which limit was reached.

## Limited repeatability check

G01 was run twice with the same OpenAI configuration. Both runs returned readable plans, and the two plans were identical. No API seed was sent. This pair is outside the 540 attempts and does not establish general determinism.

## Failure mechanism and next change

The following checks use the matched hard cases. Failure labels describe outcomes; the component removals provide the design check.

For the generalist, the most common hard-case label was no_output: 11/60 attempts. First test a stop rule for repeated identical searches and a bounded handover to the final response. Keep the existing failed attempts unchanged.
Recorded error stages: BudgetError at generalist_repair: 3; BudgetError at generalist: 8. A missing required-stage response prevents a final plan; this is a workflow failure rather than a measured distance or budget violation.

For the full team, the most common hard-case label was no_output: 14/60 attempts. First test a stop rule for repeated identical searches and a bounded handover to the final response. Keep the existing failed attempts unchanged.
Recorded error stages: BudgetError at feasibility: 12; BudgetError at coordinator_plan: 2. A missing required-stage response prevents a final plan; this is a workflow failure rather than a measured distance or budget violation.

For the team's main label no_output, full team: 14/60; without_feasibility: 18/60. The variant-minus-full success difference was -6.67 points [-20.00, 6.67]. The success interval includes zero, so the component explanation remains inconclusive. This does not isolate a causal mechanism for every labelled failure.

For the team's main label no_output, full team: 14/60; without_repair: 19/60. The variant-minus-full success difference was -21.67 points [-33.33, -8.33]. The full team had higher complete-plan success in this exploratory comparison. This does not isolate a causal mechanism for every labelled failure.

Per-attempt costs, measured pacing, repair counts and counts of fixed or introduced rule failures are in `COSTS_AND_REPAIRS.csv`. These rule counts do not include search-grounding errors as additional travel constraints.
