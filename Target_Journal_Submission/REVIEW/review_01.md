# Review round 1 — hostile statistician (reviewer #1)

**Persona and attack plan.** A referee who distrusts every p-value: cells that share a target group are not independent, the "supported" rule mixes a test with an effect-size threshold, and the Holm family and the pre-registration must match what was analysed.

**Real checks performed (not opinions).**
1. `REVIEW/checks/check_r01_stats.py` recomputes all 15 pre-registered comparisons *from `cells.csv`* with a separate code path (not from `paired_tests.csv`): MAEs, Wilcoxon signed-rank p-values and the Holm adjustment. Result: every MAE and every adjusted p reproduces `paired_tests.csv` (output in `REVIEW/checks/r01_independent_tests.csv`). The count of comparisons meeting the pre-registered rule (6 of 15) is confirmed.
2. Quantified the clustering of cells within target groups (ICC(1) of the paired differences, design effect, effective n) and re-tested every comparison with target groups as the unit (sign-flip permutation test on group means, exact for ≤ 16 groups, Holm over 15).
3. Verified that the Holm family is the 15 primary tests only and that the null baseline and the ladder estimators are separate families (as pre-registered in deviation 8).

**Findings.**
| # | Finding | Severity | Verdict |
|---|---|---|---|
| 1.1 | The cell-level Wilcoxon p-values are anti-conservative: ICC of paired differences up to 0.26, design effect up to 13.2 (rice vs random CV: 314 cells ≈ 24 effective). | Major | **Confirmed.** |
| 1.2 | Under the group-level test only 3 of the 6 "supported" comparisons survive (all SoyNAM). Rice (5 groups) and wheat (6) cannot reach significance by construction (smallest two-sided p 0.0625 / 0.031 before correction). | Major | **Confirmed.** The abstract highlighted "6 of 15" without this. |
| 1.3 | The pre-registered "supported" rule rests on cell-level tests, so "supported" overstates the evidence in rice and wheat. | Major | Partly mitigated by the existing `supported_strict` and `supported_group_level` flags, but the abstract and Discussion did not use them. |
| 1.4 | Multiple-comparison control covers the 15 primary tests but not the many exploratory comparisons (ladder, recalibration, ablation). | Minor | Already labelled exploratory; ablation is descriptive only. Kept. |
| 1.5 | Wilcoxon on |error| differences tests a location shift of paired errors, not the equality of MAE; the two can disagree. | Minor | Reported both (MAE and median-based relative reduction). Kept. |

**Fixes made.**
- New pipeline module `src/evaluation/cluster_check.py` (called from `run_all.py`, tested in `tests/test_stats.py`) writes `results/cluster_check.csv` (ICC, design effect, effective n, group-level sign-flip p, Holm).
- Results §3.3, Abstract and Discussion §4.1/§4.5 now report the cell-level count (6) **and** the group-level count (3) and state that rice/wheat are inconclusive rather than negative.
- The group-level analysis is labelled exploratory (added after review round 1); it is not part of the pre-registered endpoint.

**Residual risk.** With only 5 rice groups and 6 wheat groups no group-level inference is possible; a referee may ask for more groups or datasets. This cannot be repaired with the data available and is stated as a limitation.
