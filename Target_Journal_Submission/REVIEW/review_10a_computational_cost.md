# Review round 10a — computational-complexity, latency, memory and scalability reviewer (mandated persona "R6")

**Why this file has this name.** The mandate's sixth reviewer is a computational-cost reviewer. The sixth round actually run (`review_06.md`) used a different persona (data, ethics and licensing), so this persona was run late and is filed as 10a. `README.md` in this folder maps every round to its persona.

**Persona and attack plan.** A reviewer who runs the method on a bigger problem than the one in the paper and asks: what does it cost in time and memory, how does that grow, and is the accuracy gained worth it? Attack points: (1) is the cost table real and does it cover the sizes people will use; (2) is the memory figure meaningful; (3) what are the complexities; (4) what does the method add on top of the learner being validated; (5) is the method justified against cheaper alternatives.

## Real checks performed (2026-12-10)

1. Read `experiments/exp_cost.py` and `results/cost_table.csv`. The benchmark ran on one SoyNAM family-2 pool subsampled to 500, 1,000 and 1,500 lines.
2. **Memory column.** `peak_rss_mb` was 803.7 in all 24 rows: it is `ru_maxrss` of the whole benchmark process, which is dominated by loading the data and the genotype matrix and by the largest size. It says nothing about the cost of an estimator.
3. **Range.** The real pools stop at about 1,700 lines, so the table cannot say what happens at the sizes of a modern breeding programme (several thousand lines).
4. Wrote `experiments/exp_scaling.py` (timing benchmark only, **simulated** genotypes: eight diverged populations, 4,287 markers, 140 target lines, one thread). Each pool size (500, 1,000, 2,000, 3,000, 4,000) ran in a fresh process so that peak memory above an empty-process baseline is attributable to that size. It also times one fit of each learner at 1,000 lines. Output: `results/scaling_table.csv`, `scaling_models.csv`, `scaling_summary.json`, Supplementary Table S18. Run time of the whole benchmark: 1 min 45 s.
5. Derived the complexity by reading `folds.py`, `estimators.py` and `kernel_models.py`:
   - kernel and distance matrix: O(n²m) for n lines and m markers (one pass, and cached per genotype set);
   - Ward linkage on the condensed distance matrix: O(n²) time and memory (nearest-neighbour chain);
   - kNNDM fold search: per resolution an O(n²) pass for the cluster-to-line minimum distances, then O(n·q) per candidate assignment, with 5 resolutions × 50 candidates plus 50 random assignments, so O(n² + C·n·q);
   - k-fold CV with GBLUP: k Cholesky factorisations of order about (k−1)n/k, so O(k·n³);
   - CD/PEV theory: REML eigendecomposition O(n³) plus a solve for each target line, O(n²·n_t).
6. Compared measured growth with these: fitted log–log slopes over 500–4,000 lines were 1.9 (fold search), 2.5 (random CV), 2.5 (CV on given folds), 2.5 (Ward), 2.9 (CD/PEV), 2.5 (one GBLUP fit), 1.6 (kernel). Slopes below the asymptotic exponents are expected at these sizes (BLAS efficiency, fixed overheads); they are empirical slopes over five sizes and are reported as such.

## Findings

| # | Finding | Severity | Verdict |
|---|---|---|---|
| 10a.1 | The memory column of the first cost table was one whole-process number (803.7 MB) repeated in every row: meaningless as a cost measure. | Moderate | **Fixed**: per-size memory from fresh processes (53 MB at 500 lines to 1,407 MB at 4,000 lines above baseline; Table S18). The old column is not cited anywhere in the manuscript. |
| 10a.2 | Pool sizes stopped at 1,500, below the size of many programmes. | Moderate | **Fixed** to 4,000 (simulated genotypes, labelled as such; deviation 18). Larger pools were not run. |
| 10a.3 | Memory grows with n² (dense n × n float64 matrices; several copies exist: S, G, D and the slices). Quadratic extrapolation from 4,000 lines gives a ceiling of about 13,500 lines on the 15.7 GB test machine. | Moderate (limits who can use the code as written) | **Disclosed** in Results 3.12 and Limitation (xi); the extrapolation is marked as not measured. Not fixed: a blocked or float32 implementation was not written because no accuracy claim depends on it. |
| 10a.4 | The cost of the learner, not the fold search, dominates once the learner is non-linear: one fit at 1,000 lines took 0.029 s (GBLUP), 0.030 s (kernel regression), 5.5 s (LightGBM, 150 trees) and 3.1 s (MLP). A 5-fold CV therefore costs about 28 s or 15 s for these two, against a fold search of 0.24 s. | Informational | Reported in 3.12. The additional cost of the matched estimator is under 1% for the two non-linear learners and a factor of about 3.5 for GBLUP (where the whole CV costs 0.1 s). |
| 10a.5 | Is the extra cost justified? In compute terms the estimators are all cheap in absolute terms (kNNDM-CV 8.8 s at 4,000 lines against 4.2 s for random CV; CD/PEV 18.4 s). The question is the accuracy bought: kNNDM-CV adds a fold search (5.1 s at 4,000 lines including the clustering) on top of what cluster CV needs (0.6 s of clustering) and in SoyNAM had a significantly higher MAE than cluster CV and leave-group-out CV (Results 3.4), in rice and wheat no decided difference. | **Major for the proposed method, not for the paper** | The paper does not claim the estimator is worth its cost; the sentence "cost does not change this ranking … cluster CV was cheaper as well as at least as accurate" was added to Discussion 4.3. The honest summary is that kNNDM-CV is dominated by cluster CV on cost and accuracy in these data. |
| 10a.6 | The time of the whole study (about 76 min main run on four cores, about 19 min post-run) is stated in the README. The quick mode (7.5 min) is a smoke test and its numbers are not used. | Minor | Already documented. |
| 10a.7 | GPU: none was used (CPU-only machine); the MLP ran on CPU. No latency claim is made for deployment (this is an offline estimation procedure, not a service). | Minor | Stated in the README; no latency claim exists in the manuscript. |

## What was added to the research (not only to the wording)

- A new experiment (scaling benchmark), Table S18, Results 3.12 (new paragraph, all numbers tokenised from `scaling_table.csv`, `scaling_models.csv`, `scaling_summary.json`), Discussion 4.3 (cost-versus-benefit sentence), Limitation (xi), deviation 18 in the design log, README runtime table, `run_all.py --cost` now also runs the scaling benchmark.
- Honest status of this experiment: it is timing only. It was run after the main results were known (deviation 18), uses simulated data, and contains no accuracy outcome that could be tuned.

## Residual risk

A reviewer may still ask for the benchmark on a real pool of more than 4,000 lines or for a memory-lean implementation. Neither was done. The conclusions do not depend on it, and the limitation is stated.
