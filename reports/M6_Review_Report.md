# M6 Revised Evaluation

The revised study asks whether a team that checks and repairs a complete itinerary can meet competing travel requirements more reliably than a single planner. Both systems use the same approved Riyadh data and the same tools. All 540 new attempts are complete and replay-verified. This report describes the methods, results and limitations.

<!-- KEY_FINDINGS_START -->
## Main findings

On the twenty hard cases, the generalist passed all final constraints in 80.00% of attempts and the full team in 76.67%. The paired difference was −3.33 percentage points, with a 95% interval from −15.00 to 8.33. This does not establish a clear success advantage for either system.

Removing the repair loop reduced team success to 55.00%; this exploratory comparison is consistent with repair helping under the tested policy. Removing the feasibility role gave 70.00%, with an interval including zero for its difference from the full team. The alternate coordinator achieved 76.67%, with no clear gain and higher uncached usage cost. With the second model, success fell to 43.33% for the generalist and 8.33% for the team, mostly because required responses were not completed within the request limits.

The main limitation is completing the bounded tool workflow reliably. The first proposed follow-up is to prevent repeated identical searches and reserve room for a final handover, while retaining checking and repair. These suggestions are future work; the completed cases and prompts were not changed in response to their results.
<!-- KEY_FINDINGS_END -->

## Related work

Choi, Yoon, Chen, Jha and Pfister present [ATLAS: Constraints-Aware Multi-Agent Collaboration for Real-World Travel Planning](https://proceedings.iclr.cc/paper_files/paper/2026/hash/6c78ae0c1140902bf3a430b1725bcc4e-Abstract-Conference.html), ICLR 2026. Their framework uses constraint management and repeated plan critique. This motivates giving the feasibility specialist a full-plan checking role. Our experiment uses fixed local data and its own bounded repair workflow; it does not reproduce their benchmark results.

## Task and data

Each itinerary contains one hotel, two activities per day and two restaurants per day. Selected places must use existing dataset IDs, and activities must not repeat. The approved data contains 1,125 activities, 19,345 restaurants and 55 hotels. The CSV values and original twenty requests remain unchanged.

The original requests, G01–G20, specify duration, interests and a budget category. Twenty additional requests, H01–H20, introduce a daily distance limit, a hotel-cost cap and balanced activity requirements for two interests. Every added request has a checked feasible example. These examples are used to validate the requests and are not supplied to either model. The held-out hard cases are not used to tune prompts.

Daily distance follows hotel → activity → restaurant → activity → restaurant → hotel. It sums straight-line distances calculated from the recorded coordinates. It does not estimate road travel time. All activities and restaurants have coordinates, but only 23 of the 55 hotels do. Searches for the additional cases return hotels with recorded coordinates; original cases retain access to hotels without coordinates.

The hotel cap applies to its recorded median price multiplied by the case's stated nights. Nights are the larger of one and duration minus one, so even a one-day case explicitly includes one hotel night. The cap excludes food, transport and activities. Dataset prices are historical values.

## Systems and checking

The single agent prepares the whole plan. The team uses a coordinator, an activity specialist and a feasibility and budget specialist. The coordinator delegates work, the activity specialist proposes activities, and the feasibility specialist prepares and checks a full draft. The coordinator integrates the final plan.

Both systems can search the same three datasets and call the same deterministic plan checker. Search results include coordinates and can be ranked near a known place. Saved tool journals show whether the feasibility specialist actually called the whole-plan checker; its role name alone is not treated as evidence that checking occurred. The checker reports broken rules without changing the itinerary. Selected IDs must also have appeared in a successful search result.

After the initial plan, both systems receive deterministic feedback. The single agent makes its own repairs; the team's feasibility specialist reviews the findings before the coordinator repairs the plan. There are at most three outer repair rounds. Drafting and checking calls within a round are logged separately. Each model stage is limited to twelve HTTP requests, and each complete system run is limited to sixty.

The shared execution policy uses temperature zero, three repetitions labelled 11, 22 and 33, an 8,192-output-token ceiling, a sixty-second timeout and at least three seconds between HTTP request starts. The Responses API receives no seed parameter; the labels identify repetitions. There are no hidden provider retries. Every completed failed record remains in the results. An intermediate draft cannot replace a missing final answer.

The systems share tools and stage/global request ceilings, but this is not a fixed equal-token experiment. The team may use more calls because of its handovers and specialist reviews. Success therefore needs to be read alongside actual calls, time and cost; a performance gain would not by itself isolate specialisation from additional computation.

## Original M5 baseline

The original M5 V3 evidence was rechecked for all sixty records: twenty original requests and three repetitions. Its saved scores are shown here as historical context. The revised baseline has different tools and a repair policy, so these records are not pooled with it or used as its paired comparison. V2 evidence is not used for the baseline claims below.

| Measure | Mean ± SD of three repetition means (%) | SD across sixty runs (percentage points) |
|---|---:|---:|
| Activity preference match | 93.50 ± 2.89 | 19.44 |
| Restaurant budget match | 96.67 ± 2.89 | 18.10 |
| Hotel budget match | 96.67 ± 2.89 | 18.10 |
| Structural itinerary feasibility | 81.67 ± 2.89 | 39.02 |
| Search-tool coverage | 100.00 ± 0.00 | 0.00 |

Structural pass³ was 80%: sixteen of twenty original cases passed structural itinerary feasibility on all three repetitions. This historical measure does not certify the new distance, hotel-cost, interest-quota or search-grounding rules. Search-tool coverage records whether each search tool was used; it does not prove that every selected place was returned by search.

Eleven original records failed structural feasibility: nine contained repeated activities and two had no readable output. For example, G05 with seed 33 selected ACT_00813 on both day 1 and day 5. G07 with seed 22 failed to return a readable itinerary. These are saved outcome examples, not evidence that removing or adding a particular team role caused the failure. The [recheck evidence](../revision/reports/M5_V3_RECHECK.json) contains all counts and examples.

## Experimental comparisons

The main OpenAI grid contains forty requests, three repetitions and two systems: 240 records. The primary model is `gpt-4.1-mini-2025-04-14`. Conditions reverse order on alternate case/repetition pairs. G01–G20 and H01–H20 are reported separately as well as together. The historical M5 V3 baseline remains context and is not pooled with the revised matched baseline.

Two component-removal variants each run all twenty hard cases with three repetitions: sixty attempts per variant. One removes the feasibility specialist while leaving its tools available to the coordinator. The other removes the repair loop while keeping the initial team workflow. Each is compared with the matched full-team H20 subset.

A second 120-record group runs both systems on H01–H20 using `gpt-4o-mini-2024-07-18`. A further sixty-record hard-case condition changes only the coordinator to `gpt-4.1-2025-04-14`, with the specialists still using the main model. An improvement is not assumed.

The [dated provider amendment](../openai_study/PROTOCOL.md) defines these 540 attempts. The provider change followed partial Gemini results and repeated daily service limits, so it is not an outcome-blind preregistration. The separate P00 development pilots identified repeated searches in the smaller model's activity role. The main model was selected after it completed both P00 workflows. A shared stage-boundary instruction clarifies that each role should return its own message once it has sufficient information. No formal case was used to tune this instruction. All pilots and partial Gemini records remain outside the new comparison.

The fixed source is M5 commit `b1847286cadf7d64c4003619fae54841da2e2297`. Raw requests, responses, tool calls, plans and checks are retained with source and data hashes. Every completed failure remains in its denominator. The three OpenAI labels are repetitions, not controllable random seeds. A separate G01 same-configuration check assesses limited repeatability without establishing general determinism.

## Measures and analysis

The original scores remain visible: activity preference match (APM), restaurant budget match (RBM), hotel budget match (HBM) and structural itinerary feasibility (IFR). Required search-tool coverage (RTC) is reported separately. Structural feasibility and tool coverage alone do not certify distance, cost or search grounding.

The primary outcome is complete-constraint success on H01–H20, including search grounding. Other measures are broken-rule count, repair rounds, tool calls, HTTP requests, tokens, estimated cost and execution time. An unreadable output fails complete-constraint success and receives a no-output label. Its missing route cannot be interpreted as a successful distance check.

For each condition, the report gives the mean and sample standard deviation of the three repetition means, alongside variation across runs. Pass³ is the share of cases that pass on all three runs. Conditions are compared using one mean paired difference per case, preserving its three repetitions together. The 95% bootstrap interval uses 20,000 case resamples. A two-sided sign-flip test also operates on case means. Secondary outcomes and component-removal comparisons are exploratory.

Per-attempt execution time includes failed runs. Total elapsed time for an attempt, measured scheduled pacing and elapsed time excluding pacing are reported separately. Service checks, cooldowns and daily-quota waits occur between attempts and are logged separately; they are outside the measured time for an individual attempt. Time excluding pacing still includes network, tool and local processing. Cost estimates use the exact model snapshot and observed input and output tokens at the [listed prices](../openai_study/PROTOCOL.md#listed-token-prices). Caching discounts are ignored for the conservative estimate. List-price estimates remain separate from actual billing. Separate service-readiness requests are logged as operational overhead and excluded from individual planning-case costs. Cost and speed are interpreted alongside success, since an early failure can consume less time or fewer tokens.

## Failure interpretation and limits

Failure labels cover missing output, unknown places, repeated activities, budget, distance, preferences, structure, missing information and missing search grounding. The report retains all applicable labels and gives saved examples. Each failed attempt also receives one primary label, using the table order below when several apply.

| Primary label | Definition |
|---|---|
| No output | No readable final itinerary was returned. |
| Unknown place | A selected ID is absent from the approved dataset. |
| Repeated activity | An activity ID occurs more than once in the trip. |
| Budget | A restaurant or hotel category fails its budget rule, or total hotel cost exceeds the cap. |
| Distance | A measured daily route exceeds its stated kilometre limit. |
| Preference | The required number of distinct activities for an interest is not met. |
| Structure | The itinerary has a wrong number of days or slots, or another required structural field is invalid. |
| Missing information | A rule cannot be measured from the recorded coordinates or price. |
| Missing search grounding | A selected ID was not returned by a successful dataset search. |

Service errors and registered request-limit failures are counted separately within these outcomes. They remain in the denominator, but do not by themselves establish that one planning design is weaker.  Component-removal results are needed before attributing an observed failure to a particular role or repair mechanism.

The original data limits preference matching in G05, G08 and G15 when activities must be unique. Their maximum activity preference match is 90%, 66.67% and 80%, respectively. These ceilings do not make every structurally valid plan impossible: using another activity can fill a slot while lowering preference match. The requests remain unchanged, and such tradeoffs must be distinguished from model or coordination failures.

The study evaluates a fixed local dataset and a small set of designed requests. The added cases combine five interest pairs with four budget and distance scenarios. Shared templates limit diversity, so case-level intervals should not be read as uncertainty for every kind of travel request. Straight-line routes, historical median prices and a checked feasible example do not establish real-world booking feasibility. Model versions, service conditions and provider behavior can also affect reproducibility. Across-computer replay allows a 1e-12 km tolerance only for calculated route numbers; hashes, scores and rule decisions remain exact. The twenty deterministic feasible examples produced identical rule decisions in Colab and on the Mac. The earlier Gemini same-seed check produced matching readable plans on one case. The separate OpenAI G01 check also returned two readable, identical plans under the same configuration. No API seed was sent; neither pair establishes general determinism.

Dataset sources and licences are documented in the revision. The restaurant source lists its licence as unknown, and the shopping source has conflicting licence information. These unresolved terms must remain visible. Credentials are kept outside source files and saved model journals.

## Dataset references

The source pages below were checked on 27 November 2026. They identify the upstream sources used for the frozen processed tables, rather than a claim that a current download matches the earlier snapshot.

| Dataset and owner | Licence shown |
|---|---|
| Meshal Alsanari, [Riyadh Entertainment](https://www.kaggle.com/datasets/meshalalsanari/riyadh-entertainment), Kaggle | MIT |
| Meshal Alsanari, [Riyadh Mall](https://www.kaggle.com/datasets/meshalalsanari/riyadh-mall), Kaggle | MIT metadata; its description also states non-commercial research use |
| Audiala, [Audiala Places](https://github.com/audiala/open-data), GitHub | CC BY 4.0. Data by Audiala — [audiala.com](https://audiala.com) |
| Fahd (fahd09), [Riyadh Restaurants 20K](https://www.kaggle.com/datasets/fahd09/riyadh-restaurants-20k), Kaggle | Unknown |
| Mohammed Alsubaie, [Riyadh Hotels](https://www.kaggle.com/datasets/mohammedalsubaie/riyadh-hotels), Kaggle | Apache 2.0 |

The unknown restaurant licence and conflicting shopping-source terms remain unresolved. The [source record](../revision/DATA_SOURCES.md) documents these limits. Public availability alone does not grant permission to redistribute a dataset.

The completed OpenAI study contains 540 fresh attempts. Earlier Gemini attempts remain historical evidence and are not pooled into this target. Secondary conclusions concern H01–H20 only.


## Operational interruptions

A connection timeout stopped the first session after 43 attempts at 07:45 Riyadh on 29 November. It resumed at 19:44 Riyadh after inspection. This pause is separate from the measured time of an individual planning attempt. A bounded continuation process now waits after eligible temporary connection errors and moves to unstarted attempts. Completed failures are never replaced. Account, spending and evidence errors still stop for review. See the [connection recovery appendix](../openai_study/CONNECTION_RECOVERY.md).


The operational spending guard later recognised only [provider-reported cache discounts](../openai_study/CASH_GUARD.md), initially initially initially initially keeping the same $4.50 cash ceiling. On 30 November the global funding guard was increased to $4.90 within the already approved $5 credit, so full per-request reservations could use the remaining credit. This did not change the fixed model-stage or per-attempt request allowances; the dated receipt is in the accounting appendix. On 30 November the global funding guard was increased to $4.90 within the already approved $5 credit, so full per-request reservations could use the remaining credit. This did not change the fixed model-stage or per-attempt request allowances; the dated receipt is in the accounting appendix. On 30 November the global funding guard was increased to $4.90 within the already approved $5 credit, so full per-request reservations could use the remaining credit. This did not change the fixed model-stage or per-attempt request allowances; the dated receipt is in the accounting appendix. On 30 November the global funding guard was increased to $4.90 within the already approved $5 credit, so full per-request reservations could use the remaining credit. This did not change the fixed model-stage or per-attempt request allowances; the dated receipt is in the accounting appendix. The original accounting rows and all scientific records were preserved. Research cost tables retain uncached price estimates for comparison; they remain separate from the cash estimate and actual billing.


Two original-case attempts, baseline and team G16 repetition 22, failed immediately when a recovery process lacked internet access. Both records remain in the primary denominators and are identified as local setup failures rather than model-planning errors. The twenty hard cases do not include G16. These failures were not silently replaced. The corrected recovery process uses an unpaid connectivity check before starting further attempts.


## Completed original-case group and setup sensitivity

The revised G01–G20 group is complete: 120 attempts, including all failures. Final constraint success was 81.67% for the generalist and 83.33% for the full team. The paired difference was 1.67 percentage points, with a 95% interval from 0.00 to 5.00, so it does not establish a clear advantage. Both systems passed all three repetitions on 80% of the cases.

An explicitly post-hoc sensitivity check removes G16 entirely from both conditions, including all three repetitions, because two local setup failures affected its repetition 22. Both systems then have 84.21% success, with a zero paired difference. G16 also contains a separate connection timeout in the generalist repetition 11. This whole-case sensitivity removes those transport effects together; it does not isolate the effect of the two setup failures alone. This extra check leaves every primary record and the 540-attempt plan unchanged. It is not a reason to delete failures. The [complete original-group analysis](../openai_study/progress/original_group/ORIGINAL_GROUP.md) gives all metrics and definitions. The historical M5 V3 baseline remains separate.



## Results and interpretation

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


Values are percentages except where indicated. ± is the sample SD of the three repetition means. The API received no seed parameter. Intervals resample paired case averages, keeping all three repetitions together. SD across individual runs and exploratory sign-flip tests are in the JSON.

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

Checks use straight-line distances and historical hotel medians. They do not verify road travel, opening hours, live prices or bookings. Only twenty hard cases and three repetitions were tested. Restaurant redistribution permission and the mall source terms still need evidence from the group.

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


![Final constraint success and success on all three repetitions](openai_review/MAIN_CONSTRAINTS.png)

![Paired case-level differences and confidence intervals](openai_review/PAIRED_DIFFERENCES.png)




<!-- SECONDARY_DETAILS_START -->
## Secondary comparison details

All entries below use the twenty matched hard cases. ± is the SD of the three repetition means. Pass³ requires success on all three repetitions. Intervals are paired case-level bootstrap intervals; these secondary comparisons are exploratory.

| Team variant | Constraint success | Pass³ | Variant minus full team, points [95% interval] |
|---|---:|---:|---|
| Full team | 76.67 ± 5.77% | 55.0% | Reference |
| without_feasibility | 70.00 ± 5.00% | 35.0% | -6.67 [-20.00, 6.67] |
| without_repair | 55.00 ± 5.00% | 25.0% | -21.67 [-33.33, -8.33] |
| strong_coordinator | 76.67 ± 10.41% | 45.0% | 0.00 [-13.33, 11.67] |

| Model | Generalist success | Team success | Generalist pass³ | Team pass³ | Team minus generalist, points [95% interval] |
|---|---:|---:|---:|---:|---|
| gpt-4.1-mini-2025-04-14 | 80.00 ± 8.66% | 76.67 ± 5.77% | 65.0% | 55.0% | -3.33 [-15.00, 8.33] |
| gpt-4o-mini-2024-07-18 | 43.33 ± 5.77% | 8.33 ± 2.89% | 30.0% | 0.0% | -35.00 [-53.33, -18.33] |

The model groups were run sequentially, so model differences can also reflect service conditions. The alternate coordinator comparison changes the coordinator snapshot while preserving specialist models. It does not establish a general scaling law.

With the second model, constraint success was 43.33% for the generalist and 8.33% for the full team. The paired team-minus-generalist difference was -35.00 [-53.33, -18.33] percentage points. These results describe the registered workflow and request limits, rather than the best performance possible after tuning the model.

The second-model generalist had 33 request-limit failures and one connection timeout. The team had 55 request-limit failures: 28 in activities, 13 in feasibility, 11 in final coordinator planning and three during coordinator repair. All were no-output failures. The single service timeout cannot by itself explain the 35-point difference. These findings suggest that completing the bounded tool workflow is a major limitation for this model under the tested settings.

Changing only the coordinator gave a paired difference of 0.00 [-13.33, 11.67] percentage points. The interval includes zero, so a clear success gain is not established. This comparison is exploratory and should be read with its time and cost, not as a general claim about larger models.

### Resources on the matched hard cases

Means below include every attempt, including failures. Usage costs ignore cache discounts and exclude requests with missing usage; such requests may still be billed. Elapsed time excluding pacing still includes model, network, tool and local processing.

| Configuration | Mean requests | Mean elapsed seconds | Mean seconds excluding pacing | Mean usage cost, USD | Mean repair rounds |
|---|---:|---:|---:|---:|---:|
| Main generalist | 10.58 | 31.48 | 16.98 | 0.01145 | 0.28 |
| Full team | 16.28 | 49.79 | 30.28 | 0.01797 | 0.13 |
| Without feasibility | 13.63 | 42.61 | 25.90 | 0.01425 | 0.33 |
| Without repair | 15.17 | 47.59 | 30.36 | 0.01614 | 0.00 |
| Second-model generalist | 11.15 | 34.68 | 19.82 | 0.00337 | 0.00 |
| Second-model team | 15.97 | 47.78 | 24.67 | 0.00470 | 0.05 |
| Alternate coordinator | 15.05 | 46.93 | 27.70 | 0.03445 | 0.35 |

An early no-output failure can use fewer tokens or less time while solving nothing. These resource averages therefore accompany success and pass³; they are not a separate ranking of planning quality. Per-attempt counts of fixed and introduced rule violations are retained in `COSTS_AND_REPAIRS.csv`.

### Structural feasibility on all three repetitions

IFR checks itinerary structure. The complete-constraint pass³ measure above also requires the added travel constraints and search grounding, so the two measures are reported separately.

| Group | Generalist IFR pass³ | Team IFR pass³ |
|---|---:|---:|
| Main original 20 | 80.0% | 80.0% |
| Main hard 20 | 70.0% | 55.0% |
| Main all 40 | 75.0% | 67.5% |
| Second-model hard 20 | 30.0% | 0.0% |

### Additional main measures

Values here are counts per attempt, not percentages. ± is the SD of three repetition means. Differences and intervals retain the paired case structure.

| Cases | Measure | Generalist | Full team | Team minus generalist [95% interval] |
|---|---|---:|---:|---|
| original | Final violation count | 0.217 ± 0.058 | 0.200 ± 0.050 | -0.02 [-0.08, 0.03] |
| original | Repair rounds | 0.167 ± 0.176 | 0.267 ± 0.153 | 0.10 [-0.03, 0.28] |
| original | Tool calls | 6.750 ± 0.755 | 7.083 ± 1.026 | 0.33 [-0.23, 0.87] |
| hard | Final violation count | 0.200 ± 0.087 | 0.233 ± 0.058 | 0.03 [-0.08, 0.15] |
| hard | Repair rounds | 0.283 ± 0.104 | 0.133 ± 0.029 | -0.15 [-0.35, 0.03] |
| hard | Tool calls | 9.483 ± 1.298 | 12.450 ± 0.867 | 2.97 [1.48, 4.42] |
| combined | Final violation count | 0.208 ± 0.038 | 0.217 ± 0.038 | 0.01 [-0.06, 0.07] |
| combined | Repair rounds | 0.225 ± 0.066 | 0.200 ± 0.075 | -0.03 [-0.16, 0.11] |
| combined | Tool calls | 8.117 ± 0.450 | 9.767 ± 0.703 | 1.65 [0.77, 2.56] |

A missing final plan has a no-output violation; it does not provide measurable route or hotel-cost violations. A low count therefore cannot rescue a missing plan. Complete-constraint success keeps these attempts failed. The [540-row score table](openai_review/ATTEMPT_SCORES.csv) includes final metrics, violation counts, repair rounds, tool calls and failure labels for every attempt. Its `repetition` column contains labels, not API seeds.

<!-- SECONDARY_DETAILS_END -->
