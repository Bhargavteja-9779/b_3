"""Genotype preprocessing: marker filtering, mean imputation and the VanRaden genomic kernel with POOL-only
allele-frequency centering, computed through a rank-one update of the precomputed cross-product S = M M'.
   Z = M - 1 c'  (c = pool column means),  ZZ' = S - u 1' - 1 u' + (c'c) 11',  u = M c,  G = ZZ' / sum_j var_pool(M_j)
so that mean(diag(G_pool)) = 1 exactly. No phenotype is used anywhere in this module."""
import numpy as np

def filter_markers(M, call_rate_min=0.90, maf_min=0.05):
    obs = ~np.isnan(M)
    cr = obs.mean(0)
    mean = np.nanmean(M, 0)
    p = mean / 2.0
    maf = np.minimum(p, 1 - p)
    return (cr >= call_rate_min) & (maf >= maf_min)

def impute_mean(M):
    M = M.copy()
    mean = np.nanmean(M, 0)
    r, c = np.where(np.isnan(M))
    M[r, c] = mean[c]
    return M.astype(np.float32)

class GenotypeStore:
    """Holds the imputed genotype matrix and S = M M' (float32, exact for integer dosages)."""
    def __init__(self, M_imputed):
        self.M = np.ascontiguousarray(M_imputed, dtype=np.float32)
        self.S = (self.M @ self.M.T).astype(np.float32)

    def kernel(self, idx_pool, idx_all):
        """Genomic relationship matrix over lines idx_all (pool lines must be listed first) using pool-only centering."""
        Mp = self.M[idx_pool]
        c = Mp.mean(0, dtype=np.float64)
        varsum = float((np.mean(Mp.astype(np.float64) ** 2, axis=0) - c ** 2).sum())
        X = self.M[idx_all]
        u = X @ c.astype(np.float32)
        u = u.astype(np.float64)
        k = float(c @ c)
        S = self.S[np.ix_(idx_all, idx_all)].astype(np.float64)
        G = (S - u[:, None] - u[None, :] + k) / varsum
        return G

def genomic_distance(G):
    d = np.diag(G)
    D2 = d[:, None] + d[None, :] - 2 * G
    np.maximum(D2, 0, out=D2)
    np.fill_diagonal(D2, 0)
    return np.sqrt(D2)

def pc_distance(G, n_pc=10):
    """Euclidean distance on the top principal coordinates of G (used only in an ablation)."""
    w, V = np.linalg.eigh(G)
    idx = np.argsort(w)[::-1][:n_pc]
    X = V[:, idx] * np.sqrt(np.maximum(w[idx], 0))
    d2 = ((X[:, None, :] - X[None, :, :]) ** 2).sum(-1)
    return np.sqrt(d2)
