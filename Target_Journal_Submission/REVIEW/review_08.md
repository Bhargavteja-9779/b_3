# Review round 8 — plant-breeding practitioner (reviewer #8)

**Persona and attack plan.** A breeding-programme manager who asks what to do on Monday: is the pooled result true for *my* trait, is the size of the optimism something I could correct for, does "accuracy" mean what I select on, and is any recommendation stronger than the evidence?

**Real checks performed.**
1. Per-trait/per-environment breakdown of the GBLUP results (new module `src/evaluation/trait_check.py`, `results/trait_breakdown.csv`, Supplementary Table S16, tokens for every number quoted): SoyNAM (5 traits × 120 cells), rice (32 traits), wheat (4 yield environments).
2. Whether the estimator ranking and the sign of the optimism hold inside each trait.
3. Whether the optimism is a constant that a breeder could subtract (checked against the realised accuracy of the trait).
4. Whether the Discussion's recommendations rest on the data shown.

**Findings.**
| # | Finding | Severity | Verdict |
|---|---|---|---|
| 8.1 | The sign of the optimism is robust: random CV over-estimated in 5/5 SoyNAM traits, 32/32 rice traits and 4/4 wheat environments. | — | Confirms H1 at trait level. |
| 8.2 | The *size* of the optimism is trait-dependent and tracks how predictable the trait is: in SoyNAM +0.44 (yield, realised 0.24) to +0.13 (oil, realised 0.58); rank correlation −1.00 over five traits (descriptive). A single discount taken from one trait would be wrong for another. | Major (practical) | **Reported** (Results 3.13, Supplementary Table S16, Discussion 4.1). |
| 8.3 | In SoyNAM the ranking of estimators is the same in each of the five traits: leave-group-out CV and the mean of other families have the lowest MAE; kNNDM-CV beats random CV and CD/PEV theory in 5/5 and loses to leave-group-out CV and the other-family mean in 5/5. In rice, where group-based CV is pessimistic, kNNDM-CV has the lower MAE than leave-group-out CV in 22 of 32 traits and than cluster CV in 20 of 32, which agrees with the pooled rice MAEs (0.227 versus 0.248 and 0.251; not significant after Holm correction), but it is not so in every trait. | Moderate | Reported as such; counts are not independent evidence (traits share target groups). The pre-specified pooled analysis is unchanged. |
| 8.4 | "Accuracy" here is the correlation within one target group. Breeders select on the predicted value and care about the genetic gain, which also depends on selection intensity and on the among- versus within-family composition of the selection. | Moderate | **New limitation (xi)** with a reference to Werner et al. 2020. The study does not measure genetic gain. |
| 8.5 | Absolute accuracy for a new SoyNAM family is low for yield (0.24) and maturity (0.28). The manuscript does not claim genomic selection is useless for these traits; it states the realised values. | — | No change. |
| 8.6 | The recommendations ("validate for the deployment you intend", "calibrate against earlier deployments where available", "report an interval") follow from Results 3.9–3.11 and are conditioned on three datasets in the Discussion. | — | No change; recommendation (3) already says the recalibration needs earlier deployments. |
| 8.7 | A forward-in-time validation (earlier cycles → later cycles) and multi-environment/G×E scenarios were not evaluated. | Major (scope) | Already limitation (ii); not remedied; stated plainly in the risk report. |

**Fixes made.** Trait breakdown module, table, Results section 3.13, Discussion sentence and limitation (xi); deviation 17 logged (exploratory, after seeing results).

**Residual risk.** A practitioner reviewer may find the datasets (inbred, public, line-mean phenotypes) distant from commercial hybrid programmes; this is stated.
