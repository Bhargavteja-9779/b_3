# Claim audit (machine-generated)

Every number in the prose must come from a `{{token}}` (see claims_ledger.csv). Numbers that remain hard-coded are listed below; each must be a design constant or a label, never a result.

## Design constants quoted in the text, checked against config/default.yaml + full.yaml

| constant | config value | in text | match |
|---|---|---|---|
| min_target (30) | 30 | 30 | yes |
| min_pool (150) | 150 | 150 | yes |
| call rate (0.90) | 0.9 | 0.9 | yes |
| MAF (0.05) | 0.05 | 0.05 | yes |
| k folds (5) | 5 | 5 | yes |
| random CV repeats (2) | 2 | 2 | yes |
| kNNDM q grid | [5, 10, 20, 40, 80] | [5, 10, 20, 40, 80] | yes |
| kNNDM candidates (50) | 50 | 50 | yes |
| SoyNAM cond A n_groups (12) | 12 | 12 | yes |
| SoyNAM cond C n_groups (4) | 4 | 4 | yes |
| SoyNAM B target-in-pool (30) | 30 | 30 | yes |
| rice B (25) | 25 | 25 | yes |
| wheat B (20) | 20 | 20 | yes |
| wc clusters (10) | 10 | 10 | yes |
| bootstrap (10000) | 10000 | 10000 | yes |
| min rel. reduction (0.10) | 0.1 | 0.1 | yes |
| alpha (0.05) | 0.05 | 0.05 | yes |
| master seed (20261210) | 20261210 | 20261210 | yes |

All design constants match: True

Hard-coded numeric strings in prose: 71

| file | number | context |
|---|---|---|
| 02_introduction.md | 1 | …# 1 Introduction… |
| 03_methods.md | 2 | …# 2 Materials and methods… |
| 03_methods.md | 2.1 | …## 2.1 Datasets All datasets are public a… |
| 03_methods.md | 1 | …family. **Rice** is the Rice Diversity Panel 1 ⟦cit⟧ with ⟦tok⟧ accessions, ⟦tok⟧… |
| 03_methods.md | 250 | …ontinuous phenotypes (traits with fewer than 250 observations or fewer than ten dis… |
| 03_methods.md | 0.90 | … were retained if the call rate was at least 0.90 and the minor allele frequency at … |
| 03_methods.md | 0.05 | …0.90 and the minor allele frequency at least 0.05; missing genotypes were replaced b… |
| 03_methods.md | 2.2 | …## 2.2 Deployment scenarios and ground tr… |
| 03_methods.md | 30 | … (family, subpopulation or cluster; at least 30 phenotyped lines), a pool of train… |
| 03_methods.md | 12 | …ntains lines from other groups only (SoyNAM: 12 randomly drawn other families; ric… |
| 03_methods.md | 30 | …ines of the target group to the pool (SoyNAM 30, rice 25, wheat 20), mimicking par… |
| 03_methods.md | 25 | …he target group to the pool (SoyNAM 30, rice 25, wheat 20), mimicking partial rela… |
| 03_methods.md | 20 | …group to the pool (SoyNAM 30, rice 25, wheat 20), mimicking partial relatedness, f… |
| 03_methods.md | 30 | …luded only by pre-declared rules (fewer than 30 target lines or 150 pool lines wit… |
| 03_methods.md | 150 | …eclared rules (fewer than 30 target lines or 150 pool lines with a phenotype, or ze… |
| 03_methods.md | 2.3 | …## 2.3 Genomic relationship and distance … |
| 03_methods.md | 1 | …d so that the mean diagonal over the pool is 1. The genomic distance between line… |
| 03_methods.md | 2 | … *i* and *j* is *d*^2^ = *G*~ii~ + *G*~jj~ − 2*G*~ij~. For a target line the depl… |
| 03_methods.md | 2.4 | …## 2.4 Prediction models The primary mode… |
| 03_methods.md | 0.05 | …omputed inside each training set (clipped to 0.05–0.95) ⟦cit⟧; the equivalence of ri… |
| 03_methods.md | 0.95 | …ed inside each training set (clipped to 0.05–0.95) ⟦cit⟧; the equivalence of ridge-r… |
| 03_methods.md | 2.5 | …## 2.5 Validation estimators All estimato… |
| 03_methods.md | 5 | …- **Random CV (E0):** 5 folds, random assignment, 2 repeat… |
| 03_methods.md | 2 | …andom CV (E0):** 5 folds, random assignment, 2 repeats (SoyNAM, rice and wheat al… |
| 03_methods.md | 5 | …clustering of the pool genomic distance into 5 clusters used as the 5 folds. - **… |
| 03_methods.md | 5 | …genomic distance into 5 clusters used as the 5 folds. - **Group CV (E2):** leave-… |
| 03_methods.md | 10 | …ween target and CV distributions, clipped at 10 ⟦cit⟧. - **CD/PEV theory (E4, GBLU… |
| 03_methods.md | 5 | … hierarchically (Ward) at resolutions *q* ∈ {5, 10, 20, 40, 80}; clusters are ass… |
| 03_methods.md | 10 | …erarchically (Ward) at resolutions *q* ∈ {5, 10, 20, 40, 80}; clusters are assigne… |
| 03_methods.md | 20 | …chically (Ward) at resolutions *q* ∈ {5, 10, 20, 40, 80}; clusters are assigned to… |
| 03_methods.md | 40 | …ally (Ward) at resolutions *q* ∈ {5, 10, 20, 40, 80}; clusters are assigned to the… |
| 03_methods.md | 80 | … (Ward) at resolutions *q* ∈ {5, 10, 20, 40, 80}; clusters are assigned to the 5 f… |
| 03_methods.md | 5 | …0, 20, 40, 80}; clusters are assigned to the 5 folds at random (50 candidate assi… |
| 03_methods.md | 50 | …sters are assigned to the 5 folds at random (50 candidate assignments per resoluti… |
| 03_methods.md | 1 | …ical distribution is closest, in Wasserstein-1 distance *W*, to the target-to-poo… |
| 03_methods.md | 4 | …oratory (Supplementary design log, deviation 4).… |
| 03_methods.md | 2.6 | …## 2.6 Relatedness-gap diagnostic For eve… |
| 03_methods.md | 2.7 | …## 2.7 Endpoints and statistics The unit … |
| 03_methods.md | 15 | …errors with Holm correction ⟦cit⟧ across the 15 pre-registered comparisons (3 data… |
| 03_methods.md | 3 | …t⟧ across the 15 pre-registered comparisons (3 datasets × 5 baselines). A compari… |
| 03_methods.md | 5 | … 15 pre-registered comparisons (3 datasets × 5 baselines). A comparison is called… |
| 03_methods.md | 0.05 | …supported* if the Holm-adjusted *p* is below 0.05 and the median absolute error is a… |
| 03_methods.md | 10 | …05 and the median absolute error is at least 10% lower; a stricter flag additional… |
| 03_methods.md | 10 | …quires a significant cluster bootstrap and a 10% lower MAE. Because cells that sha… |
| 03_methods.md | 10 | …from a cluster bootstrap over target groups (10,000 resamples). Signed errors (bia… |
| 03_methods.md | 000 | …m a cluster bootstrap over target groups (10,000 resamples). Signed errors (bias), … |
| 03_methods.md | 2.8 | …## 2.8 Extension components: relatedness … |
| 03_methods.md | 80 | …: random folds, Ward-cluster folds at *q* ∈ {80, 40, 20, 10, 5} (one balanced rand… |
| 03_methods.md | 40 | …ndom folds, Ward-cluster folds at *q* ∈ {80, 40, 20, 10, 5} (one balanced random c… |
| 03_methods.md | 20 | … folds, Ward-cluster folds at *q* ∈ {80, 40, 20, 10, 5} (one balanced random clust… |
| 03_methods.md | 10 | …ds, Ward-cluster folds at *q* ∈ {80, 40, 20, 10, 5} (one balanced random cluster-t… |
| 03_methods.md | 5 | …Ward-cluster folds at *q* ∈ {80, 40, 20, 10, 5} (one balanced random cluster-to-f… |
| 03_methods.md | 1 | … be non-positive and the result clipped to [−1, 1]; a variant uses non-increasing… |
| 03_methods.md | 1 | … non-positive and the result clipped to [−1, 1]; a variant uses non-increasing is… |
| 03_methods.md | 90 | …**Group-conformal intervals.** The 90% interval for a cell is the (raw o… |
| 03_methods.md | 0.9 | …et-recalibrated) estimate plus or minus the ⌈0.9(*m* + 1)⌉-th smallest absolute res… |
| 03_methods.md | 1 | …rated) estimate plus or minus the ⌈0.9(*m* + 1)⌉-th smallest absolute residual am… |
| 03_methods.md | 0.3 | …**Decision-level errors.** For thresholds of 0.3 and 0.5 (fixed in advance) an esti… |
| 03_methods.md | 0.5 | …on-level errors.** For thresholds of 0.3 and 0.5 (fixed in advance) an estimator sa… |
| 03_methods.md | 2.9 | …## 2.9 Ablations and sensitivity analyses… |
| 03_methods.md | 0 | …ations and sensitivity analyses On replicate 0 and for GBLUP we ablated the propo… |
| 03_methods.md | 20 | …to-fold assignment, a fixed resolution *q* = 20, a Euclidean principal-coordinate … |
| 03_methods.md | 10 | … of the genomic distance, matching with only 10% or 50% of the target genotypes, a… |
| 03_methods.md | 50 | … genomic distance, matching with only 10% or 50% of the target genotypes, and a ps… |
| 03_methods.md | 10 | …robustness set on a pre-declared subset used 10 instead of 5 folds, REML instead o… |
| 03_methods.md | 5 | … on a pre-declared subset used 10 instead of 5 folds, REML instead of Haseman–Els… |
| 03_methods.md | 2.10 | …## 2.10 Leakage controls, reproducibility … |
| 03_methods.md | 20261210 | …from a master seed declared before the runs (20261210). The complete code, configuration… |
| 06_backmatter.md | 1.6 | …sets are public: SoyNAM (CRAN package SoyNAM 1.6.2), the CIMMYT wheat data (CRAN pa… |
| 06_backmatter.md | 1.1 | …2), the CIMMYT wheat data (CRAN package BGLR 1.1.4) and the Rice Diversity Panel 1 … |
| 06_backmatter.md | 1 | …age BGLR 1.1.4) and the Rice Diversity Panel 1 44K data (ricediversity.org). The … |
