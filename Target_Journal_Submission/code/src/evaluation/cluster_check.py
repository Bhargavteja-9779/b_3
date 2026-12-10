"""Group-level re-test of the 15 pre-registered comparisons (exploratory; added after review round 1).

Cells that share a target group are not independent. For each primary comparison (kNNDM-CV versus a baseline, GBLUP) this module
estimates the intra-class correlation (ICC(1)) of the paired absolute-error differences within target groups, the resulting design effect and
effective sample size, and a group-level sign-flip permutation test on the mean paired difference per group (exact for <= 16 groups,
200,000 random sign flips otherwise), Holm-adjusted over the 15 tests."""
import itertools
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
from ..utils.config import ROOT
from ..utils.seed import rng_for

BASE = ["rcv", "iwcv", "ccv", "gcv", "cd_theory"]

def holm_adjust(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o): run = max(run, (m - r) * p[i]); adj[i] = min(1.0, run)
    return adj

def signflip_p(group_means, rng, n_mc=200000):
    gm = np.asarray(group_means, float); G = len(gm); obs = abs(gm.mean())
    if G <= 16:
        signs = np.array(list(itertools.product([-1, 1], repeat=G))); perm = np.abs((signs * gm).mean(1)); return float((perm >= obs - 1e-12).mean())
    signs = rng.choice([-1, 1], size=(n_mc, G)); perm = np.abs((signs * gm).mean(1)); return float((np.sum(perm >= obs - 1e-12) + 1) / (n_mc + 1))

def icc_design_effect(diff, groups):
    diff = np.asarray(diff, float); g = pd.Series(diff).groupby(np.asarray(groups)); k = g.size().to_numpy(); G = len(k); n = len(diff); mg = g.mean().to_numpy()
    msb = (k * (mg - diff.mean()) ** 2).sum() / (G - 1); msw = ((diff - np.repeat(mg, k)) ** 2).sum() / (n - G); k0 = (n - (k ** 2).sum() / n) / (G - 1)
    icc = max(0.0, (msb - msw) / (msb + (k0 - 1) * msw)) if (msb + (k0 - 1) * msw) > 0 else 0.0
    deff = 1 + (n / G - 1) * icc; return float(icc), float(deff), float(n / deff)

def write_cluster_check(cfg):
    res = ROOT / cfg["paths"]["results"]; C = pd.read_csv(res / "cells.csv"); C = C[C.model == "gblup"]; rows = []
    for d, g in C.groupby("dataset"):
        for b in BASE:
            if b not in g.columns or "knndm" not in g.columns: continue
            s = g[["target_group", "knndm", b, "realized"]].dropna()
            if s.target_group.nunique() < 3: continue
            ea, eb = (s.knndm - s.realized).abs().to_numpy(), (s[b] - s.realized).abs().to_numpy(); diff = ea - eb
            gm = pd.Series(diff).groupby(s.target_group.to_numpy()).mean().to_numpy()
            icc, deff, neff = icc_design_effect(diff, s.target_group.to_numpy())
            rows.append(dict(dataset=d, baseline=b, n_cells=len(diff), n_groups=len(gm), mae_knndm=ea.mean(), mae_base=eb.mean(), icc=icc, design_effect=deff, eff_n=neff,
                             p_cell=float(wilcoxon(ea, eb).pvalue) if np.any(diff != 0) else 1.0, p_group_signflip=signflip_p(gm, rng_for(cfg["seed"]["master"], "cluster_check", d, b)),
                             min_attainable_p=float(2 / 2 ** len(gm)) if len(gm) <= 16 else 0.0))
    if not rows: return None
    R = pd.DataFrame(rows); R["p_cell_holm"] = holm_adjust(R.p_cell); R["p_group_holm"] = holm_adjust(R.p_group_signflip)
    R["supported_cell"] = (R.p_cell_holm < 0.05) & ((1 - R.mae_knndm / R.mae_base) > 0.0)   # direction only; the pre-registered rule is in paired_tests.csv
    R["group_level_significant"] = (R.p_group_holm < 0.05) & (R.mae_knndm < R.mae_base)
    R.to_csv(res / "cluster_check.csv", index=False); return R
