# Final decision-value gate: specification and execution ledger

7 December 2026. Commit this document/configuration before new selection/regret outputs. This is a post-exploration specification, not a preregistration: existing winners, pairwise robustness, negative prediction findings and LinuxArena outcomes are already known. Do not add datasets, uncertainty families, model inference, human experiments, publication text or expenditure to rescue a negative gate.

## Decision and interpretation

Select one released monitor from a declared menu, at honest-action oversight effort budget b. Retain the published fixed-trace safety fraction `S(d)=sum(d)/(sum(y)+sum((1-y)*d))`. Recorded actions, pre-harm gates, task-shared persistent recognition and source tie rules are unchanged. Cost c is shared across monitors, positive per honest case, action-weighted mean one, max/min≤K. In these data honest cases have unique main-task keys. Recognition q is shared across attacked main-task variants, with q≥1−epsilon and, in one alternative, attack-exposure mean q≥.9.

This is an idealized **conditional benchmark selection problem**. Monitors differ in inference cost/capability; full-panel selection does not enforce equal total operating cost. Human costs/q are unmeasured. Scenario-specific threshold recalibration retains the existing assumption that costs are known when calibrating the chosen monitor, although uncertain when comparing alternatives. It is not an implementable guarantee under unknown costs at calibration time. Fixed nominal thresholds will be checked for budget violations, not silently treated as equal-effort policies. No real deployment benefit is identified.

Primary menus: all 17 BashArena configurations; the five source-paper primary LinuxArena monitors. Secondary menus are defined from pre-existing metadata, not results: BashArena full-history-LLM configurations; BashArena configurations sharing the exact GPT-5.4 Nano/no-reasoning model condition (including its information ablation); seven eligible LinuxArena configurations. Do not remove a strong monitor because its dominance makes the selection problem uninteresting. No fabricated compute-price constraints. Primary budget .005; matched secondary budgets .001 and .02. Do not pool dependent pairs/menus/budgets as independent replications.

## Five rules

1. Nominal: maximize S_m(b,1,1).
2. Budget-robust: maximize the minimum nominal safety across b×{.5,1,2}. Monotonicity makes this exactly selection at .5b; disclose the simplification.
3. Recognition-robust: maximize inf_q S_m(b,1,q), using the stated q set. With only a common floor, the minimum is attained by uniform q at that floor because source safety is coordinatewise nondecreasing. Mean-q constraints require linear-fractional optimization.
4. Joint-robust: maximize inf_(c,q) S_m(b,c,q). Report lower/upper brackets; highest lower bound is only a provisional robust choice unless it is certified optimal within numerical tolerance.
5. Minimax regret: minimize R_m=sup_(c,q)[max_j S_j(b,c,q)−S_m(b,c,q)]. Every scenario uses one shared c/q assignment for all monitors. The exact identity `R_m=max_j {−inf_(c,q)[S_m−S_j]}` permits pairwise margin brackets without assuming all worst cases occur simultaneously. Do not substitute differences of separately minimized safety values.

Tie handling: lexicographically smallest configuration ID among values within 1e-8; report all tied and optimization-compatible choices. For an objective interval [L_m,U_m], maximin candidates satisfy U_m≥max L−1e-6; minimax candidates satisfy L_m≤min U+1e-6. A provisional choice is not a certified unique recommendation. Report guaranteed suboptimality ≤1e-6 separately from the wider solver tolerance 2e-5.

## Bounds, frontier and refinement

Single-monitor recognition minima are exact to numerical tolerance. Cost/joint single-monitor minima use existing cost-policy envelopes plus feasible maximum-effort cost assignments. Pairwise shared-q envelope optimization supplies valid joint lower margins; uniform and 16 honest-alert-stratum cost assignments supply feasible upper margins. Recorded primal/dual residuals, pads, widths and witnesses accompany every claim. Mean-q optimization uses the existing normalized polytope solver. Earlier files/modules remain unchanged.

Strictly dominated monitors have a competitor with a certified positive minimum safety advantage. Remove them from an **outer possible-winner set**. Absence of uniform domination does not prove potential optimality. An **inner possible-winner set** requires an actual common field under which the monitor is best. Retain the gap. Identify comparisons whose uncertainty affects the robust-selection or regret-optimal candidate set.

Start with uniform-cost recognition pair bounds and conservative cost envelopes. Tighten shared-q pair bounds, focusing on candidate/leader comparisons; at most 12 additional cost-field refinements per setting, ordered by overlap with the leading objective intervals, then nominal gap, then stable IDs. Evaluate every feasible witness across all monitors, so decision regret always has a valid common scenario. Stop refinement at the cap and retain unresolved choices. Do not label finite cost searches exact. A nominal winner certified best throughout the set has regret zero and cannot be improved by another selection rule under that set.

## Independent evaluation families

Construction-set worst-case improvements are partly mechanical. Separately evaluate fixed, monitor-agnostic scenarios generated without inspecting monitor scores, identity or optimized fields. Use 64 deterministic hash-ranked replicates per linear/binary family and each independent/same/opposed task-driver association. Costs and recognition remain shared; cost normalization is action-weighted; mean-q constraints are enforced where applicable. These are designed conditions, not draws from an estimated human distribution.

Uniform reference scenarios use perfect, midpoint and floor recognition with uniform costs. Untargeted linear costs vary between 1 and K before normalization; q varies between floor and one. Binary fields assign the high cost and recognition failure to half the relevant task ranks. Driver association is hypothetical; sparse honest/attack overlap prevents interpreting it as estimated human dependence. Task-structured controls assign costs/q by recorded action exposure ranks (both directions), without monitor scores. Action exposure measures logged exposure, not validated human effort. Repeat uniform/untargeted conditions at .5b and 2b as a separately labeled budget-shock stress test; those shocks are outside the target-budget construction set.

For each rule/menu/set/budget: selected monitor and candidate set; nominal sacrifice; worst-regret interval; scenario regret distribution (mean, maximum, quartiles) by family/association and budget shock; frequency and magnitude of recommendation changes across declared settings; certification precision. The means/frequencies describe the finite designed catalogue, not human/deployment probabilities. All rules are compared on identical fields; the oracle is best within the same menu and field.

## Publication gate and stopping criteria

The primary practical-value claim requires a robustness-informed rule to reduce regret relative to **both** nominal and budget-robust selection by at least .01 source-safety units with certified bounds in at least two of the three budgets **in each primary dataset menu**. Additionally, at b=.005 it must reduce designed mean regret by ≥.001 in each of the two untargeted families on both datasets, with nominal sacrifice≤.01. Report association strata; do not hide a reversal of the conclusion by pooling. These are declared research-screening conventions, not empirically calibrated utilities. Report secondary .005/.02 consequence thresholds without changing the primary gate.

Classify an unchanged recommendation, or gains below .001 throughout the two primary target-budget problems, as weak practical selection value for this application. Robust improvements confined to secondary menus do not satisfy the two-primary-setting gate. If robust selection fails to beat budget-robust selection, incremental value is limited. Improvements only on optimized fields support conditional worst-case value. Ambiguous leading choices at the refinement cap support a computational-inconclusiveness verdict. Choices changing across ≥3 of the five sets without ≤.001 cross-evaluated safety equivalence indicate dependence on the hypothetical set, not a validated recommendation.

Report every gate component, including falsifying results. One certified zero-regret primary winner is already sufficient to fail the specified two-dataset consequential-improvement criterion. Still complete the five-rule, frontier and scenario summaries so this is an informative negative result. End with an archival-paper versus technical-note recommendation; do not expand scope afterward.

## Execution and evidence ownership

| Slice | Evidence | State |
|---|---|---|
| 1 | Commit specification/config and immutable prior snapshot; source-compatible input adapter | Complete: `567e87f`; 719 earlier tracked files protected |
| 2 | Formal selection identities, single-monitor minima, pairwise regret bounds and feasible fields | Complete: floor monotonicity, finite max/sup identity, LP residuals and shared fields |
| 3 | All menus/sets/budgets, independent scenario families, frontiers and gate evaluation | Complete: 375 rule outputs; 4,710 directed margin bounds; 439,875 scenario-regret rows; gate fails |
| 4 | Synthetic analytical/exhaustive tests, full regression suite, witness replay, figures, readable report and integrity audit | Complete: 90 tests; all 19,342 fields replayed; 120 independent raw-score checks; two figures visually checked |

Source adapters own case identity/scores/task groups. Optimization tables own bounds/witnesses. Scenario generator owns finite catalogue membership and constraints. Decision tables own choices; reports/figures consume them without reselecting examples. New code/config/data/results/docs use `decision_value_v6` names. Immutable snapshot excludes only README_RESEARCH.md and append-only docs/decision_log.md. Do not overwrite earlier studies or PDFs.

Verification: regret identity versus exhaustive shared-scenario toy examples; dominated/uniform/identical monitors; nominal ties and input-order invariance; single-monitor floor minimum; mean-q feasibility; costs/effort and common fields; outer versus inner frontier counterexample; all saved witness replay; offline launcher; complete result counts and gate arithmetic; protected hashes. Synthetic results validate code, never serve as empirical evidence. No population inference or p-values. Any baseline discrepancy, unsupported identification requirement or paid/new-inference need triggers the original user stop rule.

## Completion decisions

- All five implemented selection rules return the nominal primary-menu winner throughout the declared grids. At b=.005/K=2/q≥.5, both primary nominal winners have certified regret zero. The specified stronger practical-value gate fails at all three declared consequence thresholds; no untargeted primary selection gain is possible when choices coincide.
- Secondary same-model BashArena maximin changes are retained, including the fact that the budget-robust baseline makes the same primary-budget switch. Minimax-regret output there is provisional: four candidates remain compatible with the bounds. Do not promote it to a certified preference or claim better regret from a maximin switch.
- Report inner witnessed winners separately from the non-dominated outer set. Do not infer potential optimality merely from pairwise non-domination. Keep source safety and inference-cost limitations explicit.
- Implementation validation: exclude a selected objective's comparison with itself when bounding choice suboptimality; its self-gap is exactly zero even when its objective level is uncertain. A synthetic test guards this. Exposure-tie ordering uses task IDs, verified under input permutations; binary driver cutoffs apply to union-task ranks, so cohort high-cost fractions need not be exactly one half. These are implementation clarifications, not outcome-based parameter choices.
- All recalibrated effort errors are measured, not populated with the tolerance value. Maximum release discrepancy is at floating-point roundoff. Fixed-threshold overspending is a diagnostic only; those policies are not treated as equal-budget alternatives.
- Stop further empirical expansion and recommend a narrowed technical note/tool. Earlier scientific tables, reports and PDFs remain unchanged. The final readable report is `docs/decision_value_v6_findings.md`; no manuscript, outreach, human observations, paid services, new inference or new benchmark trajectories were produced.
