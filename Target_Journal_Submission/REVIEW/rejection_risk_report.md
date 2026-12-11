# Rejection-risk report (Phase 41)

Target: Frontiers in Plant Science, Original Research. Written 2026-12-10 after review rounds 1–10 (with 10a and 10b). Severity scale: LOW, MEDIUM, HIGH, with the reason. "Fixed" says whether the underlying research or text was changed (YES), partly (PARTLY), or whether the risk can only be disclosed or reduced (NO). This report estimates risk; it does not predict the editorial decision, and no outcome is guaranteed.

## 1. Remaining novelty risk

- **RISK.** Reviewers may judge the contribution incremental: genomic kNNDM-CV is a port of a geospatial method, the relatedness ladder fits a relation established by Scutari et al. (2016), recalibration and conformal intervals are standard tools, and the proposed estimator did not beat simple group-based CV.
- **EVIDENCE.** `review_04.md` (prior art), `review_10b_competing_researcher.md`, `supplementary/gap_and_novelty.md`; scoreboard in Results 3.3: kNNDM-CV significantly better than its baselines in 6 of 18 comparisons, worse in 5, undecided in 7. Fresh searches on 2026-12-10 found nothing that applies distance-matched CV folds to genomic relatedness, but the statement is limited to those searches.
- **SEVERITY.** MEDIUM to HIGH. Novelty is the most likely reason for a desk or reviewer rejection at a journal that wants a new method.
- **MITIGATION.** The paper is framed as an audit with a negative result for its own proposal; the contribution is evidence (278 scenarios against realised accuracy), the decision-level and interval results, and the recommendation to withhold whole groups. Prior art is cited and positioned (Scutari, Werner, Ding, Linnenbrink, Brenning).
- **FIXED.** PARTLY (honest framing and positioning; the finding itself cannot be changed).

## 2. Methodology risk

- **RISK.** The evaluated GBLUP is penalised with a Haseman–Elston heritability far below REML (a REML-penalised replication of the replicate-0 condition-A cells, Tables S21 and S22, reproduced the contrasts with random and importance-weighted CV in SoyNAM and rice, but the full study was not re-run with REML); CD/PEV theory was computed for a different (REML) model than the evaluated one; ground truth is a within-group correlation of single-trial line means, not a forward-in-time or multi-environment result.
- **EVIDENCE.** Results 3.7 and Tables S9, S15, S19, S20; `review_02.md`, `review_10b`, `review_10`. Leakage unit test passes; SoyNAM environment effects re-estimated from the pool only gave the same results.
- **SEVERITY.** MEDIUM. The headline (random CV is optimistic) holds with REML (bias +0.29, +0.40, +0.14 on the subset). The CD/PEV comparison was sensitive to the heritability, which is now reported.
- **MITIGATION.** Sensitivity analyses (10 folds, REML in every fold on a subset, matched-heritability CD/PEV on all cells), limitations (ii), (viii), (x).
- **FIXED.** PARTLY. The full study was not re-run with REML in every fold (about 2 h); this is the experiment a reviewer is most likely to ask for.

## 3. Dataset risk

- **RISK.** Three public datasets of three species; only 5 rice subpopulations and 6 wheat clusters, so no group-level significance is reachable there; SoyNAM families share a parent; rice data page states no licence.
- **EVIDENCE.** Tables S1, S16; Results 3.3 (smallest attainable *p* 0.0625 and 0.031); `review_06.md` (licences: SoyNAM and BGLR GPL-3; rice undocumented, disclosed).
- **SEVERITY.** MEDIUM.
- **MITIGATION.** Rice and wheat are labelled inconclusive; no data are redistributed; checksums logged; licences stated.
- **FIXED.** NO (a larger data set would need new data); disclosed.

## 4. Statistical risk

- **RISK.** Cells within a target group are dependent (design effect up to 13.2) so cell-level *p*-values are optimistic; seven of 21 deviations are post-hoc analyses; many comparisons.
- **EVIDENCE.** Results 3.3 (group-level re-test: 3 of 6 supported comparisons survive, all in SoyNAM); design log items 12, 13, 17, 18, 19, 20; `review_01.md`, `review_10.md`.
- **SEVERITY.** MEDIUM.
- **MITIGATION.** Cluster bootstrap and group-level sign-flip test reported; Holm over the 15 pre-specified tests; exploratory labels; seeds pre-declared; 77 headline numbers independently recomputed.
- **FIXED.** YES for what could be fixed (tests added, claims narrowed); the dependence itself is a property of the data.

## 5. Reproducibility risk

- **RISK.** A stranger may not reproduce the last digits (BLAS, library versions) or may be put off by a two-hour full run and a data download; the quick run is only a smoke test.
- **EVIDENCE.** Two earlier clean-clone quick runs bit-identical; three full-run scenarios (592 values) recomputed from scratch exactly; 22 unit tests; the clean-clone check of the final commit is in `final_audit.md`; per-scenario caches make runs resumable.
- **SEVERITY.** LOW to MEDIUM.
- **MITIGATION.** Pinned requirements and environment file, checksum logging, README with run times and quirks, claims ledger of every number with its source file.
- **FIXED.** YES (as far as it can be verified here). A complete second full run was not done.

## 6. Baseline risk

- **RISK.** A reviewer may say the baselines were weak or untuned.
- **EVIDENCE.** Importance-weighted CV was one implementation (now six; Table S19); CD/PEV was computed for the wrong heritability (now corrected by sensitivity; Table S20); recalibrated random CV and the mean of other groups are strong baselines and are included; no kernel mean matching or other covariate-shift method; no tuned alternative cluster counts for cluster CV.
- **SEVERITY.** MEDIUM.
- **MITIGATION.** All sensitivity variants are reported, none selected; the negative result against the simplest baselines is stated in the abstract.
- **FIXED.** PARTLY.

## 7. Generalization risk

- **RISK.** Three crops, retrospective hold-out of existing groups, GBLUP as primary model, no genotype-by-environment structure, no forward-in-time evaluation, no animal data.
- **EVIDENCE.** Limitations (i), (ii), (v); secondary models only on subsets of 12–40 pairs per dataset.
- **SEVERITY.** MEDIUM to HIGH for a general claim; the paper limits its claims to the three datasets.
- **MITIGATION.** Claims worded as "in these datasets"; secondary models reported as qualitative.
- **FIXED.** NO; disclosed.

## 8. Writing risk

- **RISK.** Dense Results (14 subsections, many numbers); AI-assisted drafting may show in style; abstract at 348 of 350 words.
- **EVIDENCE.** `review_07.md`, `review_09.md`; main text 9,697 words against a 12,000 limit; all numbers are generated from result files.
- **SEVERITY.** LOW to MEDIUM.
- **MITIGATION.** Plain statements of negative results, no superlatives, consistent terminology (pre-specified, realised accuracy, cell, deployment scenario).
- **FIXED.** PARTLY. The human authors should shorten and rewrite in their own voice where they see fit.

## 9. Target-journal formatting risk

- **RISK.** Frontiers' requirements may have changed or may have been misread; the submission system was not tested.
- **EVIDENCE.** `journal_selection/journal_verification.md`: abstract ≤ 350 words, 5–8 keywords, IMRD, line and page numbers, counts on the first page, figures at 300 dpi with text of at least 8 pt, generative-AI disclosure, data availability, author-year references.
- **SEVERITY.** LOW. Formatting problems are usually corrected on request, but this was not verified for this journal.
- **MITIGATION.** Requirements implemented in the builder and checked in `review_07.md`; the human author should read the current guidelines before uploading.
- **FIXED.** YES as far as it can be verified offline.

## 10. Citation risk

- **RISK.** A missing relevant study, a mis-cited claim, or reliance on preprints.
- **EVIDENCE.** 42 references resolved against Crossref with DOIs; `supplementary/citation_audit.md` and `claim_audit.md`; two preprints (Runcie 2026 bioRxiv; checked); Scutari 2016 and Werner 2020 were found late and added; fresh searches in this round found nothing further.
- **SEVERITY.** LOW to MEDIUM.
- **MITIGATION.** Novelty statements limited to the searches done; a literature-search log is in the supplement.
- **FIXED.** YES for what was found; absence of further prior art cannot be proven.

## 11. Journal-scope risk

- **RISK.** A methods-and-benchmark paper may be considered out of scope for a plant-science journal.
- **EVIDENCE.** Frontiers in Plant Science publishes genomic selection and plant-breeding methods; the journal publishes genomic-prediction articles (16 of 19 recent ones examined in `journal_selection/` had unstructured abstracts, which is why the abstract is a single paragraph); the data are crop data. Whether editors regard a benchmark with a negative result as in scope was not verifiable.
- **SEVERITY.** LOW.
- **MITIGATION.** The specialty section is to be chosen by the submitting author.
- **FIXED.** n/a.

## 12. Journal-specific reviewer risk

- **RISK.** Reviewers at this journal may ask for more crops, a REML re-analysis, G×E, real breeding programmes or a method that works; some will react to the AI-assisted workflow; the time to acceptance may exceed the user's limit of 72 days.
- **EVIDENCE.** Measured acceptance times in a sample of 217 articles: median 58 days, interquartile range 42–76, 71% accepted within 72 days, about 29% not; first-decision time, acceptance rate and APC could not be verified.
- **SEVERITY.** MEDIUM. The 72-day limit is a property of the journal and the review process, and cannot be guaranteed by the authors.
- **MITIGATION.** A runner-up journal (GENETICS, Oxford University Press) is recorded; quick, complete responses to reviewers; the package contains every experiment a reviewer is likely to ask about.
- **FIXED.** NO (outside the authors' control).

## 13. Publication-integrity and compliance risk

- **RISK.** Undisclosed or poorly disclosed AI use; missing author declarations; no similarity check; the publisher's history of retractions for peer-review manipulation (not related to this work); data licence statements; originality confirmation.
- **EVIDENCE.** The manuscript states the AI use (back matter, limitation xii, cover letter) with a placeholder for the model name, version and provider; Ethics statement (public plant data, no human or animal subjects); licences; the publisher retracted articles in 2022, 2023 and 2025 (122 articles on 2025-07-29) linked to peer-review manipulation networks (`journal_verification.md`).
- **SEVERITY.** MEDIUM until the human author completes the declarations; LOW afterwards.
- **MITIGATION.** Placeholders are explicit and listed in `README.md`; the AI statement says that humans must verify and take responsibility; no fabricated references or data (all numbers traced to result files; the claims ledger and independent recomputation).
- **FIXED.** PARTLY. Only the submitting authors can complete authorship, funding, conflicts of interest, the originality statement and a similarity check.
