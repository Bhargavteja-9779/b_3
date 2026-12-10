"""Experiment 8: wall-clock cost of each validation estimator (single thread, GBLUP, SoyNAM-family-2 pool, pool subsampled to several sizes).
Run on an otherwise idle machine:  python experiments/exp_cost.py  ->  results/cost_table.csv"""
import pathlib, resource, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from src.utils.config import load_config, ROOT
from src.utils.device import limit_threads, hardware_report
limit_threads(1)
from src.training import pipeline
from src.preprocessing.genotype import GenotypeStore, genomic_distance
from src.preprocessing.scenarios import build_scenarios, usable_for_trait
from src.models.kernel_models import KernelRidge, reml_h2
from src.validation import folds as F
from src.validation.estimators import cv_estimate, cd_theory_accuracy
from src.utils.seed import rng_for
from src.utils.logging_utils import get_logger

def timed(f, reps=3):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter(); out = f(); ts.append(time.perf_counter() - t0)
    return float(np.median(ts)), out

def main(sizes=(500, 1000, 1500)):
    cfg = load_config("full"); log = get_logger("cost"); ds = pipeline.prepare_dataset("soynam", cfg, log); store = GenotypeStore(ds.M)
    sc = [s for s in build_scenarios(ds, cfg["data"]["soynam"], cfg["seed"]["master"]) if s.key == "soynam|2|A|0"][0]
    p_idx, t_idx = usable_for_trait(sc, ds.Y["yield"].to_numpy(float), cfg["data"]["soynam"]); y = ds.Y["yield"].to_numpy(float)
    rows = []; k = 5; qs = cfg["estimators"]["knndm_qs"]; ncand = cfg["estimators"]["knndm_candidates"]
    for n in sizes:
        pi = np.sort(np.random.default_rng(1).choice(p_idx, size=min(n, len(p_idx)), replace=False)); nP = len(pi); idx = np.concatenate([pi, t_idx])
        G = store.kernel(pi, idx); D = genomic_distance(G); Dpp, Dtp = D[:nP, :nP], D[nP:, :nP]; nn_t = F.target_nn(Dtp); yP = y[pi]
        fp = lambda tr, va: KernelRidge().fit(G[np.ix_(tr, tr)], yP[tr]).predict(G[np.ix_(va, tr)])
        link = F.ward_link(Dpp); fr = F.random_folds(nP, k, rng_for(1, "c")); fk = F.knndm_folds(Dpp, nn_t, k, qs, ncand, rng_for(1, "k"), link)[0]
        steps = {"kernel + distance matrix": lambda: genomic_distance(store.kernel(pi, idx)),
                 "one GBLUP fit (n_pool)": lambda: KernelRidge().fit(G[:nP, :nP], yP),
                 "random 5-fold CV (1 repeat)": lambda: cv_estimate(fp, yP, fr),
                 "Ward linkage": lambda: F.ward_link(Dpp),
                 "cluster-CV folds + CV": lambda: cv_estimate(fp, yP, F.cluster_folds(link, k)),
                 "kNNDM fold search (5 q x %d candidates)" % ncand: lambda: F.knndm_folds(Dpp, nn_t, k, qs, ncand, rng_for(1, "k"), link),
                 "kNNDM-CV given folds": lambda: cv_estimate(fp, yP, fk),
                 "CD/PEV theory (REML + PEV)": lambda: cd_theory_accuracy(G[:nP, :nP], G[nP:, :nP], G[nP:, nP:], yP, KernelRidge().fit(G[:nP, :nP], yP), h2=reml_h2(G[:nP, :nP], yP))}
        for name, f in steps.items():
            t, _ = timed(f, reps=2 if "kNNDM fold" in name else 3); rows.append(dict(pool_size=nP, n_target=len(t_idx), step=name, seconds=round(t, 4)))
    df = pd.DataFrame(rows); df["peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    out = ROOT / cfg["paths"]["results"] / "cost_table.csv"; df.to_csv(out, index=False); (out.parent / "cost_hardware.txt").write_text(str(hardware_report()))
    print(df.pivot(index="step", columns="pool_size", values="seconds").to_string())

if __name__ == "__main__":
    main()
