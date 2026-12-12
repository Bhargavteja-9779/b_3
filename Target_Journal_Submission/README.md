# Submission package: validating genomic prediction for a new breeding group

Manuscript prepared for **Frontiers in Plant Science** (Original Research; the specialty section is to be chosen by the submitting author). Journal selection and the evidence for it are in `journal_selection/`.

**Working title.** Random cross-validation overstates genomic prediction accuracy for new breeding groups: an audit of distance-matched, group-based and theory-based estimators in soybean, rice and wheat.

**Status.** See `REVIEW/final_audit.md` (final self-decision) and `REVIEW/rejection_risk_report.md` (13-category risk report). The package is complete as a scientific and technical package; a human author must complete the items listed under "Before you submit".

## Layout

| Path | Content |
|---|---|
| `journal_selection/` | `selected_journal.md`, `journal_comparison.md`, `journal_verification.md` (what was verified, what could not be) |
| `Frontiers_Plant_Science_Submission.zip` | the files to upload to the journal (see below) |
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

## Before you submit (what only the authors can do)

The upload bundle is `Frontiers_Plant_Science_Submission.zip` (manuscript DOCX and PDF, cover letter, supplementary material, Figures 1-7 as PNG, TIFF and PDF at 300 dpi). Internal files (`REVIEW/`, `PROGRESS.md`, code, caches) are deliberately not in it.

1. Enter the affiliation(s) of both authors (bracketed line under the author names) and the author contributions (CRediT taxonomy); neither was supplied. Rebuild with `code/scripts/build_manuscript.py --mode full --pdf`, `build_supplement.py --pdf`, `build_cover_letter.py full` and `build_submission_zip.py`, or edit the DOCX files directly.
2. Enter the name and version of the AI system in the Generative AI statement (bracketed). The statement itself must stay: Frontiers requires disclosure, and the authors must verify the code, results, text and references and take responsibility for them.
3. Make the GitHub repository private (it is public), because the code is meant to be available on request, and the public text may be picked up by a similarity check.
4. Confirm that the work is original and not under consideration elsewhere (the cover letter says so), choose the specialty section in the submission system, run a similarity check, and read the whole manuscript once.
5. Check what could not be verified here: the current JCR quartile and impact factor, the APC and any waiver, and the journal's current author guidelines.

## What this package does not claim

- It does not claim a new state-of-the-art estimator. The proposed estimator (genomic kNNDM-CV) was not better than simple group-based CV in the main dataset; the paper reports that, together with the negative and inconclusive results.
- It does not guarantee acceptance, and it does not claim that the time to acceptance is below 72 days: in the measured sample of the journal about 71% of papers were accepted within 72 days and about 29% were not.
