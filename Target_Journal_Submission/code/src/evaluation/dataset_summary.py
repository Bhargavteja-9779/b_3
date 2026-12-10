"""Dataset descriptors (line/marker/group/trait counts) written to results/ so the manuscript can cite them as machine-generated numbers."""
import json
import numpy as np, pandas as pd
from ..data.loaders import load_dataset
from ..preprocessing.genotype import filter_markers
from ..utils.config import ROOT

def write_dataset_summary(cfg):
    res = ROOT / cfg["paths"]["results"]; tok, rows = {}, []
    for name in ("soynam", "rice", "wheat"):
        dc = cfg["data"][name]
        if not dc.get("enabled", True): continue
        ds = load_dataset(name, ROOT / cfg["paths"]["raw"]); keep = filter_markers(ds.M, **dc["markers"])
        g = pd.Series(ds.groups.astype(str)).value_counts()
        tok[f"dsum.{name}.n_lines"] = int(len(ds.ids)); tok[f"dsum.{name}.n_markers_raw"] = int(ds.M.shape[1]); tok[f"dsum.{name}.n_markers_used"] = int(keep.sum())
        tok[f"dsum.{name}.n_groups_all"] = int(len(g)); tok[f"dsum.{name}.n_traits_loaded"] = int(ds.Y.shape[1])
        tok[f"dsum.{name}.group_min"] = int(g.min()); tok[f"dsum.{name}.group_max"] = int(g.max()); tok[f"dsum.{name}.group_median"] = float(g.median())
        tok[f"dsum.{name}.missing_genotype_rate"] = float(np.isnan(ds.M).mean())
        tok[f"dsum.{name}.kept_marker_fraction"] = float(keep.mean())
        for gl, n in g.items(): rows.append(dict(dataset=name, group=gl, n_lines=int(n)))
        for t in ds.Y.columns: tok[f"dsum.{name}.trait.{t}.n_obs"] = int(ds.Y[t].notna().sum())
    (res / "tokens_dataset.json").write_text(json.dumps(tok, indent=1)); pd.DataFrame(rows).to_csv(res / "group_sizes.csv", index=False)
    return tok
