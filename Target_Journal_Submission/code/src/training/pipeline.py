"""Orchestrates: data -> scenarios -> parallel scenario runs (cached) -> raw_results.csv / diagnostics.csv."""
import json, multiprocessing as mp, pathlib, time
import numpy as np, pandas as pd
from ..data.download import download_all
from ..data.loaders import load_dataset
from ..preprocessing.genotype import filter_markers, impute_mean, GenotypeStore
from ..preprocessing.scenarios import build_scenarios
from ..utils.config import ROOT
from ..utils.device import hardware_report
from ..utils.logging_utils import get_logger
from . import runner

def _abs(cfg, key): return (ROOT / cfg["paths"][key])

def prepare_dataset(name, cfg, log):
    dc = cfg["data"][name]
    ds = load_dataset(name, _abs(cfg, "raw"))
    keep = filter_markers(ds.M, **dc["markers"])
    log.info(f"{name}: {ds.M.shape[0]} lines, {int(keep.sum())}/{ds.M.shape[1]} markers kept after call-rate/MAF filter")
    ds.M = impute_mean(ds.M[:, keep]); ds.meta["n_markers_used"] = int(keep.sum())
    return ds

def traits_for(ds, dc):
    t = dc["traits"]
    return list(ds.Y.columns) if t == "all" else list(t)

def models_for(sc, trait, ds, dcfg_models, dataset, traits, secondary_on):
    ms = list(dcfg_models["primary"])
    sub = dcfg_models["secondary_subset"].get(dataset)
    if secondary_on and sub:
        tg_ok = sub["targets"] == "all" or sc.target_group in [str(x) for x in sub["targets"]]
        tr = sub["traits"]; tr = traits[:3] if tr == "first3" else tr
        if tg_ok and trait in tr and sc.condition in sub["conditions"] and sc.replicate in sub["replicates"]:
            ms += list(dcfg_models["secondary"])
    return ms

def run_study(cfg):
    res = _abs(cfg, "results"); res.mkdir(parents=True, exist_ok=True)
    log = get_logger("study", str(_abs(cfg, "logs") / "study.log"))
    log.info(f"mode={cfg['mode']} hardware={hardware_report()}")
    download_all(_abs(cfg, "raw"))
    all_rows, all_diag, scen_table = [], [], []
    ctx = mp.get_context("fork")
    for name in ["soynam", "rice", "wheat"]:
        dc = cfg["data"][name]
        if not dc.get("enabled", True): continue
        ds = prepare_dataset(name, cfg, log)
        store = GenotypeStore(ds.M)
        scs = build_scenarios(ds, dc, cfg["seed"]["master"], groups_subset=dc.get("only_targets"))
        traits = traits_for(ds, dc)
        log.info(f"{name}: {len(scs)} scenarios x {len(traits)} traits")
        tasks = []
        for sc in scs:
            mbt = {t: models_for(sc, t, ds, cfg["models"], name, traits, True) for t in traits}
            tasks.append((sc, traits, mbt, cfg))
            scen_table.append(dict(scenario=sc.key, dataset=name, target_group=sc.target_group, condition=sc.condition, replicate=sc.replicate,
                                   n_pool_lines=len(sc.pool), n_target_lines=len(sc.target), n_groups_in_pool=sc.n_groups_in_pool))
        t0 = time.time()
        with ctx.Pool(cfg["runtime"]["workers"], initializer=runner.init_worker, initargs=(store, ds, cfg)) as pool:
            for i, out in enumerate(pool.imap_unordered(runner.run_scenario, tasks), 1):
                all_rows += out["rows"]; all_diag += out["diag"]
                if i % 20 == 0 or i == len(tasks):
                    log.info(f"{name}: {i}/{len(tasks)} scenarios done ({time.time()-t0:.0f}s)")
        meta = dict(ds.meta); (res / f"dataset_{name}.json").write_text(json.dumps(meta, indent=1, default=str))
    rows = pd.DataFrame(all_rows); diag = pd.DataFrame(all_diag)
    rows.to_csv(res / "raw_results.csv", index=False); diag.to_csv(res / "diagnostics.csv", index=False)
    pd.DataFrame(scen_table).to_csv(res / "scenarios.csv", index=False)
    log.info(f"saved {len(rows)} result rows, {len(diag)} diagnostic rows")
    return rows, diag
