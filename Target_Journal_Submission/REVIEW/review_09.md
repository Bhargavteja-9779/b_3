# Review round 9 — handling Associate Editor (desk-decision view)

**Persona and attack plan.** The Associate Editor decides in a few days whether the manuscript goes to review. They check scope, article type and format against the journal's instructions, look for integrity and policy problems (AI use, data, ethics, conflicts, preprint/duplicate publication, reference quality), and ask whether the claims could survive an adverse reviewer. Their question is not "is it novel enough" alone but "would sending this out waste two reviewers' time, and could it embarrass the journal?".

**Real checks performed.**
1. Journal conventions measured, not assumed: the abstract headings of 19 recent *Frontiers in Plant Science* genomic-prediction articles (PubMed XML, 2025) were counted: 16 unstructured single paragraphs, 2 "Introduction/Methods/Results/Discussion", 1 "Background/Methods/Results/Conclusions".
2. Format items from the journal's author guidelines (recorded in `journal_selection/selected_journal.md`): Original Research ≤ 12,000 words; abstract ≤ 350 words; 5–8 keywords; IMRAD; line and page numbers; word/figure/table counts on the first page; figures 300 dpi and text ≥ 8 pt; Generative-AI disclosure; data availability. Each was checked in the built DOCX/PNG files (below).
3. Policy items: AI statement and acknowledgement, ethics statement, data licences, data/code availability, conflict-of-interest and funding placeholders, preprint citations flagged, retraction/integrity context of the publisher.
4. Overlap with the authors' own earlier work: not applicable (the study is new; no earlier publication exists); text-similarity software (iThenticate/Crossref Similarity Check) was **not** available and **not** run — the manuscript text was generated for this project, but a similarity check is a journal-side step the authors should expect.

**Findings and fixes.**
| # | Finding | Severity | Verdict |
|---|---|---|---|
| 9.1 | The abstract was structured (Background/Methods/Results/Conclusions) although 16 of 19 recent articles in the journal use one paragraph. | Minor | **Changed** to a single paragraph, 336 words (limit 350). |
| 9.2 | The first page lacked the word, figure and table counts that the journal asks for. | Minor | **Added** (computed at build time: abstract 336 words; main text about 8,400 words; 7 figures; 6 tables; 42 references). |
| 9.3 | Figure text was 6–7.5 pt; the journal asks for ≥ 8 pt. | Moderate | **Fixed**: all figure text ≥ 8 pt at the final width; the ladder figure labels were reduced and the MAE-axis label shortened because 8 pt text overlapped; all 10 figures re-inspected visually; PNG metadata confirm 300 dpi; widths 95–181 mm (the DOCX scales figures to the 160-mm text width). |
| 9.4 | No supplementary document existed although the text cites Tables S1–S16 and Figures S1–S3. | Blocking | **Built** (`Supplementary_Material.docx/.pdf`, 33 pages: design and deviation log, search log, 16 tables, 3 figures). |
| 9.5 | The word "pre-registered" overstated the status of the design (no external registry). | Major | Fixed in round 7. |
| 9.6 | Frontiers expects the AI tool to be named with version, model and source; the manuscript contains a bracketed placeholder for the name/version and the provider, to be completed by the submitting author (I do not put model identifiers into the pushed documents). | Blocking until completed by the human | Listed in the final audit. |
| 9.7 | The manuscript contains no author names, affiliations, funding, contributions or conflict-of-interest declarations (bracketed placeholders). | Blocking until completed by the human | Listed in the final audit. |
| 9.8 | Reviewer-expected strength: the proposed estimator did not beat simple baselines; the contribution is an audit plus negative/mixed evidence. An editor may still send it out because it is a transparent, reproducible comparison with all numbers traceable, and because the practical conclusion (random CV overstates, group-aware validation and recalibration are better) is useful. | Judgement | The cover letter states plainly that the proposed estimator was not better than the group-aware baselines. |
| 9.9 | The publisher's retractions (2022, 2023, 2025; peer-review manipulation networks) are public. | Informational | Disclosed to the author in the journal-selection files and risk report; not a technical issue of this manuscript. |
| 9.10 | Acceptance within 72 days is not guaranteed: 29 % of the journal's research articles in the sample took longer. | Informational | Stated in the journal-selection files and the risk report. |

**Editor's decision (simulated, as my own judgement):** *send to review*, provided that the author-side placeholders are completed, the AI tool is named, and the human authors take responsibility after reading the whole text. I cannot predict the outcome of peer review and give no guarantee of acceptance.
