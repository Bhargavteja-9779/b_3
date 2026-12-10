"""Relatedness-ladder interpolation (RLI), Addendum A / N1 of the pre-registered design.
Idea: CV designs differ in how close validation lines are to their training lines. Running a *ladder* of target-independent designs gives
pairs (u, r): mean nearest-neighbour genomic distance of the validation lines to the training part, and the CV accuracy. The deployment
accuracy is read off the fitted accuracy-vs-distance relation at the target's mean nearest-neighbour distance u_T (genotypes only).
No parameter is chosen with realised accuracy."""
import numpy as np
from scipy.cluster.hierarchy import fcluster
from . import folds as F

def ladder_folds(Dpp, link, k, qs, rng, groups=None):
    """name -> fold labels. Designs: 'rand' (q = n), 'q<q>' (Ward clusters, one balanced random cluster->fold assignment), optional 'group'."""
    out = {"rand": F.random_folds(len(Dpp), k, rng)}
    for q in qs:
        lab = fcluster(link, q, criterion="maxclust") - 1; qa = lab.max() + 1
        if qa < k: continue
        sizes = np.bincount(lab, minlength=qa)
        fc = np.arange(qa) if qa == k else F._assign_clusters(sizes, k, rng)
        out[f"q{q}"] = fc[lab]
    if groups is not None and len(np.unique(groups)) >= 3: out["group"] = F.group_folds(groups)
    return out

def design_profile(Dpp, folds):
    """Mean nearest-neighbour distance of validation lines to the training part of their fold."""
    return float(np.mean(F.nn_dist_cv(Dpp, folds)))

def _pava_decreasing(x, y):
    """Non-increasing isotonic regression of y on x (pool-adjacent-violators); returns fitted values in the order of sorted x."""
    o = np.argsort(x, kind="stable"); ys = np.asarray(y, float)[o]; w = np.ones(len(ys))
    vals, wts, cnt = list(-ys), list(w), [1] * len(ys)          # decreasing y == increasing -y
    i = 0
    while i < len(vals) - 1:
        if vals[i] > vals[i + 1] + 1e-15:
            tw = wts[i] + wts[i + 1]; vals[i] = (vals[i] * wts[i] + vals[i + 1] * wts[i + 1]) / tw; wts[i] = tw; cnt[i] += cnt[i + 1]
            del vals[i + 1], wts[i + 1], cnt[i + 1]; i = max(i - 1, 0)
        else: i += 1
    fit = -np.repeat(vals, cnt)
    return np.asarray(x, float)[o], fit

def rli_estimate(u, r, u_target):
    """Returns dict(rli_lin, rli_iso, slope, intercept, extrapolated, u_min, u_max). u, r: ladder design profiles and CV estimates."""
    u = np.asarray(u, float); r = np.asarray(r, float); m = ~(np.isnan(u) | np.isnan(r)); u, r = u[m], r[m]
    if len(u) < 3 or np.ptp(u) < 1e-12:
        return dict(rli_lin=np.nan, rli_iso=np.nan, slope=np.nan, intercept=np.nan, extrapolated=np.nan, u_min=np.nan, u_max=np.nan)
    b, a = np.polyfit(u, r, 1)
    if b > 0: b, a = 0.0, float(r.mean())
    lin = float(np.clip(a + b * u_target, -1, 1))
    xs, fit = _pava_decreasing(u, r)
    ux, idx = np.unique(xs, return_index=True); fx = np.array([fit[xs == v].mean() for v in ux])        # collapse ties
    if u_target < ux[0] or u_target > ux[-1]: iso = a + b * u_target                                    # linear extrapolation outside the ladder range
    else: iso = float(np.interp(u_target, ux, fx))
    return dict(rli_lin=lin, rli_iso=float(np.clip(iso, -1, 1)), slope=float(b), intercept=float(a), extrapolated=bool(u_target < u.min() or u_target > u.max()),
                u_min=float(u.min()), u_max=float(u.max()))
