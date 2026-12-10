"""Dataset loaders. Each returns a `Dataset` with
   M      : (n, p) float32 genotype dosage matrix (NaN = missing), coded 0/1/2 (count of the non-reference allele)
   ids    : line identifiers
   Y      : DataFrame (n, traits) of line-level adjusted means (BLUE-like; NaN allowed)
   groups : np.ndarray of group labels used to DEFINE deployment targets (family / subpopulation / pedigree cluster)
   meta   : dict(description, source, ...)
Phenotype pre-processing (documented in the manuscript):
   SoyNAM: line means after removing environment effects estimated jointly by backfitting (y = env + line + e), plots of check strains excluded.
   Rice: raw line means as supplied (one value per accession), -9/NA treated as missing; accessions matched by NSFTV id.
   Wheat: standardised grain-yield values as supplied in BGLR (wheat.Y)."""
from dataclasses import dataclass, field
import pathlib
import numpy as np
import pandas as pd

@dataclass
class Dataset:
    name: str
    M: np.ndarray
    ids: np.ndarray
    Y: pd.DataFrame
    groups: np.ndarray
    meta: dict = field(default_factory=dict)

def _backfit_line_means(df, trait, line_col="strain", env_col="environ", iters=30):
    d = df[[line_col, env_col, trait]].dropna()
    if d.empty:
        return pd.Series(dtype=float)
    y = d[trait].to_numpy(float)
    li, lu = pd.factorize(d[line_col]); ei, eu = pd.factorize(d[env_col])
    ln, en = len(lu), len(eu)
    l = np.zeros(ln); e = np.zeros(en); mu = y.mean()
    for _ in range(iters):
        e = np.bincount(ei, weights=y - mu - l[li], minlength=en) / np.maximum(np.bincount(ei, minlength=en), 1)
        e -= e.mean()
        l = np.bincount(li, weights=y - mu - e[ei], minlength=ln) / np.maximum(np.bincount(li, minlength=ln), 1)
    return pd.Series(mu + l, index=lu)

def load_soynam_long(raw):
    """Plot-level SoyNAM records (used only by the environment-effect sensitivity analysis)."""
    import pyreadr
    d = pyreadr.read_r(str(pathlib.Path(raw) / "soynam" / "SoyNAM" / "data" / "soynam.RData"))["data.line"].copy()
    d["strain"] = d["strain"].astype(str); d["environ"] = d["environ"].astype(str)
    return d

def load_soynam(raw):
    import pyreadr
    r = pyreadr.read_r(str(pathlib.Path(raw) / "soynam" / "SoyNAM" / "data" / "soynam.RData"))
    g, d = r["gen.raw"], r["data.line"]
    ids = g.index.astype(str).to_numpy()
    M = g.to_numpy(float).astype(np.float32)   # dosage 0/1/2 (1 = heterozygous residual in RILs); NaN = missing
    fam = d.drop_duplicates("strain").set_index("strain")["family"]
    traits = ["yield", "height", "R8", "protein", "oil"]
    Y = pd.DataFrame(index=ids)
    for t in traits:
        Y[t] = _backfit_line_means(d, t).reindex(ids)
    groups = np.array([fam.get(i, np.nan) for i in ids], dtype=float)
    keep = ~np.isnan(groups)                         # lines without family label cannot define a deployment target
    meta = {"description": "SoyNAM RILs (40 NAM families)", "source": "CRAN SoyNAM 1.6.2 (soynam.RData)", "n_dropped_no_family": int((~keep).sum())}
    return Dataset("soynam", M[keep], ids[keep], Y[keep], groups[keep].astype(int), meta)

def load_wheat(raw, n_clusters=8):
    import pyreadr
    from scipy.cluster.hierarchy import linkage, fcluster
    from scipy.spatial.distance import squareform
    r = pyreadr.read_r(str(pathlib.Path(raw) / "bglr" / "BGLR" / "data" / "wheat.RData"))
    X, Yw, A = r["wheat.X"].to_numpy(np.float32), r["wheat.Y"], r["wheat.A"].to_numpy(float)
    ids = np.array([str(i) for i in range(X.shape[0])])
    # deployment groups from the PEDIGREE matrix (independent of marker data that estimators use)
    dA = np.sqrt(np.maximum(np.diag(A)[:, None] + np.diag(A)[None, :] - 2 * A, 0))
    Z = linkage(squareform(dA, checks=False), method="ward")
    groups = fcluster(Z, n_clusters, criterion="maxclust")
    Y = pd.DataFrame(Yw.to_numpy(float), columns=[f"GY_env{c}" for c in Yw.columns], index=ids)
    meta = {"description": "CIMMYT wheat, 599 lines, 1279 DArT markers", "source": "CRAN BGLR 1.1.4 (wheat.RData)", "group_def": f"Ward clustering of pedigree distance, {n_clusters} clusters"}
    return Dataset("wheat", X, ids, Y, groups, meta)

def load_rice(raw):
    rd = pathlib.Path(raw) / "rice"
    fam = pd.read_csv(rd / "geno" / "RiceDiversity_44K_Genotypes_PLINK" / "sativas413.fam", sep=r"\s+", header=None)
    nsftv = fam[1].astype(int).to_numpy()
    ped = pd.read_csv(rd / "geno" / "RiceDiversity_44K_Genotypes_PLINK" / "sativas413.ped", sep=" ", header=None, dtype=str)
    alle = ped.iloc[:, 6:].to_numpy().reshape(len(ped), -1, 2)
    n, p, _ = alle.shape
    M = np.full((n, p), np.nan, dtype=np.float32)
    for j in range(p):
        a = alle[:, j, :]
        vals, cnt = np.unique(a[a != "0"], return_counts=True)
        if len(vals) < 2:
            M[:, j] = np.where((a == "0").any(axis=1), np.nan, 0.0); continue
        ref = vals[np.argmax(cnt)]
        dos = (a != ref).sum(axis=1).astype(np.float32)
        dos[(a == "0").any(axis=1)] = np.nan
        M[:, j] = dos
    ph = pd.read_csv(rd / "RiceDiversity_44K_Phenotypes_34traits_PLINK.txt", sep="\t")
    ph.columns = [c.strip() for c in ph.columns]
    ph = ph.set_index("NSFTVID")
    ph = ph.drop(columns=[c for c in ph.columns if c in ("HybID",)]).replace(-9, np.nan)
    ph = ph.apply(pd.to_numeric, errors="coerce")
    gp = pd.read_csv(rd / "RiceDiversity.44K.germplasm.csv", skiprows=1, engine="python", on_bad_lines="skip").dropna(subset=["NSFTV.ID"])
    gp["NSFTV.ID"] = pd.to_numeric(gp["NSFTV.ID"], errors="coerce"); gp = gp.dropna(subset=["NSFTV.ID"]); gp["NSFTV.ID"] = gp["NSFTV.ID"].astype(int)
    sub = gp.set_index("NSFTV.ID")["Sub-population"]
    groups = np.array([sub.get(i, "NA") for i in nsftv])
    Y = ph.reindex(nsftv); Y.index = nsftv.astype(str)
    drop_cols = [c for c in Y.columns if Y[c].notna().sum() < 250 or Y[c].nunique() < 10]   # continuous traits only (pre-registered, deviation #1)
    meta = {"description": "Rice Diversity Panel 1 (413 accessions, 44K SNP array)", "source": "ricediversity.org 44kgwas", "traits_dropped_lt250": drop_cols}
    return Dataset("rice", M, nsftv.astype(str), Y.drop(columns=drop_cols), groups, meta)

LOADERS = {"soynam": load_soynam, "wheat": load_wheat, "rice": load_rice}

def load_dataset(name, raw_dir, **kw):
    return LOADERS[name](raw_dir, **kw)
