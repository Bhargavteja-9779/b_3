"""Deployment-scenario construction. A scenario fixes (dataset, target group, pool condition, replicate); traits are
evaluated within it. Pools are drawn with a seed derived from (master seed, dataset, target, condition, replicate) so draws are
reproducible and independent of the trait. Exclusion rules (pre-registered) are applied per trait in `usable_for_trait`."""
from dataclasses import dataclass
import numpy as np
from ..utils.seed import rng_for

@dataclass
class Scenario:
    key: str
    dataset: str
    target_group: str
    condition: str
    replicate: int
    pool: np.ndarray      # indices into dataset lines
    target: np.ndarray    # indices into dataset lines (target lines, excluding any lines moved into the pool)
    n_groups_in_pool: int

def build_scenarios(ds, dcfg, master_seed, groups_subset=None):
    groups = np.asarray(ds.groups)
    labels = [g for g in np.unique(groups) if str(g) not in ("NA", "nan", "AROMATIC")]
    min_t = dcfg["min_target"]
    out = []
    for tg in labels:
        if groups_subset is not None and str(tg) not in groups_subset:
            continue
        t_idx = np.where(groups == tg)[0]
        if len(t_idx) < min_t:
            continue
        others = [g for g in labels if g != tg]
        for cname, cc in dcfg["conditions"].items():
            reps = cc.get("replicates", 1)
            for rep in range(reps):
                rng = rng_for(master_seed, ds.name, str(tg), cname if cname != "B" else "A", rep)   # B shares the group draw with A
                ng = cc.get("n_groups")
                chosen = others if ng in (None, "all") else list(rng.choice(others, size=min(ng, len(others)), replace=False))
                pool = np.where(np.isin(groups, chosen))[0]
                tgt = t_idx
                nin = cc.get("n_target_in_pool", 0)
                if nin:
                    rng2 = rng_for(master_seed, ds.name, str(tg), "B_lines", rep)
                    moved = rng2.choice(t_idx, size=nin, replace=False)
                    pool = np.concatenate([pool, moved]); tgt = np.setdiff1d(t_idx, moved)
                if len(tgt) < min_t:
                    continue
                key = f"{ds.name}|{tg}|{cname}|{rep}"
                out.append(Scenario(key, ds.name, str(tg), cname, rep, pool, tgt, len(chosen)))
    return out

def usable_for_trait(sc, y, dcfg):
    """Return (pool_idx, target_idx) restricted to phenotyped lines, or None if exclusion rules fail."""
    p = sc.pool[~np.isnan(y[sc.pool])]
    t = sc.target[~np.isnan(y[sc.target])]
    if len(t) < dcfg["min_target"] or len(p) < dcfg["min_pool"]:
        return None
    if np.nanstd(y[t]) == 0 or np.nanstd(y[p]) == 0:
        return None
    return p, t
