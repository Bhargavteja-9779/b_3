# Review round 2 — quantitative geneticist (reviewer #2)

**Persona and attack plan.** A breeder-geneticist who asks whether the "ground truth" is trustworthy before looking at any estimator: is the relationship matrix what the Methods say, is the "GBLUP" a real BLUP, is there any leakage between pool and target, and is the model sensibly tuned?

**Real checks performed** (`REVIEW/checks/check_r02_genetics.py`, `check_r02b_lambda.py`; outputs in `REVIEW/checks/r02*.csv`).
1. Relationship matrix: the pool-centred rank-one-update kernel was compared with an explicit centred-marker computation (Z Z'/Σvar) for one scenario per dataset: max abs difference 1e-6; mean pool diagonal 1.000000.
2. BLUP equivalence: kernel-ridge predictions (production code) were compared with primal ridge regression on the centred markers with the same penalty (3,000-marker subset for rice, because the primal solve is p × p): correlation 1.0; max abs difference 7e-4 (SoyNAM, float32 cross-product), 4e-6 (rice), 0 (wheat).
3. Scenario-level leakage on the real datasets (all 278 scenarios): zero target lines in the pool for conditions A and C, zero target-group lines in the pool for A and C, exactly 30 (SoyNAM), 25 (rice) and 20 (wheat) declared target-group lines in the condition-B pools, and no pool–target index overlap.
   *The first version of this check was vacuous for SoyNAM and wheat (integer group labels compared with string labels); it was caught because condition B reported 0 target lines, fixed by comparing as strings, and re-run.*
4. Ground-truth sensitivity to the ridge penalty on a random sample of scenario–trait pairs (60 SoyNAM, 40 rice, 30 wheat, declared seed): realised r with the Haseman–Elston penalty (pipeline default), REML and fixed heritabilities.

**Findings.**
| # | Finding | Severity | Verdict |
|---|---|---|---|
| 2.1 | The in-fold Haseman–Elston heritability is far below REML (SoyNAM 0.44 vs 0.78; rice 0.27 vs 0.84; wheat 0.17 vs 0.46; SoyNAM R8 0.35 vs 0.88 in the review-check sample and 0.38 vs 0.88 in the pipeline sample quoted in the manuscript) and their rank correlation across scenario–trait pairs is poor (Spearman −0.47 SoyNAM, 0.32 rice, −0.21 wheat). | Major | **Confirmed.** The ridge penalty of the GBLUP is therefore not well tuned. |
| 2.2 | A REML-penalised GBLUP has a higher realised accuracy (gain +0.04 SoyNAM, +0.03 rice, +0.06 wheat); realised accuracy varies by 0.14–0.21 across fixed heritabilities 0.05–0.95. The absolute accuracies reported are conservative for a REML-tuned model. | Major | **Confirmed.** |
| 2.3 | Do the conclusions about the *estimators* depend on this? | — | Pre-declared sensitivity S2 (REML in-fold, subset): bias of random CV 0.292 vs 0.297 and of kNNDM-CV 0.058 vs 0.062 in SoyNAM (rice and wheat in Table S9): unchanged. A full re-run with REML was not done (stated as a limitation). |
| 2.4 | Marker filtering uses call rate and MAF on all lines including target lines. | Minor | Uses genotypes only (allowed by the design, unlabelled target genotypes); allele frequencies for the kernel come from the pool only. No change. |
| 2.5 | Phenotypes are BLUEs pooled over environments; SoyNAM environment effects were estimated using all lines. | Minor | Sensitivity S3 (environment effects from pool lines only): unchanged conclusions. Limitation (ii) already states that G×E and forward validation are absent. |

**Fixes made.**
- New pipeline module `src/evaluation/lambda_check.py` (called from `run_all.py`) writes `results/lambda_sensitivity.csv`; Supplementary Table S15; the finding is reported in Results §3.7, in the Methods §2.9 and as limitation (viii) in the Discussion; all numbers are tokens.
- The fixed leakage check is part of `REVIEW/checks`.

**Residual risk.** A geneticist reviewer may insist that the GBLUP be REML-tuned throughout. The cost of repeating the full study with REML in every fold was not accepted within this project; the sensitivity analysis suggests the estimator conclusions do not depend on it, but this is shown on a subset only.
