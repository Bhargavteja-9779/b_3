#!/usr/bin/env python
"""Reproduce the whole study.   python run_all.py --mode quick   (pipeline check, minutes)
                                python run_all.py --mode full    (complete experiment; hours on 4 CPU cores; resumable)
Stages: download -> scenarios+runs (cached per scenario) -> analysis -> extra experiments -> figures -> tables."""
import argparse, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from src.utils.config import load_config, ROOT
from src.utils.seed import set_global_seed
from src.training.pipeline import run_study
from src.evaluation.analyze import analyze

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", choices=["quick", "full"], default="quick")
    ap.add_argument("--skip-run", action="store_true", help="only re-run analysis/figures/tables from cached results")
    ap.add_argument("--skip-ladder", action="store_true", help="skip the relatedness-ladder run (Addendum A / N1)")
    ap.add_argument("--skip-sensitivity", action="store_true", help="skip the Exp-6 robustness analyses (k=10, REML, SoyNAM environment-effect re-estimation)")
    ap.add_argument("--cost", action="store_true", help="also run the Exp-8 timing benchmark (run on an otherwise idle machine)")
    a = ap.parse_args(); cfg = load_config(a.mode); set_global_seed(cfg["seed"]["master"]); t0 = time.time()
    res = ROOT / cfg["paths"]["results"]
    if not a.skip_run: run_study(cfg)
    if not a.skip_ladder:
        from src.training.ladder_run import run_ladder
        run_ladder(cfg)                                    # cached per scenario; writes ladder_raw.csv / ladder_estimates.csv used by the analysis
    analyze(res, cfg)
    if not a.skip_sensitivity and cfg.get("sensitivity"):
        from src.training.sensitivity import run_sensitivity, summarize_sensitivity
        run_sensitivity(cfg); summarize_sensitivity(res)
        from src.training.baseline_sensitivity import run_baseline_sensitivity, summarize_baseline_sensitivity
        run_baseline_sensitivity(cfg); summarize_baseline_sensitivity(res)
        from src.training.cd_matched import run_cd_matched, analyze_cd_matched
        run_cd_matched(cfg); analyze_cd_matched(res, cfg)
        from src.training.reml_study import run_reml_study, analyze_reml_study
        run_reml_study(cfg); analyze_reml_study(res, cfg)
    from src.evaluation.dataset_summary import write_dataset_summary
    write_dataset_summary(cfg)
    from src.evaluation.cluster_check import write_cluster_check
    write_cluster_check(cfg)
    from src.evaluation.lambda_check import write_lambda_sensitivity
    write_lambda_sensitivity(cfg)
    from src.evaluation.trait_check import write_trait_breakdown
    write_trait_breakdown(cfg)
    if a.cost:
        import subprocess; subprocess.run([sys.executable, str(ROOT / "experiments" / "exp_cost.py")], check=True)
        subprocess.run([sys.executable, str(ROOT / "experiments" / "exp_scaling.py")], check=True)
    try:
        from src.visualization.figures import make_all_figures
        from src.evaluation.tables import make_all_tables
        make_all_figures(cfg); make_all_tables(cfg)
    except ImportError as e:
        print("figures/tables modules missing:", e)
    print(f"done in {time.time()-t0:.0f}s -> {res}")

if __name__ == "__main__":
    main()
