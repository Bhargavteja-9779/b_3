# Phases 3–5: gap analysis, prior-art/novelty map, hypothesis and research questions

*All statements are limited to the abstracts/metadata I actually read (see `literature_matrix.csv`, `references_verified.json`) and the search log below. No full-text review was done for all papers.*

## Search log (OpenAlex/Crossref/arXiv, performed 2026-12-09/10)
Queries covered: conformal/uncertainty in genomic prediction; leakage/preselection in GP; temporal/forward validation; accuracy prediction/reliability (PEV, CD); importance-weighted CV and covariate shift; NNDM/kNNDM CV and genomic/relatedness variants; buffered/leave-relatives-out CV; NAM leave-family-out CV.
Result: no paper applying nearest-neighbour-distance-matched CV to genomic prediction was found. This is "not found in these searches", not proof of absence.

## WHAT EXISTS?
* Theory-based accuracy/reliability prediction: CD/PEV criteria for GBLUP, incl. structured/NAM populations (Rincent 2012, 2017); deterministic equations (Schopp 2017; Dekkers 2021); partial/whole LR method (Legarra & Reverter 2018).
* Empirical evidence that accuracy depends on relatedness between candidates and training data (Clark 2012; Sallam 2015; Schopp 2017).
* Argument that CV may mislead about GS value (Runcie 2026, preprint); calls for scenario-aware benchmarks (Yan 2026).
* In geospatial ML: validation designs matching the train–test distance distribution to the prediction task (NNDM, Milà 2022; kNNDM, Linnenbrink 2024), applicability-domain indices (Meyer & Pebesma 2021), and critiques of their statistical status (Wadoux 2021).
* Calibrated intervals for GP (Kumar 2026; simulated).
## WHAT DOES IT FAIL TO ADDRESS?
1. No real-data audit that compares *validation estimators* (random, cluster, group CV, theory) with *realised deployment accuracy* over many scenarios and several species, for both linear and non-linear models.
2. Theory-based predictors are GBLUP-specific; practitioners also use kernel/ML models whose accuracy has no CD formula.
3. Matched-distance validation, used in geospatial ML, has — in our searches — not been transferred to genomic relatedness or evaluated for GP.
## WHY DOES THAT MATTER?
Selection decisions and programme designs are justified with CV accuracies; if CV systematically overestimates deployment accuracy (new families, new subpopulations), resources and expectations are mis-set; model choice may also be mis-ranked.
## WHAT WILL THIS RESEARCH ADD?
(a) An open, reproducible audit of estimator bias/error against realised accuracy in three plant datasets (SoyNAM, rice diversity panel, CIMMYT wheat); (b) a genomic adaptation of kNNDM CV (genomic-distance matching) and a "relatedness-gap" diagnostic; (c) evidence on when matching helps, including negative results; (d) comparison with CD-theory and importance weighting; (e) model-ranking consequences.
## HOW WILL IT BE VERIFIED?
Ground truth = realised Pearson r on genuinely held-out deployment targets (families/subpopulations/clusters) with the pool fixed by scenario; estimators use only pool phenotypes and unlabelled target genotypes; comparison by paired tests across scenarios with cluster bootstrap CIs; pre-specified endpoints (see `experiment_design.md`).

## Novelty map
| Existing work | Contribution | What it does NOT do |
|---|---|---|
| Rincent 2012/2017 | CD criteria for calibration-set design and reliability in NAM (GBLUP) | model-agnostic estimation; many scenarios; comparison with CV schemes |
| Dekkers 2021 / Schopp 2017 | deterministic accuracy prediction (simulation) | real-data scenario audit; non-linear models |
| Legarra & Reverter 2018 | LR estimators of population accuracy | shifted-target deployment |
| Runcie 2026 (preprint) | argues CV is misleading for GS value | empirical test of alternative estimators |
| Milà 2022; Linnenbrink 2024 | distance-matched CV for maps | genomic data; genomic prediction |
| Kumar 2026 (FPS) | conformal intervals, simulated sesame | accuracy estimation under relatedness shift |
| **This work** | genomic-distance-matched CV + relatedness-gap diagnostic + real-data scenario audit (≈ hundreds of scenarios, 3 datasets) vs random/cluster/group CV, importance weighting and CD theory | — |
*Honest positioning:* the matching idea is imported from geospatial ML; novelty is its adaptation, the diagnostic, and the empirical audit, not a new learning algorithm.

## Hypotheses
H1 (optimism): random k-fold CV overestimates realised accuracy for new-family/new-subpopulation deployments (median signed error > 0).
H2 (matching): kNNDM-style genomic-distance-matched CV has lower absolute error than random, cluster and (where defined) group CV for GBLUP across scenarios.
H3 (diagnostic): the Wasserstein distance between a CV scheme's nearest-neighbour-distance distribution and the target's (the "relatedness gap") is positively associated with that scheme's optimism.
H4 (model-agnostic): conclusions about estimator error hold for non-linear models (RKHS, gradient boosting, MLP).
H5 (selection): estimator choice changes model ranking; matched CV yields lower top-1 regret than random CV.
Any of H1–H5 may be refuted; results will be reported as found.

## Research questions ↔ experiments
RQ1 (H1) How biased are standard CV schemes against realised deployment accuracy? → Exp 1–2
RQ2 (H2) Does matching reduce estimation error, and versus theory (CD) and importance weighting? → Exp 2–3
RQ3 (H3) Does the relatedness gap explain CV optimism? → Exp 4
RQ4 (H4,H5) Do conclusions hold across models and for model selection? → Exp 5
RQ5 Sensitivity/robustness: target size, number of clusters q, distance definition, pool size, variance-component estimation, phenotype-preprocessing leakage → Exp 6–7
