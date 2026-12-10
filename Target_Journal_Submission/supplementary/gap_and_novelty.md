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

---
## Update 2026-12-10 (06:00-06:30 UTC): extension components and a second prior-art search
*Searches (OpenAlex, 2026-12-10, titles/abstracts read only):* accuracy vs genetic distance to the training set; decay of GP accuracy with relationship; predicting GP accuracy from relatedness; conformal intervals for GP accuracy across families; uncertainty of accuracy for a new family; extrapolating CV performance to distant test distributions; leave-one-family-out vs random CV in GS.
**Closest prior work found, and how the extension relates to it (honest positioning):**
| Prior work (abstract read) | What it does | Relation to this study |
|---|---|---|
| Brenning & Suesse 2026 (arXiv; target-weighted CV, TWCV) | calibration-based weighted CV using task descriptors incl. *prediction distance*, for **spatial** prediction | The idea of calibrating CV performance against a prediction-distance descriptor exists in geospatial ML. Our relatedness ladder (N1) is a **genomic adaptation** with a different construction (a ladder of target-independent fold designs, accuracy read off at the target's genomic NN distance) evaluated against realised accuracy; we do not claim the principle is new. |
| Wang et al. 2025 (DA-CV, Ecol. Inform.) | mixes random and spatial CV by dissimilarity of prediction locations | geospatial; related to matching/mixing designs; not genomic; not evaluated against realised accuracy of held-out groups in GP |
| Ding et al. 2023 (Nature) | polygenic-score accuracy decreases continuously with genetic distance from the training data (human biobanks) | supports the accuracy-vs-distance premise of N1; descriptive, not an estimator of deployment accuracy from CV, human traits |
| Aase et al. 2025 (Evolution) | across-population GP accuracy in wild sparrows relates to differentiation measures | descriptive relation, wild populations; not a validation estimator |
| Lei et al. 2018; Angelopoulos & Bates 2023; Dunn et al. 2023 | distribution-free (conformal) prediction; hierarchical/two-layer exchangeability | methodological basis for N2: we calibrate on whole other *groups*, the exchangeable unit, rather than on individuals |
| Kumar 2026 (Front. Plant Sci.) | split-conformal intervals for *individual* genomic predictions (simulated sesame) | different target: here the interval is for the **accuracy** (a group-level quantity) of a deployment, with real data and group-level calibration |
*Not found in these searches:* (i) conformal or otherwise distribution-free intervals for the **realised accuracy** of genomic prediction on a new group; (ii) a systematic audit of recalibrated random CV as a baseline against distance-aware validation for GP; (iii) decision-level (false-go) evaluation of GP validation estimators. These are statements about our searches, not proofs of absence.
**Resulting contribution structure:** (1) real-data audit of six validation estimators against realised deployment accuracy in three crops; (2) genomic adaptation of kNNDM; (3) relatedness-gap diagnostic; (4) a relatedness-ladder estimator (RLI), an adaptation of distance-calibrated validation; (5) recalibration baselines that test whether any distance-aware design beats simply correcting random CV for its average optimism; (6) leave-one-group-out conformal accuracy intervals with coverage tested on held-out groups; (7) decision-level error rates; (8) robustness analyses and negative results. Hypotheses H6-H9 (design Addendum A) accompany the extension; all may be refuted.

---
## Update 2026-12-10 (review round 4: independent prior-art re-search)
*Searches (web search plus Crossref/arXiv record checks, 2026-12-10; abstracts read, no full-text review):* distance-matched/nearest-neighbour CV for genomic prediction; spatial-CV analogues in plant breeding; conformal intervals in genomic prediction under family shift; leave-family-out versus random CV across crops; accuracy-versus-genetic-distance.
**Two relevant papers had been missed by the earlier searches and are now cited:**
| Prior work (abstract read) | What it does | Consequence for this study |
|---|---|---|
| Scutari, Mackay & Balding 2016, PLOS Genetics 12:e1006288 (Crossref-verified; abstract from the arXiv version) | clustering-and-resampling design that traces how GP accuracy decays with genetic distance (F_ST, kinship) between training and target populations; roughly linear decay in simulations and mouse, wheat and human data | The *premise* of the relatedness ladder (accuracy declines with distance) is established and is no longer presented as new. What is tested here, and not found in our searches, is using a pool-only accuracy-vs-distance fit as an *estimator* of the realised accuracy of a held-out group, audited against realised accuracy in many scenarios. |
| Werner et al. 2020, Front. Plant Sci. 11:592977 (Crossref-verified) | random-CV accuracy strongly inflated by population/family structure (940 rapeseed hybrids, 46 families) | H1 (random-CV optimism) confirms an already-described phenomenon; the contribution is its quantification against realised deployment accuracy in three crops and the comparison of corrective estimators. |
Other results of the round: no study applying NNDM/kNNDM-type matching to genomic prediction, no conformal intervals for the realised accuracy of a group, and no decision-level (false-go) evaluation of GP validation estimators were found (statements about these searches only). A CV-alpha paper on validation-set design (Rubus) and several leave-one-family-out studies exist; none of them compares distance-matched or distance-calibrated validation with realised deployment accuracy.
**Manuscript changes:** Introduction (paragraphs 2 and 4), Discussion 4.1 and the positioning paragraph, reference list (+2 entries). No hypothesis, result or number changed.
