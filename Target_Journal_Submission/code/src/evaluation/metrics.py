import numpy as np
from scipy.stats import spearmanr, kendalltau

def estimator_errors(est, truth):
    est, truth = np.asarray(est, float), np.asarray(truth, float)
    m = ~(np.isnan(est) | np.isnan(truth)); e = est[m] - truth[m]
    if m.sum() < 3: return dict(n=int(m.sum()))
    rho = spearmanr(est[m], truth[m])[0] if np.std(est[m]) > 0 else np.nan
    slope = np.polyfit(est[m], truth[m], 1)[0] if np.std(est[m]) > 0 else np.nan
    return dict(n=int(m.sum()), bias=float(e.mean()), mae=float(np.abs(e).mean()), rmse=float(np.sqrt((e ** 2).mean())),
                median_error=float(np.median(e)), spearman=float(rho), calib_slope=float(slope))

def topk_regret(est_by_model, truth_by_model):
    """True accuracy of the truly best model minus true accuracy of the model an estimator would select."""
    ms = list(truth_by_model); e = np.array([est_by_model[m] for m in ms]); t = np.array([truth_by_model[m] for m in ms])
    if np.any(np.isnan(e)) or np.any(np.isnan(t)): return np.nan, np.nan
    tau = kendalltau(e, t)[0] if len(ms) > 2 else np.nan
    return float(t.max() - t[int(np.argmax(e))]), tau
