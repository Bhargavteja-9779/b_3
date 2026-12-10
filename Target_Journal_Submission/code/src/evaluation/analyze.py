"""All reported numbers are produced here from results/raw_results.csv and results/diagnostics.csv -> results/metrics.json, statistics.json and CSV tables."""
import json, pathlib
import numpy as np, pandas as pd
from scipy.stats import spearmanr, wilcoxon
from .metrics import estimator_errors, topk_regret
from ..statistics.tests import paired_abs_error_test, holm, cluster_bootstrap

CORE = ["rcv", "iwcv", "ccv", "gcv", "cd_theory", "knndm"]
WC = ["rcv_wc", "ccv_wc", "knndm_wc"]
EXT = ["rli_lin", "rli_iso"]
ABL = ["knndm_rand", "knndm_q20", "knndm_pc", "knndm_pseudo", "knndm_t10", "knndm_t50"]

def to_wide(rows):
    ok = rows[rows.status == "ok"].copy()
    keys = ["scenario", "dataset", "target_group", "condition", "replicate", "trait", "model", "n_pool", "n_target", "n_groups_pool"]
    w = ok.pivot_table(index=keys, columns="estimator", values="value", aggfunc="first").reset_index()
    h = ok[ok.estimator == "cd_theory"][keys + ["h2_he", "h2_reml"]]
    w = w.merge(h, on=keys, how="left")
    q = ok[ok.estimator == "knndm"][keys + ["q"]].rename(columns={"q": "knndm_q"})
    return w.merge(q, on=keys, how="left")

def add_null_baseline(w):
    """Null estimator: mean realised accuracy over scenarios of OTHER target groups with the same dataset/trait/model/condition."""
    out = []
    for (d, t, m, c), g in w.groupby(["dataset", "trait", "model", "condition"]):
        for i, r in g.iterrows():
            o = g[g.target_group != r.target_group].realized
            out.append((i, o.mean() if len(o) else np.nan))
    s = pd.Series(dict(out)); w = w.copy(); w["null_mean"] = s
    return w

def cells(w, estimators):
    """Replicate-average to (dataset, model, target group, trait, condition) cells; add signed errors."""
    key = ["dataset", "model", "target_group", "trait", "condition"]
    cols = [c for c in ["realized"] + estimators if c in w.columns]
    c = w.groupby(key)[cols].mean().reset_index()
    for e in estimators:
        if e in c.columns: c["err_" + e] = c[e] - c["realized"]
    return c

def analyze(res_dir, cfg):
    res = pathlib.Path(res_dir)
    rows = pd.read_csv(res / "raw_results.csv"); diag = pd.read_csv(res / "diagnostics.csv")
    w = add_null_baseline(to_wide(rows))
    lp = res / "ladder_estimates.csv"
    if lp.exists() and lp.stat().st_size > 5:                       # Addendum A / N1: GBLUP only
        le = pd.read_csv(lp)[["scenario", "trait", "rli_lin", "rli_iso", "extrapolated", "u_target", "slope", "n_designs"]]
        w = w.merge(le, on=["scenario", "trait"], how="left"); isg = w.model != "gblup"
        for c_ in ("rli_lin", "rli_iso"): w.loc[isg, c_] = np.nan
    w.to_csv(res / "wide_results.csv", index=False)
    ests = [e for e in CORE + EXT + WC + ABL + ["null_mean"] if e in w.columns]
    C = cells(w, ests); C.to_csv(res / "cells.csv", index=False)
    M, S = {}, {}
    nb = cfg["stats"]["bootstrap"]
    # ---- Exp 1: error metrics per dataset/model/estimator (cell level) ----
    tab = []
    for (d, m), g in C.groupby(["dataset", "model"]):
        for e in ests:
            if e not in g.columns or g[e].notna().sum() < 3: continue
            r = estimator_errors(g[e], g.realized); r.update(dataset=d, model=m, estimator=e, mean_realized=float(g.realized.mean()), sd_realized=float(g.realized.std()))
            # cluster-bootstrap CIs for bias and MAE
            sub = g[["target_group", e, "realized"]].dropna(); err = (sub[e] - sub.realized).to_numpy()
            if len(sub) >= 6:
                _, lo, hi, _ = cluster_bootstrap(err, sub.target_group.to_numpy(), np.mean, nb); r["bias_ci"] = [lo, hi]
                _, lo, hi, _ = cluster_bootstrap(np.abs(err), sub.target_group.to_numpy(), np.mean, nb); r["mae_ci"] = [lo, hi]
            tab.append(r)
    T = pd.DataFrame(tab); T.to_csv(res / "estimator_error_table.csv", index=False); M["estimator_errors"] = tab
    # ---- Exp 2: primary paired comparisons (GBLUP) ----
    prim, base = cfg["stats"]["primary_estimator"], cfg["stats"]["primary_baselines"] + ["null_mean"]
    pairs, pv = [], []
    g0 = C[C.model == "gblup"]
    for d, g in g0.groupby("dataset"):
        for b in base:
            if b not in g.columns or g[b].notna().sum() < 6: continue
            sub = g.dropna(subset=["err_" + prim, "err_" + b])
            r = paired_abs_error_test(sub["err_" + prim], sub["err_" + b], sub.target_group, nb, seed=7)
            r.update(dataset=d, proposed=prim, baseline=b); pairs.append(r); pv.append(r["wilcoxon_p"])
    # Holm correction within the PRE-REGISTERED primary family (3 datasets x 5 baselines); comparisons with the null baseline are a separate exploratory family.
    for fam, sel in (("primary", [i for i, r in enumerate(pairs) if r["baseline"] != "null_mean"]), ("null", [i for i, r in enumerate(pairs) if r["baseline"] == "null_mean"])):
        ok = [i for i in sel if not np.isnan(pairs[i]["wilcoxon_p"])]
        if not ok: continue
        adj = holm([pairs[i]["wilcoxon_p"] for i in ok]); adjb = holm([pairs[i]["boot_p"] for i in ok])
        for j, i in enumerate(ok):
            r = pairs[i]; r["family"] = fam; r["wilcoxon_p_holm"] = float(adj[j]); r["boot_p_holm"] = float(adjb[j])
            # pre-registered rule: Holm-adjusted Wilcoxon p < alpha AND >= 10 % reduction of the MEDIAN |error|; 'supported_strict' additionally needs the cluster-bootstrap test
            r["supported"] = bool(r["wilcoxon_p_holm"] < cfg["stats"]["alpha"] and r["med_rel_reduction"] >= cfg["stats"]["min_rel_reduction"])
            r["supported_strict"] = bool(r["supported"] and r["boot_p_holm"] < cfg["stats"]["alpha"] and r["rel_reduction"] >= cfg["stats"]["min_rel_reduction"])
    # Addendum A / N1: ladder estimators vs the six comparators, separate Holm family (exploratory-secondary)
    lad = []
    for pe in EXT:
        if pe not in g0.columns: continue
        for d, g in g0.groupby("dataset"):
            for b in ["rcv", "iwcv", "ccv", "gcv", "cd_theory", "knndm"]:
                sub = g.dropna(subset=["err_" + pe, "err_" + b]) if ("err_" + pe) in g.columns else g.iloc[0:0]
                if len(sub) < 6: continue
                r = paired_abs_error_test(sub["err_" + pe], sub["err_" + b], sub.target_group, nb, seed=17); r.update(dataset=d, proposed=pe, baseline=b); lad.append(r)
    ok = [i for i, r in enumerate(lad) if not np.isnan(r["wilcoxon_p"])]
    if ok:
        adj, adjb = holm([lad[i]["wilcoxon_p"] for i in ok]), holm([lad[i]["boot_p"] for i in ok])
        for j, i in enumerate(ok):
            r = lad[i]; r["family"] = "ladder"; r["wilcoxon_p_holm"] = float(adj[j]); r["boot_p_holm"] = float(adjb[j])
            r["supported"] = bool(r["wilcoxon_p_holm"] < cfg["stats"]["alpha"] and r["med_rel_reduction"] >= cfg["stats"]["min_rel_reduction"])
            r["supported_strict"] = bool(r["supported"] and r["boot_p_holm"] < cfg["stats"]["alpha"] and r["rel_reduction"] >= cfg["stats"]["min_rel_reduction"])
    pairs += lad
    for fam in ("primary", "null", "ladder"):
        ok = [i for i, r in enumerate(pairs) if r.get("family") == fam and not np.isnan(r.get("wilcoxon_p_group", np.nan))]
        if ok:
            for j, a in zip(ok, holm([pairs[i]["wilcoxon_p_group"] for i in ok])):
                pairs[j]["wilcoxon_p_group_holm"] = float(a)
                pairs[j]["supported_group_level"] = bool(a < cfg["stats"]["alpha"] and pairs[j]["rel_reduction"] >= cfg["stats"]["min_rel_reduction"])
    P = pd.DataFrame(pairs)
    for c_ in ("wilcoxon_p_group", "wilcoxon_p_group_holm", "supported_group_level", "rank_biserial_group", "n_groups_tested", "family", "supported", "supported_strict", "wilcoxon_p_holm", "boot_p_holm", "med_rel_reduction", "rel_reduction_ci"):
        if c_ not in P.columns: P[c_] = np.nan
    P.to_csv(res / "paired_tests.csv", index=False); S["primary_paired_tests"] = pairs
    # ---- Exp 1b: H1 optimism of random CV (signed error vs 0), per dataset ----
    h1 = []
    for d, g in g0.groupby("dataset"):
        for e in ["rcv", "rcv_wc", "ccv", "knndm", "gcv", "cd_theory", "iwcv"]:
            if e not in g.columns: continue
            sub = g[["target_group", "err_" + e]].dropna()
            if len(sub) < 6: continue
            pt, lo, hi, p = cluster_bootstrap(sub["err_" + e].to_numpy(), sub.target_group.to_numpy(), np.mean, nb, seed=11)
            x = sub["err_" + e].to_numpy()
            wp = float(wilcoxon(x).pvalue) if np.any(x != 0) else np.nan
            h1.append(dict(dataset=d, estimator=e, mean_signed_error=pt, median_signed_error=float(np.median(x)), frac_optimistic=float((x > 0).mean()), ci_lo=lo, ci_hi=hi, boot_p=p, wilcoxon_p=wp, n=int(len(sub))))
    # H1 (pre-registered): median signed error of RANDOM CV > 0; Holm across the 3 datasets
    rc = [i for i, r in enumerate(h1) if r["estimator"] == "rcv" and not np.isnan(r["wilcoxon_p"])]
    for j, a in zip(rc, holm([h1[i]["wilcoxon_p"] for i in rc]) if rc else []): h1[j]["wilcoxon_p_holm_h1"] = float(a)
    S["signed_error_vs_zero"] = h1; pd.DataFrame(h1).to_csv(res / "signed_error_tests.csv", index=False)
    # ---- win rate: share of cells in which each primary estimator has the smallest |error| among the six ----
    wr = []
    for d, g in g0.groupby("dataset"):
        E = [e for e in CORE if "err_" + e in g.columns]; A = g[["err_" + e for e in E]].abs().dropna()
        if len(A): best = A.idxmin(axis=1).str.replace("err_", "", regex=False).value_counts(normalize=True)
        for e in E: wr.append(dict(dataset=d, estimator=e, win_rate=float(best.get(e, 0.0)), n=int(len(A))))
    pd.DataFrame(wr).to_csv(res / "win_rates.csv", index=False); S["win_rates"] = wr
    # ---- Exp 3: ablation (replicate-0 scenarios) ----
    ab = []
    for d, g in w[(w.model == "gblup") & (w.replicate == 0)].groupby("dataset"):
        for e in ["rcv", "knndm"] + [x for x in ABL if x in g.columns]:
            s = g[[e, "realized"]].dropna()
            if len(s) >= 6: ab.append(dict(dataset=d, estimator=e, n=len(s), mae=float((s[e] - s.realized).abs().mean()), bias=float((s[e] - s.realized).mean())))
    pd.DataFrame(ab).to_csv(res / "ablation_table.csv", index=False); M["ablation"] = ab
    # ---- Exp 4: relatedness-gap diagnostic ----
    dg = []
    dd = diag[diag.status == "ok"] if "status" in diag.columns else diag
    for scheme, e in [("rcv", "rcv"), ("ccv", "ccv"), ("knndm", "knndm"), ("gcv", "gcv")]:
        x = dd[dd.scheme == scheme][["scenario", "trait", "W", "dataset", "target_group"]]
        y = w[(w.model == "gblup")][["scenario", "trait", "realized", e]].dropna()
        z = x.merge(y, on=["scenario", "trait"]); z["optimism"] = z[e] - z.realized
        if len(z) > 8:
            rho = spearmanr(z.W, z.optimism)[0]
            _, lo, hi, p = cluster_bootstrap(np.arange(len(z)), z.dataset + "|" + z.target_group.astype(str), lambda ix: spearmanr(z.W.to_numpy()[ix.astype(int)], z.optimism.to_numpy()[ix.astype(int)])[0], min(nb, 2000), seed=3) if False else (rho, np.nan, np.nan, np.nan)
            dg.append(dict(scheme=scheme, n=len(z), spearman_W_vs_optimism=float(rho)))
            for d, gg in z.groupby("dataset"):
                if len(gg) > 8: dg.append(dict(scheme=scheme, dataset=d, n=len(gg), spearman_W_vs_optimism=float(spearmanr(gg.W, gg.optimism)[0])))
    S["relatedness_gap"] = dg; pd.DataFrame(dg).to_csv(res / "relatedness_gap_table.csv", index=False)
    # ---- Exp 5: model selection ----
    ms = []
    for (d, tg, tr, c, rep), g in w.groupby(["dataset", "target_group", "trait", "condition", "replicate"]):
        models = sorted(g.model.unique())
        if len(models) < 3: continue
        tru = {m: g[g.model == m].realized.iloc[0] for m in models}
        for e in ["rcv", "ccv", "gcv", "knndm", "iwcv", "rcv_wc", "knndm_wc"]:
            if e not in g.columns: continue
            est = {m: g[g.model == m][e].iloc[0] for m in models}
            reg, tau = topk_regret(est, tru)
            ms.append(dict(dataset=d, target_group=tg, trait=tr, condition=c, replicate=rep, estimator=e, n_models=len(models), regret=reg, kendall_tau=tau))
    MS = pd.DataFrame(ms, columns=["dataset", "target_group", "trait", "condition", "replicate", "estimator", "n_models", "regret", "kendall_tau"]); MS.to_csv(res / "model_selection.csv", index=False)
    if len(MS): S["model_selection"] = MS.groupby("estimator")[["regret", "kendall_tau"]].mean().reset_index().to_dict("records")
    # ---- Exp 9: error analysis ----
    ea = []
    for e in ["rcv", "knndm", "cd_theory", "gcv"]:
        if e in g0.columns:
            s = g0.dropna(subset=["err_" + e]).copy(); s["abs_err"] = s["err_" + e].abs()
            top = s.nlargest(8, "abs_err")[["dataset", "target_group", "trait", "condition", "realized", e, "abs_err"]]
            top["estimator"] = e; ea.append(top)
            hh = w[w.model == "gblup"].dropna(subset=["h2_reml"])
    if ea: pd.concat(ea).to_csv(res / "error_analysis_top.csv", index=False)
    ec = []
    wg = w[w.model == "gblup"].copy()
    for e in ["rcv", "knndm", "cd_theory", "ccv", "gcv", "iwcv"]:
        if e not in wg.columns: continue
        wg["abs_err"] = (wg[e] - wg.realized).abs()
        for var in ["h2_reml", "n_pool", "n_target", "realized"]:
            z = wg[[var, "abs_err"]].dropna()
            if len(z) > 8 and z[var].std() > 0: ec.append(dict(estimator=e, variable=var, n=int(len(z)), spearman=float(spearmanr(z[var], z.abs_err)[0])))
    pd.DataFrame(ec).to_csv(res / "error_analysis_corr.csv", index=False); S["error_analysis_corr"] = ec
    # ---- sampling-noise floor of the ground truth: realised r is itself estimated on n_target lines; SE(r) ~ (1 - r^2)/sqrt(n - 3);
    #      expected |error| of a perfect estimator of the *expected* accuracy ~ sqrt(2/pi) * SE (approximation, treats the realised r as the true r) ----
    nf = []
    for d, g in w[w.model == "gblup"].groupby("dataset"):
        r = g.realized.clip(-0.95, 0.95); se = (1 - r ** 2) / np.sqrt(np.maximum(g.n_target - 3, 1))
        nf.append(dict(dataset=d, mean_se_realized=float(se.mean()), mae_floor=float(np.sqrt(2 / np.pi) * se.mean()), median_n_target=float(g.n_target.median())))
    pd.DataFrame(nf).to_csv(res / "noise_floor.csv", index=False); S["noise_floor"] = nf
    # ---- N1 strata: RLI error for scenario-traits where the target distance lies inside vs outside the ladder range (flag fixed in the addendum; descriptive) ----
    if "extrapolated" in w.columns:
        st = []; wg_ = w[(w.model == "gblup")].dropna(subset=["rli_lin"]).copy(); wg_["ex"] = wg_["extrapolated"].astype(str).str.lower().isin(["true", "1", "1.0"])
        for (d, ex), g in wg_.groupby(["dataset", "ex"]):
            for e in ["rli_lin", "rli_iso", "rcv", "knndm"]:
                err = (g[e] - g.realized).dropna(); st.append(dict(dataset=d, extrapolated=bool(ex), estimator=e, n=int(len(err)), bias=float(err.mean()), mae=float(err.abs().mean())))
        pd.DataFrame(st).to_csv(res / "ladder_strata.csv", index=False); S["ladder_strata"] = st
    from .intervals import analyze_extension
    if True:
        C_ = C[C.model == "gblup"].copy()
        S["extension"] = {k: v for k, v in analyze_extension(C_, cfg, res).items()}
    M["n_scenarios"] = int(w.scenario.nunique()); M["n_cells_gblup"] = int(len(g0)); M["datasets"] = sorted(w.dataset.unique().tolist())
    (res / "metrics.json").write_text(json.dumps(M, indent=1, default=float)); (res / "statistics.json").write_text(json.dumps(S, indent=1, default=float))
    return M, S
