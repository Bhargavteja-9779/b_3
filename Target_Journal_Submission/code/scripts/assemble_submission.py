#!/usr/bin/env python
"""Assemble the top-level deliverable folders (results/, figures/, tables/) from the pipeline outputs in code/ and write a SHA-256 manifest.
Caches (scenario_cache, ladder_cache, probe_cache, sensitivity_cache) are not copied. Run after `python run_all.py --mode full` and the build scripts."""
import hashlib, json, pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent; CODE = HERE.parent; SUB = CODE.parent
IGN = shutil.ignore_patterns("*_cache", "__pycache__", "*.pyc")

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    for name, src in (("results", CODE / "results"), ("figures", CODE / "figures"), ("tables", CODE / "tables")):
        dst = SUB / name
        if dst.exists(): shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=IGN)
    man = {}
    for top in ("results", "figures", "tables", "manuscript", "supplementary", "REVIEW", "journal_selection"):
        for p in sorted((SUB / top).rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and "src" not in p.relative_to(SUB / top).parts[:1]:
                man[str(p.relative_to(SUB))] = {"sha256": sha(p), "bytes": p.stat().st_size}
    (SUB / "MANIFEST.json").write_text(json.dumps(man, indent=1)); print(len(man), "files in MANIFEST.json")

if __name__ == "__main__": main()
