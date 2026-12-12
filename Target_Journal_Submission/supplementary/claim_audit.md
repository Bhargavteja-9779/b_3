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

Hard-coded numeric strings in prose: 224

| file | number | context |
|---|---|---|
| 01_abstract.md | 90 | …ut its MAE (⟦tok⟧ to ⟦tok⟧). Group-conformal 90% intervals had nominal coverage bu… |
| 01_abstract.md | 0.5 | …⟧ for kNNDM-CV in SoyNAM); at a threshold of 0.5 the SoyNAM false-go rate was ⟦tok⟧… |
| 02_introduction.md | 1 | …# 1 Introduction… |
| 03_methods.md | 2 | …# 2 Materials and methods… |
| 03_methods.md | 2.1 | …## 2.1 Datasets All datasets are public a… |
| 03_methods.md | 1 | …family. **Rice** is the Rice Diversity Panel 1 ⟦cit⟧ with ⟦tok⟧ accessions, ⟦tok⟧… |
| 03_methods.md | 250 | …ontinuous phenotypes (traits with fewer than 250 observations or fewer than ten dis… |
| 03_methods.md | 30 | …tionship matrix, of which ⟦tok⟧ had at least 30 lines and served as target groups.… |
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
| 03_methods.md | 2.4 | …ground truth comes from the GBLUP of Section 2.4, whose penalty uses the in-fold Ha… |
| 03_methods.md | 3.7 | …lity; the two heritabilities differ (Section 3.7), and we added a recomputation of … |
| 03_methods.md | 20 | … of the evaluated model (post hoc, deviation 20). - **Genomic kNNDM-CV (E5, propos… |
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
| 03_methods.md | 15 | …errors with Holm correction ⟦cit⟧ across the 15 pre-specified comparisons (3 datas… |
| 03_methods.md | 3 | …it⟧ across the 15 pre-specified comparisons (3 datasets × 5 baselines). A compari… |
| 03_methods.md | 5 | …e 15 pre-specified comparisons (3 datasets × 5 baselines). A comparison is called… |
| 03_methods.md | 0.05 | …supported* if the Holm-adjusted *p* is below 0.05 and the median absolute error is a… |
| 03_methods.md | 10 | …05 and the median absolute error is at least 10% lower; a stricter flag additional… |
| 03_methods.md | 10 | …quires a significant cluster bootstrap and a 10% lower MAE. Because cells that sha… |
| 03_methods.md | 10 | …from a cluster bootstrap over target groups (10,000 resamples). Signed errors (bia… |
| 03_methods.md | 000 | …m a cluster bootstrap over target groups (10,000 resamples). Signed errors (bias), … |
| 03_methods.md | 1 | …e of the realised on the estimated accuracy (1 indicates a perfectly calibrated e… |
| 03_methods.md | 2 | …solute sampling error of a correlation, sqrt(2/π)·(1 − *r*^2^)/√(*n* − 3), averag… |
| 03_methods.md | 1 | … sampling error of a correlation, sqrt(2/π)·(1 − *r*^2^)/√(*n* − 3), averaged ove… |
| 03_methods.md | 3 | … correlation, sqrt(2/π)·(1 − *r*^2^)/√(*n* − 3), averaged over scenario–trait pai… |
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
| 03_methods.md | 0 | …k⟧ rice, ⟦tok⟧ wheat; condition A, replicate 0) we additionally refitted the GBLU… |
| 03_methods.md | 0.05 | …aseman–Elston, REML and fixed values between 0.05 and 0.95 to quantify how much the … |
| 03_methods.md | 0.95 | …ston, REML and fixed values between 0.05 and 0.95 to quantify how much the ground tr… |
| 03_methods.md | 0 | … (added after internal review). On replicate 0 and for GBLUP we ablated the propo… |
| 03_methods.md | 20 | …to-fold assignment, a fixed resolution *q* = 20, a Euclidean principal-coordinate … |
| 03_methods.md | 10 | … of the genomic distance, matching with only 10% or 50% of the target genotypes, a… |
| 03_methods.md | 50 | … genomic distance, matching with only 10% or 50% of the target genotypes, and a ps… |
| 03_methods.md | 10 | …robustness set on a pre-declared subset used 10 instead of 5 folds, REML instead o… |
| 03_methods.md | 5 | … on a pre-declared subset used 10 instead of 5 folds, REML instead of Haseman–Els… |
| 03_methods.md | 3.7 | …nsitivity to implementation choices (Section 3.7): importance-weighted CV with five… |
| 03_methods.md | 0 | …ld) as the evaluated model, on all replicate-0, condition-A scenarios of the thre… |
| 03_methods.md | 3.7 | …tion (scope declared before the run; Section 3.7). The wall-clock cost of each esti… |
| 03_methods.md | 2.10 | …## 2.10 Leakage controls, reproducibility … |
| 03_methods.md | 20261210 | …from a master seed declared before the runs (20261210). The complete code, configuration… |
| 04_results.md | 3 | …# 3 Results… |
| 04_results.md | 3.1 | …## 3.1 Scenarios, ground truth and the sa… |
| 04_results.md | 30 | …n advance by the minimum-size rule (at least 30 phenotyped target lines and 150 po… |
| 04_results.md | 150 | …ule (at least 30 phenotyped target lines and 150 pool lines, and non-zero phenotypi… |
| 04_results.md | 1 | …in wheat from ⟦tok⟧ pedigree clusters; Table 1). The cell is the unit of all test… |
| 04_results.md | 3.2 | …## 3.2 Random CV and importance-weighted … |
| 04_results.md | 2 | …alised accuracy in all three datasets (Table 2, Figures 1 and 2). The mean signed… |
| 04_results.md | 1 | …racy in all three datasets (Table 2, Figures 1 and 2). The mean signed error (est… |
| 04_results.md | 2 | …n all three datasets (Table 2, Figures 1 and 2). The mean signed error (estimate … |
| 04_results.md | 95 | …inus realised accuracy) was ⟦tok⟧ in SoyNAM (95% cluster-bootstrap interval ⟦tok⟧ … |
| 04_results.md | 3.7 | …uted with the REML heritability; see Section 3.7 for the heritability of the evalua… |
| 04_results.md | 3.3 | …## 3.3 Distance-matched CV reduced the op… |
| 04_results.md | 2 | …y less in wheat (from ⟦tok⟧ to ⟦tok⟧; Figure 2). It remained optimistic, however:… |
| 04_results.md | 3 | …the pre-specified comparisons of MAE (Figure 3, Table 3), ⟦tok⟧ of the ⟦tok⟧ comp… |
| 04_results.md | 3 | …pecified comparisons of MAE (Figure 3, Table 3), ⟦tok⟧ of the ⟦tok⟧ comparisons m… |
| 04_results.md | 0.05 | …specified decision rule (Holm-adjusted *p* < 0.05 and a median absolute error at lea… |
| 04_results.md | 10 | … < 0.05 and a median absolute error at least 10% lower than that of the baseline),… |
| 04_results.md | 10 | …t adds a significant cluster bootstrap and a 10% lower MAE. All supported comparis… |
| 04_results.md | 3.7 | …ult survived the change described in Section 3.7.… |
| 04_results.md | 15 | …evel comparisons with the six baselines (the 15 pre-specified ones and the three w… |
| 04_results.md | 0.05 | …three with the null baseline; adjusted *p* < 0.05 in either direction, without the 1… |
| 04_results.md | 10 | … *p* < 0.05 in either direction, without the 10% margin, descriptive), kNNDM-CV ha… |
| 04_results.md | 17 | … rice and wheat, which is about what chance (17%) would give or less, whereas leav… |
| 04_results.md | 15 | …e paired differences, Holm-adjusted over the 15 comparisons; an analysis added aft… |
| 04_results.md | 0.0625 | …ps, the smallest attainable two-sided *p* is 0.0625 and 0.031 before any correction, s… |
| 04_results.md | 0.031 | …llest attainable two-sided *p* is 0.0625 and 0.031 before any correction, so rice and… |
| 04_results.md | 3.4 | …## 3.4 Ablation of the proposed estimator… |
| 04_results.md | 0 | … estimator The ablation was run on replicate 0 and is descriptive; no tests were … |
| 04_results.md | 4 | …were pre-specified for its contrasts (Figure 4, Supplementary Table S6). Replacin… |
| 04_results.md | 20 | …). Fixing the clustering resolution at *q* = 20 gave a higher MAE than the grid in… |
| 04_results.md | 10 | …d better in rice (⟦tok⟧). Matching with only 10% or 50% of the target genotypes ga… |
| 04_results.md | 50 | …r in rice (⟦tok⟧). Matching with only 10% or 50% of the target genotypes gave the … |
| 04_results.md | 3.5 | …## 3.5 The relatedness gap was a weak dia… |
| 04_results.md | 3.6 | …## 3.6 Non-linear models and model select… |
| 04_results.md | 3.7 | …## 3.7 Robustness to pool conditions and … |
| 04_results.md | 12 | …three conditions (bias ⟦tok⟧ for the pool of 12 other families, ⟦tok⟧ when 30 line… |
| 04_results.md | 30 | …or the pool of 12 other families, ⟦tok⟧ when 30 lines of the target family were ad… |
| 04_results.md | 8 | …ity ratio of the nearest-neighbour distance, 8 bins, clipped at 10), it was recom… |
| 04_results.md | 10 | …arest-neighbour distance, 8 bins, clipped at 10), it was recomputed on the same pr… |
| 04_results.md | 4 | …bset with ⟦tok⟧ alternative implementations (4 or 16 bins, clipping at 3, no clip… |
| 04_results.md | 16 | …with ⟦tok⟧ alternative implementations (4 or 16 bins, clipping at 3, no clipping, … |
| 04_results.md | 3 | …e implementations (4 or 16 bins, clipping at 3, no clipping, and weights from a l… |
| 04_results.md | 19 | …e first ten principal coordinates; deviation 19, Supplementary Table S19; all vari… |
| 04_results.md | 12 | …nd between ⟦tok⟧ and ⟦tok⟧ (rice). In wheat (12 pairs) the variants and kNNDM-CV w… |
| 04_results.md | 20 | …depended on the heritability used (deviation 20). In the main study the expected a… |
| 04_results.md | 0.05 | …le S15). Across fixed heritabilities between 0.05 and 0.95 the realised accuracy var… |
| 04_results.md | 0.95 | …Across fixed heritabilities between 0.05 and 0.95 the realised accuracy varied by ⟦t… |
| 04_results.md | 21 | …ised GBLUP as the evaluated model (deviation 21; Supplementary Tables S21 and S22)… |
| 04_results.md | 0 | … model. The replication covers all replicate-0, condition-A scenarios (⟦tok⟧ SoyN… |
| 04_results.md | 0.001 | …ance-weighted CV in rice (adjusted *p* below 0.001 in each). Two comparisons differed… |
| 04_results.md | 0 | …f other groups. It covers only the replicate-0, condition-A cells, only the GBLUP… |
| 04_results.md | 3.8 | …## 3.8 Relatedness-ladder interpolation (… |
| 04_results.md | 5 | …set of target-independent CV designs (Figure 5). For the ⟦tok⟧ GBLUP cells, the l… |
| 04_results.md | 2 | …NAM, ⟦tok⟧ in rice and ⟦tok⟧ in wheat (Table 2). Its MAE was lower than that of r… |
| 04_results.md | 2 | …er clearly better than the linear one (Table 2).… |
| 04_results.md | 3.9 | …## 3.9 Recalibrated random CV is a strong… |
| 04_results.md | 4 | …k⟧ to ⟦tok⟧, depending on the dataset (Table 4). With an offset estimated from th… |
| 04_results.md | 3.10 | …## 3.10 Group-conformal intervals had the … |
| 04_results.md | 90 | …were wide (H8) Leave-one-group-out conformal 90% intervals covered the realised ac… |
| 04_results.md | 5 | …k⟧ and ⟦tok⟧ when centred on kNNDM-CV (Table 5, Figure 6), so the largest deviati… |
| 04_results.md | 6 | …k⟧ when centred on kNNDM-CV (Table 5, Figure 6), so the largest deviation from th… |
| 04_results.md | 90 | …), so the largest deviation from the nominal 90% over all estimators, centres and … |
| 04_results.md | 3.11 | …## 3.11 Decisions based on random CV or CD… |
| 04_results.md | 0.3 | … almost always "go" (H9) At the threshold of 0.3, random CV, importance-weighted CV… |
| 04_results.md | 6 | …that of CD theory was ⟦tok⟧ in SoyNAM (Table 6, Figure 7). At the threshold of 0.… |
| 04_results.md | 7 | … theory was ⟦tok⟧ in SoyNAM (Table 6, Figure 7). At the threshold of 0.5, the fal… |
| 04_results.md | 0.5 | …NAM (Table 6, Figure 7). At the threshold of 0.5, the false-go rate of random CV wa… |
| 04_results.md | 0.5 | …op decisions (false-stop rate of kNNDM-CV at 0.5 ⟦tok⟧ in SoyNAM and ⟦tok⟧ in rice)… |
| 04_results.md | 0.5 | …hed estimators (⟦tok⟧ and ⟦tok⟧ in SoyNAM at 0.5) stayed well below that of leave-g… |
| 04_results.md | 0.5 | …mator had a balanced accuracy above ⟦tok⟧ at 0.5 and the intervals were wide. In wh… |
| 04_results.md | 0.5 | …f the ⟦tok⟧ cells had a realised accuracy of 0.5 or more, too few for rates (at lea… |
| 04_results.md | 7 | …s at that threshold are not reported (Figure 7).… |
| 04_results.md | 3.12 | …## 3.12 Computational cost Computing kNNDM… |
| 04_results.md | 1 | …tional cost Computing kNNDM-CV for a pool of 1,000 lines on one thread took ⟦tok⟧… |
| 04_results.md | 000 | …onal cost Computing kNNDM-CV for a pool of 1,000 lines on one thread took ⟦tok⟧ s f… |
| 04_results.md | 1 | … ran in about a second or less for a pool of 1,500 lines with GBLUP.… |
| 04_results.md | 500 | …an in about a second or less for a pool of 1,500 lines with GBLUP.… |
| 04_results.md | 1 | …Because the real pools stop at about 1,700 lines, a scaling benchmark was… |
| 04_results.md | 700 | …Because the real pools stop at about 1,700 lines, a scaling benchmark was add… |
| 04_results.md | 18 | …as added after the first full run (deviation 18; timing only, on simulated genotyp… |
| 04_results.md | 4 | …18; timing only, on simulated genotypes with 4,287 markers and a diverged-populat… |
| 04_results.md | 287 | …; timing only, on simulated genotypes with 4,287 markers and a diverged-population … |
| 04_results.md | 1 | …clustering plus fold search) took ⟦tok⟧ s at 1,000 lines, ⟦tok⟧ s at 2,000 and ⟦t… |
| 04_results.md | 000 | …ustering plus fold search) took ⟦tok⟧ s at 1,000 lines, ⟦tok⟧ s at 2,000 and ⟦tok⟧ … |
| 04_results.md | 2 | …rch) took ⟦tok⟧ s at 1,000 lines, ⟦tok⟧ s at 2,000 and ⟦tok⟧ s at 4,000; the whol… |
| 04_results.md | 000 | …h) took ⟦tok⟧ s at 1,000 lines, ⟦tok⟧ s at 2,000 and ⟦tok⟧ s at 4,000; the whole of… |
| 04_results.md | 4 | …1,000 lines, ⟦tok⟧ s at 2,000 and ⟦tok⟧ s at 4,000; the whole of kNNDM-CV, includ… |
| 04_results.md | 000 | …000 lines, ⟦tok⟧ s at 2,000 and ⟦tok⟧ s at 4,000; the whole of kNNDM-CV, including … |
| 04_results.md | 4 | …el and the cross-validation, took ⟦tok⟧ s at 4,000 lines against ⟦tok⟧ s for rand… |
| 04_results.md | 000 | … and the cross-validation, took ⟦tok⟧ s at 4,000 lines against ⟦tok⟧ s for random C… |
| 04_results.md | 4 | …peaked at ⟦tok⟧ MB above an empty process at 4,000 lines, which extrapolates (qua… |
| 04_results.md | 000 | …aked at ⟦tok⟧ MB above an empty process at 4,000 lines, which extrapolates (quadrat… |
| 04_results.md | 15.7 | …) to a ceiling of roughly ⟦tok⟧ lines on the 15.7 GB machine used here, so much larg… |
| 04_results.md | 1 | …whatever model is validated: a single fit at 1,000 lines took ⟦tok⟧ s for GBLUP, … |
| 04_results.md | 000 | …atever model is validated: a single fit at 1,000 lines took ⟦tok⟧ s for GBLUP, ⟦tok… |
| 04_results.md | 3.13 | …## 3.13 The size of the optimism differed … |
| 04_results.md | 3.14 | …## 3.14 Summary of the hypotheses Of the n… |
| 04_results.md | 5 | …random CV), H8 (conformal coverage is within 5 points of nominal) and H9 (random … |
| 04_results.md | 3.7 | …nd rice with a REML-penalised GBLUP, Section 3.7). H3 (the relatedness gap tracks o… |
| 05_discussion.md | 4 | …# 4 Discussion… |
| 05_discussion.md | 4.1 | …## 4.1 Principal findings Using realised … |
| 05_discussion.md | 3.7 | …t depended on the heritability used; Section 3.7). This agrees with the argument th… |
| 05_discussion.md | 3.13 | …est for the least predictable trait; Section 3.13), so a single discount taken from … |
| 05_discussion.md | 4.2 | …## 4.2 Why distance matching did not do b… |
| 05_discussion.md | 3.7 | …CD/PEV theory and kNNDM-CV reversed (Section 3.7). The theory assumes that the pena… |
| 05_discussion.md | 4.3 | …## 4.3 Practical implications Three recom… |
| 05_discussion.md | 1 | … caveat that they come from three datasets. (1) Do not use random-fold CV to deci… |
| 05_discussion.md | 0.3 | …" for virtually every cell at a threshold of 0.3. (2) Where the deployment group is… |
| 05_discussion.md | 2 | …virtually every cell at a threshold of 0.3. (2) Where the deployment group is a w… |
| 05_discussion.md | 4 | …th GBLUP, kNNDM-CV took ⟦tok⟧ s at a pool of 4,000 simulated lines, of which ⟦tok… |
| 05_discussion.md | 000 | … GBLUP, kNNDM-CV took ⟦tok⟧ s at a pool of 4,000 simulated lines, of which ⟦tok⟧ s … |
| 05_discussion.md | 3 | … and not read it as a failure of the model. (3) Where earlier deployments with ob… |
| 05_discussion.md | 90 | …ch between groups as they do here, an honest 90% statement about a new group's acc… |
| 05_discussion.md | 4.4 | …## 4.4 Relation to previous work Our sett… |
| 05_discussion.md | 4.5 | …## 4.5 Limitations The study has limits t… |
| 05_discussion.md | 12 | …og, ⟦tok⟧ logged deviations, seven of which (12, 13, 17, 18, 19, 20 and 21) are an… |
| 05_discussion.md | 13 | …⟦tok⟧ logged deviations, seven of which (12, 13, 17, 18, 19, 20 and 21) are analys… |
| 05_discussion.md | 17 | …⟧ logged deviations, seven of which (12, 13, 17, 18, 19, 20 and 21) are analyses o… |
| 05_discussion.md | 18 | …gged deviations, seven of which (12, 13, 17, 18, 19, 20 and 21) are analyses or me… |
| 05_discussion.md | 19 | … deviations, seven of which (12, 13, 17, 18, 19, 20 and 21) are analyses or measur… |
| 05_discussion.md | 20 | …iations, seven of which (12, 13, 17, 18, 19, 20 and 21) are analyses or measuremen… |
| 05_discussion.md | 21 | …, seven of which (12, 13, 17, 18, 19, 20 and 21) are analyses or measurements adde… |
| 05_discussion.md | 0.3 | …ere not carried out. (vii) The thresholds of 0.3 and 0.5 are arbitrary, and the con… |
| 05_discussion.md | 0.5 | …carried out. (vii) The thresholds of 0.3 and 0.5 are arbitrary, and the conformal g… |
| 05_discussion.md | 0 | …ation of the estimator comparison (replicate-0, condition-A cells only, GBLUP onl… |
| 05_discussion.md | 3.7 | …roup-out CV in rice) is exploratory (Section 3.7). (ix) Importance-weighted CV was … |
| 05_discussion.md | 3.7 | …n a subset gave the same conclusion (Section 3.7), but they are a small sample of t… |
| 05_discussion.md | 3.12 | …s above roughly the size reported in Section 3.12 were not run. (xii) The analysis c… |
| 05_discussion.md | 4.6 | …## 4.6 Conclusions Random cross-validatio… |
| 06_backmatter.md | 1.6 | … by the authors: SoyNAM (CRAN package SoyNAM 1.6.2, licence GPL-3) ⟦cit⟧, the CIMMY… |
| 06_backmatter.md | 3 | …yNAM (CRAN package SoyNAM 1.6.2, licence GPL-3) ⟦cit⟧, the CIMMYT wheat data (CRA… |
| 06_backmatter.md | 1.1 | …t⟧, the CIMMYT wheat data (CRAN package BGLR 1.1.4, licence GPL-3) ⟦cit⟧ and the Ri… |
| 06_backmatter.md | 3 | …t data (CRAN package BGLR 1.1.4, licence GPL-3) ⟦cit⟧ and the Rice Diversity Pane… |
| 06_backmatter.md | 1 | …ce GPL-3) ⟦cit⟧ and the Rice Diversity Panel 1 44K data (ricediversity.org) ⟦cit⟧… |
| 06_backmatter.md | 2026 | …nt was found on the rice data page (accessed 2026-12-10), and the files are publicly… |
| 06_backmatter.md | 12 | …s found on the rice data page (accessed 2026-12-10), and the files are publicly do… |
| 06_backmatter.md | 10 | …ound on the rice data page (accessed 2026-12-10), and the files are publicly downl… |
| 06_backmatter.md | 256 | …e. The analysis code (data download with SHA-256 checksum logging, scenario constru… |
| cover_letter.md | 12 | …12 December 2026… |
| cover_letter.md | 2026 | …12 December 2026… |
