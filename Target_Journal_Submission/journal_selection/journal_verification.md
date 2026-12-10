# Journal verification log (what was verified, how, and what could not be)

| Item | Status | Evidence / method |
|---|---|---|
| Frontiers in Plant Science is indexed in JCR (SCIE), Scopus, PubMed, DOAJ; COPE member | Verified (publisher page) | frontiersin.org/journals/plant-science/about (fetched 2026-12-10) lists SCIE, PubMed, PMC, DOAJ, Scopus, COPE |
| JIF 2025 = 5.9, JIF quartile Q1, CiteScore 10.8 | Publisher-reported, **not verified in JCR** | frontiersin.org/about/impact table (JCR 2025 data, released June 2026); `verification_data/frontiers_official_impact_2026.json`; third-party aggregators agree on 5.9 |
| JCR category / rank 33/273 (Plant Sciences) | **Unverified** (third-party only) | aggregator websites |
| Submission→acceptance median 58 d (IQR 42–76), 71 % ≤ 72 d | **Measured** | PubMed history dates of 217 articles (2025-01…2026-06), `timeline_tool.py` |
| First-decision time | Not verified, not used | — |
| Acceptance rate | **Not verified** (not found; not fabricated) | — |
| APC | **Unverified** | DOAJ max CHF 3,150; third-party USD 2,950 |
| Author guidelines (length, IMRAD, line numbers, figures, AI policy, keywords) | Verified (official pages) | author-guidelines + article-types pages fetched 2026-12-10 |
| Legitimacy / integrity | Legitimate, indexed publisher **with documented integrity incidents** | Frontiers announced (2025-07-29) retraction of 122 articles in 5 journals tied to a peer-review manipulation network it uncovered; earlier retraction batches in 2022 (≈ a dozen) and 2023 (≈ 40) were reported by Retraction Watch; Finland's Publication Forum downgraded hundreds of Frontiers and MDPI journals (details not verified). No Clarivate delisting of Frontiers titles was found. |
| Not MDPI, not a predatory/hijacked journal | Satisfied | Frontiers Media SA; COPE; SCIE |

## Method limitations
* Received/accepted dates are publisher-recorded; survivorship (accepted papers only); the sample is the first ≤250 PubMed records sorted by publication date within the window, not a random sample.
* A median ≤ 72 d does not mean a given manuscript will be accepted in ≤ 72 d; 29 % of accepted Frontiers in Plant Science papers exceeded 72 d.
* Journals whose publishers do not deposit received/accepted dates in PubMed/Crossref (many Elsevier, IEEE, OUP non-biomedical, Taylor & Francis, SAGE titles) could not be measured and were not eligible.
