"""Manuscript tables as CSV + Markdown, generated from results/*.csv and *.json only."""
import ast, json, pathlib
import numpy as np, pandas as pd
from ..utils.config import ROOT
from ..visualization.figures import LAB, DS_LAB

def _md(df, path):
    cols = list(df.columns); lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows(): lines.append("| " + " | ".join("" if (isinstance(v, float) and np.isnan(v)) else str(v) for v in r) + " |")
    pathlib.Path(path).write_text("\n".join(lines) + "\n")

# main-text tables are numbered 1-6 in order of appearance; everything else is supplementary (tableS*)
RENAME = {"table3_primary_tests": "tableS5_primary_tests_full", "table4_ablation": "tableS6_ablation", "table5_model_selection": "tableS7_model_selection",
          "table6_signed_error": "tableS8_signed_error", "table7_sensitivity": "tableS9_sensitivity", "table8_cost": "tableS10_cost",
          "table9_recalibration": "tableS12_recalibration_full", "table10_conformal": "tableS13_conformal_full", "table11_decision": "tableS14_decision_full",
          "table12_ladder_tests": "tableS11_ladder_tests"}

def _fmtp(df):
    """p-value columns -> '<0.001' or 3 decimals (rounding to 4 decimals would turn tiny p-values into 0)."""
    import re
    df = df.copy()
    for c in df.columns:
        if re.search(r"(?i)(^|[\s_])p($|[\s_(])", str(c)) and df[c].dtype.kind == "f":
            df[c] = df[c].map(lambda x: "" if pd.isna(x) else ("<0.001" if x < 0.001 else f"{x:.3f}"))
    return df

def _save(df, out, name):
    df = _fmtp(df); name = RENAME.get(name, name); out.mkdir(parents=True, exist_ok=True); df.to_csv(out / f"{name}.csv", index=False); _md(df, out / f"{name}.md")

def _compact(res, out):
    """Main-text tables 3-6 (compact versions of the full supplementary tables)."""
    P = pd.read_csv(res / "paired_tests.csv"); P = P[P.proposed == "knndm"].copy()
    t = P[["dataset", "baseline", "mae_a", "mae_b", "med_rel_reduction", "wilcoxon_p_holm", "boot_p_holm", "supported", "supported_strict"]].copy()
    t["dataset"] = t.dataset.map(DS_LAB); t["baseline"] = t.baseline.map(lambda e: LAB.get(e, e))
    t["supported"] = t.supported.map({True: "yes", False: "no"}); t["supported_strict"] = t.supported_strict.map({True: "yes", False: "no"})
    t.columns = ["Dataset", "Baseline", "MAE kNNDM", "MAE baseline", "Rel. reduction of median |error|", "Holm p (Wilcoxon)", "Holm p (bootstrap)", "Supported", "Supported (strict)"]
    t["MAE kNNDM"] = t["MAE kNNDM"].round(3); t["MAE baseline"] = t["MAE baseline"].round(3); t["Rel. reduction of median |error|"] = t["Rel. reduction of median |error|"].round(3)
    t = _fmtp(t); t.to_csv(out / "table3_primary_tests.csv", index=False); _md(t, out / "table3_primary_tests.md")
    R = pd.read_csv(res / "recalibration_table.csv"); keep = [("rcv", "raw"), ("rcv", "offset"), ("rcv", "linear"), ("rcv", "offset_lodo"), ("knndm", "raw"), ("knndm", "offset"), ("rli_lin", "raw"), ("rli_lin", "offset"), ("gcv", "raw")]
    CAL = {"raw": "none", "offset": "offset (other groups)", "linear": "linear (other groups)", "offset_lodo": "offset (other datasets)"}
    rows = []
    for d in ["soynam", "rice", "wheat"]:
        for e, m in keep:
            r = R[(R.dataset == d) & (R.estimator == e) & (R.method == m)]
            if len(r): r = r.iloc[0]; rows.append({"Dataset": DS_LAB[d], "Estimator": LAB.get(e, e), "Calibration": CAL[m], "Bias": round(r.bias, 3), "MAE": round(r.mae, 3), "MAE 95% CI": f"[{r.mae_lo:.3f}, {r.mae_hi:.3f}]"})
    _save_raw(pd.DataFrame(rows), out, "table4_recalibration")
    C = pd.read_csv(res / "conformal_table.csv"); rows = []
    for d in ["soynam", "rice", "wheat"]:
        for e in ["rcv", "cd_theory", "gcv", "knndm", "rli_lin"]:
            for m in ["raw", "offset"]:
                r = C[(C.dataset == d) & (C.estimator == e) & (C.method == m) & (C.scope == "logo")]
                if len(r): r = r.iloc[0]; rows.append({"Dataset": DS_LAB[d], "Estimator": LAB.get(e, e), "Centre": m, "Groups": int(r.n_groups), "Coverage": round(r.coverage, 3), "Coverage 95% CI": f"[{r.cov_lo:.3f}, {r.cov_hi:.3f}]", "Mean width": round(r.mean_width, 3)})
    _save_raw(pd.DataFrame(rows), out, "table5_conformal")
    D = pd.read_csv(res / "decision_table.csv"); rows = []
    for d in ["soynam", "rice", "wheat"]:
        for tau in sorted(D.tau.unique()):
            for e in ["rcv", "cd_theory", "gcv", "knndm", "rli_lin", "null_mean"]:
                r = D[(D.dataset == d) & (D.estimator == e) & (D.tau == tau)]
                if len(r): r = r.iloc[0]; rows.append({"Dataset": DS_LAB[d], "Threshold": tau, "Estimator": LAB.get(e, e), "False-go rate": round(r.fgr, 3), "False-stop rate": round(r.fsr, 3), "Balanced accuracy": round(r.bacc, 3)})
    _save_raw(pd.DataFrame(rows), out, "table6_decision")

def _save_raw(df, out, name):
    df.to_csv(out / f"{name}.csv", index=False); _md(df, out / f"{name}.md")

def make_all_tables(cfg):
    res = ROOT / cfg["paths"]["results"]; out = ROOT / cfg["paths"]["tables"]
    for f in list(out.glob("table*.csv")) + list(out.glob("table*.md")): f.unlink()     # no stale tables from earlier numbering
    # Table 1: datasets and scenarios
    sc = pd.read_csv(res / "scenarios.csv"); raw = pd.read_csv(res / "raw_results.csv"); ok = raw[(raw.status == "ok") & (raw.model == "gblup") & (raw.estimator == "realized")]
    rows = []
    for d, g in sc.groupby("dataset"):
        meta = json.loads((res / f"dataset_{d}.json").read_text())
        o = ok[ok.dataset == d]
        rows.append({"Dataset": DS_LAB[d], "Lines": meta.get("n_lines", ""), "Markers used": meta.get("n_markers_used", ""), "Scenarios": len(g), "Scenario-trait pairs analysed": len(o),
                     "Target groups": g.target_group.nunique(), "Median pool size": int(g.n_pool_lines.median()), "Median target size": int(g.n_target_lines.median())})
    _save(pd.DataFrame(rows), out, "table1_datasets")
    # Table 2: estimator error summary (GBLUP, primary estimators)
    T = pd.read_csv(res / "estimator_error_table.csv"); T = T[(T.model == "gblup")]
    MAIN = ["rcv", "iwcv", "ccv", "gcv", "cd_theory", "knndm", "rli_lin", "rli_iso", "null_mean"]
    def _t2(df):
        t = df[["dataset", "estimator", "n", "bias", "mae", "rmse", "spearman", "calib_slope"]].copy()
        t["dataset"] = t.dataset.map(DS_LAB); t["estimator"] = t.estimator.map(lambda e: LAB.get(e, e)); t = t.round(3)
        t.columns = ["Dataset", "Estimator", "Cells", "Bias", "MAE", "RMSE", "Spearman rho", "Calibration slope"]; return t
    _save(_t2(T[T.estimator.isin(MAIN)]), out, "table2_estimator_errors")
    _save(_t2(T[~T.estimator.isin(MAIN)]), out, "tableS4_exploratory_and_ablation_estimators")
    # Table 3: primary paired tests
    P = pd.read_csv(res / "paired_tests.csv"); P_all = P; P = P[P.proposed == "knndm"]
    t3 = P[["dataset", "baseline", "n_units", "n_clusters", "mae_a", "mae_b", "rel_reduction", "rel_reduction_ci", "med_rel_reduction", "wilcoxon_p", "wilcoxon_p_holm", "boot_p_holm", "rank_biserial", "supported", "supported_strict", "wilcoxon_p_group_holm", "supported_group_level"]].copy()
    t3["dataset"] = t3.dataset.map(DS_LAB); t3["baseline"] = t3.baseline.map(lambda e: LAB.get(e, e))
    t3["rel_reduction_ci"] = t3.rel_reduction_ci.map(lambda s: "" if pd.isna(s) else "[" + ", ".join(f"{x:.2f}" for x in ast.literal_eval(s)) + "]")
    t3 = t3.round(4); t3.columns = ["Dataset", "Baseline", "Cells", "Groups", "MAE kNNDM", "MAE baseline", "Rel. MAE reduction", "95% CI", "Rel. reduction of median |error|", "Wilcoxon p", "Holm p (Wilcoxon)", "Holm p (bootstrap)", "Rank-biserial r", "Supported (pre-specified)", "Supported (strict)", "Holm p (group-level Wilcoxon)", "Supported (group-level)"]
    _save(t3, out, "table3_primary_tests")
    # Table 4: ablation; Table 5: model selection; Table 6: signed error vs zero
    A = pd.read_csv(res / "ablation_table.csv"); A["dataset"] = A.dataset.map(DS_LAB); A["estimator"] = A.estimator.map(lambda e: LAB.get(e, e)); _save(A.round(3), out, "table4_ablation")
    if (res / "model_selection.csv").exists() and (res / "model_selection.csv").stat().st_size > 5:
        M = pd.read_csv(res / "model_selection.csv")
        if len(M): s = M.groupby("estimator").agg(scenarios=("regret", "size"), mean_tau=("kendall_tau", "mean"), mean_regret=("regret", "mean")).reset_index(); s["estimator"] = s.estimator.map(lambda e: LAB.get(e, e)); _save(s.round(3), out, "table5_model_selection")
    E = pd.read_csv(res / "signed_error_tests.csv"); E["dataset"] = E.dataset.map(DS_LAB); E["estimator"] = E.estimator.map(lambda e: LAB.get(e, e)); _save(E.round(3), out, "table6_signed_error")
    sp = res / "sensitivity_table.csv"
    if sp.exists() and sp.stat().st_size > 5:
        S = pd.read_csv(sp); S["dataset"] = S.dataset.map(DS_LAB); S["estimator"] = S.estimator.map(lambda e: LAB.get(e, e)); _save(S.round(3), out, "table7_sensitivity")
    cp = res / "cost_table.csv"
    if cp.exists():
        c = pd.read_csv(cp); pv = c.pivot(index="step", columns="pool_size", values="seconds").reset_index(); pv.columns = ["Step"] + [f"Pool n = {x} (s)" for x in pv.columns[1:]]; _save(pv.round(3), out, "table8_cost")
    sp_ = res / "scaling_table.csv"
    if sp_.exists():
        c = pd.read_csv(sp_); pv = c.pivot(index="step", columns="pool_size", values="seconds").reset_index(); pv.columns = ["Step"] + [f"n = {x} (s)" for x in pv.columns[1:]]
        mem = c.groupby("pool_size").delta_rss_mb.max(); pv.loc[len(pv)] = ["Peak memory above baseline (MB), whole pipeline"] + [mem[x] for x in sorted(c.pool_size.unique())]
        _save_raw(pv.round(3), out, "tableS18_scaling")
    ip_ = res / "baseline_sensitivity_table.csv"
    if ip_.exists():
        I = pd.read_csv(ip_); I["dataset"] = I.dataset.map(DS_LAB)
        lab = {"rcv": "Random CV", "knndm": "kNNDM-CV (proposed)", "iw_main": "IW-CV, main study (8 bins, clip 10)", "iw_b4": "IW-CV, 4 bins", "iw_b16": "IW-CV, 16 bins", "iw_clip3": "IW-CV, clip 3",
               "iw_noclip": "IW-CV, no clip", "iw_clf_pc": "IW-CV, classifier on 10 PCs", "cd_reml": "CD/PEV, REML heritability (main study)", "cd_he": "CD/PEV, Haseman-Elston heritability (matches the evaluated model)",
               "rcv_reml": "Random CV (REML-penalised GBLUP)", "knndm_reml": "kNNDM-CV (REML-penalised GBLUP)", "cd_reml_vs_reml": "CD/PEV, REML heritability"}
        I["estimator"] = I.estimator.map(lab); I["truth"] = I.truth.map({"realized": "HE-penalised GBLUP (main study)", "realized_reml": "REML-penalised GBLUP"})
        I.columns = ["Dataset", "Estimator", "Compared with the realised accuracy of", "Pairs", "Bias", "MAE", "Share with lower error than kNNDM-CV"]; _save_raw(I.round(3), out, "tableS19_baseline_sensitivity")
    cm_ = res / "cd_matched_tests.csv"
    if cm_.exists():
        Q = pd.read_csv(cm_); Q["dataset"] = Q.dataset.map(DS_LAB); Q["baseline"] = Q.baseline.map({"cd_theory": "CD/PEV, REML heritability (main study)", "cd_he": "CD/PEV, Haseman-Elston heritability (matched)"})
        Q = Q[["dataset", "baseline", "n_units", "mae_a", "mae_b", "bias_knndm", "bias_baseline", "med_rel_reduction", "wilcoxon_p", "wilcoxon_p_holm"]]
        Q.columns = ["Dataset", "Baseline", "Cells", "MAE kNNDM-CV", "MAE baseline", "Bias kNNDM-CV", "Bias baseline", "Median relative reduction", "Wilcoxon p", "Holm p (3 datasets)"]
        _save(Q.round(3), out, "tableS20_cd_matched")
    re_, rt_ = res / "reml_study_errors.csv", res / "reml_study_tests.csv"
    if re_.exists() and rt_.exists():
        E = pd.read_csv(re_); E["dataset"] = E.dataset.map(DS_LAB); E["estimator"] = E.estimator.map(lambda e: LAB.get(e, e))
        E = E[["dataset", "estimator", "n", "bias", "mae", "frac_optimistic", "mean_realized", "mean_h2_reml"]]
        E.columns = ["Dataset", "Estimator", "Cells", "Bias", "MAE", "Share optimistic", "Mean realised accuracy", "Mean REML heritability"]; _save_raw(E.round(3), out, "tableS21_reml_study")
        Tt = pd.read_csv(rt_); Tt["dataset"] = Tt.dataset.map(DS_LAB); Tt["baseline"] = Tt.baseline.map(lambda e: LAB.get(e, e))
        Tt = Tt[["dataset", "baseline", "n_units", "mae_a", "mae_b", "med_rel_reduction", "wilcoxon_p_holm", "supported", "significantly_worse"]]
        Tt.columns = ["Dataset", "Baseline", "Cells", "MAE kNNDM-CV", "MAE baseline", "Median relative reduction", "Holm p", "Supported", "kNNDM-CV significantly worse"]; _save(Tt.round(3), out, "tableS22_reml_tests")
    gp = res / "group_sizes.csv"
    if gp.exists():
        g = pd.read_csv(gp); g["dataset"] = g.dataset.map(DS_LAB); g.columns = ["Dataset", "Group (target unit)", "Lines"]; _save(g, out, "tableS1_group_sizes")
    sub = cfg["models"]["secondary_subset"]; rows = []
    for d, s in sub.items():
        rows.append({"Dataset": DS_LAB[d], "Target groups": ", ".join(map(str, s["targets"])) if s["targets"] != "all" else "all", "Traits": ", ".join(s["traits"]) if isinstance(s["traits"], list) else s["traits"],
                     "Conditions": ", ".join(s["conditions"]), "Replicates": ", ".join(map(str, s["replicates"])), "Secondary models": ", ".join(cfg["models"]["secondary"])})
    _save(pd.DataFrame(rows), out, "tableS2_secondary_subset")
    for nm, name, cols, ren in (
        ("recalibration_table.csv", "table9_recalibration", ["dataset", "estimator", "method", "n", "bias", "mae", "mae_lo", "mae_hi"], ["Dataset", "Estimator", "Calibration", "Cells", "Bias", "MAE", "MAE 95% CI low", "MAE 95% CI high"]),
        ("conformal_table.csv", "table10_conformal", ["dataset", "estimator", "method", "scope", "n", "n_groups", "coverage", "cov_lo", "cov_hi", "group_coverage", "mean_width"], ["Dataset", "Estimator", "Centre", "Calibrated on", "Cells", "Groups", "Coverage", "Cov. CI low", "Cov. CI high", "Mean per-group coverage", "Mean width"]),
        ("decision_table.csv", "table11_decision", ["dataset", "estimator", "tau", "n", "fgr", "fgr_lo", "fgr_hi", "fsr", "fsr_lo", "fsr_hi", "bacc"], ["Dataset", "Estimator", "Threshold", "Cells", "False-go", "FG low", "FG high", "False-stop", "FS low", "FS high", "Balanced accuracy"])):
        pth = res / nm
        if pth.exists() and pth.stat().st_size > 5:
            T_ = pd.read_csv(pth)[cols].copy(); T_["dataset"] = T_.dataset.map(DS_LAB); T_["estimator"] = T_.estimator.map(lambda e: LAB.get(e, e)); T_.columns = ren; _save(T_.round(3), out, name)
    P_ = pd.read_csv(res / "paired_tests.csv"); L_ = P_[P_.family == "ladder"] if "family" in P_.columns else P_.iloc[0:0]
    if len(L_):
        t = L_[["dataset", "proposed", "baseline", "n_units", "n_clusters", "mae_a", "mae_b", "med_rel_reduction", "wilcoxon_p_holm", "boot_p_holm", "supported", "supported_strict"]].copy()
        t["dataset"] = t.dataset.map(DS_LAB); t["proposed"] = t.proposed.map(lambda e: LAB.get(e, e)); t["baseline"] = t.baseline.map(lambda e: LAB.get(e, e))
        t.columns = ["Dataset", "Proposed", "Baseline", "Cells", "Groups", "MAE proposed", "MAE baseline", "Rel. reduction of median |error|", "Holm p (Wilcoxon)", "Holm p (bootstrap)", "Supported", "Supported (strict)"]; _save(t.round(4), out, "table12_ladder_tests")
    ld = res / "ladder_estimates.csv"
    if ld.exists() and ld.stat().st_size > 5:
        e_ = pd.read_csv(ld); g = e_.groupby("dataset").agg(scenario_traits=("rli_lin", "size"), extrapolated=("extrapolated", "mean"), mean_slope=("slope", "mean")).reset_index(); g["dataset"] = g.dataset.map(DS_LAB)
        g.columns = ["Dataset", "Scenario-traits", "Share extrapolated", "Mean ladder slope"]; _save(g.round(3), out, "tableS3_ladder_summary")
    _compact(res, out)
    E_ = pd.read_csv(res / "estimator_error_table.csv"); E_ = E_[(E_.model != "gblup") & E_.estimator.isin(MAIN)][["dataset", "model", "estimator", "n", "bias", "mae", "rmse", "spearman"]].copy()
    if len(E_):
        E_["dataset"] = E_.dataset.map(DS_LAB); E_["estimator"] = E_.estimator.map(lambda e: LAB.get(e, e)); E_.columns = ["Dataset", "Model", "Estimator", "Cells", "Bias", "MAE", "RMSE", "Spearman rho"]
        _save_raw(E_.round(3), out, "tableS17_secondary_models")
    tb = res / "trait_breakdown.csv"
    if tb.exists() and tb.stat().st_size > 5:
        B = pd.read_csv(tb); cols = ["dataset", "trait", "n_cells", "n_groups", "mean_realised"] + [f"{k}_{e}" for e in ("rcv", "ccv", "gcv", "cd_theory", "knndm", "null_mean") for k in ("bias", "mae")]
        B = B[cols].copy(); B["dataset"] = B.dataset.map(DS_LAB)
        B.columns = ["Dataset", "Trait", "Cells", "Groups", "Mean realised r"] + [f"{k} {LAB.get(e, e)}" for e in ("rcv", "ccv", "gcv", "cd_theory", "knndm", "null_mean") for k in ("Bias", "MAE")]
        _save_raw(B.round(3), out, "tableS16_by_trait")
    lp = res / "lambda_sensitivity.csv"
    if lp.exists() and lp.stat().st_size > 5:
        L = pd.read_csv(lp); g = L.groupby("dataset").agg(pairs=("r_he", "size"), h2_he=("h2_he", "mean"), h2_reml=("h2_reml", "mean"), r_he=("r_he", "mean"), r_reml=("r_reml", "mean"), r_h005=("r_h005", "mean"), r_h02=("r_h02", "mean"), r_h05=("r_h05", "mean"), r_h08=("r_h08", "mean"), r_h095=("r_h095", "mean")).reset_index()
        g["dataset"] = g.dataset.map(DS_LAB); g.columns = ["Dataset", "Scenario-trait pairs", "Mean h2 (HE)", "Mean h2 (REML)", "Mean realised r (HE)", "Mean realised r (REML)", "r (h2 = 0.05)", "r (h2 = 0.2)", "r (h2 = 0.5)", "r (h2 = 0.8)", "r (h2 = 0.95)"]
        _save_raw(g.round(3), out, "tableS15_lambda_sensitivity")
