#!/usr/bin/env python
"""Cover letter DOCX from manuscript/src/cover_letter.md (same {{token}} / citation machinery as the manuscript)."""
import sys, pathlib, json, re
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import build_manuscript as bm
from docx_builder import Manuscript

def build(mode="full"):
    res = bm.CODE / ("results" if mode == "full" else "results_quick"); T = bm.Tokens(res)
    refs = json.loads((bm.SUB / "supplementary/references_verified.json").read_text()); C = bm.Citer(refs)
    M = Manuscript(line_numbers=False, base_size=11)
    for blk in re.split(r"\n\s*\n", (bm.SUB / "manuscript/src/cover_letter.md").read_text().strip()):
        for line in blk.split("\n"): M.para(C.render(T.render(line)), align="justify", space_after=6)
    out = bm.SUB / "manuscript" / "cover_letter.docx"; M.save(out); print("saved", out); return out

if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "full")
