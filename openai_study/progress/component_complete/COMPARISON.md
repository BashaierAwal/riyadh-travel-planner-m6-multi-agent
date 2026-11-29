# Completed component-removal comparison

All 120 hard-case component-removal attempts are complete and replayed. Each variant is compared against the same sixty full-team hard-case attempts: H01–H20 with three repetitions. Every failed attempt remains in the denominator. The second-model and coordinator groups are still running.

| Configuration | Final constraint success | Success on all three repetitions | Difference from full team and 95% paired interval |
|---|---:|---:|---|
| Full team | 76.67% | 55.00% | Reference |
| without_feasibility | 70.00% | 35.00% | -6.67 points [-20.00, 6.67] |
| without_repair | 55.00% | 25.00% | -21.67 points [-33.33, -8.33] |

The no-repair interval is below zero, consistent with the outer repair loop helping the full team under this policy. The no-feasibility interval includes zero, so this group does not establish a clear contribution from the extra specialist. These secondary comparisons are exploratory and do not establish a universal causal effect.

This does not contradict the primary result: the single generalist also has the same checker and a repair loop. The full team did not show a clear success advantage over that matched generalist.

The feasibility role reached its request limit in twelve full-team hard-case failures. Seven of these traces contained an identical repeated tool call. Removing the role did not clearly improve success; a more targeted next change is to test a bounded final handover and reserve room for the final response, while retaining measured checking and repair. Such a change should be evaluated on separate new validation cases, not used to tune the closed hard-case benchmark.


[All 120 component-removal records](ablation-v1_120.tar.xz) · [Archive checksum and replay receipt](ablation-v1_120.tar.json). The approved repository datasets are required for replay.
