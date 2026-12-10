"""Fold constructors. All depend on GENOTYPES ONLY (never phenotypes), so they can be shared by every trait and model."""
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from scipy.stats import wasserstein_distance

def random_folds(n, k, rng):
    lab = np.empty(n, dtype=int); lab[rng.permutation(n)] = np.arange(n) % k
    return lab

def ward_link(D):
    return linkage(squareform(D, checks=False), method="ward")

def cluster_folds(link, k):
    lab = fcluster(link, k, criterion="maxclust") - 1
    return lab

def group_folds(groups):
    return np.unique(groups, return_inverse=True)[1]

def nn_dist_cv(D, folds):
    """Nearest-neighbour genomic distance from every pool line to the TRAINING part of its own fold."""
    out = np.empty(len(folds))
    for f in np.unique(folds):
        m = folds == f
        out[m] = D[np.ix_(m, ~m)].min(1) if (~m).any() else np.nan
    return out

def target_nn(D_tp):
    """Nearest-neighbour distance from each target line to the whole pool (deployment condition)."""
    return D_tp.min(1)

def w_distance(nn_cv, nn_tgt):
    return float(wasserstein_distance(nn_cv, nn_tgt))

def _assign_clusters(sizes, k, rng):
    order = rng.permutation(len(sizes)); load = np.zeros(k); f = np.empty(len(sizes), dtype=int)
    for a in order:
        j = int(np.argmin(load + 1e-9 * rng.random(k))); f[a] = j; load[j] += sizes[a]
    return f

def knndm_folds(D, nn_tgt, k, qs, n_candidates, rng, link=None, mode="best"):
    """Genomic kNNDM-style folds (adapted from Linnenbrink et al. 2024): hierarchical (Ward) clusters at several resolutions q,
    clusters are assigned to k folds at random, and the assignment whose nearest-neighbour-distance ECDF is closest (Wasserstein-1)
    to the target-to-pool ECDF is retained. mode='random' returns a random candidate (ablation: no matching)."""
    n = len(D); link = link if link is not None else ward_link(D)
    best = (np.inf, None, None); cands = []
    for q in qs:
        lab = fcluster(link, q, criterion="maxclust") - 1
        qa = lab.max() + 1
        if qa < k:
            continue
        sizes = np.bincount(lab, minlength=qa)
        Dc = np.stack([D[:, lab == a].min(1) for a in range(qa)], axis=1)       # (n, qa)
        n_try = 1 if qa == k else n_candidates
        for _ in range(n_try):
            fc = np.arange(qa) if qa == k else _assign_clusters(sizes, k, rng)
            fold = fc[lab]; nn = np.empty(n)
            for f in range(k):
                rows = fold == f
                if rows.any(): nn[rows] = Dc[rows][:, fc != f].min(1)
            w = w_distance(nn, nn_tgt)
            cands.append((w, fold, q))
            if w < best[0]: best = (w, fold, q)
    # q = n: every line its own cluster, i.e. random k-fold assignments. Needed so that interpolation targets map to random CV.
    for _ in range(n_candidates):
        fold = random_folds(n, k, rng); nn = nn_dist_cv(D, fold); w = w_distance(nn, nn_tgt)
        cands.append((w, fold, n))
        if w < best[0]: best = (w, fold, n)
    if mode == "random":
        w, fold, q = cands[int(rng.integers(len(cands)))]; return fold, q, w
    return best[1], best[2], best[0]
