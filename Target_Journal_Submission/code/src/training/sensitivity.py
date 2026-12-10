"""Robustness analyses for GBLUP on replicate-0 scenarios of a pre-declared subset (Exp 6). Computed AFTER the main study; written to results/sensitivity_*.csv.
  S1  number of folds k = 10 instead of 5 (random CV and kNNDM-CV)
  S2  in-fold REML variance components instead of Haseman-Elston (random CV, kNNDM-CV; realised accuracy uses the same model)
  S3  SoyNAM only: environment effects re-estimated from POOL lines only (no target-line phenotype enters the phenotype pre-processing)."""
import copy, hashlib, json, multiprocessing as mp, pathlib, time
import numpy as np, pandas as pd
from ..data.loaders import load_soynam_long
from ..models.kernel_models import KernelRidge, reml_h2
from ..preprocessing.genotype import GenotypeStore
from ..preprocessing.scenarios import build_scenarios, usable_for_trait
from ..utils.config import ROOT
from ..utils.logging_utils import get_logger
from ..validation.estimators import pearson, cv_estimate, repeated_random_cv
from . import runner, pipeline

_SOY = {}

def _pool_only_means(long, trait, pool_ids, all_ids, iters=30):
    """Line means for ALL lines with environment effects estimated from observations of pool lines only."""
    d = long[["strain", "environ", trait]].dropna(); d = d[d.strain.astype(str).isin(set(pool_ids))]
    y = d[trait].to_numpy(float); li, lu = pd.factorize(d.strain); ei, eu = pd.factorize(d.environ); l = np.zeros(len(lu)); e = np.zeros(len(eu)); mu = y.mean()
    for _ in range(iters):
        e = np.bincount(ei, weights=y - mu - l[li], minlength=len(eu)) / np.maximum(np.bincount(ei, minlength=len(eu)), 1); e -= e.mean()
        l = np.bincount(li, weights=y - mu - e[ei], minlength=len(lu)) / np.maximum(np.bincount(li, minlength=len(lu)), 1)
    emap = dict(zip(eu, e)); dd = long[["strain", "environ", trait]].dropna().copy(); dd["adj"] = dd[trait].astype(float) - dd.environ.map(emap).astype(float).fillna(0.0)
    return dd.groupby(dd.strain.astype(str))["adj"].mean().reindex(all_ids)

def _gblup_fp(G, y, reml=False):
    def fp(tr, va):
        K = G[np.ix_(tr, tr)]; m = KernelRidge().fit(K, y[tr], h2=reml_h2(K, y[tr]) if reml else None); return m.predict(G[np.ix_(va, tr)])
    return fp

def _estimates(fp, S, y_all, nP, yT):
    yP = y_all[:nP]; fl = S["folds"]
    realized = pearson(fp(np.arange(nP), np.arange(nP, nP + len(yT))), yT)
    r0, _ = repeated_random_cv(fp, yP, fl["rcv"]); kn = cv_estimate(fp, yP, fl["knndm"])[0]
    return dict(realized=realized, rcv=r0, knndm=kn)

def sens_scenario(args):
    sc, traits, cfg = args; master = cfg["seed"]["master"]; ds = runner._G["ds"]
    cache = pathlib.Path(cfg["paths"]["sens_cache"]); cache.mkdir(parents=True, exist_ok=True)
    f = cache / (hashlib.sha1(sc.key.encode()).hexdigest()[:16] + ".json")
    if f.exists(): return json.loads(f.read_text())
    rows = []; cfg_k10 = copy.deepcopy(cfg); cfg_k10["estimators"].update(k=10, ablations=False); cfg_main = copy.deepcopy(cfg); cfg_main["estimators"]["ablations"] = False
    for trait in traits:
        y_full = ds.Y[trait].to_numpy(float); u = usable_for_trait(sc, y_full, cfg["data"][sc.dataset])
        if u is None: continue
        p_idx, t_idx = u; nP = len(p_idx); base = dict(scenario=sc.key, dataset=sc.dataset, target_group=sc.target_group, condition=sc.condition, trait=trait)
        S5 = runner._structure(sc, p_idx, t_idx, cfg_main, master); G = S5["G"]
        y_all = np.concatenate([y_full[p_idx], y_full[t_idx]]); yT = y_all[nP:]
        for variant, fp, S in (("baseline_HE_k5", _gblup_fp(G, y_all), S5), ("S2_REML_k5", _gblup_fp(G, y_all, reml=True), S5)):
            rows.append(dict(base, variant=variant, **_estimates(fp, S, y_all, nP, yT)))
        S10 = runner._structure(sc, p_idx, t_idx, cfg_k10, master)
        rows.append(dict(base, variant="S1_HE_k10", **_estimates(_gblup_fp(S10["G"], y_all), S10, y_all, nP, yT)))
        if sc.dataset == "soynam" and _SOY:
            ids = ds.ids; adj = _pool_only_means(_SOY["long"], trait, set(ids[p_idx]), ids).to_numpy(float)
            ya = np.concatenate([adj[p_idx], adj[t_idx]])
            if not np.isnan(ya).any():
                rows.append(dict(base, variant="S3_env_effects_from_pool_only", pheno_corr_with_main=float(np.corrcoef(ya, y_all)[0, 1]), **_estimates(_gblup_fp(G, ya), S5, ya, nP, ya[nP:])))
    out = dict(rows=rows); f.write_text(json.dumps(out, default=float)); return out

def run_sensitivity(cfg):
    res = ROOT / cfg["paths"]["results"]; log = get_logger("sens", str(ROOT / cfg["paths"]["logs"] / "sensitivity.log"))
    cfg = copy.deepcopy(cfg); cfg["paths"]["sens_cache"] = cfg["paths"]["results"] + "/sensitivity_cache"; sub = cfg["sensitivity"]; allrows = []
    ctx = mp.get_context("fork")
    for name in ["soynam", "rice", "wheat"]:
        s = sub.get(name)
        if not s: continue
        dc = copy.deepcopy(cfg["data"][name]); ds = pipeline.prepare_dataset(name, cfg, log); store = GenotypeStore(ds.M)
        scs = [x for x in build_scenarios(ds, dc, cfg["seed"]["master"], groups_subset=dc.get("only_targets"))
               if x.replicate == 0 and x.condition in s["conditions"] and (s["targets"] == "all" or x.target_group in [str(t) for t in s["targets"]])]
        traits = pipeline.traits_for(ds, dc); traits = traits[:3] if s["traits"] == "first3" else list(s["traits"])
        if name == "soynam": _SOY["long"] = load_soynam_long(ROOT / cfg["paths"]["raw"])
        log.info(f"{name}: {len(scs)} scenarios x {len(traits)} traits"); t0 = time.time()
        with ctx.Pool(cfg["runtime"]["workers"], initializer=runner.init_worker, initargs=(store, ds, cfg)) as pool:
            for i, out in enumerate(pool.imap_unordered(sens_scenario, [(x, traits, cfg) for x in scs]), 1):
                allrows += out["rows"]
                if i % 10 == 0 or i == len(scs): log.info(f"{name}: {i}/{len(scs)} ({time.time()-t0:.0f}s)")
    df = pd.DataFrame(allrows); df.to_csv(res / "sensitivity_raw.csv", index=False)
    return df

def summarize_sensitivity(res_dir):
    df = pd.read_csv(pathlib.Path(res_dir) / "sensitivity_raw.csv"); out = []
    for (d, v), g in df.groupby(["dataset", "variant"]):
        for e in ("rcv", "knndm"):
            err = (g[e] - g.realized).dropna(); out.append(dict(dataset=d, variant=v, estimator=e, n=len(err), bias=err.mean(), mae=err.abs().mean(), mean_realized=g.realized.mean()))
    t = pd.DataFrame(out); t.to_csv(pathlib.Path(res_dir) / "sensitivity_table.csv", index=False); return t
