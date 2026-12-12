# Progress and how to resume

The work was done by an autonomous agent in a cloud container with usage limits, so the state is kept in the repository and every expensive stage is resumable.

## State

All 42 phases of the mandate are done; the final self-decision is in `REVIEW/final_audit.md`. Open items are only those a human has to do (see `README.md`, "Before you submit").

## Resuming after an interruption

| Stage | How it resumes |
|---|---|
| Main study (278 scenarios) | per-scenario JSON cache in `code/results/scenario_cache/`; rerun `python run_all.py --mode full` and finished scenarios are skipped |
| Ladder, sensitivity, baseline sensitivity, model-matched CD/PEV | per-scenario caches (`ladder_cache`, `sensitivity_cache`, `baseline_sensitivity_cache`, `cd_matched_cache`, `reml_study_cache`) |
| Analysis, figures, tables | rebuilt from the caches in a few minutes |
| Manuscript | `python scripts/build_manuscript.py --mode full --pdf`; an unresolved token aborts the build, so a half-edited manuscript cannot be built silently |
| Supplement, cover letter, package | `build_supplement.py --pdf`, `build_cover_letter.py full`, `assemble_submission.py` |

Never delete `data/raw/MANIFEST.json` (the checksums of the downloaded data) and never call `scripts/build_refs.py` without reading it first (it drops `citation_year`; references were added by hand to `supplementary/references_verified.json`).

## Order in which things were done

Journal selection → topic and gap search → design and hypotheses (committed before the runs) → implementation and tests → main run → analysis → manuscript → review rounds 1–9 → addendum A (ladder, recalibration, conformal, decisions) → reviews 10a, 10b, 10 → audits and risk report. The design log (`supplementary/experiment_design.md`) lists every deviation with its date; analyses added after results had been seen are marked as such there and in the manuscript.

## Submission bundle (2026-12-12)

`code/scripts/build_submission_zip.py` collects the upload files into `Frontiers_Plant_Science_Submission.zip` (run it after rebuilding the manuscript, supplement and cover letter). Authors, funding, conflict of interest and code availability ("on request") were entered on 2026-12-12; the affiliations, CRediT contributions and the AI model version are still bracketed placeholders for the authors.
