"""Exp 10 (post hoc, added after reviewer 8): are the comparisons of kNNDM-CV with two of the baselines artefacts of ONE implementation choice?
(a) Importance-weighted CV.
The main study used a histogram density ratio of the nearest-neighbour distance (8 bins, clipped at 10) with no tuning. Here the IW-CV estimate is
recomputed on the pre-declared sensitivity subset (GBLUP, replicate 0, same scenarios as Exp 6) with
  iw_b4, iw_b16      4 or 16 histogram bins
  iw_clip3, iw_noclip weights clipped at 3 or not clipped (cap 1e6)
  iw_clf_pc          covariate-shift weights from an L2-regularised logistic classifier (target versus pool) on the first 10 principal coordinates of the
                     genomic relationship matrix of pool + target lines (no phenotype of the target is used; the classifier is the usual way to estimate a density ratio)
(b) CD/PEV theory.  In the main study the expected accuracy was computed with the REML heritability, whereas the realised accuracy it is compared with comes from a GBLUP
whose ridge penalty uses the in-fold Haseman-Elston heritability (the model that is evaluated).  The theory therefore described a slightly different (REML-penalised) model than the
one deployed.  Here the CD/PEV expectation is recomputed with the Haseman-Elston heritability of the evaluated model (cd_he), and, as a fully REML-consistent set, random CV,
kNNDM-CV and the realised accuracy are recomputed with REML penalties (rcv_reml, knndm_reml, realized_reml; cd_reml is the main-study value).
No variant was chosen using the outcome: all are reported. Output: results/baseline_sensitivity_raw.csv, results/baseline_sensitivity_table.csv."""
import copy, hashlib, json, multiprocessing as mp, pathlib, time
import numpy as np, pandas as pd
from ..preprocessing.genotype import GenotypeStore
from ..preprocessing.scenarios import build_scenarios, usable_for_trait
from ..utils.config import ROOT
from ..utils.logging_utils import get_logger
from ..validation import folds as F
from ..models.kernel_models import KernelRidge, reml_h2
from ..validation.estimators import cd_theory_accuracy, cv_estimate, iw_cv_estimate, pearson, repeated_random_cv
from . import runner, pipeline
from .sensitivity import _gblup_fp

VARIANTS = {"iw_main": dict(), "iw_b4": dict(n_bins=4), "iw_b16": dict(n_bins=16), "iw_clip3": dict(clip=3.0), "iw_noclip": dict(clip=1e6)}

def ridge_logistic(X, t, lam=1.0, iters=50):
    """L2-regularised logistic regression by Newton steps (intercept unpenalised)."""
    n, p = X.shape; A = np.hstack([np.ones((n, 1)), X]); w = np.zeros(p + 1); R = lam * np.eye(p + 1); R[0, 0] = 0
    for _ in range(iters):
        z = np.clip(A @ w, -30, 30); mu = 1 / (1 + np.exp(-z)); g = A.T @ (mu - t) + R @ w
        H = A.T @ (A * (mu * (1 - mu))[:, None]) + R + 1e-9 * np.eye(p + 1); step = np.linalg.solve(H, g); w -= step
        if np.abs(step).max() < 1e-8: break
    return 1 / (1 + np.exp(-np.clip(A @ w, -30, 30)))

def classifier_weights(G, nP, n_pc=10, clip=10.0):
    ev, U = np.linalg.eigh(G); idx = np.argsort(ev)[::-1][:n_pc]; X = U[:, idx] * np.sqrt(np.maximum(ev[idx], 0))
    X = (X - X.mean(0)) / (X.std(0) + 1e-12); t = np.r_[np.zeros(nP), np.ones(len(G) - nP)]
    p = ridge_logistic(X, t); odds = p[:nP] / np.maximum(1 - p[:nP], 1e-9) * (nP / (len(G) - nP))
    return np.minimum(odds, clip)

def iw_scenario(args):
    sc, traits, cfg = args; master = cfg["seed"]["master"]; ds = runner._G["ds"]
    cache = pathlib.Path(cfg["paths"]["bs_cache"]); cache.mkdir(parents=True, exist_ok=True)
    f = cache / (hashlib.sha1(sc.key.encode()).hexdigest()[:16] + ".json")
    if f.exists(): return json.loads(f.read_text())
    rows = []; cfg_main = copy.deepcopy(cfg); cfg_main["estimators"]["ablations"] = False
    for trait in traits:
        y_full = ds.Y[trait].to_numpy(float); u = usable_for_trait(sc, y_full, cfg["data"][sc.dataset])
        if u is None: continue
        p_idx, t_idx = u; nP = len(p_idx); base = dict(scenario=sc.key, dataset=sc.dataset, target_group=sc.target_group, condition=sc.condition, trait=trait)
        S = runner._structure(sc, p_idx, t_idx, cfg_main, master); G = S["G"]; fl = S["folds"]
        y_all = np.concatenate([y_full[p_idx], y_full[t_idx]]); yP = y_all[:nP]; fp = _gblup_fp(G, y_all)
        realized = pearson(fp(np.arange(nP), np.arange(nP, nP + len(t_idx))), y_all[nP:])
        r0, oofs = repeated_random_cv(fp, yP, fl["rcv"]); nn_list = [F.nn_dist_cv(S["Dpp"], f_) for f_ in fl["rcv"]]
        row = dict(base, realized=realized, rcv=r0, knndm=cv_estimate(fp, yP, fl["knndm"])[0])
        for name, kw in VARIANTS.items(): row[name] = iw_cv_estimate(yP, fl["rcv"], oofs, nn_list, S["nn_t"], **kw)
        Kpp, Ktp, Ktt = G[:nP, :nP], G[nP:, :nP], G[nP:, nP:]; m_he = KernelRidge().fit(Kpp, yP); h2r = reml_h2(Kpp, yP)
        row["cd_reml"] = cd_theory_accuracy(Kpp, Ktp, Ktt, yP, m_he, h2=h2r)             # main-study definition
        row["cd_he"] = cd_theory_accuracy(Kpp, Ktp, Ktt, yP, m_he, h2=float(m_he.h2))     # theory for the model that is evaluated
        row["h2_he"], row["h2_reml"] = float(m_he.h2), float(h2r)
        fp_r = _gblup_fp(G, y_all, reml=True)
        row["realized_reml"] = pearson(KernelRidge().fit(Kpp, yP, h2=h2r).predict(Ktp), y_all[nP:])
        row["rcv_reml"] = repeated_random_cv(fp_r, yP, fl["rcv"])[0]; row["knndm_reml"] = cv_estimate(fp_r, yP, fl["knndm"])[0]
        row["iw_clf_pc"] = iw_cv_estimate(yP, fl["rcv"], oofs, nn_list, S["nn_t"], line_weights=classifier_weights(G, nP))
        rows.append(row)
    out = dict(rows=rows); f.write_text(json.dumps(out, default=float)); return out

def run_baseline_sensitivity(cfg):
    res = ROOT / cfg["paths"]["results"]; log = get_logger("base_sens", str(ROOT / cfg["paths"]["logs"] / "baseline_sensitivity.log"))
    cfg = copy.deepcopy(cfg); cfg["paths"]["bs_cache"] = cfg["paths"]["results"] + "/baseline_sensitivity_cache"; sub = cfg["sensitivity"]; allrows = []
    ctx = mp.get_context("fork")
    for name in ["soynam", "rice", "wheat"]:
        s = sub.get(name)
        if not s: continue
        dc = copy.deepcopy(cfg["data"][name]); ds = pipeline.prepare_dataset(name, cfg, log); store = GenotypeStore(ds.M)
        scs = [x for x in build_scenarios(ds, dc, cfg["seed"]["master"], groups_subset=dc.get("only_targets"))
               if x.replicate == 0 and x.condition in s["conditions"] and (s["targets"] == "all" or x.target_group in [str(t) for t in s["targets"]])]
        traits = pipeline.traits_for(ds, dc); traits = traits[:3] if s["traits"] == "first3" else list(s["traits"])
        log.info(f"{name}: {len(scs)} scenarios x {len(traits)} traits"); t0 = time.time()
        with ctx.Pool(cfg["runtime"]["workers"], initializer=runner.init_worker, initargs=(store, ds, cfg)) as pool:
            for i, out in enumerate(pool.imap_unordered(iw_scenario, [(x, traits, cfg) for x in scs]), 1):
                allrows += out["rows"]
                if i % 10 == 0 or i == len(scs): log.info(f"{name}: {i}/{len(scs)} ({time.time()-t0:.0f}s)")
    df = pd.DataFrame(allrows); df.to_csv(res / "baseline_sensitivity_raw.csv", index=False); return df

TRUTH = {"cd_reml": "realized", "cd_he": "realized", "rcv_reml": "realized_reml", "knndm_reml": "realized_reml", "cd_reml_vs_reml": "realized_reml"}

def summarize_baseline_sensitivity(res_dir):
    df = pd.read_csv(pathlib.Path(res_dir) / "baseline_sensitivity_raw.csv"); df["cd_reml_vs_reml"] = df.cd_reml; out = []
    est = ["rcv", "knndm"] + list(VARIANTS) + ["iw_clf_pc", "cd_reml", "cd_he", "rcv_reml", "knndm_reml", "cd_reml_vs_reml"]
    for d, g in df.groupby("dataset"):
        for e in est:
            tr = TRUTH.get(e, "realized"); kn = "knndm_reml" if tr == "realized_reml" else "knndm"
            err = g[e] - g[tr]; ek = (g[kn] - g[tr]).abs(); ok = err.notna() & ek.notna()
            out.append(dict(dataset=d, estimator=e, truth=tr, n=int(err.notna().sum()), bias=err.mean(), mae=err.abs().mean(),
                            share_lower_error_than_knndm=float((err.abs()[ok] < ek[ok]).mean()) if e not in ("knndm", "knndm_reml") else np.nan))
    t = pd.DataFrame(out); t.to_csv(pathlib.Path(res_dir) / "baseline_sensitivity_table.csv", index=False); return t
