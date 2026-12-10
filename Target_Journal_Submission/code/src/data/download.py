"""Download public datasets with checksum manifest. Sources (all public):
 - SoyNAM and BGLR R-package tarballs from CRAN (GPL-3 / GPL-2+): contain soynam.RData and wheat.RData
 - Rice Diversity Panel 44K SNP set, germplasm table and 34-trait phenotype file from ricediversity.org
Files are placed in data/raw/<dataset>/ and sha256 recorded in data/raw/MANIFEST.json. Nothing is committed to git."""
import hashlib, json, pathlib, tarfile, time, zipfile
import requests

SOURCES = {
    "soynam": {"url": "https://cran.r-project.org/src/contrib/SoyNAM_1.6.2.tar.gz", "file": "SoyNAM_1.6.2.tar.gz"},
    "bglr": {"url": "https://cran.r-project.org/src/contrib/BGLR_1.1.4.tar.gz", "file": "BGLR_1.1.4.tar.gz"},
    "rice_geno": {"url": "http://www.ricediversity.org/data/sets/44kgwas/RiceDiversity.44K.MSU6.Genotypes_PLINK.zip", "file": "RiceDiversity.44K.MSU6.Genotypes_PLINK.zip"},
    "rice_pheno": {"url": "http://www.ricediversity.org/data/sets/44kgwas/RiceDiversity_44K_Phenotypes_34traits_PLINK.txt", "file": "RiceDiversity_44K_Phenotypes_34traits_PLINK.txt"},
    "rice_germplasm": {"url": "http://www.ricediversity.org/data/sets/44kgwas/RiceDiversity.44K.germplasm.csv", "file": "RiceDiversity.44K.germplasm.csv"},
}

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def fetch(url, dest, retries=4):
    for a in range(retries):
        try:
            r = requests.get(url, timeout=180, stream=True)
            r.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
            return
        except Exception:
            if a == retries - 1:
                raise
            time.sleep(2 ** a)

def download_all(raw_dir):
    raw = pathlib.Path(raw_dir); raw.mkdir(parents=True, exist_ok=True)
    manifest_p = raw / "MANIFEST.json"
    manifest = json.loads(manifest_p.read_text()) if manifest_p.exists() else {}
    for key, s in SOURCES.items():
        sub = raw / ("rice" if key.startswith("rice") else key)
        sub.mkdir(exist_ok=True)
        dest = sub / s["file"]
        if not dest.exists():
            fetch(s["url"], dest)
        manifest[key] = {"url": s["url"], "file": str(dest.relative_to(raw)), "sha256": sha256(dest), "bytes": dest.stat().st_size}
        if key == "soynam" and not (sub / "SoyNAM").exists():
            with tarfile.open(dest) as t: t.extractall(sub, filter="data")
        if key == "bglr" and not (sub / "BGLR").exists():
            with tarfile.open(dest) as t: t.extractall(sub, filter="data")
        if key == "rice_geno" and not (sub / "geno").exists():
            with zipfile.ZipFile(dest) as z: z.extractall(sub / "geno")
    manifest_p.write_text(json.dumps(manifest, indent=1))
    return manifest

if __name__ == "__main__":
    import sys
    print(json.dumps(download_all(sys.argv[1] if len(sys.argv) > 1 else "data/raw"), indent=1))
