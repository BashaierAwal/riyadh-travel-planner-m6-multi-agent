# Revised comparison: run and verify

Read [the fixed study amendment](PROTOCOL.md) first. The actual formal generation source is M5 commit `b1847286cadf7d64c4003619fae54841da2e2297`. Newer report-only commits do not replace that source identity. The approved data, original twenty cases and original M5 baseline are preserved.

## Offline checks

Install the pinned packages from `requirements.txt` with Python 3.13.18, then run:

```sh
python -m unittest openai_study.test_provider -v
python -m unittest discover -s revision/tests -v
```

No key or live call is needed. Five provider tests and twenty-three revision tests passed before formal generation.

## Formal generation

The study is complete. The saved evidence can be replayed without a key or any paid request. The commands below are for a separately authorised reproduction; starting them makes new paid calls. A worker uses an exclusive lock and saves each completed attempt.

The completed Mac execution used bounded [connection recovery](CONNECTION_RECOVERY.md) and the documented [cash-accounting update](CASH_GUARD.md). These operational changes preserve the frozen model/workflow code and all saved attempts.

For a separately authorised reproduction, use the frozen source above. Keep a restricted API key in a private local file outside the repository and output archives. Pass its path, never its value:

```sh
python -u -m openai_study.controller \
  --output /private/study-output \
  --key-file /private/credential-file \
  --ledger /private/study-budget.json
```

This command spends API credit and uses the frozen controller's original $4.50 uncached guard. The completed Mac execution instead used the documented [external accounting wrapper](CASH_GUARD.md), recognising only reported cache discounts and ending with a $4.90 global guard within the approved $5. The shared ledger included development requests as well as the formal study. It starts with a separate two-run G01 repeatability check and then runs the 540 registered attempts. A service or spending stop requires inspection; completed failures are not retried. To stop safely, create `STOP_AFTER_RECORD` inside the output folder. It stops between attempts. Remove that file only when intentionally resuming the same study. Inspect interrupted folders before any recovery.

## Verify saved evidence

Use the matching generation source with the newer independent reporting scripts. The scripts can be copied into that source's `scripts/` folder without editing its frozen generation modules.

```sh
python scripts/Verify_OpenAI_Replay.py /private/study-output/main-v1
python scripts/Report_OpenAI_Study.py /private/study-output \
  --destination /private/final-analysis
```

The reporter requires all 540 live records with matching settings, models, cases, source hashes and data hashes. It refuses partial comparisons. Only route kilometre values have a cross-platform tolerance of 1e-12; hashes, scores and rule decisions remain exact. A key is not needed for verification or analysis.

Main results are separated into original, hard and combined groups. Component and coordinator comparisons use the matched H20 full-team subset. Cost estimates use observed tokens at the published uncached prices; they remain separate from invoices. API labels 11/22/33 are repetitions, not requested seeds. Pilots, repeatability checks and partial Gemini cohorts do not enter the main comparison.

## Final study status

The completed report includes replayed tables, resource use and real failure examples. Saved evidence and figures are linked from the study progress page.

Written permission was obtained from the Riyadh Mall dataset owner to redistribute the processed dataset in a public GitHub research repository with proper attribution. The Riyadh Restaurants 20K dataset owner was contacted, and redistribution permission remains pending.

See [dataset references and licence checks](../revision/DATA_SOURCES.md). No claim of complete redistribution clearance is made.
