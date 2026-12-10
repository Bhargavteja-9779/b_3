"""Statistical procedures. Unit of analysis for paired comparisons = (target group x trait x condition) cell, replicate-averaged;
confidence intervals and a second p-value use a CLUSTER bootstrap that resamples target groups (families / subpopulations / clusters),
because cells of the same group share the target set and are not independent."""
import numpy as np
from scipy.stats import rankdata, wilcoxon

def holm(pvals):
    p = np.asarray(pvals, float); idx = np.argsort(p); m = len(p); adj = np.empty(m); run = 0.0
    for r, i in enumerate(idx):
        run = max(run, (m - r) * p[i]); adj[i] = min(1.0, run)
    return adj

def rank_biserial(d):
    d = np.asarray(d); d = d[d != 0]
    if len(d) == 0: return 0.0
    ranks = rankdata(np.abs(d))                       # average ranks for ties
    return float((ranks[d > 0].sum() - ranks[d < 0].sum()) / ranks.sum())

def cluster_bootstrap(values, clusters, stat, n_boot=10000, seed=0):
    """Resample clusters with replacement; returns (point, lo, hi, p_two_sided_vs_0)."""
    rng = np.random.default_rng(seed); values = np.asarray(values, float); clusters = np.asarray(clusters)
    uc = np.unique(clusters); idx = {c: np.where(clusters == c)[0] for c in uc}
    pt = stat(values); boots = np.empty(n_boot)
    for b in range(n_boot):
        pick = rng.choice(uc, size=len(uc), replace=True)
        boots[b] = stat(values[np.concatenate([idx[c] for c in pick])])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    p = 2 * min((boots <= 0).mean(), (boots >= 0).mean()); p = max(p, 1.0 / n_boot)
    return float(pt), float(lo), float(hi), float(min(p, 1.0))

def paired_abs_error_test(err_a, err_b, clusters, n_boot=10000, seed=0):
    """Compare |error| of estimator A (proposed) vs B (baseline) over matched units. Delta = |e_B| - |e_A| (positive = A better)."""
    a, b = np.abs(np.asarray(err_a, float)), np.abs(np.asarray(err_b, float))
    m = ~(np.isnan(a) | np.isnan(b)); a, b, cl = a[m], b[m], np.asarray(clusters)[m]
    d = b - a
    out = dict(n_units=int(m.sum()), n_clusters=int(len(np.unique(cl))), mae_a=float(a.mean()), mae_b=float(b.mean()))
    if m.sum() < 6 or np.all(d == 0):
        return dict(out, wilcoxon_p=np.nan, rank_biserial=np.nan, median_delta=np.nan, rel_reduction=np.nan)
    out["wilcoxon_p"] = float(wilcoxon(d, zero_method="wilcox").pvalue)
    out["rank_biserial"] = rank_biserial(d); out["median_delta"] = float(np.median(d))
    out["rel_reduction"] = float((b.mean() - a.mean()) / b.mean()) if b.mean() > 0 else np.nan       # on MAE (mean |error|)
    out["median_abs_err_a"], out["median_abs_err_b"] = float(np.median(a)), float(np.median(b))
    out["med_rel_reduction"] = float((np.median(b) - np.median(a)) / np.median(b)) if np.median(b) > 0 else np.nan   # pre-registered effect-size criterion
    # robustness (exploratory, NOT pre-registered): average the paired differences within each target group first, then Wilcoxon over groups (n = number of groups)
    gm = np.array([d[cl == c].mean() for c in np.unique(cl)])
    out["n_groups_tested"] = int(len(gm)); out["wilcoxon_p_group"] = float(wilcoxon(gm, zero_method="wilcox").pvalue) if len(gm) >= 5 and np.any(gm != 0) else np.nan
    out["rank_biserial_group"] = rank_biserial(gm)
    # cluster bootstrap on the paired mean difference and on relative reduction
    pt, lo, hi, p = cluster_bootstrap(d, cl, np.mean, n_boot, seed)
    out.update(mean_delta=pt, delta_ci_lo=lo, delta_ci_hi=hi, boot_p=p)
    # relative MAE reduction CI: resample clusters on both vectors jointly
    rng = np.random.default_rng(seed + 1); uc = np.unique(cl); idx = {c: np.where(cl == c)[0] for c in uc}; rr = np.empty(n_boot)
    for i in range(n_boot):
        pick = np.concatenate([idx[c] for c in rng.choice(uc, len(uc), replace=True)])
        rr[i] = (b[pick].mean() - a[pick].mean()) / max(b[pick].mean(), 1e-12)
    out["rel_reduction_ci"] = [float(np.percentile(rr, 2.5)), float(np.percentile(rr, 97.5))]
    return out
