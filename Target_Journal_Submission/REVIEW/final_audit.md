# Final audit (Phases 34, 35, 36–40, 42)

Date of the audit: 2026-12-10. Everything below was checked in this environment (cloud container, 4 CPU cores, 15.7 GB RAM, no GPU). Items that could not be checked here are listed as such.

## Phase 34 — consistency audit (manuscript, code, results, figures, tables)

| Check | How | Result |
|---|---|---|
| Every number in the text comes from a result file | Tokens `{{key|format}}` in the Markdown sources resolve against result files; an unresolved token aborts the build; `supplementary/claims_ledger.csv` stores token, raw value, rendered string and source file | 464 token substitutions in the final build; no unresolved token |
| Every rendered number appears in the DOCX | `scripts/audit_manuscript.py` searches each ledger string verbatim in the DOCX text | 0 missing |
| Independent recomputation | `REVIEW/checks/check_r10_independent_numbers.py` recomputes the headline numbers from `raw_results.csv` with separate code (own pivot, cells, null baseline, Wilcoxon and Holm, conformal, false-go, offset recalibration, win rate) | 77 of 77 match the ledger |
| Hard-coded numbers in prose | The audit lists them (213 items: section numbers, years, thresholds, counts fixed by design such as "15 tests" and "five folds") | reviewed in earlier rounds; the ones that are results (coverage, group counts, CD/PEV counts) were tokenised or verified against the files |
| Citations | 42 cited, 0 unresolved; each reference resolved against Crossref; `citation_audit.md`, `claim_audit.md` | pass |
| Cross-references | every "Supplementary Table S*" (S1–S22) and "Figure S*" (S1–S3) cited in the text exists in the supplement; section numbers cited in the text exist | pass |
| Terminology | "pre-specified" throughout the manuscript, code and design log; the word "pre-registered" survives only in early review files and in early commit messages (history, not edited) | pass, with that exception |
| Overclaiming | scan of the manuscript for "state-of-the-art", "novel", "zero risk", "significantly better": none; "guarantee" appears twice, both in the sense "no guarantee is claimed" or "the conformal guarantee relies on exchangeability" | pass |
| Code against paper | `review_03.md`; round 10b found one mismatch (CD/PEV computed with REML while the evaluated model uses Haseman–Elston); now stated in Methods and examined in Tables S19 and S20 | fixed, residual disclosed |
| Figures and tables against text | all ten figures inspected after the 8-pt font change; tables are generated from result files | pass |
| Abstract and first-page counts | abstract 348 words (limit 350); word, figure, table and reference counts are computed and printed on the first page | pass |

## Phase 35 — reproducibility audit as a stranger

| Check | Result |
|---|---|
| Fresh clone of commit da13114, `pytest` | 22 tests pass (13.5 s) |
| Fresh clone of commit da13114 (the later changes are documentation, the name of one cache directory and the regenerated package files), `python run_all.py --mode quick` | exit 0 in 580 s; the new outputs reproduce the committed ones: `raw_results.csv` (676 rows), `ladder_raw.csv`, `ladder_estimates.csv`, `diagnostics.csv` and all other tables with maximum absolute difference 0 after sorting (row order differs between runs because scenarios finish in a different order) |
| Earlier clean-clone quick runs (two) | bit-identical `raw_results.csv` (676 rows, maximum difference 0) |
| Three full-run scenarios recomputed from scratch with the cache disabled | 592 stored GBLUP values matched exactly (round 3 and `review_05.md`) |
| IW-CV main variant and CD/PEV main-study values reproduced by the new sensitivity code | maximum difference 0.0 |
| A complete second full run (about 95 min of compute) | **not done**; documented as the test a stranger should run |
| Documentation | `README.md` (package), `code/README.md` (quick start, hardware, run times, resume, layout, known quirks), `PROGRESS.md` |
| Environment | `requirements.txt` and `environment.yml` pinned to the versions used; the downloaded data are not redistributed and their SHA-256 sums are logged in `data/raw/MANIFEST.json` |

## Phases 36–40 — manuscript, cover letter, supplement, manifest

- `manuscript/Final_Manuscript.docx` and `.pdf` (Frontiers Original Research structure; line and page numbers; counts on the first page; Times New Roman; figures at 300 dpi), `cover_letter.docx`, `Supplementary_Material.docx` and `.pdf` (design log, literature search log, Tables S1–S20, Figures S1–S3).
- `MANIFEST.json` lists the SHA-256 of every file of the package; it is rebuilt by `code/scripts/assemble_submission.py` after the last rebuild.
- All items of the required folder structure exist (`journal_selection/`, `manuscript/`, `code/`, `results/`, `figures/`, `tables/`, `supplementary/`, `REVIEW/review_01.md … review_10.md`, `final_audit.md`). Three additional review files (`review_10a`, `review_10b`, `rejection_risk_report`) and a persona map (`REVIEW/README.md`) are included.
- Placeholders that only a human can fill are visible in square brackets in the manuscript and the cover letter, and listed in `README.md`.

## What was verified, what was not

Verified here: the numbers, the code paths, the tests, the clean-clone quick run, the references (Crossref), the licences of the packages, the acceptance-time sample of the target journal (217 articles, median 58 days, interquartile range 42–76, 71% within 72 days).

**Not verified (and not claimed):** the Journal Citation Reports quartile and impact factor (reported by the publisher only: JIF 5.9; the JCR needs a login), the article processing charge and any waiver, the acceptance rate, the time to first decision, similarity-checker output, the current author guidelines as displayed in the submission system, and the terms of use of the rice data page (none stated). About 29% of articles in the journal sample took longer than 72 days from submission to acceptance; the 72-day limit cannot be guaranteed.

## Phase 41 — rejection-risk report

See `rejection_risk_report.md` (13 categories, each with risk, evidence, severity, mitigation and whether it was fixed). The three largest residual risks are: modest novelty of a negative result (category 1), the evaluated model's Haseman–Elston penalty and the lack of a full REML re-run of all 954 cells (category 2; a replicate-0 condition-A REML replication was done, Tables S21 and S22), and the items that only human authors can complete (category 13).

## Phase 42 — final self-decision

**READY FOR SUBMISSION**

Reasons, stated without hedging where the evidence allows it:

1. The research question was answered with experiments against an observed ground truth, with pre-declared seeds, a leakage test, 22 passing tests and an independent recomputation of 77 headline numbers. No result in the manuscript lacks a source file.
2. The negative and mixed results are reported as such: the proposed estimator was not better than cluster or leave-group-out CV; the comparison with CD/PEV theory depends on the heritability used; rice and wheat are inconclusive; six analyses were added after results were seen and are labelled.
3. The review rounds found real defects (stale quick outputs, over-strong wording, a missing tally of losses, an uninformative memory measurement, an IW-CV implementation that was never varied, a CD/PEV heritability mismatch) and each was repaired in the research or the text, not only in the wording.
4. No fatal flaw was found in the final adversarial round.

Conditions that go with this decision (they are not optional): the submitting authors must complete and verify the placeholders listed in `README.md`, run a similarity check, read and take responsibility for the whole text and code, confirm the journal's current requirements and fees, and choose the specialty section. The decision is a self-assessment by the AI system that produced the package; it is not a prediction of acceptance, and the risk report lists what could still lead to rejection. A full REML re-run of the main study (about two hours of compute) is the one additional experiment I would run first if time allows; it was not needed to make the claims in the manuscript true, because those claims are worded to the evidence in hand.
