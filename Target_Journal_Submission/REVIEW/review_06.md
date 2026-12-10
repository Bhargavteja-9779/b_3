# Review round 6 — data, ethics, licensing and research-integrity reviewer (reviewer #6)

**Persona and attack plan.** A research-integrity officer / data steward: are the data allowed to be used and shared this way, is anything personal or secret in the package, is the AI use disclosed in the form the journal requires, and is any statement in the manuscript a promise the authors cannot keep?

**Real checks performed (2026-12-10).**
1. Licences read from the source records: CRAN `DESCRIPTION` files of SoyNAM 1.6.2 and BGLR 1.1.4 (License: GPL-3 for both); the Rice Diversity data page (`ricediversity.org/data/`) was fetched and searched for licence, terms-of-use, embargo and restriction wording: none found.
2. SHA-256 and byte counts of all five downloaded files are logged in `data/raw/MANIFEST.json` (checked present for SoyNAM, BGLR, rice genotypes, phenotypes and germplasm).
3. The repository was searched (all tracked files) for the submitting user's name and e-mail address: none present. The only hits were third-party package maintainers' addresses inside the downloaded CRAN sources, which are git-ignored (`git ls-files | grep data/raw` is empty).
4. DOCX/PDF metadata inspected: the author field was the library default (`python-docx`) and the title empty.
5. Back-matter inspected against the Frontiers requirements (data availability, ethics, author contributions, funding, acknowledgements, conflict of interest, generative-AI statement).

**Findings.**
| # | Finding | Severity | Verdict |
|---|---|---|---|
| 6.1 | The rice data page states no licence or terms of use. The data are public and published (Zhao et al. 2011) but the permission to reuse is therefore implicit, not documented. | Moderate | **Disclosed** in the Data availability statement (“no explicit licence statement was found … accessed 2026-12-10”); no rice data are redistributed in the repository. |
| 6.2 | SoyNAM and BGLR are GPL-3 packages; including their data in a repository would carry GPL obligations. | Minor | The repository does not contain them (download with checksum logging); the manuscript states the licences. |
| 6.3 | The Data availability statement promised an archive DOI without a placeholder. | Minor | **Fixed**: now an explicit placeholder “[DOI to be inserted by the submitting author]”. |
| 6.4 | No Ethics statement. Frontiers asks for one when human or animal subjects are involved; here none are. | Minor | Short Ethics statement added (public plant data only). |
| 6.5 | DOCX metadata carried the library name as author. | Minor | **Fixed**: author is the placeholder “[authors to be completed]”, title set. |
| 6.6 | Required author-side fill-ins remain (authors, affiliations, correspondence, CRediT contributions, funding, acknowledgements, conflict of interest, name/version of the AI system and provider/tool). They are deliberately left as visible bracketed placeholders and **must** be completed by the submitting author; invented values would be fabrication. | Blocking until completed by the human | Listed in the final audit and risk report. |
| 6.7 | Generative-AI use is disclosed in the manuscript (code, experiments, drafting, self-review) and in the cover letter. The Frontiers policy requires disclosure and forbids AI authorship; the human authors must verify and take responsibility. | Moderate | Compliant in form; a human must verify everything before submission. |
| 6.8 | Publisher-integrity note: the selected journal's publisher retracted batches of articles in 2022, 2023 and 2025 tied to peer-review manipulation. | Informational | Disclosed in the journal-selection documents and the risk report; it is not a reason to avoid the journal, but the author should be aware of it. |

**Fixes made.** Back-matter rewritten (licences, ethics statement, DOI placeholder); document metadata set; findings recorded.

**Residual risk.** The rice data terms remain undocumented at source; the publisher may ask for a statement of permission.
