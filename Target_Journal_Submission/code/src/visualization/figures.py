"""All figures are drawn from files in results/ (no hard-coded numbers). 300 dpi PNG + vector PDF; widths 85 mm (single) / 180 mm (double column)."""
import pathlib, warnings
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from ..utils.config import ROOT

MM = 1 / 25.4
DS_COL = {"soynam": "#257de0", "rice": "#f47230", "wheat": "#00b894"}       # categorical slots 1-3 (validated all-pairs set)
DS_LAB = {"soynam": "SoyNAM", "rice": "Rice diversity", "wheat": "CIMMYT wheat"}
HILITE, GREY, INK, MUTE = "#257de0", "#8a8f98", "#191919", "#666666"
LAB = {"rcv": "Random CV", "iwcv": "Importance-weighted CV", "ccv": "Cluster CV", "gcv": "Leave-group-out CV", "cd_theory": "CD/PEV theory",
       "knndm": "kNNDM-CV (proposed)", "rcv_wc": "Random CV, within-cluster r", "ccv_wc": "Cluster CV, within-cluster r", "knndm_wc": "kNNDM-CV, within-cluster r",
       "null_mean": "Null: mean of other groups", "knndm_rand": "kNNDM, random assignment", "knndm_q20": "kNNDM, fixed q = 20", "knndm_pc": "kNNDM, PC distance",
       "knndm_pseudo": "kNNDM, pseudo-target", "knndm_t10": "kNNDM, 10% of targets", "knndm_t50": "kNNDM, 50% of targets"}
PRIMARY = ["rcv", "iwcv", "cd_theory", "ccv", "gcv", "knndm"]

def _font():
    from matplotlib import font_manager
    have = {f.name for f in font_manager.fontManager.ttflist}
    return next((f for f in ("Arial", "Liberation Sans", "Helvetica", "DejaVu Sans") if f in have), "sans-serif")

def _style():
    import logging; logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    plt.rcParams.update({"font.family": _font(), "font.size": 7, "axes.labelsize": 7, "axes.titlesize": 7.5,
                         "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.fontsize": 6.5, "axes.linewidth": 0.6, "axes.edgecolor": MUTE,
                         "xtick.color": MUTE, "ytick.color": MUTE, "axes.labelcolor": INK, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.5, "axes.axisbelow": True, "pdf.fonttype": 42, "savefig.dpi": 300})

def _save(fig, outdir, name):
    outdir.mkdir(parents=True, exist_ok=True)
    fig.savefig(outdir / f"{name}.png", dpi=300, bbox_inches="tight", pad_inches=0.03); fig.savefig(outdir / f"{name}.pdf", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)

def _ci(x):
    import ast
    return ast.literal_eval(x) if isinstance(x, str) else x

def fig_scatter(C, out):
    """Fig 1: estimate vs realised deployment accuracy (GBLUP), one panel per validation estimator."""
    g = C[C.model == "gblup"]; fig, axs = plt.subplots(2, 3, figsize=(180 * MM, 112 * MM), sharex=True, sharey=True)
    lim = (-0.35, 1.0)
    for ax, e in zip(axs.ravel(), PRIMARY):
        ax.plot(lim, lim, color=MUTE, lw=0.7, ls="--", zorder=1)
        for d, gd in g.groupby("dataset"):
            ax.scatter(gd[e], gd.realized, s=7, color=DS_COL[d], alpha=0.65, lw=0, label=DS_LAB[d], zorder=2)
        err = (g[e] - g.realized).dropna()
        ax.set_title(LAB[e], loc="left", color=HILITE if e == "knndm" else INK, fontweight="bold" if e == "knndm" else "normal")
        ax.text(0.97, 0.04, f"MAE {err.abs().mean():.2f}\nbias {err.mean():+.2f}", transform=ax.transAxes, ha="right", va="bottom", fontsize=6.5, color=INK)
        ax.set_xlim(lim); ax.set_ylim(lim)
    for ax in axs[1]: ax.set_xlabel("Estimated accuracy (Pearson r)")
    for ax in axs[:, 0]: ax.set_ylabel("Realised accuracy on\nheld-out deployment group")
    h, l = axs[0, 0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.05), markerscale=1.4)
    fig.tight_layout(); _save(fig, out, "fig1_estimate_vs_realised")

def fig_signed(E, out, fname="fig2_signed_error", title_note=""):
    """Fig 2: mean signed error (estimate - realised) with cluster-bootstrap 95% CI, per dataset."""
    ds = [d for d in ["soynam", "rice", "wheat"] if d in E.dataset.unique()]
    fig, axs = plt.subplots(1, len(ds), figsize=(180 * MM, 62 * MM), sharey=True)
    axs = np.atleast_1d(axs); order = PRIMARY[::-1]
    for ax, d in zip(axs, ds):
        sub = E[E.dataset == d].set_index("estimator")
        for i, e in enumerate(order):
            if e not in sub.index: continue
            r = sub.loc[e]; c = HILITE if e == "knndm" else GREY
            ax.plot([r.ci_lo, r.ci_hi], [i, i], color=c, lw=1.4, solid_capstyle="round"); ax.scatter([r.mean_signed_error], [i], s=22, color=c, zorder=3, edgecolor="white", lw=0.8)
        ax.axvline(0, color=INK, lw=0.7); ax.set_yticks(range(len(order))); ax.set_yticklabels([LAB[e] for e in order])
        ax.set_title(DS_LAB[d], loc="left"); ax.set_xlabel("Estimate − realised accuracy"); ax.grid(axis="y", visible=False)
        if sub.n.notna().any(): ax.text(0.99, 0.02, f"n = {int(sub.n.iloc[0])} cells", transform=ax.transAxes, ha="right", fontsize=6, color=MUTE)
    fig.text(0.0, -0.04, "Dots: mean signed error; bars: 95% cluster-bootstrap CI over target groups. Positive = optimistic.", fontsize=6.3, color=MUTE)
    fig.tight_layout(); _save(fig, out, fname)

def fig_mae(T, out):
    """Fig 3: MAE with CI per estimator, GBLUP, per dataset (primary + null baseline + secondary within-cluster estimators)."""
    T = T[T.model == "gblup"].copy(); ds = [d for d in ["soynam", "rice", "wheat"] if d in T.dataset.unique()]
    order = ["null_mean", "gcv", "ccv", "knndm", "iwcv", "cd_theory", "rcv"]; order = order[::-1]
    fig, axs = plt.subplots(1, len(ds), figsize=(180 * MM, 60 * MM), sharey=True); axs = np.atleast_1d(axs)
    for ax, d in zip(axs, ds):
        sub = T[T.dataset == d].set_index("estimator")
        for i, e in enumerate(order):
            if e not in sub.index: continue
            r = sub.loc[e]; ci = _ci(r.mae_ci) if not (isinstance(r.mae_ci, float) and np.isnan(r.mae_ci)) else [np.nan, np.nan]
            c = HILITE if e == "knndm" else (INK if e == "null_mean" else GREY)
            ax.plot(ci, [i, i], color=c, lw=1.4, solid_capstyle="round"); ax.scatter([r.mae], [i], s=22, color=c, zorder=3, edgecolor="white", lw=0.8)
        ax.set_yticks(range(len(order))); ax.set_yticklabels([LAB[e] for e in order]); ax.set_title(DS_LAB[d], loc="left")
        ax.set_xlabel("Mean absolute error of accuracy estimate"); ax.set_xlim(left=0); ax.grid(axis="y", visible=False)
    fig.tight_layout(); _save(fig, out, "fig3_mae")

def fig_gap(w, diag, out):
    """Fig 4: relatedness-gap diagnostic W (CV-vs-target nearest-neighbour distance mismatch) vs optimism."""
    d = diag[(diag.status == "ok")] if "status" in diag.columns else diag
    g = w[w.model == "gblup"]; schemes = ["rcv", "ccv", "gcv", "knndm"]
    fig, axs = plt.subplots(1, 4, figsize=(180 * MM, 52 * MM), sharey=True)
    for ax, s in zip(axs, schemes):
        x = d[d.scheme == s][["scenario", "trait", "W"]]; y = g[["scenario", "trait", "dataset", "realized", s]].dropna()
        z = x.merge(y, on=["scenario", "trait"]); z["opt"] = z[s] - z.realized
        for ds_, gd in z.groupby("dataset"): ax.scatter(gd.W, gd.opt, s=4, color=DS_COL[ds_], alpha=0.45, lw=0)
        ax.axhline(0, color=INK, lw=0.6)
        if len(z) > 8: ax.text(0.97, 0.95, f"Spearman ρ = {spearmanr(z.W, z.opt)[0]:.2f}\nn = {len(z)}", transform=ax.transAxes, ha="right", va="top", fontsize=6.3)
        ax.set_title(LAB[s], loc="left", color=HILITE if s == "knndm" else INK); ax.set_xlabel("W (CV vs deployment NN-distance)")
    axs[0].set_ylabel("Estimate − realised")
    fig.tight_layout(); _save(fig, out, "fig4_relatedness_gap")

def fig_ablation(A, out):
    ds = [d for d in ["soynam", "rice", "wheat"] if d in A.dataset.unique()]; order = ["rcv", "knndm_rand", "knndm_pc", "knndm_q20", "knndm_pseudo", "knndm_t10", "knndm_t50", "knndm"][::-1]
    fig, ax = plt.subplots(figsize=(100 * MM, 62 * MM))
    for j, d in enumerate(ds):
        sub = A[A.dataset == d].set_index("estimator")
        for i, e in enumerate(order):
            if e in sub.index: ax.scatter(sub.loc[e, "mae"], i + (j - 1) * 0.18, s=18, color=DS_COL[d], zorder=3, edgecolor="white", lw=0.6, label=DS_LAB[d] if i == 0 else None)
    ax.set_yticks(range(len(order))); ax.set_yticklabels([LAB[e] for e in order]); ax.set_xlabel("MAE of accuracy estimate (replicate 0)"); ax.set_xlim(left=0); ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, loc="lower right"); fig.tight_layout(); _save(fig, out, "fig5_ablation")

def fig_condition(C, out):
    g = C[(C.model == "gblup") & (C.dataset == "soynam")]
    if g.empty: return
    ests = ["rcv", "ccv", "gcv", "knndm"]; conds = sorted(g.condition.unique())
    fig, axs = plt.subplots(1, len(conds), figsize=(180 * MM, 55 * MM), sharey=True); axs = np.atleast_1d(axs)
    names = {"A": "A: 12 related-by-NAM families, no target lines", "B": "B: as A + 30 target-family lines in pool", "C": "C: 4 families, no target lines"}
    for ax, c in zip(axs, conds):
        gc = g[g.condition == c]
        data = [(gc[e] - gc.realized).dropna().to_numpy() for e in ests]
        bp = ax.boxplot(data, vert=True, widths=0.55, patch_artist=True, showfliers=False, medianprops=dict(color=INK, lw=0.9), boxprops=dict(lw=0.6), whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6))
        for p, e in zip(bp["boxes"], ests): p.set_facecolor(HILITE if e == "knndm" else "#d9dce1"); p.set_alpha(0.9)
        ax.axhline(0, color=INK, lw=0.6); ax.set_xticks(range(1, len(ests) + 1)); ax.set_xticklabels(["Random", "Cluster", "Group", "kNNDM"]); ax.set_title(names.get(c, c), loc="left", fontsize=6.3); ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("Estimate − realised (SoyNAM, GBLUP)"); fig.tight_layout(); _save(fig, out, "fig6_soynam_conditions")

def fig_models(M, out):
    if M is None or M.empty: return
    s = M.groupby("estimator").agg(tau=("kendall_tau", "mean"), regret=("regret", "mean"), n=("regret", "size")).reset_index()
    order = [e for e in ["rcv", "iwcv", "ccv", "gcv", "knndm", "rcv_wc", "knndm_wc"] if e in s.estimator.values]
    s = s.set_index("estimator").loc[order]; fig, axs = plt.subplots(1, 2, figsize=(120 * MM, 52 * MM), sharey=True)
    cols = [HILITE if e == "knndm" else GREY for e in order]
    axs[0].barh(range(len(order)), s.tau, color=cols, height=0.55); axs[0].set_xlabel("Mean Kendall τ (model ranking vs realised)"); axs[0].axvline(0, color=INK, lw=0.6)
    axs[1].barh(range(len(order)), s.regret, color=cols, height=0.55); axs[1].set_xlabel("Mean regret of selected model (r)")
    axs[0].set_yticks(range(len(order))); axs[0].set_yticklabels([LAB[e] for e in order]); [a.grid(axis="y", visible=False) for a in axs]
    fig.tight_layout(); _save(fig, out, "fig7_model_selection")

def make_all_figures(cfg):
    _style(); res = ROOT / cfg["paths"]["results"]; out = ROOT / cfg["paths"]["figures"]; warnings.filterwarnings("ignore")
    C = pd.read_csv(res / "cells.csv"); w = pd.read_csv(res / "wide_results.csv"); diag = pd.read_csv(res / "diagnostics.csv")
    T = pd.read_csv(res / "estimator_error_table.csv"); E = pd.read_csv(res / "signed_error_tests.csv"); A = pd.read_csv(res / "ablation_table.csv")
    fig_scatter(C, out); fig_signed(E, out); fig_mae(T, out); fig_gap(w, diag, out); fig_ablation(A, out); fig_condition(C, out)
    ms = res / "model_selection.csv"
    if ms.exists() and ms.stat().st_size > 5: fig_models(pd.read_csv(ms), out)
