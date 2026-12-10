# Phases 6–8: Experimental design (pre-registered BEFORE any estimator was run), dataset selection, leakage audit

Registered 2026-12-10, before the first full run. Any later change is logged in "Deviations" at the bottom with its reason and date.

## 1. Estimand and ground truth
*Deployment scenario* s = (dataset, target group T_s, trait, pool condition, pool-draw replicate). Pool P_s = labelled lines available for training; target T_s = held-out group whose phenotypes are never used by any estimator or model.
**Realised accuracy** r_s(m) = Pearson r between predictions of model m (trained on all of P_s) and observed phenotypes on T_s.
**Estimate** r̂_s(e,m) = what estimator e would report using only P_s phenotypes and genotypes of P_s ∪ T_s (target genotypes only, no target phenotypes).

## 2. Datasets (public) and scenarios
| Dataset | Source / licence | Lines × SNPs | Deployment targets | Traits | Pool conditions |
|---|---|---|---|---|---|
| SoyNAM | CRAN `SoyNAM` 1.6.2 (GPL-3); Song et al. 2017 | 5,546 RILs × 4,611 SNPs, 40 families | each family (new-family deployment) | yield, height, R8, protein, oil | A: 12 random other families; B: A + 30 lines of the target family; C: 4 random other families |
| Rice Diversity Panel 1 | ricediversity.org 44K set; Zhao et al. 2011 | 413 accessions × ~37k SNPs, 5 subpopulations | each subpopulation with ≥ 30 phenotyped lines | all traits with ≥ 250 observations | A: all other subpopulations; B: A + 25 random target lines |
| CIMMYT wheat | CRAN `BGLR` 1.1.4 (GPL) ; Crossa et al. | 599 lines × 1,279 DArT, 4 traits | clusters of the *pedigree* matrix A (Ward, 8 clusters, ≥ 30 lines) | 4 | A: all other clusters; B: A + 20 random target lines |
Replicates: pool draws (SoyNAM A/B/C) repeated R times with pre-declared seeds (config). Scenario count is logged in `results/scenarios.csv`.
Why these: three species/structures (NAM families, subpopulations, breeding clusters); large number of independent targets; all downloadable; widely used (comparability).
Known limitations: phenotypes are line means (BLUEs) not plot data; SoyNAM markers are low density; wheat DArT markers binary; rice traits have heterogeneous H².

## 3. Models (applied identically; hyper-parameters fixed in config before results)
GBLUP (primary; variance components by in-fold Haseman–Elston, h² clipped to [0.05, 0.95]); RKHS Gaussian-kernel ridge (bandwidth = median heuristic); LightGBM (fixed, shallow); MLP (fixed 2-layer, early stopping on an inner 10 % split of the *training fold*). Secondary models run on a pre-declared subset of scenarios (config `secondary_subset`).

## 4. Estimators compared
E0 random k-fold CV (k=5, 2 repeats); E1 cluster CV (Ward on pool genomic distance, 5 clusters = 5 folds); E2 group CV (leave-one-group-out within pool, groups = families/subpopulations; not defined for wheat); E3 importance-weighted random CV (density ratio of nearest-neighbour distance; weights clipped at 10); E4 CD/PEV theory (GBLUP only; double-centred contrast version, Rincent-style); **E5 proposed genomic kNNDM-CV** (Linnenbrink-style: clusters q ∈ {5,10,20,40,80}; random fold assignments; minimise Wasserstein-1 distance between CV and target nearest-neighbour genomic-distance ECDFs); E6 null baseline = mean realised accuracy of all *other* scenarios of the same dataset/trait (leave-one-scenario-out), to test whether estimators explain scenario-level variation at all.
Genomic distance: d_ij² = G_ii + G_jj − 2G_ij, G = VanRaden with *pool* allele frequencies.
Fold-level metric for all CV estimators: mean over folds of within-fold Pearson r (same statistic as realised r).

## 5. Experiments (each answers an RQ)
1 Main: estimator error vs realised r (GBLUP): bias, MAE, RMSE, Spearman across scenarios, calibration slope. (RQ1,RQ2)
2 Baseline comparison: paired comparison E5 vs E0–E4,E6. (RQ2)
3 Ablation of the proposed estimator: no clustering (q=n) ; no matching (random assignment of clusters); fixed q; Euclidean-PC distance vs G-based distance; with/without target genotypes (replace target by held-out family within pool). (RQ2)
4 Relatedness-gap diagnostic: W-distance of each CV scheme vs optimism. (RQ3)
5 Other models + model selection: error of estimators for RKHS/LightGBM/MLP; Kendall τ and top-1 regret. (RQ4)
6 Robustness/sensitivity: target size (subsample target genotypes to 10–100 %), pool size, q, k, distance definition, clipping of h². (RQ5)
7 Generalization: estimators' error by dataset, by pool condition; leave-one-dataset-out choice of hyper-parameters (q grid fixed a priori). (RQ5)
8 Computational cost: wall-clock of each estimator; memory.
9 Error analysis: scenarios with largest |error| per estimator; relation to h², pool size, target size, true r near 0.

## 6. Primary endpoints and decision rules (pre-specified)
Primary: per-dataset MAE of E5 versus E0 for GBLUP (paired by scenario; two-sided Wilcoxon signed-rank on per-scenario |error| differences; Holm correction across the 3 datasets × 5 baselines family). Effect size: median paired difference of |error| and rank-biserial r; 95 % CI by cluster bootstrap over target groups (10,000 resamples; groups = families / subpopulations / clusters).
"Supported" := Holm-adjusted p < 0.05 AND median |error| reduction ≥ 10 % relative to E0. Otherwise reported as not supported.
Secondary: signed bias, Spearman tracking, calibration slope, regret.
No scenario, trait, family or model is excluded after seeing results; exclusion criteria are only (i) fewer than 30 target lines, (ii) fewer than 150 pool lines, (iii) trait with < 250 observations, (iv) target-phenotype variance = 0.

## 7. Seeds
Master seed 20261210 (declared before runs). Per-scenario seeds = SHA-256 of (dataset, target, trait-independent condition key, replicate) so fold structures are shared across traits and reproducible. Model seeds derived likewise. No seed chosen after observing results.

## 8. Leakage audit (Phase 8)
| Risk | Where it could arise | Mitigation / status |
|---|---|---|
| Subject / group leakage | related lines of target in training | targets are whole groups removed from pool; condition B deliberately adds k target lines and is labelled as such; estimators never see target phenotypes |
| Duplicate / near-duplicate lines | RIL or accession duplicates across target/pool | duplicate genotype check (identical SNP vectors) in `tests/test_data_integrity.py`; duplicates reported, and removed if cross-boundary (documented count) |
| Preprocessing leakage | allele frequencies, imputation, scaling, MAF filter | marker filters (call rate, MAF) computed on all genotypes **without phenotypes** (unsupervised; documented as transductive, available at deployment); allele-frequency centering uses pool only; imputation by pool-mean; kernel bandwidth from pool only |
| Phenotype pre-processing leakage | environment effects in BLUEs estimated on all lines | applied identically to all scenarios; sensitivity Exp 6 re-estimates environment effects from pool lines only (SoyNAM, subset) and reports the difference; residual limitation stated |
| Hyper-parameter leakage | tuning on the validation fold | variance components estimated in-fold; model hyper-parameters fixed a priori; MLP early stopping on inner split of the training fold only |
| Test contamination via estimator design | choosing q, k, distance with knowledge of realised r | grid and defaults fixed here; leave-one-dataset-out selection in Exp 7; E5 default q-grid {5,10,20,40,80} |
| Label leakage via target genotypes | matching uses target genotypes | allowed by design (unlabelled); Exp 3 "no target genotypes" ablation checks reliance |
| Augmentation / temporal / source leakage | — | none used; single source per dataset; no temporal split claimed |
| Selection of scenarios | cherry-picking | exclusion rules above only; `results/scenarios.csv` lists all scenarios incl. excluded ones with reason |

## Deviations log
1. 2026-12-10 (before any estimator was run): rice traits restricted to *continuous* traits, defined a priori as >= 10 distinct values and >= 250 observations; the two duplicated year-specific flowering-time columns are kept only if they meet the rule. Reason: Pearson-r accuracy is not meaningful for binary/ordinal scores. Not based on results.
2. 2026-12-10 (before any estimator was run): marker imputation uses the global (all-line) marker mean — unsupervised, no phenotypes — because pool-specific imputation would remove the rank-1 kernel update that makes the scenario grid computationally feasible; allele-frequency *centering* and variance scaling still use the pool only. Leakage-audit row updated accordingly (see manuscript Methods).

3. 2026-12-10 (before any estimator was run): SoyNAM family identifiers are not 1..40 (they start at 2); the pre-declared secondary-model subset was defined by a deterministic rule on the *actual* sorted family IDs (every 4th family: 2, 6, 11, 15, 23, 27, 31, 36, 40, 48). Not based on results.
4. 2026-12-10 (before the full run, after ONE technical probe scenario `soynam|2|A|0`, trait yield, whose output I saw: realised r = 0.03, random-CV r = 0.74): the probe showed that pooled fold-wise r over multi-group folds contains between-group variance, whereas the realised statistic is within a single target group. Amendment: (a) the pre-registered primary endpoint is UNCHANGED (pooled fold-wise r); (b) a SECONDARY statistic is added for all CV schemes — Pearson r of Ward-cluster-centred (q=10) predictions and phenotypes within each validation fold (`*_wc` estimators); (c) group CV (`gcv`) is within-group by construction. The decision to add (b) was informed by the probe, so (b) is labelled exploratory-secondary in the manuscript.
5. 2026-12-10 (before the full run): CD-theory baseline uses REML variance components (EMMA-style, intercept removed) instead of in-fold HE, so that the theory baseline is not handicapped; in-fold model fitting keeps HE for computational reasons (sensitivity in Exp 6). Reason: fairness of the strongest theory baseline.
6. 2026-12-10 (before the full run): compute budget — RKHS moved from primary to the secondary-model subset; SoyNAM replicates 3 -> 2; ablation estimators evaluated on replicate 0 only. Not based on results.
7. 2026-12-10 (before the full run; triggered by a failing unit test on simulated data, no real results seen): the kNNDM candidate set gains the resolution q = n (random k-fold assignments) in addition to q in {5,10,20,40,80}. Reason: when the target resembles the pool (interpolation), random CV is the matched validation; without q = n the estimator could not represent it (cf. kNNDM, Linnenbrink et al. 2024, which spans resolutions up to n). Estimator output field `q` records n when random assignment wins.
8. 2026-12-10 (before any full-run result was analysed): operationalisation of the analysis unit. The pre-registration says "paired by scenario". Because a (target group, condition) scenario is run for several replicates and several traits, the paired unit is the **cell** = (dataset, model, target group, trait, condition) with replicates averaged. Cells of the same target group share the target set and are not independent, hence the cluster bootstrap over target groups. The Holm family is exactly the pre-registered 3 datasets x 5 baselines = 15 tests; comparisons with the null baseline (E6) form a separate, exploratory family. "Supported" is the pre-registered rule (Holm-adjusted Wilcoxon p < 0.05 AND >= 10 % lower MEDIAN |error|); a stricter flag `supported_strict` additionally requires the Holm-adjusted cluster-bootstrap p < 0.05 and a >= 10 % lower MAE. Both are reported.
9. 2026-12-10 (before the full run finished): scope actually executed for Exp 6/7. Executed: fraction of target genotypes used (10 %, 50 %, 100 %), fixed q = 20 versus the q-grid, PC distance versus genomic distance, random versus matched fold assignment, pseudo-target (no target genotypes), k = 10 (subset), REML versus HE in-fold variance components (subset), SoyNAM environment effects re-estimated from pool lines only (subset). NOT executed: pool-size sweep beyond the A-versus-C condition contrast (confounded with number of groups), a separate h2-clipping sweep, and leave-one-dataset-out selection of kNNDM hyper-parameters (the q-grid was fixed a priori; the fixed-q ablation is reported instead). These omissions are stated in the manuscript limitations.
10. 2026-12-10 (before the full run): group CV (E2) is also computed for wheat as leave-one-pedigree-cluster-out (the wheat groups are the pedigree clusters; at least three groups in the pool are required), whereas section 4 above states that it is not defined for wheat. The Holm family of 15 comparisons (3 datasets x 5 baselines) already assumed E2 for all datasets. Not based on results.
