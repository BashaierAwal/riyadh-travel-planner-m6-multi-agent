# Spending guard and reported cache discounts

The approved credit is $5. The operational guard started at **$4.50** and later increased to **$4.90**, within the same approved credit; the dated update below explains why. It now recognises only caching discounts explicitly reported in the API usage records. It does not assume that a future request will receive a discount.

Every request still reserves its full uncached input ceiling and maximum output allowance before it is sent. If its usage is missing, that full reservation remains. For a completed response with reported cached input tokens, the guard applies the provider's published cached-input price. Output tokens keep their full listed price. Invalid usage stops for inspection.

| Snapshot | Uncached input | Cached input | Output |
|---|---:|---:|---:|
| gpt-4.1-mini-2025-04-14 | 0.40 | 0.10 | 1.60 |
| gpt-4o-mini-2024-07-18 | 0.15 | 0.075 | 0.60 |
| gpt-4.1-2025-04-14 | 2.00 | 0.50 | 8.00 |

USD per million tokens, checked 29 November 2026: [4.1 mini](https://developers.openai.com/api/docs/models/gpt-4.1-mini), [4o mini](https://developers.openai.com/api/docs/models/gpt-4o-mini), [4.1](https://developers.openai.com/api/docs/models/gpt-4.1).

The transition occurred after 81 formal attempts, between completed records. All 872 prior accounting rows were checked and kept unchanged. No plan, response, score or failed record was edited. The frozen model/workflow source remains `b1847286cadf7d64c4003619fae54841da2e2297`; this adjustment replaces only the ledger used by the external runner. Its source hashes and receipt are saved separately.

Main research cost tables still use uncached listed prices for a conservative comparison. The cash guard subtracts verified reported discounts to avoid stopping while approved credit remains. Neither figure is an invoice. Per-stage and per-attempt request limits, models, prompts, data, cases and scoring are unchanged.

- [Transition receipt](evidence/CASH_GUARD_POLICY.json)
- [Accounting source for inspection](cash_guard.py.txt)
- [Runner source for inspection](run_cash_guard.py.txt)

## Final funding buffer update — 30 November 2026

The external runner increased the global cash guard from $4.50 to $4.90 between completed attempts, within the already authorised $5 credit. Observed coordinator costs and the full reservation required before each request could otherwise stop the last group while approved credit remained. No additional credit was purchased. A $0.10 buffer remains.

This is a study-wide funding guard, not a per-attempt computation allowance. Models, prompts, tools, output-token limits, twelve-request stage limits, sixty-request attempt limits, data, case definitions and scores are unchanged. All prior ledger rows and failed records were preserved. The [transition receipt](evidence/CASH_LIMIT_UPDATE.json) gives the record count and source hashes. Research cost tables still use observed tokens at uncached list prices.

## Reproducing the operational accounting

Offline evidence replay needs no accounting wrapper, model key or paid calls. For a separately authorised new generation run, keep a private working directory containing the frozen repository clone as `openai_project/`. Copy `cash_guard.py.txt` and `run_cash_guard.py.txt` from this review into that working directory as `cash_guard.py` and `run_cash_guard.py`. The wrapper imports the frozen clone and changes only the accounting dependency. From that directory, use:

```sh
python run_cash_guard.py --output /private/new-study-output \
  --key-file /private/credential-file --ledger /private/new-study-budget.json
```

This makes new paid requests. The repository clone must be at the registered source commit, and the key remains outside the repository and evidence archives. A fresh study may encounter different outputs, cache discounts, service conditions or model availability. The guard can stop a new run before the full grid completes; it is not a promise that every reproduction costs the same amount.
