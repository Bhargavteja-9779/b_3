import numpy as np, pandas as pd, pytest
from src.preprocessing.genotype import GenotypeStore, genomic_distance, filter_markers, impute_mean
from src.models.kernel_models import KernelRidge, he_heritability, reml_h2
from src.validation import folds as F
from src.validation.estimators import cd_theory_accuracy, pearson

def sim_geno(n, p, rng, n_groups=1, fst=0.0):
    base = rng.uniform(0.1, 0.9, p)
    M = np.empty((n, p))
    gid = np.arange(n) % n_groups
    for g in range(n_groups):
        pg = np.clip(base + rng.normal(0, fst, p), 0.05, 0.95)
        M[gid == g] = rng.binomial(2, pg, size=((gid == g).sum(), p))
    return M.astype(np.float32), gid

def test_kernel_rank_one_matches_direct():
    rng = np.random.default_rng(0); M, _ = sim_geno(120, 300, rng)
    st = GenotypeStore(M); pool = np.arange(80); allx = np.arange(100)
    G = st.kernel(pool, allx)
    c = M[pool].mean(0); Z = M[allx] - c; varsum = (M[pool].var(0)).sum()
    assert np.allclose(G, Z @ Z.T / varsum, atol=1e-5)
    assert abs(np.mean(np.diag(G[:80, :80])) - 1) < 1e-6          # pool-normalised

def test_filters_and_imputation_do_not_touch_phenotypes():
    rng = np.random.default_rng(1); M, _ = sim_geno(50, 40, rng); M[rng.random(M.shape) < 0.05] = np.nan
    keep = filter_markers(M, 0.9, 0.05); Mi = impute_mean(M[:, keep]); assert not np.isnan(Mi).any()

def test_he_reml_recover_heritability():
    rng = np.random.default_rng(2); n, p = 700, 1500
    M, _ = sim_geno(n, p, rng); st = GenotypeStore(M); G = st.kernel(np.arange(n), np.arange(n))
    h2s_he, h2s_reml = [], []
    for _ in range(10):
        b = rng.normal(0, 1, p); g = (M - M.mean(0)) @ b; g = g / g.std() * np.sqrt(0.5); y = g + rng.normal(0, np.sqrt(0.5), n)
        h2s_he.append(he_heritability(G, y)); h2s_reml.append(reml_h2(G, y))
    assert abs(np.mean(h2s_reml) - 0.5) < 0.1 and abs(np.mean(h2s_he) - 0.5) < 0.15

def test_cd_theory_tracks_realised_accuracy_under_model():
    rng = np.random.default_rng(3); n, p = 900, 1500
    M, _ = sim_geno(n, p, rng); st = GenotypeStore(M)
    pool = np.arange(600); tgt = np.arange(600, 900); allx = np.arange(n)
    G = st.kernel(pool, allx); real, theo = [], []
    for _ in range(25):
        b = rng.normal(0, 1, p); g = (M - M.mean(0)) @ b; g = g / g.std() * np.sqrt(0.6); y = g + rng.normal(0, np.sqrt(0.4), n)
        m = KernelRidge().fit(G[:600, :600], y[:600]); real.append(pearson(m.predict(G[600:, :600]), y[600:]))
        theo.append(cd_theory_accuracy(G[:600, :600], G[600:, :600], G[600:, 600:], y[:600], m, h2=reml_h2(G[:600, :600], y[:600])))
    assert abs(np.mean(real) - np.mean(theo)) < 0.06, (np.mean(real), np.mean(theo))

def test_folds_properties():
    rng = np.random.default_rng(4); M, gid = sim_geno(300, 400, rng, n_groups=6, fst=0.15)
    st = GenotypeStore(M); G = st.kernel(np.arange(250), np.arange(300)); D = genomic_distance(G)
    Dpp, nn_t = D[:250, :250], D[250:, :250].min(1)
    rf = F.random_folds(250, 5, rng); assert np.bincount(rf).min() >= 49
    kn, q, w = F.knndm_folds(Dpp, nn_t, 5, [5, 10, 20, 40], 30, rng)
    assert set(np.unique(kn)) <= set(range(5)) and len(kn) == 250
    w_rand = F.w_distance(F.nn_dist_cv(Dpp, rf), nn_t)
    assert w <= w_rand + 1e-9                                  # matching never worse than random on this structured set

def test_group_folds_hold_out_whole_groups():
    g = np.array([0, 0, 1, 1, 2, 2]); f = F.group_folds(g); assert all(len(set(f[g == k])) == 1 for k in range(3))
