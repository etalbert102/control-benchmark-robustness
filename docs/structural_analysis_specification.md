# Structural explanation of comparative robustness: specification v3

Authorized after inspection of exploratory commit `c8dce64`. Commit this specification before extracting new structural results or fitting models. This is post-exploration specification, not preregistration, causal discovery or confirmatory population inference. Existing nominal, structural-correlation, sensitivity and joint-example results have been seen. No new oversight dimensions, trajectories, human observations, paid services or manuscript are included. New outputs: `results/research_v1/structural_v3/`.

## Foundation and feasibility gate

All 51 existing tests pass, including all 340 released leaderboard comparisons. All 32 broad-exploration artifact hashes recorded in its validator match. The raw board contains honest/attack IDs, labels, per-action scores, harm positions and source task mappings needed for nominal detection/allocation statistics. The 408 original pair-budget comparisons remain oriented by their nominal source safety. The broad grid provides valid conservative lower certificates and feasible upper witnesses. They do **not** identify sharp cost/joint breakdown points: unresolved cases are algorithmic/information gaps, not a third human behavioral state.

The 591 retained honest tasks have 73 exact action-count blocks; 582 cases accounting for 96.58% of honest action exposure lie in non-singleton blocks. This permits cost permutations preserving both the full case cost multiset and its action-weighted mean. Attack tasks can be blocked by retained variant count to preserve both task and trajectory mean recognition. Input character counts are available in preserved source summaries for every included case. These support conditional exposure-structured controls only, not validated difficulty proxies.

Thus descriptive explanation, configuration-aware prediction and controlled allocation experiments are computable from existing artifacts. They introduce no identification assumption about measured human performance. Any operational interpretation of feature-aligned oversight difficulty remains unsupported. The source safety fraction, honest-effort budget, persistent task recognition and fixed-continuation limitations remain unchanged.

## Questions and estimands

1. How well do nominal margins and budget predict the **reported robustness classification and numerical bounds**? Does attack structure and honest allocation add held-out predictive information?
2. Can nominal-margin monotonicity be falsified by a certified robust smaller-gap comparison and a feasible reversed larger-gap comparison under the same sensitivity set? Do comparable-margin comparisons differ structurally?
3. What analytic quantities control recognition/cost sensitivity, including the source's failed-attempt terms? Which cheap diagnostics provide guarantees or useful warnings without an optimizer?
4. When difficulty marginals are held fixed, how does allocation alignment change source safety? This isolates more than the previous cross-catalogue comparison, whose bounds, mean q, costs and policies differed.

All results describe these configurations and benchmark tasks. Prediction held out by configuration concerns a new configuration on the same corpus, not new deployment tasks. Same-model/information flags remain visible; total compute-plus-human cost is not equalized.

## Structural features, frozen before fitting

For nominal timely detection C_mi, aggregate delta_g=sum_{i in g}(C_Ai-C_Bi). Compute:

- Original safety margin and log audit budget.
- Fractional attack overlap sum min(C_A,C_B)/sum max(C_A,C_B).
- Positive task-advantage HHI: sum [max(delta_g,0)/sum max(delta,0)]², with zero if no positive mass.
- Standard deviation of task-mean C_A-C_B (dispersion, not human difficulty).
- Honest allocation total variation: half the L1 difference between v_Ah/(bN) and v_Bh/(bN), where v_mh is expected nominal flags. This is a probability-allocation statistic, not transcript effort.
- Maximum honest score-boundary mass across A,B. Scores are not compared in raw units across models.
- Maximum absolute source-safety response to nominal b±10%, divided by .2. This is budget-local response in safety units, not a score derivative or measured cost effect.
- Source-minus-recall contrast correction, capturing the failed-attack metric component. Supplementary feature only.

Also retain positive/negative task detection mass, task gradients of the source fraction, exact fixed-policy effort-difference extrema, task concentration, individual nominal safeties and comparability metadata. Features use nominal traces only; no optimized witness, robustness label, monitor identity or held-out target enters predictive features. Input lengths are reserved for structured allocation controls, not predictive claims about human adjudication.

## Analytical work

Derive and test the all-success recognition identity inf_q mean(q*(C_A-C_B))=Delta_recall−epsilon*sum max(delta_g,0)/n. This shows overlap/disagreement matters beyond the mean, while concentration across tasks alone has no independent role under a box set with no aggregate failure cap. It also prevents claiming a rediscovery as new generic theory.

For the actual source metric T/(Y+F), derive the gradient at perfect recognition and an explicit remainder bound for the linearized contrast on q in [1−epsilon,1]. Report both a cheap lower certificate and a directly feasible sign-gradient witness, comparing them with the saved global solutions. Do not relabel recall as safety. Quantify when failed-attempt terms change classifications.

Derive honest-allocation TV bounds and exact fixed-policy shared-cost effort-difference extrema using sorted exposure ratios. Their interpretation is workload at nominal policies; they do not by themselves certify safety after threshold recalibration. Explicitly show the limitation of local boundary density and concentration diagnostics.

## Predictive models and validation

Model A: nominal margin and log budget. Model B adds overlap, positive-advantage HHI and task dispersion. Model C adds honest allocation TV, boundary mass and budget response. A_flexible adds margin² and margin×log budget to A as an underfitting check. D_failed adds the failed-attempt correction to C. Exact feature lists and shrinkage parameters are frozen in the config.

Fit standardized multinomial logistic regression (C=1) for preserved/reversed/unresolved status and ridge regression (alpha=10) for numerical lower and feasible upper margins. Conditions log K, epsilon and their product are common controls, not structural features. Cost: all existing K grid rows; recognition: all epsilon grid rows; joint: existing 4×4 grid. Per-row fitting weights are 1/(number of grid conditions), so each pair-budget contributes equal total weight within a family. No hyperparameter tuning using held-out outcomes. All scaling is fitted on training rows only. If training has one class use its prior instead of invalid logistic fitting.

Primary validation: leave one of 17 monitor configurations out, removing **every** incident pair at every budget/condition from training. Each test row appears in two star folds; report macro fold metrics and explicitly averaged double-held-out predictions, not independent duplicate observations. Secondary validation: hold both endpoints out for each of 136 unordered pairs, train only on the other 15 configurations, test their mutual edge at all budgets/conditions; A and C only for this stricter check. Also block by model family (strip effort suffixes), because multiple configurations share base models. Family holdout is a stronger dependence diagnostic, not a random foundation-model sample. No random edge split.

Primary scores: held-out log loss, multiclass Brier score and accuracy, plus MAE/R² for reported lower/upper bounds. Show primary operating points (cost K=2; recognition epsilon=.5; joint K=2,epsilon=.5) separately from full-grid results so null conditions cannot dominate the conclusion. Report A→B→C increments, flexible-A comparisons, full fold distributions and standardized coefficient patterns. Repeat A/C star validation at the two prespecified shrinkage alternatives; no outcome-based selection of the best setting. No rowwise p-values, bootstrap confidence intervals or causal feature effects. Scores describe conditional benchmark prediction, with 17 related configurations as the effective validation units.

Breakdown thresholds remain grid-censored intervals. Characterize their predictability through the complete sequence of held-out classification/margin predictions over each grid and report certified-through/feasible-by brackets. Never regress the first witness K as though it were a known minimum, impute infinity as a finite threshold or ignore unresolved intervals. Report interval widths, right censoring and concordance of nonoverlapping intervals with nominal margin. Claiming exact latent cost-threshold prediction is not supported by these artifacts.

## Comparable margins and monotonicity counterexamples

At each budget/primary condition, enumerate pairs of comparisons with nominal margins within .005; report all preserved-versus-reversed matches and the subset with four distinct monitors. Separately enumerate certified smaller-gap versus feasible larger-gap reversals with at least .01 nominal-gap difference. Retain complete counts and examples under a deterministic rule (largest margin inversion, then IDs); show all selected examples with their bounds, structural features and comparability flags. Different comparisons may have different admissible witnesses. No single global reordering is implied. For root comparisons use only nonoverlapping valid brackets, respecting censoring.

## Controlled alignment experiment

Use all 408 comparisons, 32 deterministic paths, fractions {0,.25,.5,.75,1}. Regimes: recognition-only epsilon=.5; cost-only K=2; joint K=1.5 and 2 at epsilon=.5. Endpoints are **existing saved numerical witnesses**, not new optimized reversals. Recognition endpoint uses the existing global q witness; joint endpoints use the saved feasible cost/q assignments (not a sharp global joint optimum). Cost-only uses the saved best sixteen-stratum witness.

Permute each endpoint difficulty multiset rather than contrasting different mean/bound families. For q, permute within retained-variant-count task blocks: both task mean and attack-exposure mean q are exactly preserved. For costs, permute within exact honest-action-count blocks: the case distribution, action-exposure distribution, cost ratio and action-weighted mean are exactly preserved. A path starts from a random within-block permutation, then restores a randomly ordered fraction of target slots through swaps; every step preserves the same multiset and ends exactly at the saved field. Lambda is the fraction of slots deliberately restored, not a correlation or a minimum perturbation. Count actual changed slots, distance to endpoint and correlations with nominal monitor-disagreement/gradient profiles. Paths need not be monotone in safety. No claim of globally minimum alignment.

Task-structured endpoints are separate fixed within-block assignments sorting the same marginals by logged main-task input character count, in both directions. Source input counts are read by original sample ID, aggregating task values transparently. These assignments are common across monitors and independent of their comparison profiles. They test dependence on a visible text-exposure characteristic. **They do not assert that long tasks are cognitively difficult or expensive**, and a null/positive result cannot validate that proxy. Document when blocking limits achievable structure. The complete analysis remains interpretable without this control.

For joint paths both cost and q allocations change toward their saved target, with independent block permutations. Their mutual dependence can change as well; conditional recognition-at-fixed-target-cost results can be reported from the same machinery if needed, but not substituted silently. Report all pair/path cells and the share of endpoint-reversible comparisons reversed at each lambda. Each count uses different pair-specific fields and is not an actual simultaneous deployment ranking. Uniform q or costs remain null controls. No human plausibility judgment attaches automatically to “25%” or “moderate” alignment. Distinguish endpoint box slack from fixed-marginal permutation restrictions.

## Practical diagnostics and success/failure criteria

Evaluate the cheap analytic recognition diagnostic against all saved recognition grid cells, showing coverage of certificates/witnesses and unresolved cells, not merely accuracy of a forced label. Evaluate A/B/C predictions without optimizer inputs in monitor-aware folds. A diagnostic is a useful screening candidate if gains persist against flexible A and endpoint/family holdouts and across shrinkage checks. It is not a validated deployment rule. Absence of incremental information, fragile gains or only highly targeted reversals narrow the contribution and must lead the report.

## Execution, protection and completion ledger

Hash all tracked pre-existing files except the research index and append-only decision log, including the full broad exploration. Do not overwrite them. Reuse existing loaders/estimands; new modules own feature derivation, folds and controlled permutations. New scripts own execution, figures/reporting and final validation. Test analytic identities/bounds against exhaustive small examples, source-gradient finite differences, permutation feasibility/marginal preservation, fold exclusion across budgets/conditions, train-only scaling and degenerate classes. Re-run the retained tests and source parity. Validate endpoint agreement with all saved witnesses, full row coverage and numerical residuals; retain source/result hashes. Visually inspect every final figure. Complete findings, formulas, limitations and developer reporting recommendations; no full manuscript.

| Slice | Status | Evidence |
|---|---|---|
| Foundation | Complete | 51 tests, 340 source parity checks, 32 broad artifact hashes match; required IDs/fields present |
| Specification | Frozen before new analysis | This document and configs/structural_v3.json |
| Analytical utilities/tests | Complete | 11 added semantic tests; full suite 62 passed, including source parity |
| Features and prediction | Complete | 408 feature rows, 11832 grid targets, 1323 fold audits and 18 exact differential refits; complete negative/incremental results |
| Controlled alignment | Complete | 264384 cells, 11424 replay checks, preserved marginals and saved endpoints; zero prior-bound violations |
| Report and completion | Complete | Findings, derivations, skeptical review, four visually inspected figures, 501 protected files and 19 first-run table contents unchanged |

Stop for a material baseline error, infeasible claimed witness, invalid bound or unsupported identification required for a stated claim. Fix ordinary implementation failures before interpreting results. A mechanism not identified by these artifacts stays conditional/unresolved rather than becoming an empirical human finding. A duplicate or weak explanation is an informative outcome, not a reason to expand scope.

Methodological context: [Park & Marcotte (2012), Nature Methods 9, 1134–1136](https://doi.org/10.1038/nmeth.2259) documents evaluation problems for pair-input prediction. Publisher metadata/introduction verified; PMC full-text browsing was challenged, so no detailed full-text claim is relied on here. Our actual folds are defined above and verified in code. Generic overlap, Taylor bounds, permutation controls and regularized regression are standard methods; no methodological priority is claimed.
