"""Exp 11 (post hoc, added after reviewer 8): CD/PEV theory evaluated for the SAME model as the realised accuracy.
In the main study the CD/PEV expectation used the REML heritability whereas the realised accuracy it is compared with comes from a GBLUP penalised with the in-fold
Haseman-Elston heritability, i.e. the theory described a (REML-penalised) model different from the one deployed.  Here, for every scenario-trait pair of the main study,
the CD/PEV expectation is recomputed with the Haseman-Elston heritability of the evaluated model (cd_he).  cd_reml re-creates the main-study value and is checked against it.
The pre-specified comparison with cd_theory is unchanged; this is a sensitivity analysis.  Output: results/cd_matched_raw.csv, results/cd_matched_tests.csv."""
import copy, hashlib, json, multiprocessing as mp, pathlib, time
import numpy as np, pandas as pd
from ..models.kernel_models import KernelRidge, reml_h2
from ..preprocessing.genotype import GenotypeStore
from ..preprocessing.scenarios import build_scenarios, usable_for_trait
from ..statistics.tests import holm, paired_abs_error_test
from ..utils.config import ROOT
from ..utils.logging_utils import get_logger
from ..validation.estimators import cd_theory_accuracy
from . import runner, pipeline

def cdm_scenario(args):
    sc, traits, cfg = args; ds = runner._G["ds"]; store = runner._G["store"]
    cache = pathlib.Path(cfg["paths"]["cdm_cache"]); cache.mkdir(parents=True, exist_ok=True)
    f = cache / (hashlib.sha1(sc.key.encode()).hexdigest()[:16] + ".json")
    if f.exists(): return json.loads(f.read_text())
    rows = []
    for trait in traits:
        y_full = ds.Y[trait].to_numpy(float); u = usable_for_trait(sc, y_full, cfg["data"][sc.dataset])
        if u is None: continue
        p_idx, t_idx = u; nP = len(p_idx); idx_all = np.concatenate([p_idx, t_idx]); G = store.kernel(p_idx, idx_all)
        yP = y_full[p_idx]; Kpp, Ktp, Ktt = G[:nP, :nP], G[nP:, :nP], G[nP:, nP:]
        m = KernelRidge().fit(Kpp, yP); h2r = reml_h2(Kpp, yP)
        rows.append(dict(scenario=sc.key, dataset=sc.dataset, target_group=sc.target_group, condition=sc.condition, replicate=sc.replicate, trait=trait,
                         cd_reml=cd_theory_accuracy(Kpp, Ktp, Ktt, yP, m, h2=h2r), cd_he=cd_theory_accuracy(Kpp, Ktp, Ktt, yP, m, h2=float(m.h2)), h2_he=float(m.h2), h2_reml=float(h2r)))
    out = dict(rows=rows); f.write_text(json.dumps(out, default=float)); return out

def run_cd_matched(cfg):
    res = ROOT / cfg["paths"]["results"]; log = get_logger("cdm", str(ROOT / cfg["paths"]["logs"] / "cd_matched.log"))
    cfg = copy.deepcopy(cfg); cfg["paths"]["cdm_cache"] = cfg["paths"]["results"] + "/cd_matched_cache"; allrows = []; ctx = mp.get_context("fork")
    for name in ["soynam", "rice", "wheat"]:
        dc = copy.deepcopy(cfg["data"][name]); ds = pipeline.prepare_dataset(name, cfg, log); store = GenotypeStore(ds.M)
        scs = build_scenarios(ds, dc, cfg["seed"]["master"], groups_subset=dc.get("only_targets")); traits = pipeline.traits_for(ds, dc)
        log.info(f"{name}: {len(scs)} scenarios x {len(traits)} traits"); t0 = time.time()
        with ctx.Pool(cfg["runtime"]["workers"], initializer=runner.init_worker, initargs=(store, ds, cfg)) as pool:
            for i, out in enumerate(pool.imap_unordered(cdm_scenario, [(x, traits, cfg) for x in scs]), 1):
                allrows += out["rows"]
                if i % 40 == 0 or i == len(scs): log.info(f"{name}: {i}/{len(scs)} ({time.time()-t0:.0f}s)")
    df = pd.DataFrame(allrows); df.to_csv(res / "cd_matched_raw.csv", index=False); return df

def analyze_cd_matched(res_dir, cfg):
    """Cell-level comparison (same cells and tests as the primary analysis) of kNNDM-CV with the main-study and the model-matched CD/PEV theory."""
    res = pathlib.Path(res_dir); raw = pd.read_csv(res / "raw_results.csv"); cd = pd.read_csv(res / "cd_matched_raw.csv")
    g = raw[(raw.model == "gblup") & (raw.status == "ok") & raw.estimator.isin(["realized", "knndm", "cd_theory"])]
    w = g.pivot_table(index=["scenario", "dataset", "target_group", "condition", "replicate", "trait"], columns="estimator", values="value", aggfunc="first").reset_index()
    w = w.merge(cd[["scenario", "trait", "cd_reml", "cd_he"]], on=["scenario", "trait"], how="left")
    check = float((w.cd_reml - w.cd_theory).abs().max()); n_missing = int(w.cd_he.isna().sum())
    key = ["dataset", "target_group", "trait", "condition"]; C = w.groupby(key)[["realized", "knndm", "cd_theory", "cd_he"]].mean().reset_index()
    rows = []; nb = cfg["stats"]["bootstrap"]
    for d, gd in C.groupby("dataset"):
        for b in ("cd_theory", "cd_he"):
            sub = gd.dropna(subset=["knndm", b, "realized"]); ea, eb = sub.knndm - sub.realized, sub[b] - sub.realized
            r = paired_abs_error_test(ea, eb, sub.target_group, nb, seed=7)
            r.update(dataset=d, baseline=b, bias_baseline=float(eb.mean()), bias_knndm=float(ea.mean())); rows.append(r)
    t = pd.DataFrame(rows)
    for b in ("cd_theory", "cd_he"):
        m = t.baseline == b; t.loc[m, "wilcoxon_p_holm"] = holm(t.loc[m, "wilcoxon_p"].to_numpy())
    t["max_abs_diff_cd_reml_vs_main"] = check; t["n_missing_cd_he"] = n_missing
    t.to_csv(res / "cd_matched_tests.csv", index=False); return t
