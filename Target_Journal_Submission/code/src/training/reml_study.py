"""Exp 12 (post hoc, after reviewers 10b and 10): replication of the main estimator comparison with a REML-penalised GBLUP as the EVALUATED model.
The main study penalised the GBLUP with the in-fold Haseman-Elston heritability, which was far below the REML estimate.  Here the heritability is estimated by REML
in the final fit and in every CV fold (so the realised accuracy, all CV estimators and the CD/PEV expectation refer to the same REML-penalised model).
Scope (declared before the run): all replicate-0, condition-A scenarios of the three datasets, all traits, GBLUP only, estimators rcv, iwcv, ccv, gcv, cd_theory, knndm.
It is a confirmatory replication of the headline contrasts, not a replacement of the main study.  Output: results/reml_study_raw.csv, reml_study_errors.csv, reml_study_tests.csv."""
import copy, hashlib, json, multiprocessing as mp, pathlib, time
import numpy as np, pandas as pd
from ..models.kernel_models import KernelRidge, reml_h2
from ..preprocessing.genotype import GenotypeStore
from ..preprocessing.scenarios import build_scenarios, usable_for_trait
from ..statistics.tests import holm, paired_abs_error_test
from ..utils.config import ROOT
from ..utils.logging_utils import get_logger
from ..validation import folds as F
from ..validation.estimators import cd_theory_accuracy, cv_estimate, iw_cv_estimate, pearson, repeated_random_cv
from . import runner, pipeline

def reml_scenario(args):
    sc, traits, cfg = args; master = cfg["seed"]["master"]; ds = runner._G["ds"]
    cache = pathlib.Path(cfg["paths"]["reml_cache"]); cache.mkdir(parents=True, exist_ok=True)
    f = cache / (hashlib.sha1(sc.key.encode()).hexdigest()[:16] + ".json")
    if f.exists(): return json.loads(f.read_text())
    rows = []; cfg_main = copy.deepcopy(cfg); cfg_main["estimators"]["ablations"] = False
    for trait in traits:
        y_full = ds.Y[trait].to_numpy(float); u = usable_for_trait(sc, y_full, cfg["data"][sc.dataset])
        if u is None: continue
        p_idx, t_idx = u; nP = len(p_idx); base = dict(scenario=sc.key, dataset=sc.dataset, target_group=sc.target_group, condition=sc.condition, trait=trait)
        S = runner._structure(sc, p_idx, t_idx, cfg_main, master); G = S["G"]; fl = S["folds"]
        y_all = np.concatenate([y_full[p_idx], y_full[t_idx]]); yP = y_all[:nP]; yT = y_all[nP:]
        def fp(tr, va):
            K = G[np.ix_(tr, tr)]; return KernelRidge().fit(K, y_all[tr], h2=reml_h2(K, y_all[tr])).predict(G[np.ix_(va, tr)])
        Kpp = G[:nP, :nP]; h2r = reml_h2(Kpp, yP); m = KernelRidge().fit(Kpp, yP, h2=h2r)
        row = dict(base, realized=pearson(m.predict(G[nP:, :nP]), yT), h2_reml=float(h2r))
        r0, oofs = repeated_random_cv(fp, yP, fl["rcv"]); row["rcv"] = r0
        nn_list = [F.nn_dist_cv(S["Dpp"], f_) for f_ in fl["rcv"]]; row["iwcv"] = iw_cv_estimate(yP, fl["rcv"], oofs, nn_list, S["nn_t"])
        row["ccv"] = cv_estimate(fp, yP, fl["ccv"])[0]
        row["gcv"] = cv_estimate(fp, yP, fl["gcv"], min_val=15)[0] if fl["gcv"] is not None else np.nan
        row["knndm"] = cv_estimate(fp, yP, fl["knndm"])[0]
        row["cd_theory"] = cd_theory_accuracy(Kpp, G[nP:, :nP], G[nP:, nP:], yP, m, h2=h2r)
        rows.append(row)
    out = dict(rows=rows); f.write_text(json.dumps(out, default=float)); return out

def run_reml_study(cfg):
    res = ROOT / cfg["paths"]["results"]; log = get_logger("reml", str(ROOT / cfg["paths"]["logs"] / "reml_study.log"))
    cfg = copy.deepcopy(cfg); cfg["paths"]["reml_cache"] = cfg["paths"]["results"] + "/reml_study_cache"; allrows = []; ctx = mp.get_context("fork")
    for name in ["soynam", "rice", "wheat"]:
        dc = copy.deepcopy(cfg["data"][name]); ds = pipeline.prepare_dataset(name, cfg, log); store = GenotypeStore(ds.M)
        scs = [x for x in build_scenarios(ds, dc, cfg["seed"]["master"], groups_subset=dc.get("only_targets")) if x.replicate == 0 and x.condition == "A"]
        traits = pipeline.traits_for(ds, dc); log.info(f"{name}: {len(scs)} scenarios x {len(traits)} traits"); t0 = time.time()
        with ctx.Pool(cfg["runtime"]["workers"], initializer=runner.init_worker, initargs=(store, ds, cfg)) as pool:
            for i, out in enumerate(pool.imap_unordered(reml_scenario, [(x, traits, cfg) for x in scs]), 1):
                allrows += out["rows"]
                if i % 5 == 0 or i == len(scs): log.info(f"{name}: {i}/{len(scs)} ({time.time()-t0:.0f}s)")
    df = pd.DataFrame(allrows); df.to_csv(res / "reml_study_raw.csv", index=False); return df

def analyze_reml_study(res_dir, cfg):
    res = pathlib.Path(res_dir); df = pd.read_csv(res / "reml_study_raw.csv"); ests = ["rcv", "iwcv", "ccv", "gcv", "cd_theory", "knndm"]
    # null baseline: mean realised accuracy of the OTHER target groups of the same dataset and trait
    df["null_mean"] = np.nan
    for (d, t), g in df.groupby(["dataset", "trait"]):
        for i, r in g.iterrows():
            o = g[g.target_group != r.target_group].realized; df.loc[i, "null_mean"] = o.mean() if len(o) else np.nan
    err, tests = [], []
    for d, g in df.groupby("dataset"):
        for e in ests + ["null_mean"]:
            s = (g[e] - g.realized).dropna(); err.append(dict(dataset=d, estimator=e, n=len(s), bias=s.mean(), mae=s.abs().mean(), frac_optimistic=float((s > 0).mean()), mean_realized=g.realized.mean(), mean_h2_reml=g.h2_reml.mean()))
        for b in ["rcv", "iwcv", "ccv", "gcv", "cd_theory", "null_mean"]:
            sub = g.dropna(subset=["knndm", b, "realized"]); r = paired_abs_error_test(sub.knndm - sub.realized, sub[b] - sub.realized, sub.target_group, cfg["stats"]["bootstrap"], seed=7)
            r.update(dataset=d, baseline=b); tests.append(r)
    T = pd.DataFrame(tests); prim = T.baseline != "null_mean"
    T.loc[prim, "wilcoxon_p_holm"] = holm(T.loc[prim, "wilcoxon_p"].fillna(1.0).to_numpy()); T.loc[~prim, "wilcoxon_p_holm"] = holm(T.loc[~prim, "wilcoxon_p"].fillna(1.0).to_numpy())
    T["supported"] = (T.wilcoxon_p_holm < 0.05) & (T.med_rel_reduction >= 0.10); T["significantly_worse"] = (T.wilcoxon_p_holm < 0.05) & (T.mae_a > T.mae_b)
    pd.DataFrame(err).to_csv(res / "reml_study_errors.csv", index=False); T.to_csv(res / "reml_study_tests.csv", index=False); return pd.DataFrame(err), T
