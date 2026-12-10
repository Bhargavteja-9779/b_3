"""Sensitivity of the ground truth to the ridge penalty (added after review round 2).

For a random sample of scenario-trait pairs (condition A, replicate 0; seed derived from the master seed) the GBLUP is refitted on the whole pool with the
heritability from Haseman-Elston (pipeline default), from REML and from fixed values, and the realised correlation on the target group is compared."""
import logging
import numpy as np, pandas as pd
from ..models.kernel_models import KernelRidge, reml_h2, he_heritability
from ..preprocessing.genotype import GenotypeStore
from ..preprocessing.scenarios import build_scenarios, usable_for_trait
from ..training import pipeline
from ..utils.config import ROOT
from ..utils.seed import rng_for

TAKE = {"soynam": 60, "rice": 40, "wheat": 30}

def write_lambda_sensitivity(cfg):
    res = ROOT / cfg["paths"]["results"]; rows = []; log = logging.getLogger("lambda_check")
    for name, n_take in TAKE.items():
        dc = cfg["data"][name]
        if not dc.get("enabled", True): continue
        ds = pipeline.prepare_dataset(name, cfg, log); store = GenotypeStore(ds.M); rng = rng_for(cfg["seed"]["master"], "lambda_check", name)
        scs = [s for s in build_scenarios(ds, dc, cfg["seed"]["master"]) if s.condition == "A" and s.replicate == 0]
        pairs = [(s, t) for s in scs for t in ds.Y.columns if usable_for_trait(s, ds.Y[t].to_numpy(float), dc) is not None]
        if not pairs: continue
        for k in rng.choice(len(pairs), size=min(n_take, len(pairs)), replace=False):
            s, t = pairs[k]; y = ds.Y[t].to_numpy(float); p_idx, t_idx = usable_for_trait(s, y, dc); idx = np.concatenate([p_idx, t_idx]); G = store.kernel(p_idx, idx); n = len(p_idx)
            K, Kv = G[:n, :n], G[n:, :n]; he = he_heritability(K, y[p_idx]); rm = reml_h2(K, y[p_idx]); r = {}
            for lab, h in (("he", he), ("reml", rm), ("h005", .05), ("h02", .2), ("h05", .5), ("h08", .8), ("h095", .95)):
                r[f"r_{lab}"] = float(np.corrcoef(KernelRidge().fit(K, y[p_idx], h2=h).predict(Kv), y[t_idx])[0, 1])
            rows.append(dict(dataset=name, trait=t, target_group=s.target_group, h2_he=he, h2_reml=rm, **r))
    if not rows: return None
    D = pd.DataFrame(rows); fx = D[["r_h005", "r_h02", "r_h05", "r_h08", "r_h095"]]; D["range_fixed"] = fx.max(axis=1) - fx.min(axis=1); D.to_csv(res / "lambda_sensitivity.csv", index=False); return D
