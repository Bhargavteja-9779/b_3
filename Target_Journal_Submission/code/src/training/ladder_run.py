"""Post-hoc GBLUP run of the relatedness ladder (Addendum A / N1) for every scenario-trait of the study; writes
results/ladder_raw.csv (one row per design) and results/ladder_estimates.csv (one row per scenario-trait: RLI-lin / RLI-iso)."""
import copy, hashlib, json, multiprocessing as mp, pathlib, time
import numpy as np, pandas as pd
from ..models.kernel_models import KernelRidge
from ..preprocessing.genotype import GenotypeStore
from ..preprocessing.scenarios import build_scenarios, usable_for_trait
from ..utils.config import ROOT
from ..utils.logging_utils import get_logger
from ..utils.seed import rng_for
from ..validation import folds as F
from ..validation.estimators import cv_estimate
from ..validation.ladder import ladder_folds, design_profile, rli_estimate
from . import runner, pipeline

def ladder_scenario(args):
    sc, traits, cfg = args; master = cfg["seed"]["master"]; ds = runner._G["ds"]; lc = cfg["ladder"]
    cache = pathlib.Path(cfg["paths"]["ladder_cache"]); cache.mkdir(parents=True, exist_ok=True)
    f = cache / (hashlib.sha1(sc.key.encode()).hexdigest()[:16] + ".json")
    if f.exists(): return json.loads(f.read_text())
    designs, ests = [], []; cfg_m = copy.deepcopy(cfg); cfg_m["estimators"]["ablations"] = False; struct = {}
    for trait in traits:
        y_full = ds.Y[trait].to_numpy(float); u = usable_for_trait(sc, y_full, cfg["data"][sc.dataset])
        if u is None: continue
        p_idx, t_idx = u; nP = len(p_idx); ck = (nP, len(t_idx), int(p_idx.sum()), int(t_idx.sum()))
        if ck not in struct:
            S = runner._structure(sc, p_idx, t_idx, cfg_m, master); skey = sc.key + f"|n{nP}"
            L = ladder_folds(S["Dpp"], F.ward_link(S["Dpp"]), cfg["estimators"]["k"], lc["qs"], rng_for(master, "ladder", skey), groups=np.asarray(ds.groups)[p_idx])
            prof = {n: design_profile(S["Dpp"], fl) for n, fl in L.items()}; struct[ck] = (S, L, prof)
        S, L, prof = struct[ck]; G = S["G"]
        y_all = np.concatenate([y_full[p_idx], y_full[t_idx]]); yP = y_all[:nP]
        fp = lambda tr, va: KernelRidge().fit(G[np.ix_(tr, tr)], yP[tr]).predict(G[np.ix_(va, tr)])
        base = dict(scenario=sc.key, dataset=sc.dataset, target_group=sc.target_group, condition=sc.condition, replicate=sc.replicate, trait=trait)
        us, rs = [], []
        for name, fl in L.items():
            r = cv_estimate(fp, yP, fl, min_val=15 if name == "group" else 10)[0]; designs.append(dict(base, design=name, u=prof[name], r=r)); us.append(prof[name]); rs.append(r)
        uT = float(np.mean(S["nn_t"])); ests.append(dict(base, u_target=uT, n_designs=len(us), **rli_estimate(us, rs, uT)))
    out = dict(designs=designs, ests=ests); f.write_text(json.dumps(out, default=float)); return out

def run_ladder(cfg):
    res = ROOT / cfg["paths"]["results"]; log = get_logger("ladder", str(ROOT / cfg["paths"]["logs"] / "ladder.log"))
    cfg = copy.deepcopy(cfg); cfg["paths"]["ladder_cache"] = cfg["paths"]["results"] + "/ladder_cache"; D, E = [], []; ctx = mp.get_context("fork")
    for name in ["soynam", "rice", "wheat"]:
        dc = cfg["data"][name]
        if not dc.get("enabled", True): continue
        ds = pipeline.prepare_dataset(name, cfg, log); store = GenotypeStore(ds.M)
        scs = build_scenarios(ds, dc, cfg["seed"]["master"], groups_subset=dc.get("only_targets")); traits = pipeline.traits_for(ds, dc); t0 = time.time()
        log.info(f"{name}: ladder on {len(scs)} scenarios x {len(traits)} traits")
        with ctx.Pool(cfg["runtime"]["workers"], initializer=runner.init_worker, initargs=(store, ds, cfg)) as pool:
            for i, out in enumerate(pool.imap_unordered(ladder_scenario, [(x, traits, cfg) for x in scs]), 1):
                D += out["designs"]; E += out["ests"]
                if i % 20 == 0 or i == len(scs): log.info(f"{name}: {i}/{len(scs)} ({time.time()-t0:.0f}s)")
    pd.DataFrame(D).to_csv(res / "ladder_raw.csv", index=False); pd.DataFrame(E).to_csv(res / "ladder_estimates.csv", index=False)
    return len(D), len(E)
