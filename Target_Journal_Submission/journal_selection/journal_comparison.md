# Journal comparison (Phase 0) — machine-generated from `verification_data/`

**What was measured.** For 103 journals (OUP, Frontiers, Springer/BMC/Nature Portfolio, Elsevier/Cell Press, Wiley, PLOS, JMIR, AAAS), the *actual submission-to-acceptance interval*
(accepted date − received date) was computed for up to 150–400 sampled research articles with publication date 2025-01-01…2026-06-30.
Sources: PubMed `History` dates (`received`, `accepted`) for PubMed-indexed journals; Crossref `assertion` (`received`, `accepted`) for Springer/BMC/Nature Portfolio.
Reviews/editorials/comments were excluded by PubMed publication type. Tool: `verification_data/timeline_tool.py`; raw per-article CSVs: `verification_data/*.csv`.

**Definitions kept apart (per brief).** Values here are *submission → acceptance* among papers that were accepted and published.
They are NOT first-decision times, NOT acceptance → online times, and NOT a guarantee for any individual submission. Journals that did not supply
received/accepted dates to PubMed/Crossref (e.g. Expert Systems with Applications, IEEE journals, most Elsevier non-biomedical titles, most OUP non-biomedical titles)
could not be measured this way and were therefore not eligible for selection under the "verified ≤ 72 days" rule.
Caveat: the interval is measured on accepted papers only (survivorship), and `received` is the date the publisher recorded for the first submission.

## A. Journals with measured median ≤ 80 days (sorted by median)
| Journal (sweep label) | n papers | Median days | IQR (q25–q75) | q90 | % ≤72 d | JIF 2025 (publisher-reported) | JIF quartile (publisher-reported) |
|---|---|---|---|---|---|---|---|
| Frontiers Plant Sci | 217 | 58 | 42–76 | 111 | 71% | 5.9 | Q1 |
| Frontiers Cell Dev Biol | 120 | 58 | 43–76 | 116 | 71% | 5.3 | Q1 |
| Frontiers Endocrinol | 159 | 58 | 40–82 | 116 | 67% | 5.7 | Q1 |
| Frontiers Microbiol | 187 | 59 | 43–85 | 111 | 66% | 5.8 | Q1 |
| Frontiers Pharmacol | 159 | 61 | 46–96 | 119 | 60% | 5.4 | Q1 |
| Frontiers Neurosci | 175 | 63 | 43–93 | 136 | 58% | 4.0 | Q2 |
| Frontiers Vet Sci | 209 | 64 | 44–89 | 131 | 61% | 3.1 | Q1 |
| Frontiers Bioinform | 189 | 65 | 46–91 | 121 | 57% | 3.6 | Q1 |
| Frontiers Mol Biosci | 153 | 66 | 44–104 | 147 | 56% | 4.4 | Q2 |
| Frontiers Bioeng Biotechnol | 162 | 68 | 47–90 | 109 | 57% | 5.8 | Q1 |
| Frontiers Nutr | 186 | 68 | 45–96 | 122 | 55% | 5.5 | Q1 |
| OUP G3 | 243 | 68 | 41–110 | 140 | 56% | n/v | n/v |
| OUP Genetics | 237 | 69 | 42–113 | 156 | 52% | n/v | n/v |
| Frontiers Med | 185 | 70 | 49–103 | 124 | 52% | 3.6 | Q1 |
| Frontiers Hum Neurosci | 205 | 70 | 49–98 | 143 | 54% | 3.6 | Q1 |
| Frontiers Physiol | 171 | 71 | 48–99 | 137 | 53% | 4.3 | Q1 |
| Frontiers Digit Health | 205 | 71 | 50–108 | 167 | 51% | 5.2 | Q1 |
| Frontiers Psychiatry | 195 | 71 | 46–102 | 150 | 51% | 3.8 | Q2 |
| Frontiers Genet | 200 | 72 | 48–106 | 149 | 52% | 3.0 | Q2 |
| Frontiers Oncol | 180 | 72 | 48–105 | 152 | 50% | 3.4 | Q2 |
| Frontiers Public Health | 209 | 73 | 49–100 | 133 | 50% | 4.1 | Q1 |
| Frontiers Immunol | 135 | 74 | 49–107 | 141 | 50% | 7.0 | Q1 |
| Frontiers Comput Neurosci | 133 | 75 | 54–108 | 165 | 47% | 3.3 | Q1 |
| SPR JKSU-CIS | 299 | 76 | 59–99 | 143 | 46% | n/v | n/v |
| Frontiers Radiol | 159 | 76 | 56–104 | 137 | 47% | 4.0 | Q1 |
| Frontiers Cardiovasc Med | 170 | 78 | 52–124 | 171 | 44% | 3.0 | Q2 |
| Frontiers Neurol | 170 | 79 | 57–118 | 166 | 42% | 3.3 | Q2 |
| Frontiers Aging Neurosci | 162 | 80 | 55–113 | 163 | 44% | 5.2 | Q1 |

`n/v` = JIF/quartile not verified (journal fails/is borderline on timeline so JIF was only checked where it mattered; see journal_verification.md).
Frontiers JIF values and quartiles are copied from Frontiers' official impact page (JCR 2025 data, released June 2026); they are publisher-reported, not read from JCR directly (JCR requires a login).
OUP GENETICS: JIF 6.5, Genetics & Heredity rank 19/192 (OUP "About" page, via web search) → Q1 by rank. OUP G3: JIF 2.4, rank 107/192 → Q3 → rejected.

## B. Journals measured with median > 80 days (fail the ≤ 72 d rule)
| Journal (sweep label) | n papers | Median days | IQR (q25–q75) | q90 | % ≤72 d | JIF 2025 (publisher-reported) | JIF quartile (publisher-reported) |
|---|---|---|---|---|---|---|---|
| Frontiers Artif Intell | 217 | 82 | 62–113 | 154 | 41% | 6.7 | Q1 |
| Frontiers Neuroinform | 86 | 87 | 64–113 | 169 | 34% | 2.9 | Q2 |
| ELS Comput Struct Biotechnol J | 231 | 91 | 64–124 | 145 | 35% | n/v | n/v |
| ELS Int J Med Inform | 176 | 92 | 56–155 | 225 | 35% | n/v | n/v |
| SPR J Transl Med | 391 | 94 | 67–138 | 189 | 31% | n/v | n/v |
| SPR Plant Methods | 233 | 100 | 72–156 | 221 | 25% | n/v | n/v |
| SPR J Imaging Inform Med | 292 | 104 | 78–134 | 157 | 20% | n/v | n/v |
| WIL Adv Sci | 250 | 105 | 76–154 | 190 | 21% | n/v | n/v |
| OUP Sleep | 194 | 106 | 15–151 | 182 | 32% | n/v | n/v |
| BMC BMC Plant Biol | 250 | 109 | 75–144 | 231 | 23% | n/v | n/v |
| SPR Cancer Imaging | 196 | 111 | 70–174 | 257 | 28% | n/v | n/v |
| WIL New Phytol | 207 | 113 | 70–158 | 188 | 25% | n/v | n/v |
| OUP Eur Heart J Digit Health | 184 | 114 | 88–153 | 208 | 11% | n/v | n/v |
| SPR Brain Informatics | 66 | 117 | 81–177 | 234 | 23% | n/v | n/v |
| SPR Front Comput Sci | 198 | 118 | 83–178 | 223 | 16% | n/v | n/v |
| OUP Bioinform Adv | 199 | 123 | 93–163 | 212 | 14% | n/v | n/v |
| OUP Cereb Cortex | 186 | 124 | 92–179 | 234 | 13% | n/v | n/v |
| OUP JAMIA | 169 | 127 | 93–171 | 248 | 14% | n/v | n/v |
| OUP J Exp Bot | 177 | 127 | 90–162 | 203 | 15% | n/v | n/v |
| OUP Plant Cell Physiol | 173 | 129 | 89–188 | 270 | 17% | n/v | n/v |
| SPR BMC Med Imaging | 298 | 130 | 82–196 | 348 | 17% | n/v | n/v |
| WIL Plant Cell Environ | 215 | 130 | 93–180 | 256 | 14% | n/v | n/v |
| SPR J Cheminformatics | 292 | 132 | 103–173 | 229 | 7% | n/v | n/v |
| SPR Biomed Eng Online | 253 | 133 | 92–189 | 282 | 14% | n/v | n/v |
| WIL Plant Biotechnol J | 238 | 133 | 87–177 | 247 | 16% | n/v | n/v |
| OUP Hortic Res | 233 | 134 | 105–165 | 215 | 6% | n/v | n/v |
| SPR Insights Imaging | 293 | 138 | 97–191 | 244 | 12% | n/v | n/v |
| Springer Theor Appl Genet | 228 | 138 | 95–212 | 285 | 11% | n/v | n/v |
| ELS Comput Biol Med | 234 | 139 | 82–204 | 374 | 18% | n/v | n/v |
| OUP Plant Physiol | 241 | 145 | 88–215 | 273 | 20% | n/v | n/v |
| SPR Sci Rep | 378 | 146 | 98–207 | 306 | 12% | n/v | n/v |
| SPR BMC Genomics | 296 | 146 | 98–212 | 295 | 11% | n/v | n/v |
| ELS J Biomed Inform | 229 | 146 | 115–179 | 233 | 2% | n/v | n/v |
| SPR BMC Bioinformatics | 397 | 147 | 99–225 | 364 | 10% | n/v | n/v |
| AAAS Plant Phenomics | 194 | 147 | 108–180 | 228 | 5% | n/v | n/v |
| NAT npj Digit Med | 295 | 148 | 111–219 | 286 | 11% | n/v | n/v |
| JMIR Public Health Surveill | 233 | 148 | 104–203 | 263 | 12% | n/v | n/v |
| SPR Complex Intell Syst | 396 | 150 | 107–218 | 311 | 6% | n/v | n/v |
| WIL Plant J | 208 | 150 | 116–195 | 251 | 7% | n/v | n/v |
| SPR J Cloud Comput | 197 | 151 | 73–258 | 368 | 25% | n/v | n/v |
| Springer Sci Rep PM | 250 | 152 | 106–245 | 350 | 10% | n/v | n/v |
| OUP Bioinformatics | 198 | 157 | 114–208 | 278 | 3% | n/v | n/v |
| SPR Visual Comput Ind Biomed Art | 40 | 160 | 112–229 | 288 | 5% | n/v | n/v |
| PLOS One | 225 | 160 | 105–243 | 325 | 8% | n/v | n/v |
| ELS Comput Methods Programs Biomed | 242 | 163 | 125–224 | 288 | 4% | n/v | n/v |
| ELS Plant Commun | 214 | 164 | 121–228 | 290 | 14% | n/v | n/v |
| OUP Mol Biol Evol | 144 | 165 | 111–213 | 278 | 12% | n/v | n/v |
| SPR BMC Med Inform Decis Mak | 391 | 166 | 109–325 | 549 | 9% | n/v | n/v |
| JMIR J Med Internet Res | 199 | 166 | 96–219 | 299 | 20% | n/v | n/v |
| CELL Patterns | 122 | 167 | 124–207 | 261 | 3% | n/v | n/v |
| OUP Database | 156 | 168 | 128–222 | 293 | 2% | n/v | n/v |
| SPR Health Inf Sci Syst | 136 | 170 | 102–288 | 386 | 10% | n/v | n/v |
| WIL Hum Brain Mapp | 196 | 174 | 140–218 | 288 | 3% | n/v | n/v |
| NAT Sci Data | 392 | 176 | 123–225 | 301 | 7% | n/v | n/v |
| OUP GigaScience | 189 | 187 | 131–240 | 318 | 10% | n/v | n/v |
| SPR AI Review | 122 | 187 | 139–284 | 367 | 1% | n/v | n/v |
| JMIR Med Inform | 227 | 187 | 138–238 | 292 | 9% | n/v | n/v |
| CELL iScience | 220 | 188 | 133–237 | 312 | 4% | n/v | n/v |
| SPR Microbiome | 288 | 190 | 132–257 | 376 | 4% | n/v | n/v |
| OUP Nucleic Acids Res | 191 | 197 | 126–255 | 378 | 12% | n/v | n/v |
| PLOS Comput Biol | 230 | 198 | 147–285 | 347 | 3% | n/v | n/v |
| SPR J Big Data | 395 | 209 | 152–320 | 447 | 2% | n/v | n/v |
| SPR Machine Learning | 294 | 212 | 165–320 | 506 | 6% | n/v | n/v |
| NAT Commun Biol | 388 | 218 | 171–290 | 378 | 1% | n/v | n/v |
| ELS Neural Netw | 246 | 218 | 152–300 | 367 | 1% | n/v | n/v |
| OUP Brain Commun | 186 | 224 | 168–283 | 380 | 1% | n/v | n/v |
| SPR Applied Intelligence | 162 | 225 | 172–316 | 453 | 2% | n/v | n/v |
| ELS Med Image Anal | 243 | 232 | 173–332 | 471 | 1% | n/v | n/v |
| Nature Commun PM | 244 | 240 | 174–349 | 485 | 4% | n/v | n/v |
| NAT Commun Med | 290 | 268 | 205–376 | 453 | 1% | n/v | n/v |
| SPR Cognitive Computation | 211 | 269 | 168–400 | 616 | 4% | n/v | n/v |
| SPR Neural Comput Appl | 394 | 272 | 182–376 | 493 | 2% | n/v | n/v |
| SPR IJMLC | 298 | 286 | 223–330 | 411 | 2% | n/v | n/v |
| SPR Genome Biol | 291 | 287 | 211–389 | 532 | 1% | n/v | n/v |
| ELS Artif Intell Med | 193 | 298 | 209–389 | 464 | 1% | n/v | n/v |

## C. Interpretation
* No OUP biomedical/bioinformatics journal except GENETICS and G3 reaches a median ≤ 72 d (Bioinformatics, Briefings in Bioinformatics, GigaScience, JAMIA, Horticulture Research, Plant Physiology all > 100 d).
* Elsevier (Computers in Biology and Medicine, Artificial Intelligence in Medicine, CMPB, JBI, Neural Networks, Medical Image Analysis), Springer/Nature ML journals, JMIR, PLOS and Wiley titles measured all exceed 72 d at the median.
* Frontiers journals are the only high-JIF Q1 group with medians below 72 d. Among them Frontiers in Plant Science has the shortest median (58 d), 71 % of papers ≤ 72 d, JIF 5.9, Q1.
* Frontiers in Artificial Intelligence (JIF 6.7, Q1) has median 82 d and 41 % ≤ 72 d → rejected on the user's 72-day cap. Frontiers in Immunology (JIF 7.0) median 74 d → rejected.
