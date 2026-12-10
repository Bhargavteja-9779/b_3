#!/usr/bin/env python
"""Assemble the top-level deliverable folders (results/, figures/, tables/) from the pipeline outputs in code/ and write a SHA-256 manifest.
Caches (*_cache) are not copied. The manifest covers all deliverable folders and the source code (not the downloaded data, caches or the quick-mode and duplicate output folders under code/). Run after `python run_all.py --mode full` and the build scripts."""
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
    def add(p):
        man[str(p.relative_to(SUB))] = {"sha256": sha(p), "bytes": p.stat().st_size}
    for top in ("results", "figures", "tables", "manuscript", "supplementary", "REVIEW", "journal_selection"):
        for p in sorted((SUB / top).rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts: add(p)
    for top in ("src", "experiments", "tests", "scripts", "config"):               # code (outputs under code/results etc. are the copies above)
        for p in sorted((CODE / top).rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc": add(p)
    for f in ("run_all.py", "README.md", "requirements.txt", "environment.yml", "LICENSE"): add(CODE / f)
    for f in ("README.md", "PROGRESS.md"): add(SUB / f)
    (SUB / "MANIFEST.json").write_text(json.dumps(man, indent=1)); print(len(man), "files in MANIFEST.json")

if __name__ == "__main__": main()
