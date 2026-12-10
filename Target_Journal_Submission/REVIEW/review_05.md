# Review round 5 — reproducibility and software reviewer (reviewer #5)

**Persona and attack plan.** A reviewer who clones the repository on a clean machine, runs the one command in the README and compares the output with the committed results. Attack points: does the pipeline run from a fresh clone, is it deterministic, are the committed outputs those of the committed code, are the logs honest, is the hardware/runtime documentation correct?

**Real checks performed.**
1. Fresh `git clone` of the pushed branch into an empty directory, caches deleted, `python run_all.py --mode quick` (data download, scenario runs, analysis, ladder, sensitivity, cluster check, lambda check, figures, tables): completed without error in 433 s (run 1) and, in a second independent clone run, in 455 s (run 2). All expected output files were produced.
2. `raw_results.csv` of run 1 versus run 2, merged on (scenario, trait, model, estimator, q) with NaN-safe matching: 676 rows, 0 duplicate keys, 0 NaN mismatches, **max |difference| = 0.0** — the pipeline is deterministic across clean clones in this environment.
3. The same comparison against the quick-mode outputs that were committed earlier: max |difference| 2.4e-3 (MLP random CV 2.4e-3, CD/PEV theory 2.2e-3, MLP cluster-centred random CV 1.1e-3, all others ≤3.5e-4), which cannot be nondeterminism because the two clean runs are identical; the committed quick outputs were **stale** (generated before late code changes, and lacking some files, e.g. `statistics.json`, `win_rates.csv`).
4. Three full-run scenarios were recomputed from scratch with the cache off and compared with the committed full-run results: all 592 values identical (review round 3).
5. Unit tests: 20 passed (kernel identity, variance-component recovery, CD theory versus simulation, fold properties, no-leakage invariance when target phenotypes are scrambled, statistics, exact sign-flip and design-effect checks).
6. The log directory was inspected for hidden failures: `full_stdout.log` ends with a `KeyError` traceback (see finding 5.2).

**Findings.**
| # | Finding | Severity | Verdict |
|---|---|---|---|
| 5.1 | Committed quick-mode outputs were stale relative to the committed code (differences up to 2.4e-3; missing files). Not used for any reported number, but a reviewer comparing them would see a mismatch. | Moderate | **Fixed.** Outputs of the clean-clone run replaced them; deviation 15 logged. |
| 5.2 | `results/experiment_logs/full_stdout.log` ends with a traceback: the first full-run invocation finished all scenarios and then failed in analysis (missing columns in the paired-test table). The analysis was fixed and re-run from the cached scenario results. A reader who sees only the traceback could think the full run failed. | Moderate | **Documented** in the README (reproducibility statement) and as deviation 14; the log is kept (not deleted). |
| 5.3 | Exact reproducibility holds on the same software environment; a different BLAS or thread count may change the last digits. Hardware/software are pinned in `requirements.txt`/`environment.yml` and the hardware record is in `study.log`. | Minor | Stated in the README. |
| 5.4 | The README had no runtime table and did not mention the ladder, recalibration, conformal, cluster-check and lambda-check modules. | Minor | **Fixed.** |
| 5.5 | `--mode full` needs internet access for the first run (CRAN and ricediversity.org downloads, checksum logging); a dataset host that disappears would break it. | Minor | Stated in the README; the SHA-256 manifest allows verification of re-downloaded files. |
| 5.6 | Device detection covers CPU, CUDA and MPS, but only CPU was exercised in this project; the MLP is the only component that would use CUDA/MPS and its results could differ on those devices. | Minor | The manuscript and README state that all reported results are CPU-only. |

**Residual risk.** Cross-platform bit-reproducibility is not claimed. GPU/MPS execution paths were not tested.
