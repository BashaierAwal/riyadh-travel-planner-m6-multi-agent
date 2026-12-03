# M6 Revised Evaluation Draft — Historical Archive

> **Historical document:** This draft is retained to document the study's development and progress before completion. All 540 formal OpenAI attempts have since been completed. For the final methods, results, limitations and interpretation, see the [completed M6 evaluation report](M6_Review_Report.md). For the current dataset permission status, see [dataset references and licence checks](../revision/DATA_SOURCES.md).
 
The revised study asks whether a team that checks and repairs a complete itinerary can meet competing travel requirements more reliably than a single planner. Both systems use the same approved Riyadh data and the same tools. The formal experiments are in progress; this draft covers the study design and interpretation rules.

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

The original scores remain visible: activity preference match, restaurant budget match, hotel budget match and structural itinerary feasibility. Search-tool coverage is reported separately. Structural feasibility and tool coverage alone do not certify distance, cost or search grounding.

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

The active OpenAI study requires 540 fresh attempts. Earlier Gemini attempts remain historical evidence and are not pooled into this target. Secondary conclusions concern H01–H20 only.


## Operational interruptions

A connection timeout stopped the first session after 43 attempts at 07:45 Riyadh on 29 November. It resumed at 19:44 Riyadh after inspection. This pause is separate from the measured time of an individual planning attempt. A bounded continuation process now waits after eligible temporary connection errors and moves to unstarted attempts. Completed failures are never replaced. Account, spending and evidence errors still stop for review. See the [connection recovery appendix](../openai_study/CONNECTION_RECOVERY.md).


The operational spending guard later recognised only [provider-reported cache discounts](../openai_study/CASH_GUARD.md), keeping the same $4.50 cash ceiling. The original accounting rows and all scientific records were preserved. Research cost tables retain uncached price estimates for comparison; they remain separate from the cash estimate and actual billing.


Two original-case attempts, baseline and team G16 repetition 22, failed immediately when a recovery process lacked internet access. Both records remain in the primary denominators and are identified as local setup failures rather than model-planning errors. The twenty hard cases do not include G16. These failures were not silently replaced. The corrected recovery process uses an unpaid connectivity check before starting further attempts.


## Completed original-case group and setup sensitivity

The revised G01–G20 group is complete: 120 attempts, including all failures. Final constraint success was 81.67% for the generalist and 83.33% for the full team. The paired difference was 1.67 percentage points, with a 95% interval from 0.00 to 5.00, so it does not establish a clear advantage. Both systems passed all three repetitions on 80% of the cases.

An explicitly post-hoc sensitivity check removes G16 entirely from both conditions, including all three repetitions, because two local setup failures affected its repetition 22. Both systems then have 84.21% success, with a zero paired difference. G16 also contains a separate connection timeout in the generalist repetition 11. This whole-case sensitivity removes those transport effects together; it does not isolate the effect of the two setup failures alone. This extra check leaves every primary record and the 540-attempt plan unchanged. It is not a reason to delete failures. The [complete original-group analysis](../openai_study/progress/original_group/ORIGINAL_GROUP.md) gives all metrics and definitions. The historical M5 V3 baseline remains separate.

<!-- PRIMARY_PROGRESS_START -->
## Completed main comparison

All 240 matched main attempts have passed evidence replay: forty cases, three repetitions and two systems. This is separate from the original M5 V3 baseline. The component-removal and model comparisons are still being collected, so the full 540-attempt study is not yet complete.

On H01–H20, final constraint success was 80.00% ± 8.66 for the generalist and 76.67% ± 5.77 for the full team. The paired team-minus-generalist difference was -3.33 percentage points, with a 95% interval from -15.00 to 8.33. The interval includes zero, so this study does not establish a clear success advantage for either system. Success on all three repetitions was 65.0% and 55.0% respectively. SD describes the three repetition means; no API seed was sent.

The complete main report, per-attempt scores and case-level statistics are saved in the main evidence bundle. Failures remain in every denominator. Secondary results are needed before connecting a common failure to a particular design choice.

### Completed component checks

On the matched hard cases, success was 70.00% without the feasibility role and 55.00% without the outer repair loop, compared with 76.67% for the full team. Variant-minus-full paired differences were −6.67 points (95% interval −20.00 to 6.67) and −21.67 points (−33.33 to −8.33) respectively. The repair result is consistent with the outer loop helping under this policy; the extra feasibility-role contribution remains uncertain. These comparisons are exploratory. The single generalist also has checking and repair, so this does not establish an advantage from adding more agents. The second-model and coordinator comparisons are still running.
<!-- PRIMARY_PROGRESS_END -->
