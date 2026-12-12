# Why Frontiers in Plant Science, and what could still go wrong

**Journal:** Frontiers in Plant Science (Frontiers Media SA; gold open access; JIF 5.9 and Q1, both publisher-reported and not read from JCR).

**Title:** Random cross-validation overstates genomic prediction accuracy for new breeding groups: an audit of distance-matched, group-based and theory-based estimators in soybean, rice and wheat (184 characters).

**Authors:** Bhargav Teja P N and Rajay Vedaraj I S (corresponding author, rajay@vit.ac.in).

## Reasons for the choice
1. **Review criteria fit a validation study.** Frontiers' own guidance says reviewers and editors assess the soundness of the research (question, methods, data, analysis, evidence for the conclusions) and not its novelty or expected impact (https://www.frontiersin.org/guidelines/peer-review-guidelines, https://www.frontiersin.org/about/peer-review; checked 2026-12-12). A paper whose main proposal did not beat simple group-wise CV is therefore not penalised for that.
2. **Scope.** The journal regularly publishes genomic prediction, plant breeding and bioinformatics papers; the topic is a core one (see `selected_journal.md`).
3. **Time.** In 217 research articles published 2025-01 to 2026-06, the median time from submission to acceptance was 58 days (IQR 42-76); 71% were accepted within 72 days and 29% were not (PubMed history dates; `verification_data/Frontiers_Plant_Sci.csv`). This is a property of the journal's past papers, not a promise for this manuscript.
4. **Not a mega-journal of the excluded kind:** not MDPI, not a hijacked or predatory title; indexed in Web of Science, Scopus and PubMed (per the journal's own pages).

## Why the manuscript has a reasonable chance (no guarantee)
- The ground truth is observed: 278 deployment scenarios in three public datasets, in which a whole family, subpopulation or pedigree cluster is withheld and the realised accuracy is compared with each estimator.
- Design, primary endpoint and seeds were fixed before the runs; 21 deviations are logged, seven of them post hoc and labelled as such.
- Negative and mixed results are reported as found, and the claims were narrowed after an internal review found a real flaw (the CD/PEV heritability mismatch).
- A REML-penalised replication reproduced the main contrasts with random and importance-weighted CV in SoyNAM and rice.
- Every number in the text is generated from result files; an independent recomputation matches 102 of 102 checked values.
- The practical message (do not use random-fold CV to decide on deployment to a new group) is useful to breeders.

## Risks that remain
- **Novelty.** Genomic kNNDM-CV is a port from geospatial machine learning and did not beat cluster CV or leave-group-out CV; a reviewer may call the paper incremental (risk report, category 1).
- **Unanimity.** Acceptance at Frontiers needs the reviewers and the handling editor to agree.
- **Scope of the evidence.** Public data only, three datasets, few groups in rice and wheat (wheat comparisons are underpowered), no field or forward-in-time validation, GBLUP as the main model with a Haseman-Elston penalty (the REML replication covers replicate-0, condition-A cells only).
- **Generative-AI use.** Frontiers requires the disclosure; some reviewers react to it. The authors must verify the code, results and citations themselves.
- **Unverified here:** JCR quartile, APC, acceptance rate and first-decision time.

I cannot give an acceptance probability. Nothing in this package guarantees acceptance or a decision within 72 days.
