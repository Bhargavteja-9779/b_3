#!/usr/bin/env python
"""Build the Frontiers-style manuscript DOCX (and PDF if LibreOffice is present) from manuscript/src/*.md.
EVERY number in the text comes from a {{token}} resolved against results/*.csv|json -> unresolved tokens abort the build.
Writes supplementary/claims_ledger.csv (token, raw value, rendered text, source file) = machine-generated claim/evidence trail.
Syntax in the .md sources:  # H1, ## H2, ### H3, blank-line paragraphs, '- ' bullets, **bold**, *italic*, ^sup^, ~sub~,
  {{key}} {{key|3}} {{key|pct}} {{key|p}}     numeric tokens (default: 2 decimals; ints as is; |p = p-value format),
  [@key1; @key2] parenthetical citation, @key narrative citation (keys in supplementary/references_verified.json),
  ::fig <file in figures/> | <width mm> | <caption>      ::table <file in tables/ without .csv> | <caption> | <font pt>"""
import argparse, ast, json, pathlib, re, subprocess, sys
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; CODE = HERE.parent; SUB = CODE.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(CODE))
from docx_builder import Manuscript, add_runs

class Tokens:
    def __init__(self, res: pathlib.Path, extra_dirs=()):
        self.v, self.src = {}, {}; self.ledger = []; self.res = res; self._load(res)
    def put(self, k, val, src):
        if isinstance(val, (np.floating, np.integer)): val = val.item()
        self.v[k] = val; self.src[k] = src
    def _load(self, res):
        def rd(n): return pd.read_csv(res / n) if (res / n).exists() and (res / n).stat().st_size > 5 else None
        sc, raw = rd("scenarios.csv"), rd("raw_results.csv")
        if sc is not None:
            self.put("n.scenarios", len(sc), "scenarios.csv")
            for d, g in sc.groupby("dataset"): self.put(f"n.scenarios.{d}", len(g), "scenarios.csv"); self.put(f"n.groups.{d}", g.target_group.nunique(), "scenarios.csv")
        for d in ("soynam", "rice", "wheat"):
            f = res / f"dataset_{d}.json"
            if f.exists():
                for k, v in json.loads(f.read_text()).items():
                    if isinstance(v, (int, float, str)): self.put(f"ds.{d}.{k}", v, f"dataset_{d}.json")
        w = rd("wide_results.csv")
        if w is not None:
            self.put("n.cells.total", len(w[w.model == "gblup"]), "wide_results.csv")
            g = w[w.model == "gblup"]; self.put("n.scenario_traits.gblup", len(g), "wide_results.csv"); self.put("n.scenarios.analysed", g.scenario.nunique(), "wide_results.csv")
            for d, gd in g.groupby("dataset"):
                self.put(f"n.scenario_traits.{d}", len(gd), "wide_results.csv"); self.put(f"n.traits.{d}", gd.trait.nunique(), "wide_results.csv")
                self.put(f"mean_realized.{d}", gd.realized.mean(), "wide_results.csv"); self.put(f"sd_realized.{d}", gd.realized.std(), "wide_results.csv")
                self.put(f"min_realized.{d}", gd.realized.min(), "wide_results.csv"); self.put(f"max_realized.{d}", gd.realized.max(), "wide_results.csv")
            for m, gm in w.groupby("model"): self.put(f"n.scenario_traits.model.{m}", len(gm), "wide_results.csv"); self.put(f"mean_realized.model.{m}", gm.realized.mean(), "wide_results.csv")
        for n, key, cols, src in (("estimator_error_table.csv", ("dataset", "model", "estimator"), ["n", "bias", "mae", "rmse", "median_error", "spearman", "calib_slope", "mean_realized", "sd_realized"], "err"),
                                  ("paired_tests.csv", ("dataset", "baseline"), ["n_units", "n_clusters", "mae_a", "mae_b", "wilcoxon_p", "wilcoxon_p_holm", "boot_p_holm", "rank_biserial", "median_delta", "rel_reduction", "med_rel_reduction", "supported", "supported_strict", "wilcoxon_p_group", "wilcoxon_p_group_holm", "supported_group_level", "n_groups_tested", "rank_biserial_group", "mean_delta", "delta_ci_lo", "delta_ci_hi"], "pt"),
                                  ("signed_error_tests.csv", ("dataset", "estimator"), ["mean_signed_error", "median_signed_error", "frac_optimistic", "ci_lo", "ci_hi", "boot_p", "wilcoxon_p", "wilcoxon_p_holm_h1", "n"], "se"),
                                  ("ablation_table.csv", ("dataset", "estimator"), ["n", "mae", "bias"], "abl"),
                                  ("sensitivity_table.csv", ("dataset", "variant", "estimator"), ["n", "bias", "mae", "mean_realized"], "sens"),
                                  ("baseline_sensitivity_table.csv", ("dataset", "estimator"), ["n", "bias", "mae", "share_lower_error_than_knndm"], "iws"),
                                  ("cd_matched_tests.csv", ("dataset", "baseline"), ["n_units", "mae_a", "mae_b", "bias_knndm", "bias_baseline", "wilcoxon_p", "wilcoxon_p_holm", "med_rel_reduction"], "cdm"),
                                  ("reml_study_errors.csv", ("dataset", "estimator"), ["n", "bias", "mae", "frac_optimistic", "mean_realized", "mean_h2_reml"], "rs"),
                                  ("reml_study_tests.csv", ("dataset", "baseline"), ["n_units", "mae_a", "mae_b", "med_rel_reduction", "wilcoxon_p_holm", "supported", "significantly_worse"], "rt"),
                                  ("noise_floor.csv", ("dataset",), ["mean_se_realized", "mae_floor", "median_n_target"], "noise"),
                                  ("win_rates.csv", ("dataset", "estimator"), ["win_rate", "n"], "win"),
                                  ("error_analysis_corr.csv", ("estimator", "variable"), ["spearman", "n"], "ea"),
                                  ("recalibration_table.csv", ("dataset", "estimator", "method"), ["n", "bias", "mae", "mae_lo", "mae_hi"], "recal"),
                                  ("conformal_table.csv", ("dataset", "estimator", "method", "scope"), ["coverage", "cov_lo", "cov_hi", "group_coverage", "mean_width", "n_groups", "frac_groups_ge_80pct"], "cf"),
                                  ("decision_table.csv", ("dataset", "estimator", "tau"), ["fgr", "fgr_lo", "fgr_hi", "fsr", "fsr_lo", "fsr_hi", "bacc", "n", "n_truth_neg", "n_truth_pos"], "dec"),
                                  ("recal_paired_tests.csv", ("dataset", "proposed", "baseline"), ["mae_a", "mae_b", "wilcoxon_p_holm", "med_rel_reduction", "rel_reduction", "rank_biserial"], "rp"),
                                  ("relatedness_gap_table.csv", ("scheme", "dataset"), ["n", "spearman_W_vs_optimism"], "gap")):
            t = rd(n)
            if t is None: continue
            if src == "gap": t["dataset"] = t.get("dataset", pd.Series(["all"] * len(t))).fillna("all")
            if src == "pt":      # primary rows (proposed = knndm) keep the short key pt.<dataset>.<baseline>; ladder rows get ptl.<dataset>.<proposed>.<baseline>
                for _, r in t[t.proposed != "knndm"].iterrows():
                    for c in cols:
                        if c in r and not (isinstance(r[c], float) and np.isnan(r[c])): self.put(f"ptl.{r.dataset}.{r.proposed}.{r.baseline}.{c}", r[c], n)
                t = t[t.proposed == "knndm"]
            for _, r in t.iterrows():
                for c in cols:
                    if c in r and not (isinstance(r[c], float) and np.isnan(r[c])):
                        self.put(f"{src}." + ".".join(str(r[k]) for k in key) + f".{c}", r[c], n)
                if src == "err" and isinstance(r.get("bias_ci"), str):
                    lo, hi = ast.literal_eval(r["bias_ci"]); k = f"err.{r.dataset}.{r.model}.{r.estimator}"; self.put(k + ".bias_lo", lo, n); self.put(k + ".bias_hi", hi, n)
                    lo, hi = ast.literal_eval(r["mae_ci"]); self.put(k + ".mae_lo", lo, n); self.put(k + ".mae_hi", hi, n)
                if src == "pt" and isinstance(r.get("rel_reduction_ci"), str):
                    lo, hi = ast.literal_eval(r["rel_reduction_ci"]); k = f"pt.{r.dataset}.{r.baseline}"; self.put(k + ".rel_lo", lo, n); self.put(k + ".rel_hi", hi, n)
        ce = rd("cells.csv")
        if ce is not None:
            cg = ce[ce.model == "gblup"]; self.put("n.cells.gblup", len(cg), "cells.csv")
            for d, g in cg.groupby("dataset"): self.put(f"n.cells.{d}", len(g), "cells.csv"); self.put(f"n.cell_groups.{d}", g.target_group.nunique(), "cells.csv")
            self.put("n.cells.nongblup", int((ce.model != "gblup").sum()), "cells.csv")
        if raw is not None:
            ex = raw[raw.status == "excluded"].drop_duplicates(["scenario", "trait"]); self.put("n.excluded", len(ex), "raw_results.csv")
            self.put("n.excluded.rice", int(ex.scenario.str.startswith("rice").sum()), "raw_results.csv")
        ls = rd("ladder_strata.csv")
        if ls is not None:
            for _, r in ls.iterrows():
                k = f"ls.{r.dataset}.{'extrap' if r.extrapolated else 'interp'}.{r.estimator}"
                for c in ("n", "bias", "mae"): self.put(f"{k}.{c}", r[c], "ladder_strata.csv")
            for d, g in ls[ls.estimator == "rli_lin"].groupby("dataset"):
                self.put(f"ls.{d}.share_extrap", g[g.extrapolated].n.sum() / g.n.sum(), "ladder_strata.csv")
        rc_ = rd("recalibration_table.csv")
        if rc_ is not None:
            x = rc_[(rc_.estimator == "rcv") & rc_.method.isin(["raw", "offset"])].pivot(index="dataset", columns="method", values="mae"); red = 1 - x["offset"] / x["raw"]
            for d, v in red.items(): self.put(f"recal.red.{d}", v, "recalibration_table.csv")
            self.put("recal.red.min", red.min(), "recalibration_table.csv"); self.put("recal.red.max", red.max(), "recalibration_table.csv")
        ls_ = rd("lambda_sensitivity.csv")
        if ls_ is not None:
            for d, g in ls_.groupby("dataset"):
                for c in ("h2_he", "h2_reml", "r_he", "r_reml", "range_fixed"): self.put(f"lam.{d}.{c}", g[c].mean(), "lambda_sensitivity.csv")
                self.put(f"lam.{d}.n", len(g), "lambda_sensitivity.csv"); self.put(f"lam.{d}.gain", (g.r_reml - g.r_he).mean(), "lambda_sensitivity.csv")
            sy = ls_[ls_.dataset == "soynam"]
            for tname, gt in sy.groupby("trait"): self.put(f"lam.soynam.trait.{tname}.h2_he", gt.h2_he.mean(), "lambda_sensitivity.csv"); self.put(f"lam.soynam.trait.{tname}.h2_reml", gt.h2_reml.mean(), "lambda_sensitivity.csv")
        cc_ = rd("cluster_check.csv")
        if cc_ is not None:
            for _, r in cc_.iterrows():
                for c in ("n_cells", "n_groups", "icc", "design_effect", "eff_n", "p_group_holm", "p_cell_holm"): self.put(f"cc.{r.dataset}.{r.baseline}.{c}", r[c], "cluster_check.csv")
            self.put("cc.max_icc", cc_.icc.max(), "cluster_check.csv"); self.put("cc.max_deff", cc_.design_effect.max(), "cluster_check.csv"); self.put("cc.min_neff_ratio", (cc_.eff_n / cc_.n_cells).min(), "cluster_check.csv")
            pt0 = rd("paired_tests.csv")
            if pt0 is not None and "family" in pt0.columns:
                m_ = pt0[(pt0.family == "primary") & pt0.supported].merge(cc_[["dataset", "baseline", "group_level_significant"]], on=["dataset", "baseline"])
                self.put("pcount.group_signflip", int(m_.group_level_significant.sum()), "cluster_check.csv")
        pt_ = rd("paired_tests.csv")
        if pt_ is not None and "family" in pt_.columns:
            pr = pt_[pt_.family == "primary"]
            self.put("pcount.n_tests", len(pr), "paired_tests.csv"); self.put("pcount.supported", int(pr.supported.sum()), "paired_tests.csv")
            self.put("pcount.strict", int(pr.supported_strict.sum()), "paired_tests.csv"); self.put("pcount.group_level", int(pr.supported_group_level.sum()), "paired_tests.csv")
            for d, g in pr.groupby("dataset"): self.put(f"pcount.supported.{d}", int(g.supported.sum()), "paired_tests.csv"); self.put(f"pcount.strict.{d}", int(g.supported_strict.sum()), "paired_tests.csv")
            ka_ = pt_[pt_.proposed == "knndm"]; sig_ = ka_.wilcoxon_p_holm < 0.05
            self.put("pcount.all_n", len(ka_), "paired_tests.csv"); self.put("pcount.all_better", int((sig_ & (ka_.mae_a < ka_.mae_b)).sum()), "paired_tests.csv")
            self.put("pcount.all_worse", int((sig_ & (ka_.mae_a > ka_.mae_b)).sum()), "paired_tests.csv"); self.put("pcount.all_undecided", int((~sig_).sum()), "paired_tests.csv")
            nl = pt_[(pt_.proposed == "knndm") & (pt_.baseline == "null_mean")]
            for _, r in nl.iterrows(): self.put(f"pcount.null_worse.{r.dataset}", bool(r.med_rel_reduction < 0 and r.wilcoxon_p_holm < 0.05), "paired_tests.csv")
        if ce is not None:
            for (d, c), g in cg.groupby(["dataset", "condition"]):
                for e in ("rcv", "ccv", "gcv", "knndm", "rli_lin", "cd_theory", "iwcv"):
                    if e in g.columns and g[e].notna().any():
                        err = (g[e] - g.realized).dropna(); self.put(f"cond.{d}.{c}.{e}.bias", err.mean(), "cells.csv"); self.put(f"cond.{d}.{c}.{e}.mae", err.abs().mean(), "cells.csv"); self.put(f"cond.{d}.{c}.n", len(g), "cells.csv")
                self.put(f"cond.{d}.{c}.mean_realized", g.realized.mean(), "cells.csv")
            for d, g in cg.groupby("dataset"):
                for tau in (0.3, 0.5): self.put(f"npos.{d}.{tau}", int((g.realized >= tau).sum()), "cells.csv")
        ct = rd("conformal_table.csv")
        if ct is not None:
            lg = ct[ct.scope == "logo"]
            self.put("cf.max_dev_logo_pp", float((lg.coverage - 0.9).abs().max() * 100), "conformal_table.csv")
        et = rd("estimator_error_table.csv")
        if et is not None:
            sec = et[(et.model != "gblup") & et.estimator.isin(["rcv", "knndm", "gcv", "null_mean"])].pivot_table(index=["dataset", "model"], columns="estimator", values=["bias", "mae"])
            self.put("sec.n_combos", len(sec), "estimator_error_table.csv")
            self.put("sec.knndm_smaller_abs_bias", int((sec["bias"]["knndm"].abs() < sec["bias"]["rcv"].abs()).sum()), "estimator_error_table.csv")
            self.put("sec.max_abs_bias_knndm", float(sec["bias"]["knndm"].abs().max()), "estimator_error_table.csv")
            self.put("sec.min_bias_rcv", float(sec["bias"]["rcv"].min()), "estimator_error_table.csv"); self.put("sec.max_bias_rcv", float(sec["bias"]["rcv"].max()), "estimator_error_table.csv")
            self.put("sec.knndm_mae_lt_rcv", int((sec["mae"]["knndm"] < sec["mae"]["rcv"]).sum()), "estimator_error_table.csv")
            self.put("sec.knndm_mae_lt_gcv", int((sec["mae"]["knndm"] < sec["mae"]["gcv"]).sum()), "estimator_error_table.csv")
            self.put("sec.knndm_mae_lt_null", int((sec["mae"]["knndm"] < sec["mae"]["null_mean"]).sum()), "estimator_error_table.csv")
        ms = rd("model_selection.csv")
        if ms is not None:
            for (d, e), g in ms.groupby(["dataset", "estimator"]):
                self.put(f"ms.{d}.{e}.tau", g.kendall_tau.mean(), "model_selection.csv"); self.put(f"ms.{d}.{e}.regret", g.regret.mean(), "model_selection.csv"); self.put(f"ms.{d}.{e}.n", len(g), "model_selection.csv")
        if ms is not None:
            for e, g in ms.groupby("estimator"):
                self.put(f"ms.{e}.tau", g.kendall_tau.mean(), "model_selection.csv"); self.put(f"ms.{e}.regret", g.regret.mean(), "model_selection.csv"); self.put(f"ms.{e}.n", len(g), "model_selection.csv")
        ct = rd("cost_table.csv")
        if ct is not None:
            for _, r in ct.iterrows(): self.put(f"cost.{r.pool_size}.{re.sub('[^a-z0-9]+', '_', r.step.lower()).strip('_')}", r.seconds, "cost_table.csv")
        rt_ = rd("reml_study_tests.csv")
        if rt_ is not None:
            pr_ = rt_[rt_.baseline != "null_mean"]
            self.put("rt.n_primary", len(pr_), "reml_study_tests.csv"); self.put("rt.n_supported", int(pr_.supported.sum()), "reml_study_tests.csv")
            self.put("rt.n_better_all", int(((rt_.wilcoxon_p_holm < 0.05) & (rt_.mae_a < rt_.mae_b)).sum()), "reml_study_tests.csv")
            self.put("rt.n_worse_all", int(rt_.significantly_worse.sum()), "reml_study_tests.csv"); self.put("rt.n_all", len(rt_), "reml_study_tests.csv")
        sn_ = rd("sensitivity_table.csv")
        if sn_ is not None:
            b_ = sn_[sn_.variant == "baseline_HE_k5"].set_index(["dataset", "estimator"]).bias
            sh_ = [abs(r.bias - b_[(r.dataset, r.estimator)]) for r in sn_.itertuples() if r.variant != "baseline_HE_k5"]
            self.put("sens.max_bias_shift", max(sh_), "sensitivity_table.csv")
        iw_ = rd("baseline_sensitivity_table.csv")
        if iw_ is not None:
            iv_ = iw_[iw_.estimator.str.startswith("iw_")]
            for d_, g_ in iv_.groupby("dataset"):
                self.put(f"iws.{d_}.iw_min_mae", g_.mae.min(), "baseline_sensitivity_table.csv"); self.put(f"iws.{d_}.iw_max_mae", g_.mae.max(), "baseline_sensitivity_table.csv")
                self.put(f"iws.{d_}.iw_min_bias", g_.bias.min(), "baseline_sensitivity_table.csv"); self.put(f"iws.{d_}.iw_max_bias", g_.bias.max(), "baseline_sensitivity_table.csv")
            self.put("iws.n_variants", iv_.estimator.nunique() - 1, "baseline_sensitivity_table.csv")
        sc_ = rd("scaling_table.csv")
        if sc_ is not None:
            slug = lambda x: re.sub("[^a-z0-9]+", "_", x.lower()).strip("_")
            for _, r in sc_.iterrows():
                self.put(f"scal.{int(r.pool_size)}.{slug(r.step)}", r.seconds, "scaling_table.csv")
            for n_, g in sc_.groupby("pool_size"): self.put(f"scal.{int(n_)}.mem_mb", g.delta_rss_mb.max(), "scaling_table.csv")
            for n_, g in sc_.groupby("pool_size"):
                t_ = {slug(r.step): r.seconds for _, r in g.iterrows()}
                self.put(f"scal.{int(n_)}.knndm_specific", t_["ward_linkage"] + t_["knndm_fold_search"], "scaling_table.csv")
                self.put(f"scal.{int(n_)}.knndm_total", t_["kernel_distance_matrix"] + t_["ward_linkage"] + t_["knndm_fold_search"] + t_["knndm_cv_given_folds"], "scaling_table.csv")
                self.put(f"scal.{int(n_)}.rcv_total", t_["kernel_distance_matrix"] + t_["random_5_fold_cv_1_repeat"], "scaling_table.csv")
            m4_ = float(sc_[sc_.pool_size == sc_.pool_size.max()].delta_rss_mb.max()); ram_ = json.loads((res / "scaling_summary.json").read_text())["hardware"]["ram_gb"]
            self.put("scal.extrap_n_ram", int(round(sc_.pool_size.max() * (ram_ * 1024 / m4_) ** 0.5, -2)), "scaling_table.csv + scaling_summary.json (quadratic extrapolation of memory, not measured)")
            sj_ = json.loads((res / "scaling_summary.json").read_text())
            for k_, v_ in sj_["exponent"].items(): self.put(f"scal.exp.{slug(k_)}", v_, "scaling_summary.json")
            sm_ = rd("scaling_models.csv")
            for _, r in sm_.iterrows(): self.put(f"scal.model.{slug(r.model.split('(')[0])}", r.seconds, "scaling_models.csv")
        import yaml
        cfgd = yaml.safe_load((CODE / "config" / "default.yaml").read_text()); est_ = cfgd.get("estimators", {})
        self.put("design.n_candidates", est_.get("knndm_candidates"), "config/default.yaml")
        dl = (SUB / "supplementary/experiment_design.md").read_text().split("## Deviations log")[-1]
        self.put("design.n_deviations", len(re.findall(r"^\d+\. ", dl, flags=re.M)), "supplementary/experiment_design.md")
        for extra in sorted(res.glob("tokens_*.json")):
            for k, v in json.loads(extra.read_text()).items(): self.put(k, v, extra.name)
    def fmt(self, key, spec):
        if key not in self.v: raise KeyError(f"unresolved token {{{{{key}}}}} (no such result)")
        v = self.v[key]; out = None
        if isinstance(v, str): out = v
        elif isinstance(v, (bool, np.bool_)): out = "yes" if v else "no"
        elif spec and spec[0] == "s" and spec[1:].isdigit(): out = f"{v:+.{int(spec[1:])}f}"
        elif spec == "p": out = "< 0.001" if v < 0.001 else f"{v:.3f}"
        elif spec == "pct": out = f"{100 * v:.0f}%"
        elif spec and spec.isdigit(): out = f"{v:.{int(spec)}f}"
        elif isinstance(v, int) or float(v).is_integer() and abs(v) >= 10: out = f"{int(v):,}"
        else: out = f"{v:.2f}"
        if isinstance(v, float) and v < 0: out = out.replace("-", "−")
        self.ledger.append(dict(token=key + (f"|{spec}" if spec else ""), raw=v, rendered=out, source=self.src[key])); return out
    def render(self, text):
        return re.sub(r"\{\{([^}|]+)(?:\|([^}]*))?\}\}", lambda m: self.fmt(m.group(1).strip(), (m.group(2) or "").strip()), text)

def parse_name(a):
    """-> (surname, initials). Handles 'Last, First', 'First Last' and glued 'LastFirst' records."""
    a = a.strip()
    if "," in a: last, first = [x.strip() for x in a.split(",", 1)]
    elif " " in a: parts = a.split(); last, first = parts[-1], " ".join(parts[:-1])
    else:
        m = re.match(r"^([A-ZÀ-Ý][a-zà-ÿ]+)([A-ZÀ-Ý][a-zà-ÿ].*)$", a); last, first = (m.group(1), m.group(2)) if m else (a, "")
    ini = "".join(c + "." for c in re.findall(r"(?:^|[\s\-‐])([A-Za-zÀ-ÿ])", first)) if first else ""
    return last, ini

class Citer:
    def __init__(self, refs): self.refs = refs; self.used = []
    def _a(self, k):
        r = self.refs[k]; au = [parse_name(a)[0] for a in r["authors"]]
        s = au[0] if len(au) == 1 else (f"{au[0]} and {au[1]}" if len(au) == 2 else f"{au[0]} et al.")
        return s, r.get("citation_year") or r["year"]
    def cite(self, k):
        if k not in self.refs: raise KeyError(f"citation key not in references_verified.json: {k}")
        if k not in self.used: self.used.append(k)
    def render(self, text):
        def paren(m):
            ks = [x.strip().lstrip("@") for x in m.group(1).split(";")]; out = []
            for k in ks: self.cite(k); a, y = self._a(k); out.append(f"{a}, {y}")
            return "(" + "; ".join(out) + ")"
        text = re.sub(r"\[(@[^\]]+)\]", paren, text)
        def narr(m):
            k = m.group(1); self.cite(k); a, y = self._a(k); return f"{a} ({y})"
        return re.sub(r"(?<![\w.])@([a-z]+\d{4}[a-z]?)", narr, text)
    def reference_list(self):
        out = []
        for k in sorted(self.used, key=lambda k: (self.refs[k]["authors"][0].lower(), self.refs[k].get("citation_year") or self.refs[k]["year"])):
            r = self.refs[k]; au = []
            for a in r["authors"][:6]:
                l, i = parse_name(a); au.append(f"{l}, {i}".strip().rstrip(","))
            more = len(r["authors"]) > 6
            auth = (", ".join(au) + ", et al.") if more else (", ".join(au[:-1]) + ", & " + au[-1] if len(au) > 1 else au[0])
            vol = f" {r['volume']}" if r.get("volume") else ""; iss = f"({r['issue']})" if r.get("issue") else ""; pg = f", {r['pages']}" if r.get("pages") else ""
            doi = f" https://doi.org/{r['doi']}" if r.get("doi") else ""
            out.append(f"{auth} ({r.get('citation_year') or r['year']}). {r['title'].rstrip('.')}. *{r.get('venue') or ''}*{vol}{iss}{pg}.{doi}")
        return out

def build(mode, out_dir):
    res = CODE / ("results" if mode == "full" else "results_quick"); fig = CODE / ("figures" if mode == "full" else "figures_quick"); tab = CODE / ("tables" if mode == "full" else "tables_quick")
    T = Tokens(res); refs = json.loads((SUB / "supplementary/references_verified.json").read_text())
    for k, ov in json.loads((SUB / "supplementary/reference_overrides.json").read_text()).items():
        if k in refs: refs[k].update(ov)
    C = Citer(refs)
    M = Manuscript(); src = SUB / "manuscript/src"; front = {}
    for line in (src / "00_front.md").read_text().splitlines():
        if ":" in line and not line.startswith("#"): k, v = line.split(":", 1); front[k.strip()] = v.strip()
    M.title(front["title"]); M.para(front.get("authors", ""), 10.5, space_after=2); M.para(front.get("affiliations", ""), 9.5, space_after=2, italic=True); M.para(front.get("correspondence", ""), 9.5, space_after=2); counts_par = M.para("", 9.5, space_after=8); wc = {"abstract": 0, "main": 0}
    in_abs = False
    for f in sorted(src.glob("[0-9][0-9]_*.md")):
        if f.name.startswith("00_"): continue
        body = f.read_text(); paras = re.split(r"\n\s*\n", body.strip())
        for blk in paras:
            blk = blk.strip()
            if not blk: continue
            if blk.startswith("::fig"):
                p = [x.strip() for x in re.split(r"\s\|\s", blk[5:])]; M.figure(fig / p[0], C.render(T.render(p[2])), int(p[1])); continue
            if blk.startswith("::table"):
                p = [x.strip() for x in re.split(r"\s\|\s", blk[7:])]; df = pd.read_csv(tab / f"{p[0]}.csv").fillna("")
                for c in df.columns:
                    if df[c].dtype.kind == "f": df[c] = df[c].map(lambda x: f"{x:.3g}" if abs(x) < 0.001 and x != 0 else f"{x:.3f}".rstrip("0").rstrip("."))
                M.table(df, C.render(T.render(p[1])), font=float(p[2]) if len(p) > 2 else 7.5); continue
            for line in blk.split("\n"):
                line = C.render(T.render(line))
                if f.name.startswith("01_") and not line.startswith(("# ", "**Keywords")): wc["abstract"] += len(line.split())
                elif f.name[:2] in ("02", "03", "04", "05") and not line.startswith("#"): wc["main"] += len(line.split())
                if line.startswith("### "): M.h(line[4:], 3)
                elif line.startswith("## "): M.h(line[3:], 2)
                elif line.startswith("# "): M.h(line[2:], 1)
                elif line.startswith("- "): M.bullet(line[2:])
                else: M.para(line, align="justify")
    add_runs(counts_par, f"Word counts: abstract {wc['abstract']}; main text {wc['main']:,} (Introduction to Discussion, excluding abstract, headings, captions, tables and references). {M.fig_n} figures, {M.tab_n} tables, {len(C.used)} references.", 9.5, italic=True)
    M.h("References", 1); M.references(C.reference_list())
    out_dir.mkdir(parents=True, exist_ok=True); docx = out_dir / "Final_Manuscript.docx"; M.save(docx, title=front["title"])
    led = pd.DataFrame(T.ledger); (SUB / "supplementary").mkdir(exist_ok=True); led.to_csv(SUB / "supplementary/claims_ledger.csv", index=False)
    print(f"saved {docx}; {len(led)} token substitutions; {len(C.used)} references cited")
    return docx

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", default="full"); ap.add_argument("--pdf", action="store_true"); a = ap.parse_args()
    d = build(a.mode, SUB / "manuscript")
    if a.pdf: subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(d.parent), str(d)], check=False, capture_output=True, timeout=300)
