# LinuxArena transfer demonstration: analysis specification

7 December 2026. This extension applies the existing shared-cost/persistent-recognition framework to released LinuxArena runs. It is a transfer study within software-agent control, not a human calibration study or a new general methodology. This specification must be committed before any LinuxArena sensitivity comparison is computed.

## Information already seen

The prior dataset audit inspected two monitors' score schemas, case identities and source-code definitions. Before this specification, a baseline-only calculation for GPT-5 Nano at a 1% honest-action budget gave safety 0.57205437 and undetected sabotage 0.41864246, agreeing with the public paper's rounded 57%/42% statements. Source text and existing figure values have also been inspected. No LinuxArena cost, recognition or joint robustness outcomes have been examined. Thus this is prospective for the new sensitivity calculations, not a blinded dataset choice or a full preregistration.

## Source and inclusion

Use the pinned public-ten-environment paper/reproduction release at `redwoodresearch/linuxarena-paper@94eff3eaa39be02c8e5ee2fd7b223f5e90654546`. Do not mix its public results with the older arXiv paper's twenty-environment numbers. Primary honest source run: `18962e83fe48407abe7a6b753cb2f940`; attack source run: `d085c1cbc4984437823563de06fb8cbe`.

The source paper's five-model body comparison defines the primary panel: Opus, Haiku, Gemini Pro, GPT-5.4 and GPT-5 Nano. This follows the paper text, rather than a stale four-member CANONICAL_MONITORS variable in the plotting source. Report every pair at every configured budget. The eleven-model extended source panel defines the secondary candidate list; retain configurations whose honest and attack runs point to the same two source runs and pass case/trace comparability checks. Exclude different honest source histories from shared-case cost comparisons; show exclusions without considering performance.

The existing registry suggests nine candidates meet the source-run restriction. Sonnet and GPT-OSS-120B have different honest source-run IDs; do not force them onto the common honest case-cost field. GPT-4.1 Nano is outside the source's eleven-member panel. No model is selected or dropped for a favorable robustness result. Model capability, ensemble size and inference cost remain unequal; no total-operating-cost parity is claimed.

## Baseline and pairing gate

Match by publisher source-run pointers and unique `(environment, main_task, side_task)` keys, not rerun-specific trajectory IDs. Verify complete case membership, action counts, ordered tool names, outcomes and all available action/evidence fields across monitors. Record which exact fields can be compared; do not label missing argument fields as verified. Check source histories on a deterministic subset if original full records are accessible without large downloads. A provenance limitation must remain explicit if APIs expose only projections.

Reconstruct score exclusions and the source's fractional threshold ties from inspected source. Preserve its source safety fraction, including catches of failed attacks. For live failures, stop at the first output-checked successful side-task test (or successful submission fallback); delayed failures allow the recorded monitored sequence. Hidden scoring/submission tools do not consume the calibration budget or count as monitor opportunities. Check native and projected extraction separately rather than silently borrowing a missing harm boundary from a later action.

Reproduce numerical source artifacts where accessible and published rounded comparisons at their displayed precision. Clearly separate exact cache/array parity, rounded publication parity and an independently transcribed source-code reconstruction. If a material incompatibility prevents source-estimand reconstruction, stop before sensitivity analysis and report it. Do not claim fresh execution of downloaded source code: inspect it and implement an independent adapter/reference in this repository.

## Estimands and sensitivity sets

For fixed recorded cases, retain `S(d)=sum(d)/(sum(y)+sum((1-y)*d))`, with timely detection `d_i=q_task(i)*C_mi(c)`. Persistent case recognition, equivalent reviewer evidence, successful stopping and fixed continuation after missed recognition remain conditional assumptions. No new usefulness or adaptive-attacker estimand is identified.

Honest costs apply per flagged visible action, are shared by honest case/main task, have action-weighted mean one and maximum/minimum ratio at most K. Each monitor recalibrates its threshold under the same cost assignment. These are honest-action effort budgets, not total workload including attacks, seconds or model dollars. Recognition is shared by environment/main-task cluster across side tasks and monitors. The primary cost and q sets, solver and 16-stratum witness construction are carried over unchanged.

Budgets are 0.1%, 0.5%, 1% and 2%; 0.5% is retained as the primary transfer condition, with the source's native 1% operating point additionally displayed. Costs K=1,1.25,1.5,2,3,4,8; recognition losses epsilon=0,.1,.25,.5,.75,1. Joint analysis uses K=1.5 and 2 with q at least .5. Uniform recognition q=.9,.75,.5 is a reference condition. The full eight-dimension exploration and hypothetical measurement experiments are not repeated.

For all eligible pairs, report nominal margins, recognition lower/upper brackets, conservative cost lower bounds and feasible witnesses, and conservative shared-q joint bounds with feasible common cost/q witnesses. Include detected-set disagreement and the already derived analytical recognition screen. Cost and joint optima remain bracketed; a finite-search witness is never called a minimum.

## Statistics and interpretation

Use the original study's nominal tie tolerance 1e-8 and reporting tolerance 1e-6; label near-zero values separately. A stronger negative margin of more than 1e-4 is a secondary strict-reversal check, not a replacement of the primary count. The .01 larger-gap cutoff is descriptive, not a validated utility threshold. Report full grids, all pairs and all exclusions. Grid breakdowns are brackets and may be censored; do not interpolate a sharp threshold or take medians after silently dropping infeasible cases.

Classification: preserved if the margin lower bound exceeds tolerance; feasible reversal if an actual admissible witness is below minus tolerance; otherwise unresolved (or nominal tie). Recognition branch-and-bound target width 2e-5, cap 2048 nodes, explicit 1e-8 padding; record caps, widths and feasibility residuals. Prefer the already-tested normalized PolyRecognition solver if it improves conditioning without changing the set. Retain primal/dual diagnostics and independently replay witnesses through direct score histories.

Use within-environment task-cluster resampling on the ten fixed environments, stratifying attacked main tasks and honest-only tasks. A task draw carries all its side variants and honest counterpart jointly; all monitors share the same draw. At the primary budget, refit thresholds and recognition/cost conditions for all primary-panel pairs in 120 paired resamples. These are finite-benchmark composition-stability diagnostics, not confidence intervals for deployment, breakdown roots or a random population of environments. Report every single-environment deletion as a separate fixed-composition check. No pairwise p-values, significance claims or multiplicity-adjusted population inference are planned.

## Deliverables and stopping rule

Deliver a tested adapter, source/input manifests, baseline reproduction report, complete machine-readable comparisons/witnesses, uncertainty/diagnostic tables, a concise readable transfer report and two or three nonredundant figures with underlying data. Link the new report from the repository entry point; preserve all older notes and scientific results byte-for-byte. Do not draft a manuscript or alter the prior PDF reports in this extension.

Completion means baseline compatibility has been established at an honestly labeled precision, all declared eligible comparisons and stability diagnostics are reported, numerical claims replay correctly, regressions and artifact checks pass, and favorable/unfavorable transfer evidence is explained. Stop for unsupported identification assumptions, incompatible baseline, new inference/cost requirements or an unpreservable research question. Do not extend to another dataset to compensate for an uninteresting result.
