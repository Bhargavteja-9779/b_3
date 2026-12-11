# Validating genomic prediction for deployment: code, data pipeline and reproduction guide

This repository reproduces every number, figure and table of the accompanying manuscript. It compares estimators of the *deployment accuracy* of genomic prediction
(random, cluster and leave-group-out cross-validation, importance-weighted CV, CD/PEV theory and a genomic adaptation of kNNDM-CV) against the accuracy **actually realised**
on held-out deployment groups (families, subpopulations, pedigree clusters) in three public datasets (SoyNAM, Rice Diversity Panel 1, CIMMYT wheat).

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate        # or: conda env create -f environment.yml
pip install -r requirements.txt
python -m pytest -q tests                                  # unit tests incl. the target-phenotype leakage test
python run_all.py --mode quick                             # pipeline check on a small subset (not used for any reported result)
python run_all.py --mode full                              # the complete study (resumable, see below)
```
`run_all.py --mode full` downloads the public datasets (CRAN packages SoyNAM 1.6.2 and BGLR 1.1.4, ricediversity.org files) to `data/raw/` and logs their SHA-256 sums in `data/raw/MANIFEST.json`;
this needs internet access once. It then runs all scenarios, the statistics, the robustness analyses, the dataset descriptors, the figures and the tables.
Add `--cost` to time the estimators (run on an otherwise idle machine) and `--skip-sensitivity` or `--skip-run` to skip parts.

## Hardware and runtime
Device detection (`src/utils/device.py`) covers CPU, CUDA and Apple MPS; the kernel models and the fold construction are CPU/NumPy code, only the MLP uses the detected device.
Each worker process is limited to one BLAS/OpenMP thread; `runtime.workers` in `config/default.yaml` sets the number of processes (default 4).
The reported results were produced on 4 CPU cores, 15 GB RAM, no GPU (see `results/experiment_logs/study.log` for the exact hardware record and timings).

Measured wall-clock times on that machine (4 cores, one BLAS thread per worker, 4 worker processes):

| Stage | Time |
|---|---|
| `--mode quick` (clean clone, data download excluded; two independent runs) | 433 s and 455 s before the baseline-sensitivity step was added; 580 s (9 min 40 s) for commit da13114, including it |
| `--mode full`, main study (278 scenarios, 26,437 result rows) | about 76 min (`results/experiment_logs/study.log`) |
| `--mode full`, post-run (ladder, sensitivity, cluster/lambda checks, figures, tables) | about 19 min (`post_stdout.log`: 1,120 s) |
| Timing benchmark `--cost` (kNNDM fold search at a pool of 1,000 lines / random 5-fold CV / CD-PEV) | 0.30 s / 0.11 s / 0.31 s |
| Scaling benchmark `--cost` (`exp_scaling.py`, pools of 500 to 4,000 simulated lines, fresh process per size) | about 1 min 45 s |
| Baseline sensitivity (`baseline_sensitivity.py`, 67 scenario–trait pairs) | about 2 min |
| Model-matched CD/PEV (`cd_matched.py`, all scenario–trait pairs of the main study) | about 10 min (see `results/experiment_logs/cd_matched.log`) |
| REML-penalised replication (`reml_study.py`, replicate-0 condition-A scenarios, all traits, GBLUP only; REML in every fold) | about 34 min on 4 cores (see `results/experiment_logs/reml_study.log`) |

## Reproducibility statement (checked, see `REVIEW/review_05.md`)
* Two independent clean-clone runs of `python run_all.py --mode quick` produced bit-identical `raw_results.csv` (676 rows, maximum absolute difference 0).
* A third clean-clone run of commit da13114 (the later changes are documentation and the name of one cache directory) (`pytest`: 22 passed; `run_all.py --mode quick`, exit 0) reproduced the committed `raw_results.csv`, `ladder_*.csv` and `diagnostics.csv` with maximum absolute difference 0 after sorting (the row order differs between runs because scenarios finish in a different order).
* Three full-run scenarios (SoyNAM, rice, wheat; 592 stored GBLUP values) were recomputed from scratch in a fresh process with the cache disabled and matched the stored values exactly (maximum absolute difference 0).
* The values depend on the pinned library versions (`requirements.txt`) and on one BLAS thread per worker; a different BLAS or a different number of threads can change the last digits of floating-point results, which is why the checks above are exact only on the same environment.
* `results/experiment_logs/full_stdout.log` ends with a `KeyError` traceback: the first invocation of the full run finished all scenarios and then failed in the analysis stage; the analysis code was fixed and the analysis, ladder, sensitivity, figures and tables were re-run from the cached scenario results (`post_stdout.log`). No scenario result was recomputed (deviation 14 in `supplementary/experiment_design.md`).

## Resuming after an interruption
Every (scenario) result is written to `results/scenario_cache/<hash>.json` as soon as it is finished. Re-running the same command resumes from the cache; set `runtime.overwrite: true` to recompute.
Seeds are derived from one master seed (`seed.master` in the config; declared before any run) through SHA-256 of (dataset, target group, condition, replicate), so a re-run reproduces the same pools, folds and model seeds.

## Layout
| Path | Content |
|---|---|
| `config/default.yaml`, `quick.yaml`, `full.yaml` | all design constants (fixed before results were inspected); `quick` overrides them for the pipeline check |
| `src/data` | downloaders (with checksums) and dataset loaders |
| `src/preprocessing` | marker filtering/imputation, pool-centred VanRaden kernel (rank-one update), genomic distance, scenario construction |
| `src/models` | GBLUP/kernel ridge (Haseman–Elston and REML variance components), LightGBM, MLP |
| `src/validation` | fold constructors (random, cluster, group, genomic kNNDM) and the estimators (CV, importance-weighted CV, CD/PEV theory) |
| `src/training` | scenario runner, pipeline, post-hoc sensitivity analyses |
| `src/validation/ladder.py`, `src/training/ladder_run.py` | relatedness-ladder interpolation (RLI) estimators |
| `src/evaluation`, `src/statistics` | metrics, paired tests (Wilcoxon, Holm, cluster bootstrap), recalibration, group-conformal intervals, decision metrics, tables, dataset descriptors; `cluster_check.py` (group-level re-test, design effect) and `lambda_check.py` (ridge-penalty sensitivity) were added after review rounds 1 and 2 |
| `src/visualization` | figures (300 dpi PNG + vector PDF, 85/180 mm widths) |
| `experiments/exp_cost.py`, `experiments/exp_scaling.py` | timing benchmark (Experiment 8) and scaling benchmark on simulated genotypes with per-size peak memory and learner fit times (Experiment 9, post hoc) |
| `src/training/baseline_sensitivity.py`, `src/training/cd_matched.py` | post-hoc sensitivity of two baselines to implementation choices: importance-weighted CV variants and CD/PEV theory with the heritability of the evaluated model (Experiments 10 and 11; deviations 19 and 20) |
| `src/training/reml_study.py` | post-hoc replication of the main estimator comparison with a REML-penalised GBLUP as the evaluated model, on replicate-0 condition-A scenarios (Experiment 12; deviation 21; Supplementary Tables S21 and S22) |
| `tests/` | unit tests: kernel identity, variance-component recovery, CD theory vs. simulation, fold properties, **no-leakage invariance**, statistics |
| `scripts/` | reference verification (`build_refs.py`), manuscript builder and audits (`build_manuscript.py`, `audit_manuscript.py`) |
| `results/` | `raw_results.csv`, `diagnostics.csv`, `metrics.json`, `statistics.json`, analysis CSVs, logs |

## What is *not* in the quick mode
`quick` runs 4 SoyNAM families, 2 rice subpopulations and 2 wheat clusters with one replicate and light settings. Its numbers are not reported anywhere.

## Licence and data
Code: MIT licence. Datasets keep their original licences/terms (see `data/raw/MANIFEST.json` for sources); they are not redistributed here.
