# Main comparison complete

All **240 main attempts** are complete and have passed independent evidence replay: G01–G20 and H01–H20, three repetitions, generalist and full team. There are 193 final successes and 47 failures, with every failure retained.

On the hard cases, constraint success was 80.00% for the generalist and 76.67% for the team. The paired team-minus-generalist difference was −3.33 percentage points, with a 95% interval from −15.00 to 8.33. This does not establish a clear advantage for either system. Success on all three repetitions was 65% and 55% respectively.

- [Complete main report](progress/main_complete/REPORT.md)
- [Main statistics and real failure examples](progress/main_complete/SUMMARY.json)
- [Per-attempt results](progress/main_complete/RESULTS.csv)
- [All 240 raw records and archive checksums](progress/main_complete/evidence/MAIN_EVIDENCE_MANIFEST.json)
- [Trace review of stage-limit failures](progress/main_complete/MAIN_STAGE_LIMIT_TRACE.json)
- [Original-group setup sensitivity](progress/original_group/ORIGINAL_GROUP.md)

The [120 component-removal attempts](progress/component_complete/COMPARISON.md) are also complete and verified. The 120 second-model attempts and 60 alternate-coordinator attempts remain in progress. The full **540-attempt study is not yet complete**. Main results alone do not establish which component causes an observed failure.

Most hard-case failures ended without a final response after a role used its twelve-request allowance. Twelve team failures reached this limit in the feasibility role; seven of those included at least one identical repeated tool call. This describes the trace; the matched ablations are needed to check the design explanation. No model prompt or hard case is changed in response to these results.

The approved data and original twenty requests remain unchanged. The historical M5 V3 baseline and partial Gemini studies remain separate. The [connection appendix](CONNECTION_RECOVERY.md) records transport stops and the two known original-case setup failures. The [cash guard](CASH_GUARD.md) keeps the study within the authorised credit using only reported cache discounts.
