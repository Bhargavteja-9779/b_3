# Review round 4 — novelty and prior-art reviewer (reviewer #4)

**Persona and attack plan.** A reviewer who has read the genomic-prediction validation literature and the geospatial-validation literature and asks: "what here is actually new, and what has already been shown?" The attack is a fresh, independent prior-art search (not a re-read of the earlier search log) on each claimed contribution.

**Real checks performed (2026-12-10).**
Five new literature searches (web search; Crossref and arXiv record look-ups for each candidate paper; abstracts read, no full texts): (a) distance-matched/nearest-neighbour CV and its genomic analogues; (b) spatial-CV analogues in plant breeding; (c) conformal intervals in genomic prediction under family shift; (d) leave-family-out versus random CV across crops; (e) accuracy as a function of genetic distance/relatedness to the training set.

**Findings.**
| # | Finding | Severity | Verdict |
|---|---|---|---|
| 4.1 | **Scutari, Mackay & Balding 2016 (PLOS Genetics)** was missing. It uses clustering and resampling to vary the genetic distance between training and target populations and reports an approximately linear decay of GP accuracy with F_ST or kinship, in simulation and in mouse, wheat and human data. This pre-empts the *premise* of the relatedness-ladder estimator. | Major | **Confirmed.** Cited in Introduction, Discussion and the novelty log; the ladder is now described as an *estimator built on an established relation*, audited against realised accuracy, not as a discovery of the relation. |
| 4.2 | **Werner et al. 2020 (Front. Plant Sci.)** was missing. It shows that random-CV accuracy is strongly inflated by family/population structure in rapeseed. H1 therefore confirms a known phenomenon. | Major | **Confirmed.** Cited; Discussion 4.1 now states that the contribution is the quantification against realised deployment accuracy in three crops and the comparison of corrective estimators, not the existence of the optimism. |
| 4.3 | No study applying NNDM/kNNDM-type matching to genomic relatedness was found (consistent with the first search). | — | The claim stays limited to "in our searches" (Introduction, Discussion, Supplementary). |
| 4.4 | No study giving conformal intervals for the *realised accuracy* of a group, evaluating recalibrated random CV as a baseline, or evaluating go/no-go error rates for GP validation estimators was found. | — | Stays limited to "in our searches". |
| 4.5 | The "novelty" of the paper is mostly an audit and an adaptation, and the proposed estimator did not beat blocking. A reviewer may judge the contribution as incremental. | Major (framing) | Accepted as a limitation of the work; the manuscript already says the proposed estimator is "an improvement on random CV, not an improvement on blocking", reports negative results first, and makes no "first" or "novel" claim. |

**Fixes made.** Two references added (Crossref-verified: DOI, title, first author, year; the Scutari abstract was read from its arXiv version because Crossref has none); `gap_and_novelty.md` and `literature_matrix.csv` updated; Introduction (paragraphs 2 and 4), Discussion 4.1 and the positioning paragraph reworded. No result, hypothesis or number changed.

**Residual risk.** The searches were of titles/abstracts through a general web search and public APIs; JCR-indexed databases (Web of Science, Scopus) were not available. A relevant paper may still have been missed; the manuscript says so.
