"""Review round 1 (hostile statistician): independent recomputation of the 15 pre-registered tests from cells.csv
(not from paired_tests.csv), the clustering of cells within target groups (ICC, design effect), and a group-level
sign-flip permutation test as an alternative that respects the clustering.  Usage: python -I check_r01_stats.py <code_dir>"""
import sys, itertools, json
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
code = sys.argv[1]
C = pd.read_csv(f"{code}/results/cells.csv"); C = C[C.model == "gblup"]
P = pd.read_csv(f"{code}/results/paired_tests.csv"); P = P[P.family == "primary"]
BASE = ["rcv", "iwcv", "ccv", "gcv", "cd_theory"]
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o): run = max(run, (m - r) * p[i]); adj[i] = min(1.0, run)
    return adj
rows = []
for d, g in C.groupby("dataset"):
    for b in BASE:
        s = g[["target_group", "knndm", b, "realized"]].dropna()
        ea, eb = (s.knndm - s.realized).abs().to_numpy(), (s[b] - s.realized).abs().to_numpy(); diff = ea - eb
        p = wilcoxon(ea, eb).pvalue if np.any(diff != 0) else 1.0
        # group-level sign-flip permutation test on the mean paired difference per target group
        gm = pd.Series(diff).groupby(s.target_group.to_numpy()).mean().to_numpy(); G = len(gm); obs = abs(gm.mean())
        if G <= 16: signs = np.array(list(itertools.product([-1, 1], repeat=G))); perm = np.abs((signs * gm).mean(1)); pp = float((perm >= obs - 1e-15).mean())
        else:
            rng = np.random.default_rng(1); signs = rng.choice([-1, 1], size=(200000, G)); perm = np.abs((signs * gm).mean(1)); pp = float((np.sum(perm >= obs - 1e-15) + 1) / (len(perm) + 1))
        # ICC(1) of paired differences within target group and design effect
        grp = pd.Series(diff).groupby(s.target_group.to_numpy()); k = grp.size().to_numpy(); n = len(diff); mg = grp.mean().to_numpy()
        msb = (k * (mg - diff.mean()) ** 2).sum() / (G - 1); msw = ((diff - np.repeat(mg, k)) ** 2).sum() / (n - G); k0 = (n - (k ** 2).sum() / n) / (G - 1)
        icc = max(0.0, (msb - msw) / (msb + (k0 - 1) * msw)); deff = 1 + (n / G - 1) * icc
        rows.append(dict(dataset=d, baseline=b, n_cells=n, n_groups=G, mae_knndm=ea.mean(), mae_base=eb.mean(), p_cell=p, p_group_signflip=pp, icc=icc, design_effect=deff, eff_n=n / deff))
R = pd.DataFrame(rows); R["p_cell_holm"] = holm(R.p_cell); R["p_group_holm"] = holm(R.p_group_signflip)
M = R.merge(P[["dataset", "baseline", "mae_a", "mae_b", "wilcoxon_p_holm", "supported"]], on=["dataset", "baseline"])
M["mae_match"] = np.isclose(M.mae_knndm, M.mae_a, atol=1e-9) & np.isclose(M.mae_base, M.mae_b, atol=1e-9)
M["holm_match"] = np.isclose(M.p_cell_holm, M.wilcoxon_p_holm, atol=1e-6)
pd.set_option("display.width", 220)
print(M[["dataset", "baseline", "n_cells", "n_groups", "mae_knndm", "mae_base", "mae_match", "p_cell_holm", "holm_match", "p_group_holm", "icc", "design_effect", "eff_n", "supported"]].round(4).to_string())
print("\nAll MAE values reproduce paired_tests.csv:", bool(M.mae_match.all()), "| all cell-level Holm p reproduce:", bool(M.holm_match.all()))
sup = M[M.supported]; print("pre-registered 'supported' comparisons:", len(sup), "| of those still p<0.05 under group-level sign-flip (Holm over 15):", int((sup.p_group_holm < 0.05).sum()))
print(sup[["dataset", "baseline", "p_cell_holm", "p_group_holm"]].round(4).to_string(index=False))
M.round(6).to_csv(sys.argv[2] if len(sys.argv) > 2 else "/dev/null", index=False)
