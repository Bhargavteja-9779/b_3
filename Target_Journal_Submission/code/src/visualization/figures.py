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
       "rli_lin": "Relatedness ladder (RLI)", "rli_iso": "Relatedness ladder, isotonic", "knndm_pseudo": "kNNDM, pseudo-target", "knndm_t10": "kNNDM, 10% of targets", "knndm_t50": "kNNDM, 50% of targets"}
PRIMARY = ["rcv", "iwcv", "cd_theory", "ccv", "gcv", "knndm"]

def _font():
    from matplotlib import font_manager
    have = {f.name for f in font_manager.fontManager.ttflist}
    return next((f for f in ("Arial", "Liberation Sans", "Helvetica", "DejaVu Sans") if f in have), "sans-serif")

def _style():
    import logging; logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    plt.rcParams.update({"font.family": _font(), "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8.5,
                         "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "axes.linewidth": 0.6, "axes.edgecolor": MUTE,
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
        ax.text(0.97, 0.04, f"MAE {err.abs().mean():.2f}\nbias {err.mean():+.2f}", transform=ax.transAxes, ha="right", va="bottom", fontsize=8, color=INK, bbox=dict(fc="white", ec="none", alpha=0.75, pad=1.2))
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
        nn = f" (n = {int(sub.n.iloc[0])} cells)" if sub.n.notna().any() else ""
        ax.set_title(DS_LAB[d] + nn, loc="left"); ax.set_xlabel("Estimate − realised accuracy"); ax.grid(axis="y", visible=False)
    fig.text(0.0, -0.04, "Dots: mean signed error; bars: 95% cluster-bootstrap CI over target groups. Positive = optimistic.", fontsize=8, color=MUTE)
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
        ax.set_xlabel("MAE of accuracy estimate"); ax.set_xlim(left=0); ax.grid(axis="y", visible=False)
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
        if len(z) > 8: ax.text(0.97, 0.95, f"Spearman ρ = {spearmanr(z.W, z.opt)[0]:.2f}\nn = {len(z)}", transform=ax.transAxes, ha="right", va="top", fontsize=8)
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
    fig.tight_layout(rect=(0, 0.07, 1, 1)); h, l = ax.get_legend_handles_labels(); fig.legend(h, l, frameon=False, loc="lower center", ncol=3, fontsize=8); _save(fig, out, "fig5_ablation")

def fig_condition(C, out):
    g = C[(C.model == "gblup") & (C.dataset == "soynam")]
    if g.empty: return
    ests = ["rcv", "ccv", "gcv", "knndm"]; conds = sorted(g.condition.unique())
    fig, axs = plt.subplots(1, len(conds), figsize=(180 * MM, 55 * MM), sharey=True); axs = np.atleast_1d(axs)
    names = {"A": "A: pool of 12 other families", "B": "B: A + 30 lines of the target family", "C": "C: pool of 4 other families"}
    for ax, c in zip(axs, conds):
        gc = g[g.condition == c]
        data = [(gc[e] - gc.realized).dropna().to_numpy() for e in ests]
        bp = ax.boxplot(data, vert=True, widths=0.55, patch_artist=True, showfliers=False, medianprops=dict(color=INK, lw=0.9), boxprops=dict(lw=0.6), whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6))
        for p, e in zip(bp["boxes"], ests): p.set_facecolor(HILITE if e == "knndm" else "#d9dce1"); p.set_alpha(0.9)
        ax.axhline(0, color=INK, lw=0.6); ax.set_xticks(range(1, len(ests) + 1)); ax.set_xticklabels(["Random", "Cluster", "Group", "kNNDM"]); ax.set_title(names.get(c, c), loc="left", fontsize=8); ax.grid(axis="x", visible=False)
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

def fig_ladder(w, ladder_raw, out):
    """Fig 8: worked examples of the relatedness ladder (pre-declared rule: lexicographically first condition-A replicate-0 scenario of each dataset, its first trait)."""
    g = w[(w.model == "gblup") & (w.condition == "A") & (w.replicate == 0)].dropna(subset=["rli_lin"]); ds = [d for d in ["soynam", "rice", "wheat"] if d in g.dataset.unique()]
    if not ds: return
    fig, axs = plt.subplots(1, len(ds), figsize=(180 * MM, 58 * MM), sharey=True); axs = np.atleast_1d(axs)
    for ax, d in zip(axs, ds):
        gd = g[g.dataset == d].sort_values(["scenario", "trait"]).iloc[0]; L = ladder_raw[(ladder_raw.scenario == gd.scenario) & (ladder_raw.trait == gd.trait)].sort_values("u")
        ax.scatter(L.u, L.r, s=14, color=GREY, zorder=2); 
        for _, r in L.iterrows():
            if r.design in ("rand", "group"): ax.annotate(r.design, (r.u, r.r), textcoords="offset points", xytext=(3, 3), fontsize=8, color=MUTE)
        xs = np.linspace(min(L.u.min(), gd.u_target) * 0.95, max(L.u.max(), gd.u_target) * 1.05, 20); ax.plot(xs, gd.intercept_ + gd.slope * xs if "intercept_" in gd else np.nan, color=HILITE, lw=1)
        ax.axvline(gd.u_target, color=INK, lw=0.6, ls=":"); ax.scatter([gd.u_target], [gd.realized], marker="D", s=22, color=INK, zorder=4, label="Realised")
        ax.scatter([gd.u_target], [gd.rli_lin], s=22, color=HILITE, zorder=4, label="RLI estimate"); ax.scatter([gd.u_target], [gd.rcv], s=22, color="#f47230", zorder=4, label="Random CV")
        ax.set_title(f"{DS_LAB[d]}\ntarget {gd.target_group}, {gd.trait}", loc="left", fontsize=8); ax.set_xlabel("Mean nearest-neighbour genomic distance")
    axs[0].set_ylabel("CV accuracy (Pearson r)"); h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.08))
    fig.tight_layout(); _save(fig, out, "fig8_ladder_examples")

def fig_conformal(Ctab, out):
    """Fig 9: leave-one-group-out conformal 90% intervals: empirical coverage and mean width, raw and offset-recalibrated."""
    t = Ctab[(Ctab.scope == "logo")]; ds = [d for d in ["soynam", "rice", "wheat"] if d in t.dataset.unique()]
    if t.empty: return
    ests = [e for e in ["rcv", "iwcv", "cd_theory", "ccv", "gcv", "knndm", "rli_lin"] if e in t.estimator.unique()][::-1]
    fig, axs = plt.subplots(2, len(ds), figsize=(180 * MM, 96 * MM), sharey=True, squeeze=False)
    for j, d in enumerate(ds):
        for i, e in enumerate(ests):
            for v, off, mk in (("raw", -0.13, "o"), ("offset", 0.13, "s")):
                r = t[(t.dataset == d) & (t.estimator == e) & (t.method == v)]
                if r.empty: continue
                r = r.iloc[0]; c = HILITE if e in ("knndm", "rli_lin") else GREY
                axs[0, j].plot([r.cov_lo, r.cov_hi], [i + off] * 2, color=c, lw=1.1); axs[0, j].scatter([r.coverage], [i + off], s=16, color=c, marker=mk, zorder=3, edgecolor="white", lw=0.5, label=("raw" if v == "raw" else "offset-recalibrated") if i == 0 else None)
                axs[1, j].scatter([r.mean_width], [i + off], s=16, color=c, marker=mk, zorder=3, edgecolor="white", lw=0.5)
        axs[0, j].axvline(1 - t.alpha.iloc[0], color=INK, lw=0.7, ls="--"); axs[0, j].set_title(DS_LAB[d], loc="left"); axs[0, j].set_xlabel("Coverage of realised accuracy"); axs[1, j].set_xlabel("Mean interval width (r units)"); axs[1, j].set_xlim(left=0)
        for a in axs[:, j]: a.grid(axis="y", visible=False)
    for a in axs[:, 0]: a.set_yticks(range(len(ests))); a.set_yticklabels([LAB[e] for e in ests])
    h, l = axs[0, 0].get_legend_handles_labels(); seen = dict(zip(l, h))
    fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.legend(seen.values(), seen.keys(), frameon=False, loc="lower center", ncol=2, fontsize=8, bbox_to_anchor=(0.5, 0.0)); _save(fig, out, "fig9_conformal_intervals")

def fig_decision(Dtab, out):
    """Fig 10: false-go rate and false-stop rate at the pre-declared thresholds."""
    ds = [d for d in ["soynam", "rice", "wheat"] if d in Dtab.dataset.unique()]; taus = sorted(Dtab.tau.unique())
    if not ds: return
    ests = [e for e in ["rcv", "iwcv", "cd_theory", "ccv", "gcv", "knndm", "rli_lin", "null_mean"] if e in Dtab.estimator.unique()][::-1]
    fig, axs = plt.subplots(len(taus), len(ds), figsize=(180 * MM, 52 * len(taus) * MM / 1.2), sharey=True, squeeze=False)
    for a, tau in enumerate(taus):
        for j, d in enumerate(ds):
            ax = axs[a, j]
            for i, e in enumerate(ests):
                r = Dtab[(Dtab.dataset == d) & (Dtab.estimator == e) & (Dtab.tau == tau)]
                if r.empty: continue
                r = r.iloc[0]; c = HILITE if e in ("knndm", "rli_lin") else (INK if e == "null_mean" else GREY)
                ax.plot([r.fgr_lo, r.fgr_hi], [i - 0.12] * 2, color=c, lw=1.1); ax.scatter([r.fgr], [i - 0.12], s=16, color=c, marker="o", zorder=3, edgecolor="white", lw=0.5)
                ax.plot([r.fsr_lo, r.fsr_hi], [i + 0.12] * 2, color=c, lw=1.1, alpha=0.6); ax.scatter([r.fsr], [i + 0.12], s=16, color=c, marker="s", zorder=3, edgecolor="white", lw=0.5)
            ax.set_xlim(-0.02, 1.02); ax.set_title(f"{DS_LAB[d]}, τ = {tau:g}", loc="left"); ax.grid(axis="y", visible=False)
            if Dtab[(Dtab.dataset == d) & (Dtab.tau == tau)].empty:
                ax.text(0.5, 0.5, "not reported: fewer than three\ncells in one truth class", transform=ax.transAxes, ha="center", va="center", fontsize=8, color=GREY)
            if a == len(taus) - 1: ax.set_xlabel("● false-go rate   ■ false-stop rate")
    for a in axs[:, 0]: a.set_yticks(range(len(ests))); a.set_yticklabels([LAB[e] for e in ests])
    fig.tight_layout(); _save(fig, out, "fig10_decision_errors")

def make_all_figures(cfg):
    _style(); res = ROOT / cfg["paths"]["results"]; out = ROOT / cfg["paths"]["figures"]; warnings.filterwarnings("ignore")
    C = pd.read_csv(res / "cells.csv"); w = pd.read_csv(res / "wide_results.csv"); diag = pd.read_csv(res / "diagnostics.csv")
    T = pd.read_csv(res / "estimator_error_table.csv"); E = pd.read_csv(res / "signed_error_tests.csv"); A = pd.read_csv(res / "ablation_table.csv")
    fig_scatter(C, out); fig_signed(E, out); fig_mae(T, out); fig_gap(w, diag, out); fig_ablation(A, out); fig_condition(C, out)
    lr = res / "ladder_raw.csv"
    if lr.exists() and lr.stat().st_size > 5:
        wl = w.copy()
        le = pd.read_csv(res / "ladder_estimates.csv")[["scenario", "trait", "intercept", "slope"]].rename(columns={"intercept": "intercept_"})
        wl = wl.merge(le, on=["scenario", "trait"], how="left", suffixes=("", "_l")); wl["slope"] = wl["slope_l"] if "slope_l" in wl.columns else wl["slope"]
        fig_ladder(wl, pd.read_csv(lr), out)
    for nm, fn in (("conformal_table.csv", fig_conformal), ("decision_table.csv", fig_decision)):
        pth = res / nm
        if pth.exists() and pth.stat().st_size > 5: fn(pd.read_csv(pth), out)
    ms = res / "model_selection.csv"
    if ms.exists() and ms.stat().st_size > 5: fig_models(pd.read_csv(ms), out)
