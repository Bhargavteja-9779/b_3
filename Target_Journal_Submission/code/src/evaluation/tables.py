"""Manuscript tables as CSV + Markdown, generated from results/*.csv and *.json only."""
import ast, json, pathlib
import numpy as np, pandas as pd
from ..utils.config import ROOT
from ..visualization.figures import LAB, DS_LAB

def _md(df, path):
    cols = list(df.columns); lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows(): lines.append("| " + " | ".join("" if (isinstance(v, float) and np.isnan(v)) else str(v) for v in r) + " |")
    pathlib.Path(path).write_text("\n".join(lines) + "\n")

def _save(df, out, name):
    out.mkdir(parents=True, exist_ok=True); df.to_csv(out / f"{name}.csv", index=False); _md(df, out / f"{name}.md")

def make_all_tables(cfg):
    res = ROOT / cfg["paths"]["results"]; out = ROOT / cfg["paths"]["tables"]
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
    t2 = T[["dataset", "estimator", "n", "bias", "mae", "rmse", "spearman", "calib_slope"]].copy()
    t2["dataset"] = t2.dataset.map(DS_LAB); t2["estimator"] = t2.estimator.map(lambda e: LAB.get(e, e)); t2 = t2.round(3)
    t2.columns = ["Dataset", "Estimator", "Cells", "Bias", "MAE", "RMSE", "Spearman rho", "Calibration slope"]; _save(t2, out, "table2_estimator_errors")
    # Table 3: primary paired tests
    P = pd.read_csv(res / "paired_tests.csv")
    t3 = P[["dataset", "baseline", "n_units", "n_clusters", "mae_a", "mae_b", "rel_reduction", "rel_reduction_ci", "med_rel_reduction", "wilcoxon_p", "wilcoxon_p_holm", "boot_p_holm", "rank_biserial", "supported", "supported_strict", "wilcoxon_p_group_holm", "supported_group_level"]].copy()
    t3["dataset"] = t3.dataset.map(DS_LAB); t3["baseline"] = t3.baseline.map(lambda e: LAB.get(e, e))
    t3["rel_reduction_ci"] = t3.rel_reduction_ci.map(lambda s: "" if pd.isna(s) else "[" + ", ".join(f"{x:.2f}" for x in ast.literal_eval(s)) + "]")
    t3 = t3.round(4); t3.columns = ["Dataset", "Baseline", "Cells", "Groups", "MAE kNNDM", "MAE baseline", "Rel. MAE reduction", "95% CI", "Rel. reduction of median |error|", "Wilcoxon p", "Holm p (Wilcoxon)", "Holm p (bootstrap)", "Rank-biserial r", "Supported (pre-registered)", "Supported (strict)", "Holm p (group-level Wilcoxon)", "Supported (group-level)"]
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
