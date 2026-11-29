# Current provider change — 29 November 2026

The active study has moved to OpenAI and starts a new 540-attempt grid. See the [current status](../STATUS.md) and [provider amendment](../../openai_study/PROTOCOL.md). The reset schedule and partial counts below are historical Gemini evidence. They are not the active queue and are not pooled with the new cohort.

---

# Live resumption — 29 November 2026, 03:18 Riyadh

An immediate guarded retry was requested after the quota stop. The second model passed both synthetic availability checks with HTTP 200, and the next unstarted study attempt, treatment H16 with seed 22, was observed active with three HTTP 200 responses. The generation worker has therefore resumed before the scheduled reset check. No completed failed attempt was retried or replaced. Availability can change, so this observation is not a guarantee that the rest of the batch will finish.

The verified backed-up count remains **199 of 540 selected attempts**, with 341 remaining and 18 supplementary attempts retained separately. An active unfinished attempt is not counted as saved. The guarded 11:00:30 Riyadh resumption checker remains a fallback and will wait if a generation queue is still active.

## Previous verified checkpoint and quota observations

# Current verified status — 29 November 2026, 03:04 Riyadh

**199 of 540 selected attempts are saved, backed up and verified; 341 remain.** Another 18 saved original-case second-model attempts are retained separately. Counts include failures.

| Selected group | Verified saved | Required |
|---|---:|---:|
| Main, all forty cases | 103 | 240 |
| Second model, hard cases | 93 | 120 |
| Component removals, hard cases | 3 | 120 |
| Alternative coordinator, hard cases | 0 | 60 |
| Total | 199 | 540 |

The [three-attempt component-removal backup](../evidence/Riyadh_Review_Ablation_Checkpoint_3.zip) passed native Colab verification and independent Python 3.12 replay with no numerical differences. Its [settings and saved errors](ABLATION_SETTINGS_CHECK_3.json) were checked. ZIP SHA256: `1ba0c0e3c731fde84788b5ab1ac19c9cd78e3f71a9f2f2a9dae3694699e02cca`. The full component-removal group remains incomplete and no component-effect estimate is claimed.

At 03:03 Riyadh, the bounded sequence had finished because of quota responses. The main readiness check returned 429; the second-model and component-removal groups stopped after saved 429 failures; the coordinator readiness checks returned 200 then 429 and started no coordinator attempt. No generation workers remained active and there were no unfinished attempts in the selected grids.

A separate one-time reset checker was observed waiting for 29 November at **11:00:30 Riyadh (08:00:30 UTC)**. It will check conditions before resuming unstarted attempts. It refuses unfinished journals, inspection states and an exhausted local resource cap. This depends on Colab and Drive remaining available; scheduling is not evidence of a future successful run. See [the execution appendix](PRIORITY_EXECUTION.md). The frozen generation source, approved data, cases, models and limits remain unchanged.

## Earlier verified checkpoints

# Verified checkpoint — 29 November 2026, 02:57 Riyadh

The latest verified backups contain 103 main attempts and 111 second-model attempts. Of these, 196 count toward the amended 540-attempt design; 18 original-case second-model attempts remain supplementary. The selected remainder is 344. Failures are included. Live component-removal attempts may have advanced beyond these backed-up counts.

The second-model group reached a daily quota response after 93 of its required 120 hard-case attempts. Its [111-attempt backup](../evidence/Riyadh_Review_Second_Model_Checkpoint_111.tar.xz) passed native Colab verification and independent Python 3.12 replay with no numerical differences. All 940 generation requests matched the [registered settings](SECOND_MODEL_SETTINGS_CHECK_111.json). The backup retains 42 internal request-limit failures and 31 service failures: 21 HTTP 503, 8 connection/timeouts and 2 daily-quota responses. Published archive SHA256: `afd636344ec42c883e8153b3c1deda2670f9fca0d79a36f1095e858e43178ee7`; original ZIP SHA256: `152ddebb85d531b556bf7f3d2a060b9a6a77384a0a9d56e49a4e4e777221af44`. The compressed archive preserves exactly the original ZIP file contents.

The bounded queue moved to the component-removal group after successful availability checks. A one-time 11:00:30 Riyadh reset-resumption check was installed separately; this is a schedule, not evidence that a later resumption occurred. It depends on the Colab session and Drive connection remaining available. The [execution appendix](PRIORITY_EXECUTION.md) records the controls. Complete selected groups are still required before comparison results. The following entries remain historical checkpoints.

# Verified checkpoint — 29 November 2026, 02:34 Riyadh

The current reduced study requires 540 attempts. Verified backups contain 103 main attempts plus 101 second-model attempts. The latter include 83 hard-case attempts and 18 supplementary original-case attempts. Thus **186 of 540 selected attempts are backed up and verified; 354 remain**. Counts include failures. The live worker may have advanced; only this checkpoint is claimed here.

The [101-attempt second-model archive](../evidence/Riyadh_Review_Second_Model_Checkpoint_101.tar.xz) passed native Colab verification and independent Python 3.12 replay, with no numerical differences. Its 834 generation requests passed the [registered-settings audit](SECOND_MODEL_SETTINGS_CHECK_101.json). There are 37 retained internal request-limit failures and 30 service failures: 21 HTTP 503, 8 connection/timeouts and 1 daily-quota response. The archive contains completed attempts only. Published archive SHA256: `c1fc53980076b5ca7c69d55d2c79090dced35e489889c0ec4f56b1c603da5c04`; original ZIP SHA256: `cb326410afb05bc0d2a2648782035c66c49faf39ec6673dd0d154dcb602ec4c7`.

The [dated scope amendment](../SCOPE_AMENDMENT_2026-11-29.md) records the reduction after partial outcomes existed. Complete selected groups, including all failed attempts, are required. No partial performance comparison or claim of submission readiness is made. The bounded continuation has resumed under the frozen generation source; no provider switch was made.

## Earlier checkpoints and scope history

The dated entries below are historical. Their earlier 840-attempt target is superseded by the amendment.

# Current completion target — 29 November 2026

The [scope amendment](../SCOPE_AMENDMENT_2026-11-29.md) defines 540 required Gemini attempts. The latest verified [M5 progress record](https://github.com/BashaierAwal/riyadh-travel-planner-m5-final/blob/main/revision/reports/PROGRESS.md) contains 200 saved attempts: 182 count toward the amended design and 18 are preserved supplementary evidence. The older M6 snapshot below remains historical. The selected remainder is 358. The historical 840-entry manifests remain intact. No newer live count is claimed here.

# Current experiment progress

Updated 28 November 2026, 20:42 Riyadh. The revised comparison is incomplete. Counts below describe verified saved snapshots, including failed attempts.

## Main grid

The gemini-3.5-flash-lite grid has 103 of 240 saved records: 54 original-case records covering G01–G09, and 49 hard-case records. H01–H08 are complete with both systems and three requested seeds; H09 has one of six records. The full hard group requires 120 records, so no hard-case performance comparison is claimed.

The checkpoint contains 875 generation requests. Six attempts ended at the registered model-stage request limit, two with HTTP 503 service errors, and two with HTTP 429 daily model-quota errors. The latest quota stop was baseline H09, seed 11. The quota identifier was `GenerateRequestsPerDayPerProjectPerModel-FreeTier`. All failed records remain included and will not be replaced.

[Main 103-record evidence](../evidence/Riyadh_Review_Main_Checkpoint_103.tar.xz). Published archive SHA256: `940357e1df70aa5b3519e29015e79fe28c7f641702af5ebe5c42618ff5e243ce`. Its files match the downloaded ZIP exactly; ZIP SHA256: `d7ce673af0d7f4449370936bfce2d6c3444750b90fdfa611fee56bce5e2b9d87`.

## Second-model grid

The gemini-3.1-flash-lite checkpoint contains 88 of 240 records: 18 original-case records covering G01–G03, and 70 hard-case records. H01–H11 are complete; H12 has four of six records. This hard group also remains incomplete.

The checkpoint contains 738 generation requests. Thirty-three attempts ended at the registered model-stage request limit. Twenty-four ended with provider-service errors: seventeen HTTP 503 responses, six connection or timeout failures, and one earlier HTTP 429 daily-quota response. The scheduled continuation stopped after its bounded temporary-error continuations were used. All failed attempts remain included.

[Second-model 88-record evidence](../evidence/Riyadh_Review_Second_Model_Checkpoint_88.tar.xz). Published archive SHA256: `a99201e11cdd784f53beb8463ccbd62c9aa1eec471de93f7d08e0ebeb95a3d50`. Its files match the downloaded ZIP exactly; ZIP SHA256: `f1b852c03e7322fc89ef72d2f162e171fcfb00f1d26a48663ee1c7b43c2ecd42`.

## Verification

Both archives passed native exact verification in Colab with Python 3.13.18, including source and dataset checksums, record and journal integrity, scores and dataset-backed tool replay. The archives contain completed records only. The main snapshot was taken while its grid was stopped; the later second-model snapshot excludes its active unfinished attempt. The [main settings audit](MAIN_SETTINGS_CHECK_103.json) and [second-model settings audit](SECOND_MODEL_SETTINGS_CHECK_88.json) checked every saved generation request against its registered model, requested seed, temperature zero and 8,192-output-token ceiling. Requested settings do not prove provider seed determinism.

The second-model archive also passed the Mac replay check with the documented route-only 1e-12 km tolerance. The main archive has two additional cross-version text differences: Python 3.13 qualifies a missing-argument error with `Tools.`, while local Python 3.9 omits that prefix. The [explicit replay note](MAIN_REPLAY_NOTE_103.json) lists both occurrences. A separate local check with only those exact error-text mappings passed; raw journals were not rewritten. Scores and rule decisions matched exactly. The maximum route-number difference in each archive was 1.4211e-14 km. The unchanged Mac verifier alone does not pass the main archive, so that limitation remains visible. Native exact verification is the reference.

## Continuation and remaining work

The queued 28 November continuation ran after the daily quota reset. Main advanced from 54 to 103 records and second model from 61 to 79. The scheduled sequence finished at 11:03 UTC. Reconnecting the notebook later recovered the same runtime and saved source.

At 17:07 UTC (20:07 Riyadh), a new bounded second-model continuation was started after several hours without requests. It checks availability with separate synthetic text before starting an unstarted study case. A live check at 17:38 UTC confirmed both readiness requests returned HTTP 200 and the controller was running. The 17:42 UTC snapshot then verified 88 saved second-model records. The live count can advance beyond this snapshot; this page does not claim any later outcome. Saved failed attempts are never retried. The main grid remains stopped at its daily model quota. Component-removal and coordinator-only grids remain pending.

All generation uses frozen source commit `797621176f2148d804d111437713a7c1c3d899b8`, approved data, cases, seeds, prompts, tools and limits. The [execution appendix](PRIORITY_EXECUTION.md) records the order: finish a started original case, then H01–H20, then remaining original cases. All forty inputs remain registered. Hard-group completion is an intermediate milestone, not a reduced study.

## Interpretation and full scope

The full 840-record Gemini study is retained: main 240, component removals 240, second model 240 and coordinator-only 120. No paid upgrade or provider switch was made. The deadline constraint has been removed.

These snapshots contain 191 of 840 planned study attempts (22.74%), including failures. This percentage measures saved experimental attempts, not overall submission readiness. Complete predefined groups are required before reporting paired estimates, confidence intervals and pass³. The remaining experiments, revised result tables, error analysis and final M6 report are still required.

The [role-tool audit](ROLE_TOOL_AUDIT_54.json) and [original-case coverage note](ORIGINAL_CASE_COVERAGE.md) remain diagnostics. They do not replace a complete comparison or establish the cause of a revised failure.
