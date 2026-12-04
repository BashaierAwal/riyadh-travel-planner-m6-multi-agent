## Current review study

The new OpenAI study uses separate matched cohorts; partial Gemini records remain historical evidence. See the [provider amendment and fixed comparison plan](openai_study/PROTOCOL.md). All **540 revised attempts are complete and replay-verified**. See the [results and evidence](openai_study/PROGRESS.md). Written permission was obtained from the Riyadh Mall dataset owner to redistribute the processed dataset with proper attribution. Redistribution permission for Riyadh Restaurants 20K remains pending.

The OpenAI Responses API did not support a seed parameter in our experimental setup. Therefore, three repetitions were conducted for each test case under identical settings within each configuration. Labels 11, 22 and 33 identify repetitions rather than fixed generation seeds. The evaluation reports means, sample standard deviations and paired 95% confidence intervals.

# M6 review revision

The revised comparison follows the updated M5 evaluation. It keeps the approved datasets and G01–G20, adds H01–H20, and gives both systems the same checking tools and a maximum of three repairs.

- [Current OpenAI study scope](openai_study/PROTOCOL.md)
- [Current run and completion instructions](openai_study/README.md)
- [Current protocol](openai_study/PROTOCOL.md)
- [Current status](revision/STATUS.md)
- [Current study status](reports/M6_Current_Status.md)
- [Completed revised M6 evaluation](reports/M6_Review_Report.md)
- [Original and harder cases](revision/cases/)
- [Shared implementation and run instructions](openai_study/README.md)
- [Development pilot results](openai_study/PILOT_REVIEW.json)
- [Dataset references and licence checks](revision/DATA_SOURCES.md)

The new [reproduction notebook](notebooks/M6_OpenAI_Review.ipynb) starts with all paid-run controls off. The new formal comparison is complete and reported in [the revised evaluation](reports/M6_Review_Report.md). The earlier experiment and its evidence are preserved below as history. Its results are not results for the harder requests or the revised repair workflow.

## M7 offline reproduction

The final M7 report is supported by an independently checked offline reproduction script. The script reproduces the descriptive results, paired statistical tests, ablation confidence intervals, and Figures 2–5 from the saved experimental records without making new API calls.

- [M7 reproduction script](scripts/Reproduce_M7_Results.py)
- [Final verification report](reports/FINAL_VERIFICATION_REPORT.json)
- [Verified M6 input snapshot](https://github.com/BashaierAwal/riyadh-travel-planner-m6-multi-agent/tree/8fa21e338f450cd3c55ed14d2bb3e6b65ff4a7f6)

### Reproduction instructions

The repaired command was checked with Python 3.13.18 and the pinned analysis libraries below. Install these separately from any live experiment environment:

```bash
python -m pip install -r requirements-m7-reproduction.txt
```

Download the [frozen M6 ZIP snapshot](https://github.com/BashaierAwal/riyadh-travel-planner-m6-multi-agent/archive/8fa21e338f450cd3c55ed14d2bb3e6b65ff4a7f6.zip) for commit `8fa21e338f450cd3c55ed14d2bb3e6b65ff4a7f6`. The script accepts the extracted repository folder name used by the official commit download, checks ZIP integrity and verifies the embedded commit identifier. Use this frozen snapshot rather than a ZIP of the current main branch. Access to the snapshot and its datasets remains subject to the documented redistribution restrictions.

From the repository root, run:

```bash
python scripts/Reproduce_M7_Results.py \
  --m6-zip riyadh-travel-planner-m6-multi-agent-8fa21e338f450cd3c55ed14d2bb3e6b65ff4a7f6.zip \
  --output M7_reproduction
```

The input ZIP must be available locally under the specified filename, and the output directory must not already exist.

The script generates 13 CSV files, four figures in PNG and PDF formats, a SHA-256 output manifest, and a verification summary.

### Final verification results

| Verification | Result |
|---|---:|
| Formal experimental attempts | 540 |
| Score comparisons | 8,100 |
| Failure-label comparisons | 1,080 |
| Total score and label comparisons | 9,180 |
| Score and failure-label mismatches | 0 |
| Earlier external-reference CSV comparison | Reported 13/13; reference files not published |
| Generated CSV row counts and SHA-256 manifest | 13/13 passed |
| Generated figure file checks | 8/8 passed |
| New API calls | 0 |

The repaired script completed offline on the official frozen ZIP: all 9,180 saved-field and failure-label comparisons matched, the preserved resource CSV and scientific JSON summary matched, and 13 CSV files plus eight figure files were generated. Their row counts and the 13 CSV manifest hashes were checked. No model API was called.

The earlier verification report recorded 13/13 numerical comparisons against separately calculated reference outputs, with tolerances of `1e-12`. Those reference CSVs and the external comparison procedure have not been published. The command above does not repeat that separate reference comparison; generating 13 files and checking their hashes is a different check. The verification report retains the earlier claim with this limitation stated explicitly. The generated figures reproduce the numerical results and are not necessarily visually identical to the report figures.

This procedure reproduces the analysis of saved experimental evidence rather than generating new model responses. No API key or additional model expenditure is required.

## Earlier M6 experiment

**Updated 9 November 2026: formal-v3 completed and verified — 120 live records, 484 HTTP requests. See reports/M6_Report.md for the completed comparison. Earlier incomplete versions are preserved separately.**

# M6 — Riyadh Travel Planner

M6 is an independent three-agent implementation and controlled evaluation, with its own Colab notebook and submission. M5 is preserved in its separate repository.

Start with [M6_README.md](M6_README.md), [the protocol](docs/M6_Experiment_Protocol.md), and [the bilingual team guide](M6_Team_Guide.html).

Notebook: [M6_Colab_Run.ipynb](notebooks/M6_Colab_Run.ipynb). All live flags are false by default.

Status: offline implementation/tests and the two-record live pilot complete; formal comparison complete. Mock results are not research evidence. See [the pilot report](reports/M6_Pilot_Report.md).

Working Drive notebook: [M6_Colab_Run.ipynb](https://colab.research.google.com/drive/1q633AqPjDEXYOWSFh70txF9yJooBnG-O).

The frozen scorer, search tools, data and golden cases are copied from verified M5 commit e59f1b49c0c6d7d695a885df6cf9fafe4113ab61. See M6_Provenance.json.

GitHub includes the [120 complete formal-v3 records and tool journals](m6_runs/formal-v3/), [comparison and cost summary](reports/M6_Report.md), and [saved-evidence audit](reports/M6_Formal_Audit.json). No separate archive or model key is needed to verify the formal results. See [run storage and verification](m6_runs/README.md).

Formal-v1 is incomplete after runtime-storage loss: only 12 raw records are recovered despite a 114-record progress log. See [the execution incident](reports/M6_Execution_Incident.md). No complete formal-v1 comparison is claimed; formal-v2 then stopped after five requests because the provider reported its daily free-tier quota exhausted. Its one complete record and interrupted journal are preserved in Drive and locally.

## Supplementary itinerary judge

The [supplementary judge evaluation](evaluation/llm_judge/JUDGE_REPORT.md) completed on 25 November 2026: all 114 readable plans were graded (59 baseline, 55 three-agent), with six generation failures reported separately. Mean quality scores were **4.496/5** and **4.532/5**. The small conditional difference does not establish overall superiority. [Grades, reasons and saved evidence](evaluation/llm_judge/) and an offline verifier are included. The original formal-v3 results and evidence remain unchanged.

## Dataset sources and licences

Source pages were checked on 27 November 2026. The approved processed CSVs remain unchanged.

| Source | Owner | Licence shown |
|---|---|---|
| [Riyadh Entertainment](https://www.kaggle.com/datasets/meshalalsanari/riyadh-entertainment) | Meshal Alsanari | MIT |
| [Riyadh Mall](https://www.kaggle.com/datasets/meshalalsanari/riyadh-mall) | Meshal Alsanari | MIT metadata; the description also states non-commercial research use |
| [Audiala Places](https://github.com/audiala/open-data) | Audiala | CC BY 4.0; Data by Audiala — [audiala.com](https://audiala.com) |
| [Riyadh Restaurants 20K](https://www.kaggle.com/datasets/fahd09/riyadh-restaurants-20k) | Fahd (fahd09) | Unknown |
| [Riyadh Hotels](https://www.kaggle.com/datasets/mohammedalsubaie/riyadh-hotels) | Mohammed Alsubaie | Apache 2.0 |

Written permission was obtained from the Riyadh Mall dataset owner to include the processed dataset in a public GitHub research repository with proper attribution. The Riyadh Restaurants 20K dataset owner was contacted to clarify redistribution permissions, and confirmation remains pending. Public availability does not establish redistribution permission. Data without confirmed redistribution rights should not be publicly shared. See [the full source references and checks](revision/DATA_SOURCES.md). No claim of complete redistribution clearance is made.
