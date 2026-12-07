# Broader exploration: completion and research decisions

The committed exploratory specification is `0598113`; the integrated execution code is `50eaabe`. The complete numerical run is reproducible offline using `sh scripts/run_exploration_v2.sh`. The final validation artifact is `results/research_v1/exploration_v2/validation.json`. This is author-side research and software verification, not independent peer review.

## Scope completed

The output covers all eight dimensions through three distinct designs: a joint bounded-set grid for every original pair at all three budgets; a finite catalogue of common task fields crossing cost families, threshold knowledge, recognition coupling and review persistence; and task/variant reweighting with recalibrated policies and recognition optimization. It does not exhaust every cross-product. In particular, composition diagnostics use uniform costs, prevalence changes only recorded-action workload accounting, and the independent/per-review models do not have sharp joint-set optimizations. These exclusions are explicit scope limits, not filled-in empirical findings.

The deliverables are the committed plan/configuration, additional formal definitions, complete CSVs and witness arrays, a findings report, three PDF/PNG figures with source data, reusable modules, semantic tests, and direct raw-score validation. The original primary specification, technical note v2, companion bundle, all earlier scientific tables and downloaded evidence remain protected. No full manuscript was drafted.

## Findings that change the research decision

Interactions merit central treatment. At the primary budget, K=1.5 and recognition floor .5 yield ten comparisons with positive separate guarantees and a feasible joint reversal. Their original source-safety advantages range from approximately 2.40 to 6.72 percentage points. At K=2, two other jointly reversed comparisons retain both separate guarantees, with original advantages approximately 9.07 and 12.05 percentage points. These are complete subset descriptions, not a pair chosen for a dramatic outcome. The all-grid result is 30 joint-only cells across 30 pair-budget comparisons, including the previously observed pilot.

The untargeted scenario catalogue is a useful counterweight. At the primary budget its scenarios reverse between zero and twelve of 136 original orders, with a design-dependent median of two; at most one comparison with an original gap at least .01 reverses in any one scenario. These finite fields are not sampled human behavior and do not have the same constraint distribution as the adversarial analysis. They show that choosing adversarial fields versus common untargeted fields materially changes the empirical picture.

Calibration should be presented as a resource-accounting issue. Fixed policies preserve perfect-recognition safety, while their realized effort moves above or below the nominal target. Interpolated-cost policies assume the correct mean scale and partial relative allocation knowledge. Their safety cannot be compared with oracle recalibration as though true human effort were equal. This is a useful explanation of the estimand, not evidence of a deployable policy's inferiority.

Recognition persistence is a consequential conditional model choice, but its own detection effects partly follow mechanically from repeated opportunities. It belongs among declared model checks unless independent human evidence justifies promoting a particular dependence structure. None of the computations estimates it.

## Recommended publication scope after exploration

Retain the source-faithful joint cost–recognition framework as the main contribution, supported by all-pair results and explicit invariance/unresolved regions. Treat calibration resource accounting as a secondary methodological point. Keep the broad catalogue, review-persistence models, composition and prevalence accounting as transparently exploratory diagnostics. The evidence does not warrant an eight-mechanism human-behavior paper or a claim of generic mathematical invention.

Highest-return remaining work is independent review of the proof/optimizer claims, tighter shared-cost bounds for the unresolved region, and feedback on operationally interpretable cost/recognition constraints. A larger grid alone will not validate human parameters or establish deployment generalizability. Quantitative measurement priority requires a decision target and a realistic measurement-error model; set contractions are not value-of-information estimates.

## Verification record

The existing 340 released leaderboard values are checked by the retained full test suite. Twelve added semantic tests bring the suite to 51 tests. They cover weighted source fractions, cost/effort calibration, saturation, exhaustive two-review coins, recognition endpoints and ordering, pre-harm versus full-recorded exposure, stable task fields, cost caps, weighted optimization and composition pairing.

The corpus validator replays all 6528 feasible joint witnesses, reproduces 1632 cost-face and 1632 recognition-face rows, checks nested lower bounds, null/persistence identities and complete scenario coverage, and independently evaluates 1241 scenario–monitor conditions using raw score lists and direct products. It verifies workload arithmetic separately. All 455 protected prior files are checked, and nine first-run numerical CSV checksums guard against changes during final integration. Sampling confidence intervals and empirical human-parameter distributions are not reported.

The first verifier pass exposed numeric inference of task-ID strings on CSV reload. The verifier now explicitly reads task IDs as strings; numerical execution used original string IDs throughout. No baseline or scientific result changed. The separate first-pass replay succeeded; final integrated status and exact file/source hashes are in `validation.json`.

All three figures are visually inspected for labels, clipping and consistency with CSV tables. The complete integrated runner passed. The final validation record confirms every check above, all nine first-run numerical CSVs are byte-identical, and all 455 protected prior files remain unchanged. No scientific computation is pending within this exploratory specification. Independent peer/proof review and the explicit out-of-scope extensions remain future work.

## Remaining limitations

Human costs, q, recognition persistence and shared evidence are unmeasured. Joint lower bounds remain conservative; upper witnesses need not be optimal. Common-field scenarios are finite hypotheses, not an identified distribution. Task reweighting does not identify a real deployment distribution or missing outcomes. Workload accounting excludes early stopping, adaptation and total compute. The selected seven-pair v1 resampling diagnostics remain unchanged; this expansion adds no population-level confidence claims. Generic methodology remains established prior work. The two-page note is intentionally unchanged pending review of the broader findings.
