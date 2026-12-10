"""Addendum A / N2-N3: leave-one-group-out recalibration baselines, group-conformal accuracy intervals and decision-level metrics.
Input: results/cells.csv (GBLUP cells: realised accuracy and every estimator, replicates averaged). A 'group' is the target group
(family / subpopulation / pedigree cluster); the target group of a cell is ALWAYS excluded from its own calibration (no peeking)."""
import math
import numpy as np, pandas as pd
from ..statistics.tests import cluster_bootstrap, holm, paired_abs_error_test

def _other(C, i, scope):
    r = C.loc[i]
    return C[(C.dataset == r.dataset) & (C.target_group != r.target_group)] if scope == "logo" else C[C.dataset != r.dataset]

def calibrate(C, e, method="offset", scope="logo", min_cells=10):
    """Recalibrated estimate for every cell using only cells of other groups (scope='logo') or other datasets (scope='lodo')."""
    out = pd.Series(np.nan, index=C.index); off_used = pd.Series(np.nan, index=C.index)
    cache = {}
    for i, r in C.iterrows():
        key = (r.dataset, r.target_group) if scope == "logo" else r.dataset
        if key not in cache:
            o = _other(C, i, scope)[[e, "realized"]].dropna()
            if len(o) < min_cells: cache[key] = None
            elif method == "offset": cache[key] = (1.0, float((o.realized - o[e]).mean()))          # realised ~ 1*est + offset
            else:
                if o[e].std() < 1e-9: cache[key] = (0.0, float(o.realized.mean()))
                else: b, a = np.polyfit(o[e], o.realized, 1); cache[key] = (float(b), float(a))
        c = cache[key]
        if c is not None and not np.isnan(r[e]): out[i] = c[0] * r[e] + c[1]
    return out

def conformal(C, est, e_name, alpha=0.10, min_cells=10, scope="logo"):
    """Split-conformal interval est +/- q, q = ceil((1-alpha)(m+1))-th smallest |realised - est| among m cells of other groups/datasets.
    `est` is the (possibly recalibrated) estimate aligned with C. Returns DataFrame(lo, hi, q, covered) aligned with C."""
    res = pd.DataFrame(index=C.index, columns=["lo", "hi", "q", "covered"], dtype=float); sc = (C.realized - est).abs(); cache = {}
    for i, r in C.iterrows():
        key = (r.dataset, r.target_group) if scope == "logo" else r.dataset
        if key not in cache:
            o = sc[_other(C, i, scope).index].dropna().sort_values().to_numpy(); m = len(o)
            k = math.ceil((1 - alpha) * (m + 1)); cache[key] = (np.inf if k > m else o[k - 1]) if m + 1 > min_cells else np.nan
        q = cache[key]
        if not np.isnan(est[i]) and not np.isnan(q): res.loc[i] = [est[i] - q, est[i] + q, q, float(est[i] - q <= r.realized <= est[i] + q)]
    return res

def analyze_extension(C, cfg, res):
    cc = cfg["conformal"]; nb = min(cfg["stats"]["bootstrap"], 2000); alpha = cc["alpha"]; ests = [e for e in cc["estimators"] if e in C.columns]
    C = C.reset_index(drop=True); rec, conf, dec, S = [], [], [], {}
    est_variants = {}
    for e in ests:
        est_variants[(e, "raw")] = C[e]
        for m in ("offset", "linear"):
            est_variants[(e, m)] = calibrate(C, e, m, "logo", cc["min_calibration_cells"])
            est_variants[(e, m + "_lodo")] = calibrate(C, e, m, "lodo", cc["min_calibration_cells"])
    for (e, v), x in est_variants.items():
        for d, g in C.groupby("dataset"):
            err = (x[g.index] - g.realized).dropna()
            if len(err) < 6: continue
            sub = g.loc[err.index]; _, lo, hi, _ = cluster_bootstrap(err.abs().to_numpy(), sub.target_group.to_numpy(), np.mean, nb, seed=5)
            rec.append(dict(dataset=d, estimator=e, method=v, n=int(len(err)), bias=float(err.mean()), mae=float(err.abs().mean()), mae_lo=lo, mae_hi=hi, rmse=float(np.sqrt((err ** 2).mean()))))
    # conformal intervals around raw and offset-recalibrated estimates; LOGO (guarantee target) and LODO (stress test)
    for e in ests:
        for v, scope in (("raw", "logo"), ("offset", "logo"), ("raw", "lodo"), ("offset_lodo", "lodo")):
            x = est_variants[(e, v)]; cf = conformal(C, x, e, alpha, cc["min_calibration_cells"], scope)
            for d, g in C.groupby("dataset"):
                cv = cf.loc[g.index].dropna(subset=["covered"])
                if len(cv) < 6: continue
                sub = g.loc[cv.index]; cov_pt, lo, hi, _ = cluster_bootstrap(cv.covered.to_numpy(), sub.target_group.to_numpy(), np.mean, nb, seed=6)
                gcov = cv.covered.groupby(sub.target_group.to_numpy()).mean()
                conf.append(dict(dataset=d, estimator=e, method=v + ("" if scope == "logo" else ""), scope=scope, alpha=alpha, n=int(len(cv)), n_groups=int(len(gcov)), coverage=float(cov_pt), cov_lo=lo, cov_hi=hi,
                                 group_coverage=float(gcov.mean()), frac_groups_ge_80pct=float((gcov >= 0.8).mean()), mean_width=float((cv.hi - cv.lo).replace(np.inf, np.nan).mean()), infinite_intervals=int(np.isinf(cv.q).sum())))
    # decision-level metrics
    for tau in cc["thresholds"]:
        for e in ests + ["null_mean"]:
            if e not in C.columns: continue
            for d, g in C.groupby("dataset"):
                s = g[[e, "realized", "target_group"]].dropna()
                if len(s) < 10: continue
                neg, pos = s[s.realized < tau], s[s.realized >= tau]
                if len(neg) < 3 or len(pos) < 3: continue
                def stat(ix, what):
                    z = s.iloc[ix.astype(int)]; ng, ps = z[z.realized < tau], z[z.realized >= tau]
                    fgr = float((ng[e] >= tau).mean()) if len(ng) else np.nan; fsr = float((ps[e] < tau).mean()) if len(ps) else np.nan
                    return {"fgr": fgr, "fsr": fsr, "bacc": 1 - 0.5 * (fgr + fsr)}[what]
                row = dict(dataset=d, estimator=e, tau=tau, n=int(len(s)), n_truth_neg=int(len(neg)), n_truth_pos=int(len(pos)))
                for what in ("fgr", "fsr", "bacc"):
                    pt = stat(np.arange(len(s)), what)
                    rng = np.random.default_rng(9); cl = s.target_group.to_numpy(); uc = np.unique(cl); idx = {c: np.where(cl == c)[0] for c in uc}; bs = []
                    for _ in range(nb):
                        z = np.concatenate([idx[c] for c in rng.choice(uc, len(uc), replace=True)]); v = stat(z.astype(float), what)
                        if not np.isnan(v): bs.append(v)
                    row[what] = pt; row[what + "_lo"], row[what + "_hi"] = (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))) if bs else (np.nan, np.nan)
                dec.append(row)
    # paired tests against recalibrated baselines (separate Holm family)
    pr = []; pairs = [("knndm", "raw", "rcv", "offset"), ("knndm", "raw", "rcv", "linear"), ("rli_lin", "raw", "rcv", "offset"), ("knndm", "offset", "rcv", "offset"), ("rli_lin", "offset", "rcv", "offset")]
    for pe, pv_, be, bv in pairs:
        if (pe, pv_) not in est_variants or (be, bv) not in est_variants: continue
        for d, g in C.groupby("dataset"):
            a = (est_variants[(pe, pv_)][g.index] - g.realized); b = (est_variants[(be, bv)][g.index] - g.realized); ok = ~(a.isna() | b.isna())
            if ok.sum() < 8: continue
            r = paired_abs_error_test(a[ok], b[ok], g.target_group[ok], nb, seed=13); r.update(dataset=d, proposed=f"{pe}[{pv_}]", baseline=f"{be}[{bv}]"); pr.append(r)
    okp = [i for i, r in enumerate(pr) if not np.isnan(r.get("wilcoxon_p", np.nan))]
    if okp:
        for j, a in zip(okp, holm([pr[i]["wilcoxon_p"] for i in okp])): pr[j]["wilcoxon_p_holm"] = float(a)
    for name, rows in (("recalibration_table", rec), ("conformal_table", conf), ("decision_table", dec), ("recal_paired_tests", pr)):
        pd.DataFrame(rows).to_csv(res / f"{name}.csv", index=False); S[name] = rows
    return S
