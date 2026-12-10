"""Review round 3 (ML methodologist): (1) recompute the null baseline independently (no self-inclusion; leave-one-group-out mean of REALISED accuracy over the other
groups of the same dataset, trait, model and condition) and compare with the column in cells.csv; (2) recompute three full-run GBLUP scenarios from scratch
in a fresh process (cache disabled) and compare every stored value with raw_results.csv (determinism / reproducibility of the production pipeline).
Usage: python check_r03_ml.py <code_dir>"""
import sys, logging, tempfile, copy
import numpy as np, pandas as pd
code = sys.argv[1]; sys.path.insert(0, code)
from src.utils.config import load_config
# ---------- (1) null baseline (definition: mean realised accuracy over the scenario-trait rows of all OTHER target groups, replicates pooled)
W = pd.read_csv(f"{code}/results/wide_results.csv"); W = W[W.model == "gblup"]; C = pd.read_csv(f"{code}/results/cells.csv"); C = C[C.model == "gblup"]; exp = {}
for (d, t, m, c), g in W.groupby(["dataset", "trait", "model", "condition"]):
    for tg in g.target_group.unique():
        o = g[g.target_group != tg].realized; exp[(d, t, m, c, str(tg))] = o.mean() if len(o) else np.nan
C["exp"] = [exp.get((r.dataset, r.trait, r.model, r.condition, str(r.target_group)), np.nan) for r in C.itertuples()]; dd = (C.exp - C.null_mean).abs().dropna()
print(f"(1) null baseline recomputed independently for {len(dd)} cells: max |recomputed - stored| = {dd.max():.2e}")
# ---------- (2) fresh recomputation of three scenarios
from src.training import pipeline, runner
from src.preprocessing.genotype import GenotypeStore
from src.preprocessing.scenarios import build_scenarios
cfg = load_config("full"); cfg = copy.deepcopy(cfg); tmp = tempfile.mkdtemp(); cfg["paths"]["cache"] = tmp; cfg["runtime"]["overwrite"] = True
raw = pd.read_csv(f"{code}/results/raw_results.csv"); raw = raw[(raw.status == "ok") & (raw.model == "gblup")]
log = logging.getLogger("r03"); logging.basicConfig(level=logging.ERROR); worst = {}
for name, key in (("soynam", "soynam|2|A|0"), ("rice", "rice|ADMIX|B|0"), ("wheat", "wheat|1|A|0")):
    ds = pipeline.prepare_dataset(name, cfg, log); dc = cfg["data"][name]; traits = pipeline.traits_for(ds, dc)
    sc = [s for s in build_scenarios(ds, dc, cfg["seed"]["master"]) if s.key == key][0]
    mbt = {t: ["gblup"] for t in traits}; runner.init_worker(GenotypeStore(ds.M), ds, cfg); out = runner.run_scenario((sc, traits, mbt, cfg))
    new = pd.DataFrame(out["rows"]); new = new[new.model == "gblup"]; old = raw[raw.scenario == key]
    kcols = ["trait", "estimator"] + (["q"] if "q" in new.columns else [])
    mg = old.merge(new, on=kcols, suffixes=("_old", "_new")); d = (mg.value_old - mg.value_new).abs()
    worst[key] = (len(old), len(new), len(mg), float(d.max()), float((d > 1e-9).mean()), mg.loc[d.idxmax(), "estimator"] if len(mg) else None)
for k, v in worst.items(): print(f"(2) {k}: stored rows={v[0]}, recomputed={v[1]}, matched={v[2]}, max |diff|={v[3]:.2e}, share of values differing >1e-9={v[4]:.1%}, worst estimator={v[5]}")
