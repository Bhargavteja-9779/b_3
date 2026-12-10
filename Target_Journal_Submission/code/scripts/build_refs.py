"""Resolve candidate references against Crossref (+OpenAlex abstract) and store verified metadata.
Usage: python scripts/build_refs.py  -> supplementary/references_verified.json
Each entry: key -> {doi, title, authors, year, venue, type, crossref_ok, abstract(if any), query}
Entries given as a DOI are fetched directly; entries given as a title are matched by Crossref bibliographic
search and flagged `matched_by_title=True` so a human can confirm the match (printed to stdout)."""
import json, re, sys, time, html, pathlib, requests
OUT = pathlib.Path(__file__).resolve().parents[2] / "supplementary" / "references_verified.json"
# key: (DOI or None, title-query, expected first-author surname, expected year)
REFS = {
 "wang2025": ("10.1016/j.ecoinf.2025.103287", None, "Wang", 2025),
 "brenning2026": ("10.48550/arxiv.2603.29981", None, "Brenning", 2026),
 "ding2023": ("10.1038/s41586-023-06079-4", None, "Ding", 2023),
 "aase2025": ("10.1093/evolut/qpaf202", None, "Aase", 2025),
 "lei2018": ("10.1080/01621459.2017.1307116", None, "Lei", 2018),
 "dunn2023": ("10.1080/01621459.2022.2060113", None, "Dunn", 2023),
 "angelopoulos2023": ("10.1561/2200000101", None, "Angelopoulos", 2023),
 "meuwissen2001": ("10.1093/genetics/157.4.1819", None, "Meuwissen", 2001),
 "vanraden2008": ("10.3168/jds.2007-0980", None, "VanRaden", 2008),
 "habier2007": ("10.1534/genetics.107.081190", None, "Habier", 2007),
 "daetwyler2013": ("10.1534/genetics.112.147983", None, "Daetwyler", 2013),
 "crossa2014": ("10.1038/hdy.2013.16", None, "Crossa", 2014),
 "crossa2010": ("10.1534/genetics.110.118521", None, "Crossa", 2010),
 "perez2014": ("10.1534/genetics.114.164442", None, "Pérez", 2014),
 "zhao2011": ("10.1038/ncomms1467", None, "Zhao", 2011),
 "xavier2016": ("10.1534/g3.116.032268", None, "Xavier", 2016),
 "rincent2012": ("10.1534/genetics.112.141473", None, "Rincent", 2012),
 "rincent2017": ("10.1007/s00122-017-2956-7", None, "Rincent", 2017),
 "dekkers2021": ("10.1186/s12711-021-00647-w", None, "Dekkers", 2021),
 "runcie2026": ("10.64898/2026.01.05.697784", None, "Runcie", 2026),
 "mila2022": ("10.1111/2041-210x.13851", None, "Milà", 2022),
 "linnenbrink2024": ("10.5194/gmd-17-5897-2024", None, "Linnenbrink", 2024),
 "wadoux2021": ("10.1016/j.ecolmodel.2021.109692", None, "Wadoux", 2021),
 "roberts2017": ("10.1111/ecog.02881", None, "Roberts", 2017),
 "kumar2026": ("10.3389/fpls.2026.2021142", None, "Kumar", 2026),
 "schopp2017": ("10.1534/g3.117.300076", None, "Schopp", 2017),
 "sallam2015": ("10.3835/plantgenome2014.05.0020", None, "Sallam", 2015),
 "jarquin2014": ("10.1007/s00122-013-2243-1", None, "Jarqu", 2014),
 "burgueno2012": ("10.2135/cropsci2011.06.0299", None, "Burgue", 2012),
 "perezenciso2019": ("10.3390/genes10070553", None, "Pérez-Enciso", 2019),
 "abdollahi2020": ("10.1186/s12711-020-00531-z", None, "Abdollahi", 2020),
 "endelman2011": ("10.3835/plantgenome2011.08.0024", None, "Endelman", 2011),
 "clark2012": ("10.1186/1297-9686-44-4", None, "Clark", 2012),
 "pszczola2012": ("10.3168/jds.2011-4338", None, "Pszczola", 2012),
 "legarra2018": ("10.1186/s12711-018-0426-6", None, "Legarra", 2018),
 "meyer2021": ("10.1111/2041-210X.13650", None, "Meyer", 2021),
 "austin2025": ("10.1126/sciadv.adx6976", None, "Austin", 2025),
 "yan2026": ("10.3390/agronomy16121131", None, "Yan", 2026),
 "gianola2013": ("10.1534/genetics.113.151753", None, "Gianola", 2013),
 "ke2017": (None, "LightGBM: A Highly Efficient Gradient Boosting Decision Tree", "Ke", 2017),
 "sugiyama2007": (None, "Covariate shift adaptation by importance weighted cross validation", "Sugiyama", 2007),
 "pedregosa2011": (None, "Scikit-learn: Machine Learning in Python", "Pedregosa", 2011),
 "holm1979": (None, "A simple sequentially rejective multiple test procedure", "Holm", 1979),
 "wilcoxon1945": ("10.2307/3001968", None, "Wilcoxon", 1945),
 "song2017": (None, "Genetic characterization of the soybean nested association mapping population", "Song", 2017),
 "goddard2009": ("10.1007/s10709-008-9308-0", None, "Goddard", 2009),
 "vanraden2009": ("10.3168/jds.2008-1514", None, "VanRaden", 2009),
 "zou2005": ("10.1111/j.1467-9868.2005.00503.x", None, "Zou", 2005),
 "friedman2010": (None, "Regularization paths for generalized linear models via coordinate descent", "Friedman", 2010),
 "gianola2006": ("10.1534/genetics.105.049510", None, "Gianola", 2006),
 "garg2022": (None, "Leveraging unlabeled data to predict out-of-distribution performance", "Garg", 2022),
}
def short(a): return f"{a.get('family','')}, {a.get('given','')}".strip(", ")
def inv(ii):
    if not ii: return ""
    pos={}
    for w,ps in ii.items():
        for p in ps: pos[p]=w
    return " ".join(pos[k] for k in sorted(pos))
def crossref_by_doi(doi):
    r=requests.get("https://api.crossref.org/works/"+doi,timeout=60)
    return r.json()["message"] if r.status_code==200 else None
def crossref_by_title(t):
    r=requests.get("https://api.crossref.org/works",params={"query.bibliographic":t,"rows":3},timeout=60)
    return r.json()["message"]["items"] if r.status_code==200 else []
def openalex_abs(doi):
    try:
        r=requests.get("https://api.openalex.org/works/https://doi.org/"+doi,timeout=60)
        if r.status_code==200: return inv(r.json().get("abstract_inverted_index"))
    except Exception: pass
    return ""
out={}
for key,(doi,tq,sur,yr) in REFS.items():
    rec={"key":key,"query_doi":doi,"query_title":tq,"crossref_ok":False}
    m=None
    try:
        if doi: m=crossref_by_doi(doi)
        else:
            for it in crossref_by_title(tq):
                t=(it.get("title") or [""])[0].lower()
                if tq.lower()[:40] in t or t[:40] in tq.lower():
                    m=it; rec["matched_by_title"]=True; break
    except Exception as e: rec["error"]=str(e)
    if m:
        iss=(m.get("issued",{}).get("date-parts") or [[None]])[0][0]
        rec.update(crossref_ok=True,doi=m.get("DOI"),title=html.unescape(re.sub(r"<[^>]+>","",(m.get("title") or [""])[0])),
                   authors=[short(a) for a in m.get("author",[])],year=iss,venue=(m.get("container-title") or [""])[0],
                   type=m.get("type"),volume=m.get("volume"),issue=m.get("issue"),pages=m.get("page"))
        rec["first_author_matches"]=sur.lower() in (rec["authors"][0].lower() if rec["authors"] else "")
        rec["year_matches"]=(iss==yr)
        rec["abstract"]=openalex_abs(m.get("DOI")) if m.get("DOI") else ""
    if not rec["crossref_ok"]:
        try:
            r=requests.get("https://api.openalex.org/works",params={"search":tq,"per-page":5,"select":"id,doi,title,publication_year,authorships,primary_location,type"},timeout=60).json()
            for w in r.get("results",[]):
                t=(w.get("title") or "").lower()
                au=(w["authorships"][0]["author"]["display_name"] if w.get("authorships") else "")
                if tq.lower()[:35] in t and sur.lower() in au.lower():
                    rec.update(crossref_ok=False,openalex_ok=True,doi=(w.get("doi") or "").replace("https://doi.org/","") or None,title=w["title"],
                               authors=[a["author"]["display_name"] for a in w["authorships"]],year=w.get("publication_year"),
                               venue=((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "",type=w.get("type"),
                               first_author_matches=True,year_matches=(w.get("publication_year")==yr),matched_by_title=True)
                    break
        except Exception as e: rec["error"]=str(e)
    out[key]=rec
    flag="OK " if (rec["crossref_ok"] or rec.get("openalex_ok")) and rec.get("first_author_matches") and rec.get("year_matches") else "CHECK"
    print(f"{flag} {key:16s} {rec.get('year')} | {(rec.get('title') or '')[:70]} | {(rec.get('authors') or [''])[0]} | {rec.get('venue','')[:30]} | {rec.get('doi')}",flush=True)
    time.sleep(0.2)
OUT.write_text(json.dumps(out,indent=1,ensure_ascii=False))
print("saved",OUT)
