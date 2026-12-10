"""Scenario runner: for every (scenario, trait) compute the realised target accuracy and every estimator's estimate, for every model.
Per-scenario results are cached as JSON so an interrupted full run resumes without recomputation."""
import hashlib, json, os, pathlib, time
import numpy as np
from scipy.cluster.hierarchy import fcluster
from ..utils.seed import rng_for, derive_seed
from ..utils.device import limit_threads, detect_device
from ..preprocessing.genotype import genomic_distance, pc_distance
from ..preprocessing.scenarios import usable_for_trait
from ..models.kernel_models import KernelRidge, gaussian_kernel_from_distance, reml_h2
from ..models.ml_models import LightGBMModel, MLPModel
from ..validation import folds as F
from ..validation.estimators import (pearson, cv_estimate, repeated_random_cv, iw_cv_estimate, cd_theory_accuracy, within_cluster_r)

_G = {}   # per-process globals set by init_worker (copy-on-write under fork)

def init_worker(store, ds, cfg):
    n = cfg["runtime"].get("threads_per_worker", 1)
    limit_threads(n)
    _G.update(store=store, ds=ds, cfg=cfg, device=detect_device())

def _fp_factory(model, ctx, y_all):
    """Return fit_predict(train_local, val_local) closure; `ctx` carries G, D, X for lines [pool..., target...] in local indexing."""
    seed = ctx["seed"]
    if model == "gblup":
        G = ctx["G"]
        def fp(tr, va):
            return KernelRidge().fit(G[np.ix_(tr, tr)], y_all[tr]).predict(G[np.ix_(va, tr)])
    elif model == "rkhs":
        K = ctx["K"]
        def fp(tr, va):
            return KernelRidge().fit(K[np.ix_(tr, tr)], y_all[tr]).predict(K[np.ix_(va, tr)])
    elif model == "lightgbm":
        X = ctx["X"]
        def fp(tr, va):
            return LightGBMModel(seed).fit(X[tr], y_all[tr]).predict(X[va])
    elif model == "mlp":
        X = ctx["X"]; dev = _G["device"]
        def fp(tr, va):
            return MLPModel(seed, device=dev).fit(X[tr], y_all[tr]).predict(X[va])
    else:
        raise ValueError(model)
    return fp

def _structure(sc, p_idx, t_idx, cfg, master):
    """Genotype-only structures for this scenario/line-set: kernel, distances, fold assignments for every CV scheme."""
    store = _G["store"]; ds = _G["ds"]; ecfg = cfg["estimators"]
    idx_all = np.concatenate([p_idx, t_idx]); nP = len(p_idx)
    G = store.kernel(p_idx, idx_all)
    D = genomic_distance(G)
    Dpp, Dtp = D[:nP, :nP], D[nP:, :nP]
    nn_t = F.target_nn(Dtp)
    link = F.ward_link(Dpp)
    k = ecfg["k"]; skey = sc.key + f"|n{nP}"
    folds = {}
    folds["rcv"] = [F.random_folds(nP, k, rng_for(master, "rcv", skey, r)) for r in range(ecfg["random_repeats"])]
    folds["ccv"] = F.cluster_folds(link, k)
    gl = np.asarray(ds.groups)[p_idx]
    folds["gcv"] = F.group_folds(gl) if len(np.unique(gl)) >= 3 else None
    rk = rng_for(master, "knndm", skey)
    kn, q, w = F.knndm_folds(Dpp, nn_t, k, ecfg["knndm_qs"], ecfg["knndm_candidates"], rk, link)
    folds["knndm"] = kn; folds["knndm_q"] = q
    folds["wc_lab"] = fcluster(link, ecfg.get("wc_clusters", 10), criterion="maxclust") - 1
    if ecfg.get("ablations", True):
        folds["knndm_rand"] = F.knndm_folds(Dpp, nn_t, k, ecfg["knndm_qs"], ecfg["knndm_candidates"], rng_for(master, "knndm_rand", skey), link, mode="random")[0]
        folds["knndm_q20"] = F.knndm_folds(Dpp, nn_t, k, [20], ecfg["knndm_candidates"], rng_for(master, "knndm_q20", skey), link)[0]
        for frac in (0.1, 0.5):          # sensitivity: matching with only a fraction of the target genotypes
            rr = rng_for(master, f"knndm_t{frac}", skey); sub_t = rr.choice(len(nn_t), size=max(5, int(round(frac * len(nn_t)))), replace=False)
            folds[f"knndm_t{int(frac*100)}"] = F.knndm_folds(Dpp, nn_t[sub_t], k, ecfg["knndm_qs"], ecfg["knndm_candidates"], rng_for(master, f"knndm_t{frac}f", skey), link)[0]
        Dpc = pc_distance(G[:nP, :nP]); 
        pc_nn_t = np.min(pc_distance(G)[nP:, :nP], axis=1)
        folds["knndm_pc"] = F.knndm_folds(Dpc, pc_nn_t, k, ecfg["knndm_qs"], ecfg["knndm_candidates"], rng_for(master, "knndm_pc", skey), F.ward_link(Dpc))[0]
        # no target genotypes: pseudo-target = a random pool group (or random Ward cluster) removed from the pool distances
        pg = gl if len(np.unique(gl)) >= 3 else F.cluster_folds(link, 5)
        ug = np.unique(pg); rg = rng_for(master, "pseudo", skey); gsel = ug[int(rg.integers(len(ug)))]
        m = pg == gsel
        if m.sum() >= 10 and (~m).sum() >= 50:
            nn_pseudo = Dpp[np.ix_(m, ~m)].min(1)
            sub = np.where(~m)[0]
            folds["knndm_pseudo"] = (sub, F.knndm_folds(Dpp[np.ix_(sub, sub)], nn_pseudo, k, ecfg["knndm_qs"], ecfg["knndm_candidates"], rng_for(master, "knndm_pseudo", skey), F.ward_link(Dpp[np.ix_(sub, sub)]))[0])
    diag = {}
    schemes = {"rcv": folds["rcv"][0], "ccv": folds["ccv"], "knndm": folds["knndm"]}
    if folds["gcv"] is not None: schemes["gcv"] = folds["gcv"]
    for nm, fl in schemes.items():
        nn = F.nn_dist_cv(Dpp, fl)
        diag[nm] = dict(W=F.w_distance(nn, nn_t), nn_cv_median=float(np.median(nn)), nn_target_median=float(np.median(nn_t)))
    diag["knndm"]["q"] = int(q)
    return dict(G=G, D=D, Dpp=Dpp, nn_t=nn_t, folds=folds, diag=diag, idx_all=idx_all, nP=nP)

def run_scenario(args):
    sc, traits, models_by_trait, cfg = args
    master = cfg["seed"]["master"]; ds = _G["ds"]
    cache = pathlib.Path(cfg["paths"]["cache"]); cache.mkdir(parents=True, exist_ok=True)
    f = cache / (hashlib.sha1(sc.key.encode()).hexdigest()[:16] + ".json")
    if f.exists() and not cfg["runtime"].get("overwrite", False):
        return json.loads(f.read_text())
    t0 = time.time(); rows, diags = [], []
    struct_cache = {}
    for trait in traits:
        y_full = ds.Y[trait].to_numpy(float)
        u = usable_for_trait(sc, y_full, cfg["data"][sc.dataset])
        if u is None:
            rows.append(dict(scenario=sc.key, trait=trait, status="excluded")); continue
        p_idx, t_idx = u
        ck = (len(p_idx), len(t_idx), int(p_idx.sum()), int(t_idx.sum()))
        if ck not in struct_cache:
            struct_cache[ck] = _structure(sc, p_idx, t_idx, cfg, master)
        S = struct_cache[ck]; nP = S["nP"]
        y_all = np.concatenate([y_full[p_idx], y_full[t_idx]])
        yP = y_all[:nP]; yT = y_all[nP:]
        base = dict(scenario=sc.key, dataset=sc.dataset, target_group=sc.target_group, condition=sc.condition, replicate=sc.replicate,
                    trait=trait, n_pool=int(nP), n_target=int(len(t_idx)), n_groups_pool=sc.n_groups_in_pool, status="ok")
        for dk, dv in S["diag"].items():
            diags.append(dict(base, scheme=dk, **dv))
        for model in models_by_trait[trait]:
            ctx = dict(G=S["G"], seed=derive_seed(master, "model", sc.key, trait, model))
            if model == "rkhs":
                Dpp = S["Dpp"]; theta = float(np.median(Dpp[np.triu_indices(nP, 1)] ** 2)) + 1e-12
                ctx["K"] = gaussian_kernel_from_distance(S["D"], theta)
            if model in ("lightgbm", "mlp"):
                ctx["X"] = _G["store"].M[S["idx_all"]]
            fp = _fp_factory(model, ctx, y_all)
            trn = np.arange(nP); tst = np.arange(nP, nP + len(t_idx))
            pred = fp(trn, tst)
            def add(est, val, **kw): rows.append(dict(base, model=model, estimator=est, value=val, **kw))
            add("realized", pearson(pred, yT))
            # --- estimators computed on POOL only (indices local to pool) ---
            fpp = lambda tr, va: fp(tr, va)   # pool-local indices coincide with the first nP positions of the combined arrays
            fl = S["folds"]
            r0, oofs = repeated_random_cv(fpp, yP, fl["rcv"]); add("rcv", r0)
            add("rcv_wc", float(np.nanmean([within_cluster_r(o, yP, f_, fl["wc_lab"]) for o, f_ in zip(oofs, fl["rcv"])])))
            nn_list = [F.nn_dist_cv(S["Dpp"], f_) for f_ in fl["rcv"]]
            add("iwcv", iw_cv_estimate(yP, fl["rcv"], oofs, nn_list, S["nn_t"]))
            e_c, _, oof_c = cv_estimate(fpp, yP, fl["ccv"]); add("ccv", e_c); add("ccv_wc", within_cluster_r(oof_c, yP, fl["ccv"], fl["wc_lab"]))
            if fl["gcv"] is not None:
                add("gcv", cv_estimate(fpp, yP, fl["gcv"], min_val=15)[0])
            e_k, _, oof_k = cv_estimate(fpp, yP, fl["knndm"]); add("knndm", e_k, q=int(fl["knndm_q"])); add("knndm_wc", within_cluster_r(oof_k, yP, fl["knndm"], fl["wc_lab"]))
            if cfg["estimators"].get("ablations", True) and model in cfg["estimators"]["ablation_models"] and sc.replicate in cfg["estimators"].get("ablation_replicates", [0]):
                for nm in ("knndm_rand", "knndm_q20", "knndm_pc", "knndm_t10", "knndm_t50"):
                    add(nm, cv_estimate(fpp, yP, fl[nm])[0])
                if "knndm_pseudo" in fl:
                    sub, lab = fl["knndm_pseudo"]
                    fsub = lambda tr, va, sub=sub: fp(sub[tr], sub[va])
                    add("knndm_pseudo", cv_estimate(fsub, yP[sub], lab)[0])
            if model == "gblup":
                m = KernelRidge().fit(S["G"][:nP, :nP], yP); h2r = reml_h2(S["G"][:nP, :nP], yP)
                add("cd_theory", cd_theory_accuracy(S["G"][:nP, :nP], S["G"][nP:, :nP], S["G"][nP:, nP:], yP, m, h2=h2r), h2_he=float(m.h2), h2_reml=h2r)
    out = dict(rows=rows, diag=diags, seconds=time.time() - t0)
    f.write_text(json.dumps(out, default=lambda o: float(o) if isinstance(o, (np.floating, np.integer)) else str(o)))
    return out
