# Review round 10 — final adversarial review (mandated persona "R10")

**Persona and rules.** An adversarial reviewer who has not seen rounds 1–9, reads the finished package once more from the top, and tries to find (1) one fatal reason to reject, then (2) up to 10 major, (3) up to 20 moderate and (4) all minor weaknesses. I was told not to invent problems and to report fewer if fewer exist. Below, "new" means not raised in rounds 1–9; "disclosed" means the manuscript already says it. After the list I returned to author mode.

## Checks that were run in this round (independent of rounds 1–9)

| # | Check | Result |
|---|---|---|
| a | Full re-read of the resolved manuscript text (Introduction to Conclusions) with the question "is every sentence true of the numbers next to it?" | 6 defects found, all fixed (listed under "Found and fixed") |
| b | Independent recomputation of 77 headline numbers from `raw_results.csv` with separate code (`checks/check_r10_independent_numbers.py`: own pivot, cells, null baseline, Wilcoxon and Holm, conformal, false-go, offset recalibration, win rate) | 77/77 match the claims ledger (the earlier run was 75/75; two new numbers added) |
| c | Every rendered number string in the ledger searched verbatim in the DOCX text | 0 missing |
| d | Citations: 42 cited, 0 unresolved; every "Supplementary Table S*" and "Figure S*" reference resolves to a table or figure in the supplement (S1–S20, Figures S1–S3) | pass |
| e | Fresh prior-art search (three queries; see round 10b) | nothing new that contradicts the novelty statements, which are limited to "our searches" |
| f | Git history against the pre-specification claim: design document committed 04:33 UTC, code 05:31, first full-run results 14:32 (all 2026-12-10) | consistent; quick-mode and probe runs preceded the full run and are disclosed in the deviation log |
| g | Unit tests: 22 pass, including the target-phenotype leakage test | pass |
| h | Scaling and sensitivity experiments added in this round are reproducible from `run_all.py --cost` and the post-run stage; the IW-CV main variant and the CD/PEV main-study values were reproduced exactly (difference 0.0) | pass |
| i | Does the evaluated model, a GBLUP with a Haseman–Elston penalty, invalidate the ground truth? Tested with the REML sensitivity (Table S9, S19): the bias of random CV and of kNNDM-CV moves by 0.04 or less in every dataset (largest change: kNNDM-CV in wheat, +0.047 to +0.009) | not fatal; it did expose a flaw in the CD/PEV baseline (below) |

## (1) The one fatal reason

I tried three candidates and none survived.

- *Candidate 1: the ground truth is the accuracy of a deliberately weak model (heritability far below REML), so "optimism" is partly an artefact.* Check (i): with a REML-penalised GBLUP as the evaluated model, random CV is still optimistic (SoyNAM bias +0.29, rice +0.40, wheat +0.14 on the subset) and kNNDM-CV much less so. The headline (H1) does not depend on the penalty. It does matter for CD/PEV theory (fixed, see below).
- *Candidate 2: the estimators leak target phenotypes.* The leakage unit test scrambles target phenotypes and asserts that every estimator is unchanged; SoyNAM environment effects re-estimated from pool lines only left the results unchanged (Table S9). No leak found.
- *Candidate 3: the pre-specification is not real.* Git history supports it (check f); the manuscript says "pre-specified", not "registered", and explains. One residue: early commit messages use the word "pre-registered". It is history and cannot be edited; it is mentioned here and in `final_audit.md`.

**No fatal flaw found.**

## (2) Major weaknesses (10)

| # | Weakness | New or disclosed | Action |
|---|---|---|---|
| M1 | The proposed estimator is not better than cheap alternatives (cluster CV, leave-group-out CV, mean of other groups, recalibrated random CV). The paper is an audit with a negative result for its own proposal; a journal may consider the novelty modest. | Disclosed throughout (title, abstract, 3.3, 4.1) | None possible without changing the science; the framing is honest. Risk listed in the rejection-risk report. |
| M2 | The evaluated GBLUP uses a Haseman–Elston heritability that is far below REML (0.44 against 0.78 in SoyNAM, 0.27 against 0.84 in rice, 0.17 against 0.46 in wheat). Absolute accuracies are those of a conservative model, and a full REML re-run was not done. | Disclosed (3.7, limitation viii); partly new in this round (see M3) | Subset analyses (S9, S19) show the main conclusions hold. **Partly addressed after round 10 (Exp 12, deviation 21):** a REML-penalised replication (REML heritability in the final fit and in every fold) of the replicate-0, condition-A cells of all three datasets (SoyNAM 200, rice 159, wheat 24 cells; GBLUP only) reproduced the six supported comparisons by count (not the same set: the wheat CD/PEV advantage was not reproduced and one new difference, kNNDM-CV against leave-group-out CV in rice, appeared; Tables S21, S22). The full 954-cell study, the other models and the other replicates were not re-run with REML. |
| M3 | **New (found in rounds 10b/10):** CD/PEV theory was computed with the REML heritability but compared with the accuracy of the HE-penalised model. | New | **Fixed in the research**: recomputed for all 954 cells with the matched heritability (Table S20) and, on the subset, with a REML-consistent set (S19); only the SoyNAM superiority of kNNDM-CV over CD/PEV is robust; text, abstract, cover letter corrected; deviation 20. |
| M4 | Rice (5 groups) and wheat (6 groups) cannot reach significance at the group level. | Disclosed | Stated as inconclusive. |
| M5 | The ground truth is a within-group correlation of single-trial line means pooled over environments; no forward-in-time, no G×E, not genetic gain. | Disclosed (ii), (x) | None. |
| M6 | Seven of the 21 logged deviations are analyses or measurements added after results had been seen (12, 13, 17, 18, 19, 20, 21). Many looks raise the chance of a pattern found by chance. | Disclosed in 4.5 (vi), cover letter, design log | All labelled exploratory; none replaces a pre-specified result. |
| M7 | Conceptual proximity to Scutari et al. 2016 (accuracy as a function of genetic distance): the ladder estimator is, in essence, a fitted version of that relation. | Disclosed in 1 and 4.4 | None. |
| M8 | Reproducibility rests on pinned versions and one BLAS thread per worker; I verified exact recomputation of three full-run scenarios and bit-identical quick runs, not a complete second full run. | Disclosed in `code/README.md` | A complete clean-clone full run (about 2 h) is the one test a stranger should do; it is documented. |
| M9 | Only five alternative IW-CV settings were tried; no kernel mean matching or other covariate-shift methods. | Disclosed (ix) | None. |
| M10 | Several items can only be completed by humans (authors, funding, conflict of interest, AI model name and version, archive DOI, originality statement, similarity check, JCR quartile, APC). | Disclosed (README, cover letter, back matter) | Listed in the final audit as the reason the package is "ready" only after those steps. |

## (3) Moderate weaknesses (I found 11; I did not pad to 20)

1. The pre-specified "supported" rule (10% lower median absolute error plus Holm 0.05) is a convention, not derived (disclosed).
2. Cell-level *p*-values are optimistic (design effect up to 13.2); group-level re-test is exploratory (disclosed).
3. Table S20's Holm correction is over three datasets per baseline, not over the 15 primary tests, so its *p*-values are not comparable to Table 3's (stated in the caption; new).
4. Secondary models were run on small subsets (12–40 pairs per dataset) with fixed hyper-parameters (disclosed).
5. Conformal intervals assume exchangeability between groups and were wide (disclosed); leave-one-dataset-out intervals failed in rice (reported).
6. The wheat target groups are clusters of a pedigree matrix, not breeding programmes; four yield environments of one trait (disclosed in Methods; now says how many clusters were eligible).
7. Wheat and rice sample sizes of the sensitivity subset are 12 and 15 pairs, so the REML-consistent CD/PEV comparison is weak evidence (stated as a subset analysis).
8. The scaling benchmark is simulated and single-machine (limitation xi).
9. The noise floor (0.057–0.092 MAE) is of the same order as some differences between estimators (disclosed).
10. The null baseline pools replicates and conditions of other groups; it is not an independently derived quantity (defined in Methods).
11. The text of Results is dense (14 subsections, many numbers); readability suffers although the word count is far below the journal limit (writing risk).

## (4) Minor weaknesses

- Early commit messages say "pre-registered" (history, cannot be rewritten; the paper and design log say "pre-specified").
- Reference list has 42 entries; two relevant sources are preprints (Runcie 2026, bioRxiv; checked in Crossref).
- `scripts/build_refs.py` drops `citation_year` and must not be re-run blindly (documented in `PROGRESS.md`).
- `full_stdout.log` ends with a traceback from the first analysis attempt (documented, deviation 14).
- The figures are PNG at 300 dpi with text of at least 8 pt; vector PDFs are also provided.
- "Deployment" is retrospective; it is called "deployment scenario" consistently, but a pedant will say "hold-out".

## Found and fixed in author mode (during this round)

| Defect | Fix |
|---|---|
| Abstract and cover letter said CD/PEV over-estimated in all datasets; this depends on the heritability used | Abstract, cover letter, heading 3.2, Discussion 4.1 and 4.6 rewritten; Results 3.7 new paragraph; Methods 2.5 states the mismatch |
| Abstract said kNNDM-CV was "not" better than leave-group-out CV; it was significantly worse in SoyNAM | Abstract now states the higher MAE with the numbers; tally of better / worse / undecided (6 / 5 / 7 of 18) added to Results 3.3 |
| Win-rate sentence said "at or below chance (17%)" while wheat was 18% | "about what chance would give or less" |
| Recommendation 3 said the offset "was not clearly beaten by the matched estimators" | Now gives both MAEs per dataset and marks the rice difference as marginal |
| Methods said wheat has eight clusters while the analyses use six | Methods now says that 6 of the eight had at least 30 lines |
| Memory column of the first cost table was one whole-process constant | New scaling benchmark with per-size memory (round 10a) |

## Residual verdict of this round

No fatal reason; the ten major weaknesses are either disclosed or fixed; the one new substantive finding (the CD/PEV heritability mismatch) was repaired in the research and narrowed in the claims. The remaining risk is dominated by M1 (modest novelty of a negative result), M2 (weak evaluated model, no full REML re-run) and M10 (human steps).
