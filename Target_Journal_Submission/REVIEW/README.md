# Review rounds: persona map

The review rounds were run one after the other, each with a different persona and each followed by changes to the research or the manuscript before the next round. Three personas named in the original mandate (computational cost, competing researcher, final adversarial) were not run in their mandated order, because the first nine rounds used a different plan; they were run afterwards and are filed under 10a, 10b and 10. Nothing has been renumbered, because commit messages, the design log and code comments refer to the round numbers below.

| File | Persona (what it attacked) | Mandated persona it covers |
|---|---|---|
| `review_01.md` | Hostile statistician: units of analysis, multiplicity, clustering, noise floor | R1 (hostile reviewer) and R3 (statistics, fairness, seeds, leakage), partly |
| `review_02.md` | Quantitative geneticist: heritability, ground truth, ridge penalty, trait dependence | R5 (dataset validity, external validity), partly |
| `review_03.md` | Machine-learning methodologist: leakage, tuning, baselines, code against paper | R4 (ML methodology, code-vs-paper) |
| `review_04.md` | Novelty and prior-art reviewer (new searches; Scutari 2016 and Werner 2020 found and cited) | R2 (novelty and prior art) |
| `review_05.md` | Reproducibility and software reviewer (clean-clone runs, stale outputs found and replaced) | R3/R4, reproducibility |
| `review_06.md` | Data, ethics, licensing and integrity | not in the mandate list; kept as an extra round |
| `review_07.md` | Writing, claims and journal-format reviewer | R7 (writing, figures, tables, references, guidelines) |
| `review_08.md` | Plant-breeding practitioner (is the result usable?) | not in the mandate list; kept as an extra round |
| `review_09.md` | Handling Associate Editor (desk-decision view) | R9 (Associate Editor) |
| `review_10a_computational_cost.md` | Computational-complexity, latency, memory and scalability reviewer (new scaling benchmark) | R6 (cost and scalability) |
| `review_10b_competing_researcher.md` | Competing researcher with a similar method (scoreboard, baseline fairness checks) | R8 (competing researcher) |
| `review_10.md` | Final adversarial review, independent of rounds 1–9 | R10 (final adversarial) |
| `final_audit.md` | Consistency audit, reproducibility audit as a stranger, 13-category rejection-risk report, final decision | Phases 34, 35, 41, 42 |
| `rejection_risk_report.md` | The 13-category report on its own | Phase 41 |

`checks/` holds the scripts that were run to support the reviews (each recomputes its numbers from the result files) and their outputs.

The reviewers are personas that I (an AI system) played against my own work. They are not independent human reviewers, they share my blind spots, and the review rounds do not replace peer review.
