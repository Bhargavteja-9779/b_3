# PROGRESS / RESUME FILE (read this first after any restart)

Constraint from user: acceptance (submission->acceptance) <= 72 days max; prefer OUP/Frontiers/Springer/Elsevier/Wiley etc (NOT MDPI); Q1 JCR; high JIF.
Environment: CPU only (4 cores, 15GB), no GPU. venv at /home/user/venv (pip install of ML stack; torch cpu).
Reachable: pypi, pytorch cpu, UCI, zenodo, huggingface, openalex, crossref, arxiv, frontiers, springer, nature, openml, physionet.
Blocked (403/418): sciencedirect, academic.oup.com, ieeexplore, scimago, doaj. JCR site needs login (JIF from publisher pages only).

## Status log (append newest at bottom)
- [2026-12-09] Session start. Repo empty. Created Target_Journal_Submission/ skeleton.
- [2026-12-09] ML stack installed in /home/user/venv (torch 2.15 cpu, sklearn, lightgbm, xgboost, statsmodels). Use /home/user/venv/bin/python.
- [2026-12-09] PHASE 0 journal sweep: built timeline tool (scratchpad j/timeline.py; copy in journal_selection/verification_data/tools). Measures REAL submission->acceptance
  from PubMed history dates (received/accepted) & Crossref assertions (Springer) for articles pub 2025-01..2026-06.
  FINDINGS: ALL OUP journals tested median 106-224d (Bioinformatics 157, BiB 127, GigaScience 187, JAMIA 127) -> fail 72d cap.
  Springer/Nature ML journals median 100-290d -> fail (J Big Data 209, CIS 150, Sci Rep 146, npj DM 148). JKSU-CIS 76d (46%<=72).
  Frontiers Q1 (2026 JCR via frontiersin.org/about/impact): Plant Sci JIF5.9 med58d 71%<=72; Bioeng Biotech 5.8 med68; Microbiol 5.8 med59;
  Endocrinol 5.7 med58; Cell Dev Biol 5.3 med58; Pharmacol 5.4 med61; Nutr 5.5 med68; Immunol 7.0 med74; Artif Intell 6.7 Q1 med82(41%<=72) ; Digit Health 5.2 med71.
  Tentative target: Frontiers in Plant Science (OrigRes <=12000 words; IMRaD; 5-8 keywords; replication note). Sweep3 (Elsevier/JMIR/PLOS/Wiley/plant) pending -> scratchpad j/sweep3.out
  JCR JIF source = publisher-reported (Frontiers official page, JCR 2025 data released June 2026); JCR itself needs login -> state as "publisher-reported; not independently verified in JCR".
- [PRIOR ART HIT] Kumar et al. 2026 Front Plant Sci doi:10.3389/fpls.2026.2021142 "Calibrated genomic selection: split-conformal PIs for deep & linear GP in simulated sesame" (pub 2026-11-30).
  => REJECT topic "conformal intervals for GP" (occupied in target journal, 9 days ago). Only possible residual: real data + shift-aware, thin -> avoid.
- [2026-12-10] SWEEP3 DONE. Only OUP journals w/ median<=72d: GENETICS (n=237 med69 q25 42 q75 113 q90 156; 52%<=72d; OUP/GSA; JIF 2025=6.5 per OUP About page; Genetics&Heredity rank 19/192 => Q1 by rank (quartile inferred from rank, JCR not directly accessible)) and G3 (med68 but JIF 2.4 rank 107/192 => Q3 -> REJECT).
  Others all >72d median: Elsevier (CBM 139, AIIM 298, CMPB 163, JBI 146, CSBJ 91, IJMI 92, NeuralNet 218), JMIR 148-187, PLOS CB 198, PLOS One 160, Wiley (Adv Sci 105, PBJ 133, PCE 130, NewPhytol 113), OUP plant (HortRes 134, PlantPhysiol 145, JXB 127), Plant Phenomics 147, BMC Plant Biol 109, TAG 138, Nat Commun 240.
  Frontiers also: Bioinform 65 (JIF3.6 Q1), Vet Sci 64.
  CANDIDATE TARGETS: (A) GENETICS (OUP; hybrid OA; sections incl. Statistical Genetics&Genomics, Genomic Prediction; data+code must be in public 3rd-party repo; DAS required) ; (B) Frontiers in Plant Science (fallback; med58, JIF5.9 Q1).
  Genetics APC unverified (aggregators say ~$3.2-3.4k hybrid OA, optional). Acceptance rate unverified.
- [2026-12-10] **JOURNAL DECIDED: Frontiers in Plant Science** (JIF 5.9 Q1 publisher-reported; measured med 58d, 71%<=72d). Runner-up GENETICS (OUP; med 69d; JIF 6.5). Docs written in journal_selection/{selected_journal,journal_comparison,journal_verification}.md (+verification_data/).
- [2026-12-10] **TOPIC DECIDED**: Genomic-distance-matched (NNDM/kNNDM-style) validation to estimate DEPLOYMENT accuracy of genomic prediction vs. random CV / cluster CV / group-CV / CD-PEV theory; ground truth = realized accuracy on held-out deployment scenarios.
  Datasets (all public): SoyNAM (CRAN SoyNAM_1.6.2, 5546 RILs, 4611 SNP, 40 fam), Rice Diversity 44K (ricediversity.org/data/sets/44kgwas/: Genotypes_PLINK.zip, 34 traits, germplasm.csv), CIMMYT wheat (CRAN BGLR_1.1.4 wheat.RData 599x1279). Optional mice.
  Prior art to cite/differentiate: Rincent 2017 TAG (CD criteria NAM), Dekkers 2021 GSE, Runcie 2026 bioRxiv (CV overestimates GS value), Milà 2022 MEE (NNDM LOO CV), Linnenbrink 2024 GMD (kNNDM), Wadoux 2021 (spatial CV critique), Kumar 2026 FPS (conformal GS, simulated), Sugiyama 2007 IWCV.
  REJECTED topics: conformal GP (Kumar 2026 FPS), plant-disease image classification (saturated), generic GP DL benchmark (Agronomy 2026 perspective + many).
  Helper scripts in scratchpad: oa.py (OpenAlex search), abs.py (abstracts). Data downloads in scratchpad/data (re-download via scripts/download_data.py once written).
- NEXT: Phase 5-8 (RQs, experimental design doc, leakage audit), then build code at Target_Journal_Submission/code/ (config, src/, run_all.py quick/full).
- [2026-12-10] Phases 3-8 DONE: supplementary/{literature_matrix.csv, gap_and_novelty.md, experiment_design.md(pre-registered, leakage audit), references_verified.json (44 refs verified via Crossref/OpenAlex; build with code/scripts/build_refs.py)}.
- NEXT: BUILD CODE in Target_Journal_Submission/code (see experiment_design.md for exact spec). Order: utils/config -> data download+loaders -> preprocessing (G via pool-freq centering using S=MM' trick) -> models (gblup HE in-fold) -> estimators (rcv,ccv,gcv,iwcv,cd_theory,knndm,null) -> scenario runner (cache per scenario) -> stats -> figures/tables -> run_all.py quick/full. Benchmark fit speed before fixing replicates R.

## 2026-12-10 — code package built, quick run verified, FULL RUN LAUNCHED
- Code committed (b9a1d0d). pytest: 8 passed (kernel, HE/REML, CD-theory simulation, folds, group folds, leakage invariance).
- `run_all.py --mode quick` ran end-to-end (676 rows). First quick run took 1905 s because BLAS/torch threads were oversubscribed in forked workers
  -> fixed with threadpoolctl + torch.set_num_threads in `limit_threads` (1 thread per worker; single-scenario timing: GBLUP 7.5 s, +LightGBM ~88 s, +MLP ~68 s).
- Null baseline renamed `null_mean` (pandas parses the string "null" as NaN).
- FULL run launched in background: `python run_all.py --mode full` (4 workers; est. ~70 min; log results/experiment_logs/study.log; per-scenario cache => resumable:
  just re-run the same command after a restart).
- Full-mode size: soynam 240 scenarios x 5 traits (1200 usable), rice 20 x 32 (618), wheat 18 x 4 (72); secondary models on 40/15/12 scenario-traits.
- NEXT (while it runs): src/visualization/figures.py, src/evaluation/tables.py, README/requirements/environment.yml; then analysis re-run (`--skip-run`), manuscript, 10 review rounds.
- [2026-12-10 ~05:50] Full run in progress (started 05:36, est. finish ~06:50-07:10; resume with `cd Target_Journal_Submission/code && python run_all.py --mode full`, cache makes it incremental).
  Built meanwhile: statistics/tests.py (tests in tests/test_stats.py; fixed tie bug in rank_biserial), evaluation/{analyze,tables,dataset_summary}.py, visualization/figures.py (fig1-7), training/sensitivity.py (k=10, REML, SoyNAM env-effect re-estimation; smoke-tested on quick),
  experiments/exp_cost.py (run on idle machine after full run: `python experiments/exp_cost.py`), scripts/{docx_builder,build_manuscript}.py (token-driven manuscript; sources in manuscript/src/*.md; claims ledger -> supplementary/claims_ledger.csv),
  supplementary/reference_overrides.json (venue fields for 6 refs not machine-verified -> flagged). Deviations log now has items 1-10.
  Manuscript sources written: 02_introduction.md, 03_methods.md. STILL TO WRITE: 00_front.md, 01_abstract.md, 04_results.md, 05_discussion.md, 06_backmatter.md (after results).
  PIPELINE AFTER FULL RUN: (1) `python run_all.py --mode full --skip-run` (analysis+sensitivity+figs+tables) (2) `python experiments/exp_cost.py` (3) write results/discussion using tokens (4) `python scripts/build_manuscript.py --mode full --pdf` (5) audits, 10 review rounds (REVIEW/), cover letter, risk report, final decision.
- [2026-12-10 ~06:20] NOVELTY EXTENSION (user request "improve more novelty"): pre-registered Addendum A (deviation 11) BEFORE any full-run output was opened:
  N1 relatedness-ladder interpolation (RLI-lin/iso, GBLUP; src/validation/ladder.py, src/training/ladder_run.py), N2 LOGO/LODO recalibration baselines + group-conformal 90% intervals, N3 decision-level false-go/stop rates (src/evaluation/intervals.py), hypotheses H6-H9.
  2nd prior-art search done (closest: TWCV Brenning&Suesse 2026 arXiv, DA-CV Wang 2025, Ding 2023 Nature, Aase 2025 Evolution, conformal Lei 2018/Angelopoulos 2023/Dunn 2023, Kumar 2026) -> supplementary/gap_and_novelty.md updated; 7 new refs verified & merged (references_verified.json now 51; build_refs.py would DROP citation_year -> do NOT re-run it blindly).
  Tests: 20 expected (tests/test_extension.py 6 new). Quick-mode pipeline incl. ladder verified (ladder quick run 65 s). Figures fig8-10, tables 9-12/S3 added.
  WHEN MAIN RUN FINISHES: (1) `python -c "from src.training.ladder_run import run_ladder ..."` or `run_all.py --mode full --skip-run` (it now runs sensitivity but NOT ladder -> run ladder first: see scripts below) (2) analysis -> figures/tables (3) exp_cost on idle machine (4) write 01_abstract/04_results/05_discussion using tokens (5) build, audits, 10 review rounds, cover letter, risk report, final decision.
