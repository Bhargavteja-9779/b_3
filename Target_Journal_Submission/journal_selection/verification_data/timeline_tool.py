"""Empirical submission->acceptance times from PubMed history dates (received/accepted) and Crossref assertions (Springer).
Selection: articles with publication date 2025-01-01..2026-06-30; up to N sampled per journal (esearch order = relevance-free pub date desc)."""
import requests, time, sys, json, re, statistics as st, xml.etree.ElementTree as ET, csv, os
from datetime import date
OUT="/home/user/b_3/Target_Journal_Submission/journal_selection/verification_data"; os.makedirs(OUT,exist_ok=True)
EU="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
def pm_ids(ta, n):
    term=f'"{ta}"[ta] AND 2025/01/01:2026/06/30[dp] AND journal article[pt]'
    ids=[]; 
    r=requests.get(EU+"esearch.fcgi",params={"db":"pubmed","term":term,"retmax":n,"retmode":"json","sort":"pub_date"},timeout=60).json()["esearchresult"]
    return r.get("idlist",[]), int(r.get("count",0))
def pm_dates(ids):
    rows=[]
    for i in range(0,len(ids),150):
        b=ids[i:i+150]
        for attempt in range(3):
            try:
                x=requests.post(EU+"efetch.fcgi",data={"db":"pubmed","id":",".join(b),"retmode":"xml"},timeout=120).text; break
            except Exception as e: time.sleep(2)
        root=ET.fromstring(x)
        for art in root.findall("PubmedArticle"):
            pmid=art.findtext("MedlineCitation/PMID"); d={}
            for h in art.findall("PubmedData/History/PubMedPubDate"):
                s=h.get("PubStatus")
                try: d[s]=date(int(h.findtext("Year")),int(h.findtext("Month")),int(h.findtext("Day")))
                except: pass
            title=(art.findtext("MedlineCitation/Article/ArticleTitle") or "")[:80]
            pt=[p.text for p in art.findall("MedlineCitation/Article/PublicationTypeList/PublicationType")]
            rows.append((pmid,d.get("received"),d.get("accepted"),title,"|".join(pt)))
        time.sleep(0.4)
    return rows
def summarize(name,days,total):
    if len(days)<8: return f"{name:34s} n_dates={len(days):3d} (of ~{total}) -> too few"
    days=sorted(days); n=len(days); q=lambda p:days[min(n-1,int(p*n))]
    return f"{name:34s} n={n:3d} med={st.median(days):5.0f} q25={q(.25):4d} q75={q(.75):4d} q90={q(.9):4d} min={days[0]:3d} %<=72d={100*sum(d<=72 for d in days)/n:3.0f}% %<=60={100*sum(d<=60 for d in days)/n:3.0f}%  (pubs~{total})"
def run_pubmed(name,ta,n=250):
    ids,total=pm_ids(ta,n); time.sleep(0.4)
    rows=pm_dates(ids)
    days=[]; 
    with open(f"{OUT}/{re.sub(r'[^A-Za-z0-9]+','_',name)}.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["pmid","received","accepted","days","title","pubtypes"])
        for pmid,r,a,t,pt in rows:
            dd=(a-r).days if (r and a) else ""
            w.writerow([pmid,r,a,dd,t,pt])
            if dd!="" and 0<=dd<2000 and "Review" not in pt and "Editorial" not in pt and "Comment" not in pt: days.append(dd)
    return summarize(name,days,total)
def run_crossref(name,issn,n=250):
    days=[]; cur="*"; got=0
    r=requests.get(f"https://api.crossref.org/journals/{issn}/works",params={"filter":"from-pub-date:2025-01-01,until-pub-date:2026-06-30,type:journal-article","rows":min(n,1000),"select":"DOI,assertion,title"},timeout=90).json()["message"]
    from datetime import datetime
    def p(s):
        try: return datetime.strptime(s.strip(),"%d %B %Y").date()
        except: return None
    for it in r["items"]:
        a={x["name"]:x["value"] for x in (it.get("assertion") or []) if x.get("name") in("received","accepted")}
        if "received" in a and "accepted" in a:
            d1,d2=p(a["received"]),p(a["accepted"])
            if d1 and d2 and 0<=(d2-d1).days<2000: days.append((d2-d1).days)
    return summarize(name,days,r.get("total-results"))
if __name__=="__main__":
    mode=sys.argv[1]; name=sys.argv[2]; key=sys.argv[3]; n=int(sys.argv[4]) if len(sys.argv)>4 else 250
    print(run_pubmed(name,key,n) if mode=="pm" else run_crossref(name,key,n),flush=True)
