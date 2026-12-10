"""Leakage test: every estimator must be INVARIANT to the target phenotypes (only the 'realized' value may change)."""
import numpy as np, pandas as pd
from src.data.loaders import Dataset
from src.preprocessing.genotype import GenotypeStore
from src.preprocessing.scenarios import build_scenarios
from src.training import runner
from src.utils.config import load_config
from .test_core import sim_geno

def make_ds(seed=0, n=420, p=350, groups=7):
    rng = np.random.default_rng(seed); M, gid = sim_geno(n, p, rng, n_groups=groups, fst=0.12)
    b = rng.normal(0, 1, p); g = (M - M.mean(0)) @ b; y = g / g.std() + rng.normal(0, 1, n)
    return Dataset("toy", M, np.array([str(i) for i in range(n)]), pd.DataFrame({"y": y}), np.array([f"g{i}" for i in gid]), {})

def _cfg(tmp):
    cfg = load_config("quick"); cfg["paths"]["cache"] = str(tmp); cfg["runtime"]["overwrite"] = True
    cfg["data"]["toy"] = dict(min_target=30, min_pool=150, conditions={"A": {"n_groups": "all", "replicates": 1}, "B": {"n_groups": "all", "n_target_in_pool": 20, "replicates": 1}})
    cfg["estimators"]["knndm_candidates"] = 5
    return cfg

def run_one(ds, sc, cfg):
    runner.init_worker(GenotypeStore(ds.M), ds, cfg)
    return pd.DataFrame(runner.run_scenario((sc, ["y"], {"y": ["gblup"]}, cfg))["rows"])

def test_estimators_invariant_to_target_phenotypes(tmp_path):
    cfg = _cfg(tmp_path / "a"); ds1 = make_ds()
    scs = build_scenarios(ds1, cfg["data"]["toy"], cfg["seed"]["master"], groups_subset=["g0"])
    assert {s.condition for s in scs} == {"A", "B"}
    for sc in scs:
        r1 = run_one(ds1, sc, cfg)
        ds2 = make_ds(); rng = np.random.default_rng(99)
        ds2.Y.loc[ds2.Y.index[sc.target], "y"] = rng.normal(size=len(sc.target)) * 10 + 5      # scramble ONLY this scenario's target phenotypes
        r2 = run_one(ds2, sc, cfg)
        m = r1.merge(r2, on=["scenario", "estimator"], suffixes=("_1", "_2"))
        est = m[m.estimator != "realized"]
        assert len(est) >= 10 and np.allclose(est.value_1.astype(float), est.value_2.astype(float), equal_nan=True, atol=1e-9), sc.key
        real = m[m.estimator == "realized"]
        assert not np.allclose(real.value_1.astype(float), real.value_2.astype(float))      # the truth does react to target phenotypes

def test_pool_and_target_are_disjoint_and_exclusions_applied():
    ds = make_ds(); cfg = load_config("quick")
    dc = dict(min_target=30, min_pool=150, conditions={"A": {"n_groups": "all", "replicates": 1}, "B": {"n_groups": "all", "n_target_in_pool": 20, "replicates": 1}})
    for s in build_scenarios(ds, dc, 1):
        assert len(np.intersect1d(s.pool, s.target)) == 0
        assert not np.any(np.isin(s.pool, np.where(ds.groups == f"g{s.target_group[1:]}")[0])) or s.condition == "B"
