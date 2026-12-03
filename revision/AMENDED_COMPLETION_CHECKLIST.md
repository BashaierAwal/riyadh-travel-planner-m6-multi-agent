> **Historical document:** This checklist is retained as a record of the amended Gemini study. All 540 formal OpenAI attempts have since been completed. Gemini attempts remain separate historical evidence and are not included in the completed OpenAI comparison. See the [final M6 evaluation report](../reports/M6_Review_Report.md), the [OpenAI study documentation](../openai_study/README.md) and the [current dataset permission status](DATA_SOURCES.md).

# Completing the amended Gemini study

The [29 November amendment](SCOPE_AMENDMENT_2026-11-29.md) defines the selected 540 attempts. Keep original manifests, all saved failures and supplementary attempts intact.

| Evidence group | Required attempts | Final report scope |
|---|---:|---|
| Main, G01–G20 | 120 | Original cases, baseline and full team |
| Main, H01–H20 | 120 | Hard cases, baseline and full team |
| Component removals, H01–H20 | 120 | Both variants against the main full team |
| Second model, H01–H20 | 120 | Baseline and full team using the second model |
| Alternative coordinator, H01–H20 | 60 | Against the main full team |
| Total | 540 | Failures included |

## Evidence checks and final tables

After saving a fresh complete backup, run from the project root with supported Python 3.12 or the original Colab Python 3.13 runtime:

```sh
python scripts/Report_Amended_Study_540.py /path/to/saved/study --destination /path/to/final-analysis
```

The exporter audits original journals, source and dataset hashes, record checksums, tool replay and scores. It requires all five selected groups, the registered models and shared settings. It rejects synthetic evidence, missing selected attempts, duplicates and unfinished journals. No result bundle is written when a selected group is incomplete. Historical secondary manifests may remain incomplete outside H01–H20, as explicitly documented in the amendment.

The bundle contains separate original/hard main reports, hard-group secondary reports, three comparisons against the full team, observed cost estimates, timing, failure counts and saved examples. It retains mean, SD, paired case-level intervals and pass³. Supplemental original-case second-model records are counted separately; they never fill missing hard-case slots. A completed evidence bundle does not by itself resolve dataset permissions or finish the written submission.

## Written submission

- Replace pending revised-results sections using the audited bundle only.
- Explain distance as recorded-coordinate straight-line distance and hotel costs as historical dataset prices.
- Keep original M5 V3 scores separate from revised matched baselines.
- State that the scope changed after partial outcomes; secondary conclusions concern H01–H20 only.
- Report service failures and request-limit failures alongside plan failures and costs. Do not present a cheap failed attempt as better efficiency without its success rate.
- Include a real saved example for each observed main failure category; state when a category did not occur.
- Clarify restaurant sharing permission and the conflicting shopping-source terms with the group. Keep unresolved items visible until evidence is received.
- Check the final report, figures, citations, links and runnable instructions, then review the project link that the professor already has.
