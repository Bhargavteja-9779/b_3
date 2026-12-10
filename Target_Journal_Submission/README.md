# Submission package: validating genomic prediction for a new breeding group

Manuscript prepared for **Frontiers in Plant Science** (Original Research; the specialty section is to be chosen by the submitting author). Journal selection and the evidence for it are in `journal_selection/`.

**Working title.** Random cross-validation overstates genomic prediction accuracy for new breeding groups: an audit of distance-matched, group-based and theory-based estimators in soybean, rice and wheat.

**Status.** See `REVIEW/final_audit.md` (final self-decision) and `REVIEW/rejection_risk_report.md` (13-category risk report). The package is complete as a scientific and technical package; a human author must complete the items listed under "Before you submit".

## Layout

| Path | Content |
|---|---|
| `journal_selection/` | `selected_journal.md`, `journal_comparison.md`, `journal_verification.md` (what was verified, what could not be) |
| `manuscript/` | `Final_Manuscript.docx` and `.pdf`, `cover_letter.docx`, `Supplementary_Material.docx` and `.pdf`; `src/` holds the Markdown sources in which every result number is a token resolved from the result files |
| `code/` | the complete pipeline (`src/`, `experiments/`, `tests/`, `scripts/`, `config/`, `run_all.py`, `requirements.txt`, `environment.yml`, `README.md` with the reproduction guide) |
| `results/` | `raw_results.csv` (all estimator values), `metrics.json`, `statistics.json`, all derived tables, `experiment_logs/` (a copy of the run that produced the manuscript) |
| `figures/`, `tables/` | the ten figures (300 dpi PNG) and the main and supplementary tables (CSV and Markdown) |
| `supplementary/` | design document and deviation log (`experiment_design.md`), literature matrix, verified references, citation audit, claim audit, `claims_ledger.csv` (every number in the text with its source file) |
| `REVIEW/` | the review rounds `review_01.md` … `review_10.md` (with 10a and 10b), `final_audit.md`, `rejection_risk_report.md`, `README.md` (persona map) and `checks/` |
| `MANIFEST.json` | SHA-256 of every deliverable file and of the source code (not of the downloaded data, caches or the quick-mode and duplicate output folders under `code/`) |

## Reproduce

```bash
cd code
pip install -r requirements.txt
python -m pytest -q tests
python run_all.py --mode quick     # pipeline check, minutes
python run_all.py --mode full      # complete study, about 1.5 to 2 hours on 4 cores
python scripts/build_manuscript.py --mode full --pdf
```

The full guide, hardware, run times and the list of known quirks are in `code/README.md`.

## Before you submit (the human author must do these; none can be done by the pipeline)

1. Replace the bracketed placeholders: authors, affiliations, corresponding author, author contributions (CRediT), funding, acknowledgements, competing interests.
2. Fill in the generative-AI statement: the name, version and provider of the AI system (the code, the analysis scripts, the drafting and the review rounds were produced with an AI system; Frontiers requires that disclosure, and the human authors must verify and take responsibility for everything).
3. Archive the repository (for example on Zenodo) and insert the DOI where the Data availability statement has a placeholder.
4. Confirm that the work is original, not under consideration elsewhere, and choose the specialty section in the submission system.
5. Read and verify the whole manuscript and rerun the code; run a similarity check (none was run here).
6. Check the facts that could not be verified from this environment: the current Journal Citation Reports quartile and impact factor, the article processing charge, and any waiver; and read the journal's current author guidelines.

## What this package does not claim

- It does not claim a new state-of-the-art estimator. The proposed estimator (genomic kNNDM-CV) was not better than simple group-based CV in the main dataset; the paper reports that, together with the negative and inconclusive results.
- It does not guarantee acceptance, and it does not claim that the time to acceptance is below 72 days: in the measured sample of the journal about 71% of papers were accepted within 72 days and about 29% were not.
