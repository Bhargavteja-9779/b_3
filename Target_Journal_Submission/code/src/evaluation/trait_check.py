"""Per-trait breakdown of estimator error (added after review round 8; exploratory, descriptive).

Reads results/cells.csv (GBLUP rows), writes results/trait_breakdown.csv and results/tokens_trait.json (numbers quoted in the manuscript)."""
import json
import numpy as np, pandas as pd
from ..utils.config import ROOT

EST = ["rcv", "iwcv", "ccv", "gcv", "cd_theory", "knndm", "rli_lin", "null_mean"]

def write_trait_breakdown(cfg):
    res = ROOT / cfg["paths"]["results"]
    c = pd.read_csv(res / "cells.csv"); c = c[c.model == "gblup"]; rows = []
    for (d, t), g in c.groupby(["dataset", "trait"]):
        r = {"dataset": d, "trait": t, "n_cells": len(g), "n_groups": g.target_group.nunique(), "mean_realised": g.realized.mean()}
        for e in EST:
            err = (g[e] - g.realized).dropna(); r[f"bias_{e}"] = err.mean() if len(err) else np.nan; r[f"mae_{e}"] = err.abs().mean() if len(err) else np.nan
        rows.append(r)
    B = pd.DataFrame(rows); B.to_csv(res / "trait_breakdown.csv", index=False)
    tok = {}
    for d, g in B.groupby("dataset"):
        tok[f"trt.{d}.n_traits"] = int(len(g)); tok[f"trt.{d}.rcv_pos_bias"] = int((g.bias_rcv > 0).sum())
        for e in ("rcv", "iwcv", "ccv", "gcv", "cd_theory", "null_mean"):
            tok[f"trt.{d}.knndm_lt.{e}"] = int((g.mae_knndm < g[f"mae_{e}"]).sum())
        if len(g) >= 3:
            tok[f"trt.{d}.rho_real_bias"] = float(g.mean_realised.rank().corr(g.bias_rcv.rank()))
        tok[f"trt.{d}.bias_min"] = float(g.bias_rcv.min()); tok[f"trt.{d}.bias_max"] = float(g.bias_rcv.max())
    for _, r in B[B.dataset == "soynam"].iterrows():
        for k, v in (("n", r.n_cells), ("real", r.mean_realised), ("rcv_b", r.bias_rcv), ("knndm_b", r.bias_knndm), ("rcv_mae", r.mae_rcv), ("knndm_mae", r.mae_knndm), ("gcv_mae", r.mae_gcv), ("null_mae", r.mae_null_mean)):
            tok[f"trt.soynam.{r.trait}.{k}"] = float(v)
    (res / "tokens_trait.json").write_text(json.dumps(tok, indent=1))
    return B
