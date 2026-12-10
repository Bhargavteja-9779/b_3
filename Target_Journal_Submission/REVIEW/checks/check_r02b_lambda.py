"""Review round 2b: how much does the realised GBLUP accuracy (the ground truth) depend on the heritability used to set the ridge penalty?
For a random sample of scenario-trait pairs (declared seed), refit GBLUP on the whole pool with h2 = HE (pipeline default), REML, and fixed values,
and compare the realised correlation.  Also tabulates HE and REML heritability per trait.  Usage: python check_r02b_lambda.py <code_dir> <out_csv>"""
import sys, logging
import numpy as np, pandas as pd
code = sys.argv[1]; sys.path.insert(0, code)
from src.utils.config import load_config
from src.training import pipeline
from src.preprocessing.genotype import GenotypeStore
from src.preprocessing.scenarios import build_scenarios, usable_for_trait
from src.models.kernel_models import KernelRidge, reml_h2, he_heritability
cfg = load_config("full"); logging.basicConfig(level=logging.ERROR); rng = np.random.default_rng(424242); rows = []
for name, n_take in (("soynam", 60), ("rice", 40), ("wheat", 30)):
    ds = pipeline.prepare_dataset(name, cfg, logging.getLogger("x")); dc = cfg["data"][name]; store = GenotypeStore(ds.M); scs = [s for s in build_scenarios(ds, dc, cfg["seed"]["master"]) if s.condition == "A" and s.replicate == 0]
    pairs = [(s, t) for s in scs for t in ds.Y.columns if usable_for_trait(s, ds.Y[t].to_numpy(float), dc) is not None]
    for k in rng.choice(len(pairs), size=min(n_take, len(pairs)), replace=False):
        s, t = pairs[k]; y = ds.Y[t].to_numpy(float); p_idx, t_idx = usable_for_trait(s, y, dc); idx = np.concatenate([p_idx, t_idx]); G = store.kernel(p_idx, idx); n = len(p_idx)
        K, Kv = G[:n, :n], G[n:, :n]; he = he_heritability(K, y[p_idx]); rm = reml_h2(K, y[p_idx])
        r = {}
        for lab, h in (("HE", he), ("REML", rm), ("h2=0.05", .05), ("h2=0.2", .2), ("h2=0.5", .5), ("h2=0.8", .8), ("h2=0.95", .95)):
            pred = KernelRidge().fit(K, y[p_idx], h2=h).predict(Kv); r[lab] = float(np.corrcoef(pred, y[t_idx])[0, 1])
        rows.append(dict(dataset=name, trait=t, target=s.target_group, h2_he=he, h2_reml=rm, **{f"r_{k_}": v for k_, v in r.items()}))
D = pd.DataFrame(rows); D.to_csv(sys.argv[2], index=False); pd.set_option("display.width", 250)
cols = [c for c in D.columns if c.startswith("r_")]
print("mean realised r by heritability setting:\n", D.groupby("dataset")[cols].mean().round(3).to_string())
print("\nmean |r(HE) - r(REML)|:", D.assign(d=(D.r_HE - D.r_REML).abs()).groupby("dataset").d.mean().round(3).to_dict())
fx = D[["r_h2=0.05", "r_h2=0.2", "r_h2=0.5", "r_h2=0.8", "r_h2=0.95"]]; D["range_fixed"] = fx.max(axis=1) - fx.min(axis=1)
print("mean range of realised r across the five fixed h2 values:", D.groupby("dataset").range_fixed.mean().round(3).to_dict())
print("\nper-trait mean HE / REML heritability (SoyNAM):\n", D[D.dataset == "soynam"].groupby("trait")[["h2_he", "h2_reml"]].mean().round(3).to_string())
