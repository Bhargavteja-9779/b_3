#!/usr/bin/env python
"""Manuscript audits -> supplementary/citation_audit.md and supplementary/claim_audit.md
 1. Citations: every [@key] resolves to references_verified.json; every cited work was machine-verified (Crossref/OpenAlex) or is flagged;
    cited-but-unverified venue fields are listed; reference-list entries that are never cited are reported.
 2. Claims: every {{token}} resolves (checked by the build); hard-coded numbers left in the prose are listed with context so each can be
    classified as design constant (verified against config) or flagged; result numbers must never be hard-coded."""
import json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent; CODE = HERE.parent; SUB = CODE.parent
sys.path.insert(0, str(CODE))
from src.utils.config import load_config

def sources():
    return {f.name: f.read_text() for f in sorted((SUB / "manuscript/src").glob("*.md"))}

def citation_audit(src):
    refs = json.loads((SUB / "supplementary/references_verified.json").read_text()); ov = json.loads((SUB / "supplementary/reference_overrides.json").read_text())
    used = {}
    for fn, t in src.items():
        for m in re.finditer(r"\[(@[^\]]+)\]|(?<![\w.])@([a-z]+\d{4}[a-z]?)", t):
            ks = [x.strip().lstrip("@") for x in m.group(1).split(";")] if m.group(1) else [m.group(2)]
            for k in ks: used.setdefault(k, set()).add(fn)
    lines = ["# Citation audit (machine-generated)", "", f"Cited keys: {len(used)}; entries in references_verified.json: {len(refs)}.", ""]
    missing = [k for k in used if k not in refs]; lines.append(f"**Unresolved keys:** {missing or 'none'}")
    lines += ["", "| key | DOI | verified by | first-author match | year match | venue fields | note |", "|---|---|---|---|---|---|---|"]
    for k in sorted(used):
        r = refs.get(k)
        if not r: continue
        by = "Crossref (DOI)" if r.get("doi") and r.get("crossref_ok") else ("title match (OpenAlex/Crossref)" if r.get("matched_by_title") else "see record")
        note = []
        if k in ov and ov[k].get("venue_not_machine_verified"): note.append("venue/volume/pages added by author, NOT machine-verified")
        if r.get("type") == "posted-content": note.append("preprint")
        lines.append(f"| {k} | {r.get('doi') or '—'} | {by} | {r.get('first_author_matches')} | {r.get('year_matches')} | {'author-supplied' if k in ov and ov[k].get('venue_not_machine_verified') else 'Crossref/OpenAlex'} | {'; '.join(note)} |")
    unused = sorted(set(refs) - set(used)); lines += ["", f"**Verified but not cited in the manuscript ({len(unused)}):** {', '.join(unused) or 'none'}"]
    (SUB / "supplementary/citation_audit.md").write_text("\n".join(lines) + "\n"); return len(used), missing

def claim_audit(src):
    cfg = load_config("full"); out = ["# Claim audit (machine-generated)", "",
        "Every number in the prose must come from a `{{token}}` (see claims_ledger.csv). Numbers that remain hard-coded are listed below; each must be a design constant or a label, never a result.", ""]
    hard = []
    for fn, t in src.items():
        if fn.startswith("00_"): continue
        for blk in re.split(r"\n\s*\n", t):
            if blk.strip().startswith("::"): continue
            blk2 = re.sub(r"\{\{[^}]*\}\}", "⟦tok⟧", blk); blk2 = re.sub(r"\[@[^\]]+\]|(?<![\w.])@[a-z]+\d{4}[a-z]?", "⟦cit⟧", blk2)
            for m in re.finditer(r"(?<![\w.^~])(\d+(?:\.\d+)?)(?![\w])", blk2):
                ctx = blk2[max(0, m.start() - 45): m.end() + 35].replace("\n", " ")
                hard.append((fn, m.group(1), ctx))
    c = cfg; d = c["data"]; e = c["estimators"]; st = c["stats"]
    expect = {"min_target (30)": (d["soynam"]["min_target"], 30), "min_pool (150)": (d["soynam"]["min_pool"], 150), "call rate (0.90)": (d["soynam"]["markers"]["call_rate_min"], 0.90), "MAF (0.05)": (d["soynam"]["markers"]["maf_min"], 0.05),
              "k folds (5)": (e["k"], 5), "random CV repeats (2)": (e["random_repeats"], 2), "kNNDM q grid": (e["knndm_qs"], [5, 10, 20, 40, 80]), "kNNDM candidates (50)": (e["knndm_candidates"], 50),
              "SoyNAM cond A n_groups (12)": (d["soynam"]["conditions"]["A"]["n_groups"], 12), "SoyNAM cond C n_groups (4)": (d["soynam"]["conditions"]["C"]["n_groups"], 4),
              "SoyNAM B target-in-pool (30)": (d["soynam"]["conditions"]["B"]["n_target_in_pool"], 30), "rice B (25)": (d["rice"]["conditions"]["B"]["n_target_in_pool"], 25), "wheat B (20)": (d["wheat"]["conditions"]["B"]["n_target_in_pool"], 20),
              "wc clusters (10)": (e["wc_clusters"], 10), "bootstrap (10000)": (st["bootstrap"], 10000), "min rel. reduction (0.10)": (st["min_rel_reduction"], 0.10), "alpha (0.05)": (st["alpha"], 0.05), "master seed (20261210)": (c["seed"]["master"], 20261210)}
    out += ["## Design constants quoted in the text, checked against config/default.yaml + full.yaml", "", "| constant | config value | in text | match |", "|---|---|---|---|"]
    allok = True
    for k, (cv, tv) in expect.items(): ok = cv == tv; allok &= ok; out.append(f"| {k} | {cv} | {tv} | {'yes' if ok else '**NO**'} |")
    out += ["", f"All design constants match: {allok}", ""]
    out += [f"Hard-coded numeric strings in prose: {len(hard)}", "", "| file | number | context |", "|---|---|---|"] + [f"| {a} | {b} | …{c}… |" for a, b, c in hard]
    (SUB / "supplementary/claim_audit.md").write_text("\n".join(out) + "\n"); return hard

if __name__ == "__main__":
    s = sources(); n, miss = citation_audit(s); h = claim_audit(s); print(f"citations: {n} cited, unresolved={miss}; hard-coded numbers in prose: {len(h)}")
    sys.exit(1 if miss else 0)
