import numpy as np
from src.statistics.tests import holm, rank_biserial, cluster_bootstrap, paired_abs_error_test

def test_holm_known_values():
    adj = holm([0.01, 0.04, 0.03, 0.005])      # sorted: .005,.01,.03,.04 -> x4,x3,x2,x1 = .02,.03,.06,.04 -> monotone: .02,.03,.06,.06
    assert np.allclose(adj, [0.03, 0.06, 0.06, 0.02])
    assert np.all(holm([0.5, 0.9]) <= 1.0)

def test_rank_biserial_extremes():
    assert rank_biserial(np.array([1.0, 2.0, 3.0])) == 1.0
    assert rank_biserial(np.array([-1.0, -2.0, -3.0])) == -1.0
    assert abs(rank_biserial(np.array([1.0, -1.0]))) < 1e-9

def test_cluster_bootstrap_covers_true_mean_and_detects_shift():
    rng = np.random.default_rng(0); cl = np.repeat(np.arange(30), 5); x = rng.normal(0.5, 0.3, 150) + np.repeat(rng.normal(0, 0.2, 30), 5)
    pt, lo, hi, p = cluster_bootstrap(x, cl, np.mean, 2000, seed=1)
    assert lo < 0.5 < hi and p < 0.05
    x0 = rng.normal(0.0, 0.3, 150); _, lo0, hi0, p0 = cluster_bootstrap(x0, cl, np.mean, 2000, seed=1)
    assert lo0 < 0 < hi0 and p0 > 0.05

def test_paired_test_direction_and_effect():
    rng = np.random.default_rng(1); n = 60; cl = np.repeat(np.arange(12), 5)
    e_prop = rng.normal(0, 0.05, n); e_base = rng.normal(0.2, 0.05, n)     # baseline biased -> larger |error|
    r = paired_abs_error_test(e_prop, e_base, cl, 1000, seed=2)
    assert r["mae_a"] < r["mae_b"] and r["wilcoxon_p"] < 1e-6 and r["med_rel_reduction"] > 0.5 and r["rank_biserial"] > 0.9
    r2 = paired_abs_error_test(e_base, e_prop, cl, 1000, seed=2)        # swapped: proposed worse
    assert r2["rel_reduction"] < 0 and r2["rank_biserial"] < -0.9


def test_group_signflip_exact_minimum_p():
    """With G = 5 groups all differing in the same direction the exact two-sided sign-flip p equals 2 / 2^5 = 0.0625."""
    import numpy as np
    from src.evaluation.cluster_check import signflip_p
    assert abs(signflip_p([0.1, 0.2, 0.05, 0.3, 0.12], np.random.default_rng(0)) - 0.0625) < 1e-12


def test_icc_zero_for_group_independent_noise_and_high_for_group_effects():
    import numpy as np
    from src.evaluation.cluster_check import icc_design_effect
    rng = np.random.default_rng(1); g = np.repeat(np.arange(20), 15)
    icc0, deff0, _ = icc_design_effect(rng.normal(size=300), g)
    icc1, deff1, _ = icc_design_effect(rng.normal(size=20)[g] * 3 + rng.normal(size=300) * 0.2, g)
    assert icc0 < 0.1 and deff0 < 2 and icc1 > 0.9 and deff1 > 10
