# Review round 3 — machine-learning methodologist (reviewer #3)

**Persona and attack plan.** A reviewer who looks for unfair comparisons, hidden degrees of freedom and irreproducible numbers: are the baselines implemented the way the paper says, is the null baseline leak-free, and does the production pipeline give the same numbers when run again?

**Real checks performed** (`REVIEW/checks/check_r03_ml.py`).
1. The null baseline was recomputed independently from `wide_results.csv` (mean realised accuracy over the scenario–trait rows of all *other* target groups of the same dataset, trait, model and condition): max |recomputed − stored| = 5.6e-17 over all 954 cells. The leave-one-out structure is confirmed (within each dataset/trait/condition set the null estimate is −0.999 correlated with the cell's own realised accuracy, as it must be for a leave-one-out mean).
2. Three full-run scenarios (SoyNAM `2|A|0`, rice `ADMIX|B|0`, wheat `1|A|0`; all traits, all estimators) were recomputed from scratch in a fresh process with the cache disabled and compared with `raw_results.csv`: 592 stored values, max |difference| = 0.0 for every value.
3. Clean-clone test: the pushed branch was cloned into an empty directory and `python run_all.py --mode quick` was run (data download, runs, analysis, ladder, sensitivity, figures, tables): completed in 433 s. See review round 5 for the repeat-run determinism comparison.

**Findings.**
| # | Finding | Severity | Verdict |
|---|---|---|---|
| 3.1 | The Methods describe the null baseline as "mean of other groups"; the code averages over scenario–trait rows with replicates pooled, which differs from a mean of group means in 1.3 % of cells (rice only, max 0.037; headline MAE identical to four decimals). | Minor | Wording made precise in Methods §2.5. |
| 3.2 | The comparison between kNNDM-CV (needs no earlier deployment) and the null/recalibrated baselines (need earlier realised accuracies) is not like for like. | Major (framing) | Already stated in Results §3.9 and limitation (iv); wording kept. |
| 3.3 | Garden of forking paths: many kNNDM variants, `_wc` estimators and ladder variants were added after seeing probe or quick-mode results. | Major | Primary endpoint is the single pre-specified `knndm`; the variants are labelled exploratory/ablation and none is used for a headline claim; deviation log has 11 entries (limitation vi). No change. |
| 3.4 | Importance weighting is a histogram density ratio of nearest-neighbour distance, a weak implementation of covariate-shift correction; the matched-estimator grids were not tuned per dataset. | Minor | Added to the limitations (ix). |
| 3.5 | Secondary models were not tuned and ran on small subsets; model-selection results are descriptive. | Minor | Already stated; no inference claimed. |
| 3.6 | The ladder (RLI) includes the leave-group-out design as one rung where defined; it is target-independent, so no leakage, but it is partly a recalibration of group CV. | Minor | Stated in Methods §2.8 (target-independent designs); phenomenon visible in Fig. 5. No change. |

**Fixes made.** Methods §2.5 null-baseline definition; limitation (ix) in the Discussion; independent null-baseline check saved.

**Residual risk.** Exploratory estimator variants remain; the paper's claims do not rest on them.
