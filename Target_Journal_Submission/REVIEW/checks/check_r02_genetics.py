"""Review round 2 (quantitative geneticist): (1) is the genomic relationship matrix what the paper says it is? (rank-one pool-centred update vs
explicit centred marker matrix); (2) is the 'GBLUP' of the pipeline the ridge-regression BLUP (kernel-ridge vs primal ridge on markers)?;
(3) scenario-level leakage on the REAL datasets (target lines never in the pool except the declared condition-B lines);
(4) behaviour of the in-fold heritability estimator (HE vs REML, share of clipped values).  Usage: python check_r02_genetics.py <code_dir>"""
import sys, logging
import numpy as np, pandas as pd
from scipy.stats import spearmanr
code = sys.argv[1]; sys.path.insert(0, code)
from src.utils.config import load_config
from src.training import pipeline
from src.preprocessing.genotype import GenotypeStore
from src.preprocessing.scenarios import build_scenarios, usable_for_trait
from src.models.kernel_models import KernelRidge
cfg = load_config("full"); log = logging.getLogger("r02"); logging.basicConfig(level=logging.ERROR)
out = {}
for name in ("soynam", "rice", "wheat"):
    ds = pipeline.prepare_dataset(name, cfg, log); dc = cfg["data"][name]; store = GenotypeStore(ds.M)
    scs = build_scenarios(ds, dc, cfg["seed"]["master"]); trait = list(ds.Y.columns)[0]; y = ds.Y[trait].to_numpy(float)
    # ---- (3) leakage audit over ALL scenarios
    bad_overlap = 0; n_b = 0; b_counts = set(); target_in_pool_A_C = 0
    for sc in scs:
        pool, tgt = set(map(int, sc.pool)), set(map(int, sc.target)); ov = pool & tgt; gstr = np.asarray(ds.groups).astype(str)   # NB: group labels may be ints -> compare as str
        n_in = sum(1 for i in pool if gstr[i] == str(sc.target_group))
        if sc.condition in ("A", "C"):
            target_in_pool_A_C += len(ov); bad_overlap += int(n_in > 0)
        else: n_b += 1; b_counts.add(n_in); bad_overlap += int(len(ov) > 0)
    # ---- (1)+(2) on one representative scenario with a usable trait
    sc = next(s for s in scs if s.condition == "A" and usable_for_trait(s, y, dc) is not None)
    p_idx, t_idx = usable_for_trait(sc, y, dc); p_idx = p_idx[:600]; allidx = np.concatenate([p_idx, t_idx])
    G = store.kernel(p_idx, allidx)
    X = ds.M[allidx].astype(np.float64); c = X[: len(p_idx)].mean(0); Z = X - c; varsum = (Z[: len(p_idx)] ** 2).mean(0).sum(); Gi = (Z @ Z.T) / varsum
    kern_err = float(np.abs(G - Gi).max()); diag_mean = float(np.mean(np.diag(G)[: len(p_idx)]))
    npool = len(p_idx); ytr = y[p_idx]
    cols = np.arange(ds.M.shape[1]) if ds.M.shape[1] <= 5000 else np.sort(np.random.default_rng(0).choice(ds.M.shape[1], 3000, replace=False))   # primal ridge needs a p x p solve
    st2 = GenotypeStore(ds.M[:, cols]); G2 = st2.kernel(p_idx, allidx); K_tt, K_vt = G2[:npool, :npool], G2[npool:, :npool]
    m = KernelRidge().fit(K_tt, ytr); pred_kernel = m.predict(K_vt)
    X2 = ds.M[allidx][:, cols].astype(np.float64); Z2 = X2 - X2[:npool].mean(0); vs2 = (Z2[:npool] ** 2).mean(0).sum(); lam = m.lam
    Zp, Zv = Z2[:npool] / np.sqrt(vs2), Z2[npool:] / np.sqrt(vs2)
    beta = np.linalg.solve(Zp.T @ Zp + lam * np.eye(Zp.shape[1]), Zp.T @ (ytr - ytr.mean())); pred_primal = ytr.mean() + Zv @ beta
    out[name] = dict(n_scen=len(scs), target_lines_found_in_pool_AC=target_in_pool_A_C, scenarios_with_group_leak=bad_overlap, condB_target_lines_in_pool=sorted(b_counts),
                     max_abs_kernel_diff=kern_err, mean_diag_pool=round(diag_mean, 6), h2=round(m.h2, 3), max_abs_pred_diff_kernel_vs_primal=float(np.abs(pred_kernel - pred_primal).max()),
                     pred_corr=float(np.corrcoef(pred_kernel, pred_primal)[0, 1]))
R = pd.DataFrame(out).T; pd.set_option("display.width", 250); print(R.to_string())
raw = pd.read_csv(f"{code}/results/raw_results.csv"); h = raw[(raw.estimator == "cd_theory") & (raw.model == "gblup")][["dataset", "h2_he", "h2_reml"]].dropna()   # h2 columns are stored on the cd_theory rows
print("\nHE vs REML heritability (scenario-trait pairs, GBLUP):")
for d, g in h.groupby("dataset"):
    print(f"  {d}: n={len(g)}  Spearman(HE,REML)={spearmanr(g.h2_he, g.h2_reml)[0]:.3f}  HE at lower clip 0.05: {(g.h2_he <= 0.0501).mean():.1%}  HE at upper clip 0.95: {(g.h2_he >= 0.9499).mean():.1%}  mean HE={g.h2_he.mean():.3f} mean REML={g.h2_reml.mean():.3f}")
R.to_csv(sys.argv[2] if len(sys.argv) > 2 else "/dev/null")
