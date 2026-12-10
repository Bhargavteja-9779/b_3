import numpy as np, pandas as pd
from src.validation.ladder import rli_estimate, _pava_decreasing, ladder_folds, design_profile
from src.evaluation.intervals import calibrate, conformal

def test_rli_recovers_exact_line_and_flags_extrapolation():
    u = np.linspace(0.2, 1.0, 6); r = 0.9 - 0.6 * u
    o = rli_estimate(u, r, 0.7); assert abs(o["rli_lin"] - (0.9 - 0.42)) < 1e-9 and abs(o["rli_iso"] - o["rli_lin"]) < 1e-9 and o["extrapolated"] is False
    assert rli_estimate(u, r, 1.4)["extrapolated"] is True

def test_rli_slope_constraint_and_clipping():
    u = np.linspace(0.2, 1.0, 5); r = 0.2 + 0.1 * u                      # accuracy INCREASING with distance is implausible -> slope forced to 0
    o = rli_estimate(u, r, 0.9); assert o["slope"] == 0.0 and abs(o["rli_lin"] - r.mean()) < 1e-9
    assert -1 <= rli_estimate(u, 5 - 10 * u, 3.0)["rli_lin"] <= 1

def test_pava_is_nonincreasing():
    rng = np.random.default_rng(0); x = rng.random(40); y = -x + rng.normal(0, 0.3, 40); xs, f = _pava_decreasing(x, y)
    assert np.all(np.diff(f) <= 1e-12)

def test_ladder_designs_cover_increasing_distance_on_clustered_data():
    from src.validation import folds as F
    rng = np.random.default_rng(1); centers = rng.normal(0, 3, (8, 5)); X = np.vstack([c + rng.normal(0, 0.3, (40, 5)) for c in centers])
    D = np.sqrt(((X[:, None] - X[None]) ** 2).sum(-1)); link = F.ward_link(D)
    L = ladder_folds(D, link, 5, [80, 40, 20, 10, 5], np.random.default_rng(2)); prof = {k: design_profile(D, v) for k, v in L.items()}
    assert prof["rand"] < prof["q5"]                                      # random folds keep close neighbours in training; coarse clusters remove them

def _synthetic_cells(n_groups=30, per=6, seed=0):
    rng = np.random.default_rng(seed); rows = []
    for g in range(n_groups):
        shift = rng.normal(0, 0.1)
        for j in range(per):
            real = rng.uniform(0.1, 0.8); rows.append(dict(dataset="d", target_group=str(g), realized=real, est=real + 0.2 + shift + rng.normal(0, 0.05)))
    return pd.DataFrame(rows)

def test_conformal_logo_coverage_close_to_nominal_and_offset_narrows():
    C = _synthetic_cells(); raw = conformal(C, C.est, "est", 0.1); off = conformal(C, calibrate(C, "est", "offset"), "est", 0.1)
    assert 0.8 <= raw.covered.mean() <= 1.0 and 0.8 <= off.covered.mean() <= 1.0
    assert (off.hi - off.lo).mean() < (raw.hi - raw.lo).mean()           # removing the average optimism shrinks the interval

def test_calibration_and_conformal_never_use_own_group():
    C = _synthetic_cells(); g = "7"; C2 = C.copy(); C2.loc[C2.target_group == g, "realized"] += 5.0   # corrupt ONLY the target group's truth
    for m in ("offset", "linear"):
        a, b = calibrate(C, "est", m), calibrate(C2, "est", m); ix = C.index[C.target_group == g]
        assert np.allclose(a[ix], b[ix]), m
    qa = conformal(C, C.est, "est", 0.1).q; qb = conformal(C2, C2.est, "est", 0.1).q; ix = C.index[C.target_group == g]
    assert np.allclose(qa[ix], qb[ix])
