"""Accuracy estimators. Each returns the estimate of the Pearson correlation between predictions and phenotypes in the (unseen) target.
A `fit_predict(train_idx, val_idx)` closure (indices local to the pool) hides the model."""
import numpy as np

def pearson(a, b):
    if len(a) < 3 or np.std(a) < 1e-12 or np.std(b) < 1e-12: return np.nan
    return float(np.corrcoef(a, b)[0, 1])

def wpearson(a, b, w):
    w = w / w.sum(); ma, mb = (w * a).sum(), (w * b).sum()
    va, vb = (w * (a - ma) ** 2).sum(), (w * (b - mb) ** 2).sum()
    if va < 1e-12 or vb < 1e-12: return np.nan
    return float((w * (a - ma) * (b - mb)).sum() / np.sqrt(va * vb))

def cv_estimate(fit_predict, y, folds, min_val=10, only_folds=None):
    """Mean over folds of within-fold Pearson r (same statistic as the realised target accuracy). Returns (estimate, per-fold r, oof preds)."""
    n = len(y); rs, oof = [], np.full(n, np.nan)
    for f in np.unique(folds):
        va = np.where(folds == f)[0]; tr = np.where(folds != f)[0]
        pred = fit_predict(tr, va); oof[va] = pred
        if len(va) >= min_val and (only_folds is None or f in only_folds):
            r = pearson(pred, y[va])
            if not np.isnan(r): rs.append(r)
    return (float(np.mean(rs)) if rs else np.nan), rs, oof

def repeated_random_cv(fit_predict, y, fold_list, min_val=10):
    ests, oofs = [], []
    for folds in fold_list:
        e, _, oof = cv_estimate(fit_predict, y, folds, min_val); ests.append(e); oofs.append(oof)
    return float(np.nanmean(ests)), oofs

def density_ratio_weights(nn_cv, nn_tgt, n_bins=8, clip=10.0):
    """Histogram density ratio p_target(d)/p_cv(d) on common quantile bins (clipped, add-one smoothing)."""
    edges = np.unique(np.quantile(np.concatenate([nn_cv, nn_tgt]), np.linspace(0, 1, n_bins + 1)))
    edges[0] -= 1e-9; edges[-1] += 1e-9
    hc = np.histogram(nn_cv, edges)[0] + 1.0; ht = np.histogram(nn_tgt, edges)[0] + 1.0
    ratio = (ht / ht.sum()) / (hc / hc.sum())
    b = np.clip(np.digitize(nn_cv, edges) - 1, 0, len(ratio) - 1)
    return np.minimum(ratio[b], clip)

def iw_cv_estimate(y, folds_list, oofs, nn_cv_list, nn_tgt, min_val=10, n_bins=8, clip=10.0, line_weights=None):
    """Importance-weighted CV (Sugiyama et al. 2007 idea) re-using the random-CV out-of-fold predictions.
    Default (main study): histogram density ratio of nearest-neighbour distance, 8 bins, clipped at 10.  `n_bins`, `clip` and `line_weights`
    (one pre-computed weight per pool line, e.g. from a classifier on principal components) are used only by the post-hoc sensitivity analysis."""
    ests = []
    for folds, oof, nn in zip(folds_list, oofs, nn_cv_list):
        w = density_ratio_weights(nn, nn_tgt, n_bins=n_bins, clip=clip) if line_weights is None else line_weights
        rs = []
        for f in np.unique(folds):
            va = np.where(folds == f)[0]
            if len(va) >= min_val:
                r = wpearson(oof[va], y[va], w[va])
                if not np.isnan(r): rs.append(r)
        if rs: ests.append(np.mean(rs))
    return float(np.mean(ests)) if ests else np.nan

def cd_theory_accuracy(K_pp, K_tp, K_tt, y_pool, model, h2=None):
    """Expected Pearson r on the target under the GBLUP model (CD/PEV theory, contrast-centred, Rincent-style).
    Uses variance components fitted on the pool by `model` (already fitted): r^2 = var(g_hat)/var(y) within the target."""
    s = model.scale; h2 = model.h2 if h2 is None else h2; lam = (1 - h2) / h2
    A = K_pp / s + lam * np.eye(len(K_pp))
    Kpp, Ktp, Ktt = K_pp / s, K_tp / s, K_tt / s
    from scipy.linalg import cho_factor, cho_solve
    Q = Ktp @ cho_solve(cho_factor(A, lower=True, check_finite=False), Ktp.T, check_finite=False)
    n = len(Ktt)
    def ctr_tr(M): return (np.trace(M) - M.sum() / n) / (n - 1)
    var_ghat = h2 * ctr_tr(Q); var_g = h2 * ctr_tr(Ktt)
    return float(np.sqrt(max(var_ghat, 0) / (var_g + (1 - h2))))


def within_cluster_r(pred, y, folds, lab, min_val=10):
    """Secondary statistic: Pearson r of cluster-centred predictions/phenotypes (clusters = Ward clusters of the pool), per validation fold, averaged.
    Removes between-cluster variance so that it targets within-group (e.g. within-family) accuracy, which is what a single new group experiences."""
    rs = []
    for f in np.unique(folds):
        va = np.where(folds == f)[0]
        if len(va) < min_val: continue
        pc, yc = pred[va].astype(float).copy(), y[va].astype(float).copy(); keep = np.zeros(len(va), bool)
        for g in np.unique(lab[va]):
            m = lab[va] == g
            if m.sum() >= 2:
                pc[m] -= pc[m].mean(); yc[m] -= yc[m].mean(); keep |= m
        if keep.sum() >= min_val:
            r = pearson(pc[keep], yc[keep])
            if not np.isnan(r): rs.append(r)
    return float(np.mean(rs)) if rs else np.nan
