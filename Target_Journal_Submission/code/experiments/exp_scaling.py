"""Experiment 9: how the cost of the validation estimators scales with the size of the training pool, and what it adds to the cost of the
learner being validated.  TIMING BENCHMARK ONLY: genotypes are SIMULATED (a few diverged populations, 4,287 markers) because the real
pools top out at about 1,700 lines; nothing from this script is an accuracy result and nothing here is used as evidence about accuracy.

Each pool size runs in a FRESH subprocess (single thread) so that peak resident memory is attributable to that size (the whole-process
peak in cost_table.csv is dominated by loading the data and is therefore a constant).

    python experiments/exp_scaling.py            -> results/scaling_table.csv, results/scaling_models.csv, results/scaling_summary.json
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SIZES = (500, 1000, 2000, 3000, 4000)
N_TARGET, N_MARK, K = 140, 4287, 5

WORKER = r'''
import json, resource, sys, time
sys.path.insert(0, sys.argv[1])
import numpy as np
from src.utils.device import limit_threads
limit_threads(1)
from src.preprocessing.genotype import GenotypeStore, genomic_distance
from src.models.kernel_models import KernelRidge, reml_h2
from src.validation import folds as F
from src.validation.estimators import cv_estimate, cd_theory_accuracy
from src.utils.seed import rng_for
n, n_t, m, k = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
qs = [int(q) for q in sys.argv[6].split(",")]; ncand = int(sys.argv[7])
rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
base_rss = rss()
rng = np.random.default_rng(7)
# simulated structured panel: 8 founders' frequencies diverged from an ancestral one, lines drawn from their population
pops = 8; anc = rng.uniform(0.1, 0.9, m); fr = np.clip(anc + rng.normal(0, 0.12, (pops, m)), 0.02, 0.98)
lab = rng.integers(0, pops, n + n_t)
M = (rng.random((n + n_t, m)) < fr[lab]).astype(np.float32) * 2.0
y = (M[:n] - M[:n].mean(0)) @ rng.normal(0, 1, m) / np.sqrt(m) + rng.normal(0, 1, n)
pi = np.arange(n); idx = np.arange(n + n_t)
out = []
def timed(name, f, reps):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter(); r = f(); ts.append(time.perf_counter() - t0)
    out.append(dict(pool_size=n, step=name, seconds=float(np.median(ts)), peak_rss_mb=rss())); return r
store = GenotypeStore(M)
timed("kernel + distance matrix", lambda: genomic_distance(store.kernel(pi, idx)), 2)
G = store.kernel(pi, idx); D = genomic_distance(G); Dpp, Dtp = D[:n, :n], D[n:, :n]; nn_t = F.target_nn(Dtp)
fp = lambda tr, va: KernelRidge().fit(G[np.ix_(tr, tr)], y[tr]).predict(G[np.ix_(va, tr)])
link = timed("Ward linkage", lambda: F.ward_link(Dpp), 2)
fr_ = F.random_folds(n, k, rng_for(1, "c"))
timed("one GBLUP fit (n_pool)", lambda: KernelRidge().fit(G[:n, :n], y), 2)
timed("random 5-fold CV (1 repeat)", lambda: cv_estimate(fp, y, fr_), 2)
fk = timed("kNNDM fold search", lambda: F.knndm_folds(Dpp, nn_t, k, qs, ncand, rng_for(1, "k"), link), 2)[0]
timed("kNNDM-CV given folds", lambda: cv_estimate(fp, y, fk), 2)
timed("CD/PEV theory (REML + PEV)", lambda: cd_theory_accuracy(G[:n, :n], G[n:, :n], G[n:, n:], y, KernelRidge().fit(G[:n, :n], y), h2=reml_h2(G[:n, :n], y)), 1)
for r in out: r["baseline_rss_mb"] = base_rss
print(json.dumps(out))
'''

MODELS = r'''
import json, sys, time
sys.path.insert(0, sys.argv[1])
import numpy as np
from src.utils.device import limit_threads
limit_threads(1)
from src.models.kernel_models import KernelRidge
from src.models.ml_models import LightGBMModel, MLPModel
n, m = int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(3)
X = rng.integers(0, 3, (n, m)).astype(np.float32); y = X[:, :50].sum(1) + rng.normal(0, 2, n)
Xc = X - X.mean(0); K = Xc @ Xc.T; K = K / np.mean(np.diag(K))
rows = []
def t(name, f):
    t0 = time.perf_counter(); f(); rows.append(dict(model=name, pool_size=n, n_markers=m, seconds=time.perf_counter() - t0))
t("GBLUP (kernel ridge, HE h2)", lambda: KernelRidge().fit(K, y))
t("RKHS (Gaussian kernel ridge)", lambda: KernelRidge().fit(np.exp(-(np.maximum(np.diag(K)[:, None] + np.diag(K)[None, :] - 2 * K, 0)) / 2.0), y))
t("LightGBM (150 trees)", lambda: LightGBMModel().fit(X, y))
t("MLP (64 hidden, early stopping)", lambda: MLPModel().fit(X, y))
print(json.dumps(rows))
'''

def main():
    import numpy as np, pandas as pd
    sys.path.insert(0, str(ROOT))
    from src.utils.config import load_config
    from src.utils.device import hardware_report
    cfg = load_config("full"); qs = ",".join(str(q) for q in cfg["estimators"]["knndm_qs"]); ncand = cfg["estimators"]["knndm_candidates"]
    rows = []
    for n in SIZES:
        r = subprocess.run([sys.executable, "-I", "-c", WORKER, str(ROOT), str(n), str(N_TARGET), str(N_MARK), str(K), qs, str(ncand)], capture_output=True, text=True)
        if r.returncode != 0: raise SystemExit(r.stderr[-2000:])
        rows += json.loads(r.stdout.strip().splitlines()[-1]); print("pool", n, "done", flush=True)
    df = pd.DataFrame(rows); out = ROOT / cfg["paths"]["results"]
    df["delta_rss_mb"] = (df.peak_rss_mb - df.baseline_rss_mb).round(1); df["seconds"] = df.seconds.round(4)
    df.to_csv(out / "scaling_table.csv", index=False)
    mrows = []
    for n in (1000,):
        r = subprocess.run([sys.executable, "-I", "-c", MODELS, str(ROOT), str(n), str(N_MARK)], capture_output=True, text=True)
        if r.returncode != 0: raise SystemExit(r.stderr[-2000:])
        mrows += json.loads(r.stdout.strip().splitlines()[-1])
    mdf = pd.DataFrame(mrows); mdf["seconds"] = mdf.seconds.round(3); mdf.to_csv(out / "scaling_models.csv", index=False)
    summ = {"hardware": hardware_report(), "sizes": list(SIZES), "n_markers": N_MARK, "k": K, "n_candidates": ncand, "qs": qs, "exponent": {}}
    for step, g in df.groupby("step"):
        g = g.sort_values("pool_size"); sl = np.polyfit(np.log(g.pool_size), np.log(g.seconds), 1)[0]; summ["exponent"][step] = round(float(sl), 2)
    (out / "scaling_summary.json").write_text(json.dumps(summ, indent=1, default=str))
    print(df.pivot(index="step", columns="pool_size", values="seconds").to_string()); print(df.groupby("pool_size").delta_rss_mb.max().to_string())
    print(mdf.to_string()); print(summ["exponent"])

if __name__ == "__main__":
    main()
