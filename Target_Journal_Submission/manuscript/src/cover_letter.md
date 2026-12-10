[Date]

To the Editor, Frontiers in Plant Science (suggested specialty section: Plant Breeding; to be confirmed by the submitting author)

Dear Editor,

We submit the Original Research article "Random cross-validation overstates genomic prediction accuracy for new breeding groups: an audit of distance-matched, group-based and theory-based estimators in soybean, rice and wheat" for consideration in Frontiers in Plant Science.

Breeders use cross-validation inside a training population to decide whether a genomic model is worth deploying, yet the model is usually applied to a new family or subpopulation. We tested how well common validation estimators predict the accuracy that is actually realised on such a group. We withheld whole families, subpopulations or pedigree clusters in three public datasets (SoyNAM, the Rice Diversity Panel and a CIMMYT wheat set) and compared {{n.scenarios}} deployment scenarios ({{n.cells.gblup}} analysis cells) against the estimates of random, importance-weighted, cluster and leave-group-out cross-validation, CD/PEV theory, a genomic adaptation of distance-matched cross-validation (kNNDM), a relatedness-ladder interpolation, recalibrated random cross-validation, group-conformal intervals and go/no-go decisions.

The main findings are practical. Random cross-validation over-estimated the deployment accuracy in all three datasets (mean signed error between {{se.wheat.rcv.mean_signed_error|s2}} and {{se.rice.rcv.mean_signed_error|s2}}), and so did importance weighting and CD/PEV theory. Genomic distance matching reduced the bias but did not outperform withholding whole groups or clusters, or recalibrating random cross-validation with the accuracies of earlier groups. Only {{pcount.supported}} of {{pcount.n_tests}} pre-specified comparisons of the proposed estimator were supported, and none against the group-aware estimators. We report this negative result in full because it changes the advice that follows from the work: validate for the deployment that is intended, and report an interval, not a single value. The group-conformal intervals have nominal coverage but are wide, and we say so.

We would like to draw attention to how the study was conducted. The experimental design, the primary endpoint, the decision rules and the random seeds were fixed before the full run, and the {{design.n_deviations}} deviations from the design are logged and reported with their reasons, including six analyses or measurements (a group-level re-test, a ridge-penalty check, a per-trait breakdown, a cost benchmark, an importance-weighted-CV implementation check and a heritability check of the CD/PEV baseline) that were added after results had been seen and are labelled as such. Every result number in the manuscript is generated from machine-written result files (descriptive numbers such as dataset sizes come from the data files, and a few quantities taken from the literature or the study design are stated in the text), and the complete code, configuration, per-scenario results and tests are provided so that the analysis can be repeated with one command. A generative AI system was used to help write the code and the manuscript, and this is disclosed in the Generative AI statement; the authors are responsible for the content.

[The submitting author must confirm that the work has not been published and is not under consideration elsewhere.] The datasets are public and their sources and licences are given in the manuscript. [Statement on conflicts of interest, funding and author contributions to be completed by the submitting author.] [Suggested reviewers and the corresponding author's details to be completed by the submitting author.]

Sincerely,

[Corresponding author name, affiliation and e-mail]
