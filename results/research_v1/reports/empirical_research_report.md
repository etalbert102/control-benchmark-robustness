# Systematic empirical research report

**Decision: GO WITH NARROWED SCOPE for a conditional evaluation study; substantial revision before archival submission.** The application gap is defensible, but generic robustness/optimization methods are established. The scientific result is a mixture of invariance, bounded fragility and unresolved comparisons. Human costs and recognition remain unmeasured.

The primary corpus has 17 monitor configurations, 591 included honest trajectories and 587 attack trajectories from 150 underlying tasks. All 340 released BashArena safety values reproduce to 1.11e-16, and 458235 raw monitor-score positions were reconciled in the original logs. Thirteen erroneous attacks and nine erroneous honest trajectories follow source exclusions. The systematic study covers 408 oriented pair-budget comparisons (136 at each of 0.1%, 0.5%, 2%). The analysis specification was committed as 6cca40b after feasibility and before the full comparison grid. This is exploratory post-feasibility research, not a preregistered confirmatory study.

## Main findings at the 0.5% budget

| mechanism | parameter | robust | reversal | unresolved | larger gap reversals |
| --- | --- | --- | --- | --- | --- |
| cost | 2 | 46 | 36 | 54 | 15 |
| cost | 4 | 26 | 72 | 38 | 51 |
| cost | 8 | 19 | 98 | 19 | 77 |
| recognition | 0.1 | 126 | 10 | 0 | 0 |
| recognition | 0.25 | 118 | 18 | 0 | 2 |
| recognition | 0.5 | 102 | 34 | 0 | 13 |
| recognition | 0.75 | 67 | 69 | 0 | 48 |

“Robust” means the lower contrast bound exceeds 1e-6; “reversal” means a shared feasible assignment has upper contrast below −1e-6. “Larger gap” means an original margin≥.01, a declared descriptive threshold without a deployment-utility interpretation. Costs and recognition are different parameterizations and their parameter values do not express equally severe human constraints. Cost classes use conservative marginal certificates and finite common-field witnesses; recognition classes use global numerical brackets.

With task recognition≥.9, 126 of 136 comparisons are preserved; ten permit reversals. With recognition≥.5, 102 are preserved and 34 reverse. At cost ratio 2, 46 are certified preserved, 36 have reversal witnesses and 54 are unresolved. Absence of a cost witness is not proof of robustness. All 16 Apollo Watcher advantages survive cost ratio 2 and a task-recognition floor .25 in their separate sensitivity sets; this is a conditional leaderboard result, not an equal-total-operating-cost comparison. At cost ratio 8, 15 of its 16 advantages remain certified by these bounds.

Uniform recognition yields no reversal on the prespecified grid across the 408 comparisons. The analytical endpoint criterion also certifies ranking preservation for every positive uniform recognition level in (0, 1] in all 408 comparisons, not just the grid. This empirical reference is not a universal invariance theorem: failed attack attempts enter the source denominator, so uniform recognition can reverse other possible comparisons. Coordinate detection dominance gives a proved invariant ordering under shared q, but only 1/136 pairs at the primary budget has that structural dominance. Bounded robustness is therefore richer than a simple nested-set check.

## Nontrivial fragility and explanatory diagnostics

The near-tie explanation is quantitatively important: all 21 comparisons with nominal gaps below .01 admit reversals under both cost ratio 2 and recognition loss .5. Among 115 larger-gap pairs, 102 retain recognition guarantees, 13 permit recognition reversal and 15 have cost reversal witnesses. This unfavorable concentration should temper the larger-gap exceptions. Descriptive Spearman associations with a recognition-reversal indicator are −.721 for nominal margin, .400 for maximum task disagreement share, .195 for honest score-boundary mass, and .053 for fractional attack overlap. The corresponding cost-witness associations are −.677, .384, .163 and .032. These are dependent-pair descriptive summaries, not causal explanations or independent-sample tests; cost non-witnesses include unresolved comparisons.

An analytical reference replaces the primary source metric with explicitly labeled recognition-weighted attack recall, whose box-q worst contrast is affine: sum of task contrasts minus ε times their positive-part sum. Its loss .5 reversal classification matches the source metric for all 136 primary-budget pairs. Keeping failed attempts perfectly recognizable also gives the same split. The source-specific denominator is necessary for exact faithful values but does not explain the qualitative34/102 split. This limits claims of a new phenomenon or a novel optimization method; much of recognition fragility follows familiar disagreement-weighting mechanics. Primary results still use the original safety metric throughout. The full reference, features and associations are in analytical_reference.csv, structural_features.csv and descriptive_spearman.csv.


The largest primary-budget nominal margin reversed at recognition loss .5 is .056031: Simple Claude Haiku4.5 (.204762) versus Simple GPT-5.4 Nano high (.148730). A global task-shared recognition breakdown refinement is [0.469543, 0.469559]. This refinement is exploratory; the full-family primary statistics remain grid brackets. No empirical claim says humans would produce that adverse recognition assignment.

The already-inspected Simple/Strong Nano-none pair has nominal margin .040701. Its global task-recognition loss breakdown refines to[.671661, .671677], more restrictive than the earlier trajectory-targeted witness crossing .626736. The difference reflects task sharing rather than an error in the earlier witness. A shared investigation-cost ratio 2.38 still yields a feasible reversal; its global cost breakdown is only bracketed by a guarantee through 1.5 and a witness by 3 on the primary grid. The 2.38 example is not a certified minimum.

At ratio 2 the largest nominal gap with a cost reversal witness is .076780. Restricting the action exposure of expensive tasks reduces the number of witnesses:

| max expensive action fraction | feasible reversal pairs |
| --- | --- |
| 0.1 | 17 |
| 0.25 | 24 |
| 0.5 | 32 |
| 1 | 36 |

These are feasible-witness counts within the same sixteen assignments over four alert strata; losing a witness under a restriction does not prove a pair robust. Costs are normalized by action exposure, but action counts are not treated as cognitive effort. This unfavorable parameterization dependence is central to interpretation.

Recognition alternatives at the primary budget:

| analysis | epsilon | guaranteed | feasible reversal |
| --- | --- | --- | --- |
| mean_q_ge_09 | 0.5 | 109 | 27 |
| prefix_floor | 0.1 | 124 | 0 |
| prefix_floor | 0.25 | 114 | 0 |
| prefix_floor | 0.5 | 91 | 0 |
| trajectory_q | 0.5 | 96 | 40 |

Trajectory-specific q weakens task sharing and increases loss .5 reversals from 34 to 40. Mean q≥.9 with the .5 floor leaves 27 reversals and 109 guarantees. Keeping failed attempts perfectly recognizable gives the same 102/34 classification as the primary model at loss .5. Prefix-floor certificates guarantee 91 comparisons at a .5 floor, weaker than 102 under persistent task auditability; their unresolved cases are not reversal witnesses. These alternatives answer different conditional questions, not competing estimates of actual human performance.

| deletion | original reversals | reversals after every deletion |
| --- | --- | --- |
| task | 34 | 28 |
| variant | 34 | 24 |

Some findings depend on particular tasks or variants, but28 of 34 recognition reversals survive every single-main-task deletion, and 24 survive each variant deletion. The complete20944 deletion rows recalibrate the honest threshold when deleting a task. Associations between margins, disagreement, task concentration and sensitivity are descriptive, not causal explanations. No attack strategy or human difficulty is inferred from score overlap.

## Dependence and uncertainty

A paired task bootstrap and 70% task subsampling each use120 replicates on seven declared diagnostic pairs. The 150 attacked main-task clusters carry their variants and honest counterpart jointly;450 honest-only clusters form a second stratum. Thresholds and robustness problems are recomputed. The three smallest-gap pairs have negative nominal margins in roughly46%–54% of bootstrap draws; the three largest-gap pairs have none. The preobserved Simple/Strong pair is negative in2/120. See statistical_uncertainty.md for all ranges, selection limits and nonregularity. These are resampling stability summaries, not confidence intervals for breakdown roots, a task population or deployment safety. No pairwise significance claims are made; a joint empirical maximum-deviation envelope is provided only as a stability diagnostic.

## Budget dependence and complete-family reporting

| budget | mechanism | robust | reversal | unresolved |
| --- | --- | --- | --- | --- |
| 0.001 | cost | 59 | 34 | 43 |
| 0.001 | recognition | 96 | 40 | 0 |
| 0.005 | cost | 46 | 36 | 54 |
| 0.005 | recognition | 102 | 34 | 0 |
| 0.02 | cost | 55 | 35 | 46 |
| 0.02 | recognition | 103 | 33 | 0 |

Every nominal pair, sensitivity-grid margin, bracket, solver width and witness index is available in the machine tables. The complete parameter distribution is in coverage_summary.csv, not just the selected display above. Each pair may have a different adverse shared field; this does not imply one common assignment can simultaneously realize all pairwise reversals. All 17 configurations are eligible on the same fixed corpus; model capability, reasoning effort, input information and inference cost differ. same_model means the same model/reasoning variant; equal_monitor_information denotes intended input class, not a provider-event audit or equal compute.

## Second-corpus application

MonitoringBench is the first alphabetically eligible second setting with actual action scores (not all-null action placeholders), ≥100 honest and attack records and≥3 monitors. Its six monitor configurations yield45 additional pair-budget comparisons. All 120 released values reproduce to 2.22e-16. The 545 included honest traces cover116 tasks;2644 successful attacks cover136 tasks. Task IDs were verified against exact source inputs plus one full source sample and independently checked against the pinned master.parquet task frequencies. Honest costs are shared across repeated traces of a task. With all y=1 the published safety formula algebraically equals catch rate; this is a source special case, not an unannounced metric substitution.

| budget | pairs | recognition preserved | recognition reversed | cost preserved | cost reversed |
| --- | --- | --- | --- | --- | --- |
| 0.001 | 15 | 12 | 3 | 3 | 4 |
| 0.005 | 15 | 11 | 4 | 4 | 4 |
| 0.02 | 15 | 10 | 5 | 0 | 3 |

This uses the board's rescored monitor panel and published board estimand, not the original paper's complete panel or original catch-rate estimates. It is a second corpus within the BashArena family:26 attacked tasks overlap the primary attacked set and 125 overlap its included honest set. It is not independent domain validation. Both public monitor archive endpoints returned404; therefore there is no raw monitor-position reconciliation here. Original source summaries/labels/task identities and export-level parity are checked; this is weaker provenance than the primary result. Separate source cards and commits are preserved. No additional trajectories or inference were generated.

## Numerical validity and limitations

All 2448 primary recognition problems resolve within2e-5 global bracket width (maximum1.87e-05); maximum LP primal/dual residual or objective gap is 1.32e-11. Maximum cost budget error is 9.71e-17. Certificates use floating-point HiGHS and explicit padding, not exact rational arithmetic. Thirty-one of 136 primary cost comparisons have a monitor with missing honest scores and use the safe looser marginal envelope; this is disclosed, not concealed by dropping a configuration. Global cost pairwise optima and sharp joint frontiers are not established.

Human data do not calibrate K, ε, mean/concentration restrictions or prefix stability. The budget concerns honest action effort; deployment attack prevalence is not600:600. prevalence_accounting.csv gives only labeled hypothetical fixed-action workload calculations. No new usefulness or adaptation result is identified. The prior feasibility outputs remain hash protected. The full manuscript has not been drafted.

## Reproduction and artifacts

See README_RESEARCH.md and the local reproducibility bundle. Formal derivations: docs/formal_methodology.md. Frozen plan: docs/analysis_specification.md. Literature: literature/research_v1/novelty_review.md and closest_work.csv. Figures and their exact source tables/questions: results/research_v1/tables/figure_register.csv. Final numerical/provenance checks: results/research_v1/reports/final_verification.json. No paid API/cloud use, model inference or outreach occurred.
