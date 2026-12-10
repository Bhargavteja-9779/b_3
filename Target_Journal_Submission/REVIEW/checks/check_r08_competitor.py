"""Reviewer 8 (competing researcher) checks, recomputed from result files only (no re-run of models).
  1. Scoreboard: against each of the six baselines, in how many dataset-level comparisons is kNNDM-CV significantly BETTER, significantly WORSE (Holm p<0.05
     in the opposite direction), or undecided?  (the 15 primary + the exploratory null baseline)
  2. How much of the MAE reduction from random CV to the full kNNDM-CV is already obtained by holding out clusters with a RANDOM assignment (no matching)?
  3. Raw kNNDM-CV versus recalibrated random CV (offset from the other groups): which has the lower MAE?
Run:  python -I REVIEW/checks/check_r08_competitor.py   -> REVIEW/checks/r08_competitor.csv"""
import pathlib
import pandas as pd
R = pathlib.Path(__file__).resolve().parents[2] / "code" / "results"
P = pd.read_csv(R / "paired_tests.csv"); P = P[P.proposed == "knndm"].copy()
def verdict(r):
    if r.wilcoxon_p_holm < 0.05 and r.mae_a < r.mae_b: return "kNNDM better"
    if r.wilcoxon_p_holm < 0.05 and r.mae_a > r.mae_b: return "kNNDM worse"
    return "undecided"
P["verdict"] = P.apply(verdict, axis=1)
rows = [dict(check="scoreboard", dataset=r.dataset, item=r.baseline, mae_knndm=round(r.mae_a, 3), mae_other=round(r.mae_b, 3), p_holm=r.wilcoxon_p_holm, result=r.verdict) for r in P.itertuples()]
A = pd.read_csv(R / "ablation_table.csv").set_index(["dataset", "estimator"])
for d in ["soynam", "rice", "wheat"]:
    rc, kr, kn = (A.loc[(d, e), "mae"] for e in ("rcv", "knndm_rand", "knndm"))
    rows.append(dict(check="share_of_gain_without_matching", dataset=d, item="(MAE_rcv - MAE_knndm_rand)/(MAE_rcv - MAE_knndm)", mae_knndm=round(kn, 3), mae_other=round(kr, 3), p_holm="", result=round((rc - kr) / (rc - kn), 2)))
Rc = pd.read_csv(R / "recalibration_table.csv"); E = pd.read_csv(R / "estimator_error_table.csv")
for d in ["soynam", "rice", "wheat"]:
    raw = E[(E.dataset == d) & (E.model == "gblup") & (E.estimator == "knndm")].mae.iloc[0]
    rcv_off = Rc[(Rc.dataset == d) & (Rc.estimator == "rcv") & (Rc.method == "offset")].mae.iloc[0]
    rows.append(dict(check="raw_knndm_vs_recalibrated_rcv", dataset=d, item="offset-recalibrated random CV", mae_knndm=round(raw, 3), mae_other=round(rcv_off, 3), p_holm="", result="recalibrated rcv lower" if rcv_off < raw else "raw kNNDM lower"))
out = pd.DataFrame(rows); out.to_csv(pathlib.Path(__file__).with_name("r08_competitor.csv"), index=False)
print(out.to_string())
print(P.groupby("verdict").size().to_string())
