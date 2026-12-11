"""Review round 10 (final adversarial check): recompute headline manuscript numbers INDEPENDENTLY from results/raw_results.csv only
(no pipeline analysis code: own pivot, own cell aggregation, own Holm, own conformal and decision code) and compare them with the values
in supplementary/claims_ledger.csv; then confirm that each rendered ledger string occurs in the DOCX text.
Run:  python -I REVIEW/checks/check_r10_independent_numbers.py   (from Target_Journal_Submission/)"""
import math, pathlib, re, sys, json
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
import docx

ROOT = pathlib.Path(__file__).resolve().parents[2]
R = pd.read_csv(ROOT / "code/results/raw_results.csv"); L = pd.read_csv(ROOT / "supplementary/claims_ledger.csv").drop_duplicates("token").set_index("token")
R = R[(R.status == "ok") & (R.model == "gblup")].copy()
key = ["dataset", "target_group", "condition", "replicate", "trait"]
W = R.pivot_table(index=key, columns="estimator", values="value", aggfunc="first")      # one row per scenario-trait
W = W.reset_index(); W["target_group"] = W.target_group.astype(str)
cell_keys = ["dataset", "target_group", "condition", "trait"]
C = W.groupby(cell_keys).mean(numeric_only=True).reset_index()                           # replicates averaged -> one row per cell
# own null baseline: mean realised over scenario-trait ROWS of all other groups (same dataset, trait, condition), replicates pooled
null = []
for _, r in C.iterrows():
    o = W[(W.dataset == r.dataset) & (W.trait == r.trait) & (W.condition == r.condition) & (W.target_group != r.target_group)]
    null.append(o.realized.mean() if len(o) else np.nan)
C["null_mean"] = null
EST = ["rcv", "iwcv", "ccv", "gcv", "cd_theory", "knndm", "null_mean"]
rows = []
def chk(token, mine, tol=1e-6):
    if token not in L.index: rows.append((token, mine, np.nan, "token not in ledger")); return
    theirs = float(L.loc[token, "raw"]); ok = abs(mine - theirs) <= tol * max(1, abs(theirs)); rows.append((token, mine, theirs, "ok" if ok else "MISMATCH"))
def tok(prefix, suffix):  # ledger tokens carry a format spec after "|"
    c = [t for t in L.index if t.startswith(prefix + suffix)]
    return c[0] if c else prefix + suffix
for d, g in C.groupby("dataset"):
    for e in EST:
        err = (g[e] - g.realized).dropna()
        if len(err) == 0: continue
        for name, val in (("mae", err.abs().mean()), ("bias", err.mean())):
            for pat in (f"err.{d}.gblup.{e}.{name}", f"se.{d}.{e}.mean_signed_error" if name == "bias" else None):
                if pat and any(t.startswith(pat + "|") or t == pat for t in L.index): chk(tok(pat, ""), val)
    err = (g.rcv - g.realized).dropna()
    t = f"se.{d}.rcv.frac_optimistic"; chk(tok(t, ""), float((err > 0).mean()))
# paired Wilcoxon, own Holm over the 15 pre-specified tests
P = []
for d, g in C.groupby("dataset"):
    for b in ["rcv", "iwcv", "ccv", "gcv", "cd_theory"]:
        a_, b_ = (g.knndm - g.realized).abs(), (g[b] - g.realized).abs(); m = a_.notna() & b_.notna(); dlt = (b_[m] - a_[m]).to_numpy()
        P.append((d, b, wilcoxon(dlt, zero_method="wilcox").pvalue, a_[m].mean(), b_[m].mean(), np.median(b_[m]), np.median(a_[m])))
P = pd.DataFrame(P, columns=["d", "b", "p", "mae_a", "mae_b", "med_b", "med_a"]); order = np.argsort(P.p.to_numpy()); adj = np.empty(len(P)); run = 0.0
for rank, i in enumerate(order):
    run = max(run, (len(P) - rank) * P.p.iloc[i]); adj[i] = min(1.0, run)
P["p_holm"] = adj; P["rel_med"] = (P.med_b - P.med_a) / P.med_b; P["supported"] = (P.p_holm < 0.05) & (P.rel_med >= 0.10)
for _, r in P.iterrows():
    for name, val in (("mae_a", r.mae_a), ("mae_b", r.mae_b)):
        t = f"pt.{r.d}.{r.b}.{name}"; 
        if any(x.startswith(t) for x in L.index): chk(tok(t, ""), val)
    t = f"pt.{r.d}.{r.b}.wilcoxon_p_holm"
    if any(x.startswith(t) for x in L.index):
        theirs = float(L.loc[tok(t, ""), "raw"]); ok = (abs(r.p_holm - theirs) <= 1e-3 * max(1, theirs)) or (r.p_holm < 1e-6 and theirs < 1e-6); rows.append((t, r.p_holm, theirs, "ok" if ok else "MISMATCH"))
chk("pcount.supported", float(P.supported.sum()))
# own split-conformal (leave-one-group-out) coverage and width, raw centre
for d, g in C.groupby("dataset"):
    for e in ("rcv", "knndm", "gcv"):
        h = g.dropna(subset=[e, "realized"]).copy(); h["res"] = (h.realized - h[e]).abs(); cov = []; wid = []
        for _, r in h.iterrows():
            o = h[h.target_group != r.target_group].res.to_numpy(); m = len(o)
            if m + 1 <= 10: continue
            k = math.ceil(0.9 * (m + 1)); q = np.sort(o)[k - 1] if k <= m else np.inf
            cov.append(float(r.res <= q)); wid.append(2 * q)
        for name, val in (("coverage", np.mean(cov)), ("mean_width", np.mean(wid))):
            t = f"cf.{d}.{e}.raw.logo.{name}"
            if any(x.startswith(t) for x in L.index): chk(tok(t, ""), val, tol=1e-6)
# own go/no-go false-go rate
for d, g in C.groupby("dataset"):
    for e in ("rcv", "knndm", "cd_theory"):
        for tau in (0.3, 0.5):
            h = g.dropna(subset=[e, "realized"]); neg = h[h.realized < tau]
            t = f"dec.{d}.{e}.{tau}.fgr"
            if len(neg) and any(x.startswith(t) for x in L.index): chk(tok(t, ""), float((neg[e] >= tau).mean()))
# own offset recalibration of random CV (leave-one-group-out offsets)
for d, g in C.groupby("dataset"):
    h = g.dropna(subset=["rcv", "realized"]).copy(); errs = []
    for _, r in h.iterrows():
        o = h[h.target_group != r.target_group]; off = (o.rcv - o.realized).mean(); errs.append(abs(r.rcv - off - r.realized))
    t = f"recal.{d}.rcv.offset.mae"
    if any(x.startswith(t) for x in L.index): chk(tok(t, ""), float(np.mean(errs)))
# win rate among the six pre-specified estimators
six = ["rcv", "iwcv", "ccv", "gcv", "cd_theory", "knndm"]
for d, g in C.groupby("dataset"):
    A = (g[six].sub(g.realized, axis=0)).abs().dropna(); best = A.idxmin(axis=1).value_counts(normalize=True)
    for e in ("knndm", "gcv"):
        t = f"win.{d}.{e}.win_rate"
        if any(x.startswith(t) for x in L.index): chk(tok(t, ""), float(best.get(e, 0.0)), tol=1e-3)
# REML-penalised replication (Exp 12, deviation 21): bias, MAE and the primary Holm family recomputed from the raw file with my own code
RS = pd.read_csv(ROOT / "code/results/reml_study_raw.csv")
for d, g in RS.groupby("dataset"):
    for e in ("rcv", "iwcv", "ccv", "gcv", "cd_theory", "knndm"):
        s_ = (g[e] - g.realized).dropna()
        for col, val in (("bias", s_.mean()), ("mae", s_.abs().mean()), ("n", float(len(s_)))):
            t = f"rs.{d}.{e}.{col}"
            if any(x.startswith(t) for x in L.index): chk(tok(t, ""), float(val))
raw_p = {}
for d, g in RS.groupby("dataset"):
    for b in ("rcv", "iwcv", "ccv", "gcv", "cd_theory"):
        h = g.dropna(subset=["knndm", b, "realized"]); dlt = (h[b] - h.realized).abs() - (h.knndm - h.realized).abs()
        raw_p[(d, b)] = float(wilcoxon(dlt, zero_method="wilcox").pvalue)
order = sorted(raw_p, key=raw_p.get); m_ = len(order); run = 0.0; holm_p = {}
for i, k in enumerate(order): run = max(run, min(1.0, (m_ - i) * raw_p[k])); holm_p[k] = run
nsup = 0
for (d, b), p_ in holm_p.items():
    h = RS[RS.dataset == d].dropna(subset=["knndm", b, "realized"]); a_ = (h.knndm - h.realized).abs(); b_ = (h[b] - h.realized).abs()
    nsup += int(p_ < 0.05 and (np.median(b_) - np.median(a_)) / np.median(b_) >= 0.10)
    t = f"rt.{d}.{b}.wilcoxon_p_holm"
    if any(x.startswith(t) for x in L.index): chk(tok(t, ""), p_, tol=1e-4)
chk("rt.n_supported", float(nsup))
res = pd.DataFrame(rows, columns=["token", "independent", "ledger", "verdict"]); res.to_csv(ROOT / "REVIEW/checks/r10_independent_numbers.csv", index=False)
print(res.verdict.value_counts().to_string()); print(res[res.verdict != "ok"].to_string())
# ledger string present in the DOCX text?
D = docx.Document(ROOT / "manuscript/Final_Manuscript.docx"); txt = "\n".join(p.text for p in D.paragraphs) + "\n" + "\n".join(c.text for t in D.tables for r in t.rows for c in r.cells)
miss = []
for t, r in L.iterrows():
    s = str(r.rendered)
    if s and s not in txt and s.replace("< 0.001", "<0.001") not in txt: miss.append((t, s))
print(f"ledger entries: {len(L)}; rendered strings not found verbatim in the DOCX text: {len(miss)}"); print(miss[:15])
