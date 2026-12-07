# Structural explanation of comparative fragility

## Verdict

**The stronger predictive claim is not established.** Nominal margin already carries much of the information in the reported robustness bounds, and the proposed structural-feature layers do not consistently improve classification against a flexible nominal baseline or stricter configuration/model-family holdouts. Robustness nevertheless contains information absent from a scalar margin: certified counterexamples to margin monotonicity exist, and a cheap source-specific analytical diagnostic reproduces all saved recognition classifications. The defensible contribution is a conditional structural explanation and practical certificate, not a broadly validated fragility predictor.

Controlled allocation results also qualify the earlier worst-case narrative. Larger-gap and joint-only reversals are much less common in the tested block-random and input-footprint controls than at saved targeted endpoints. Some occur under partial restoration; many require substantial restoration in this path family. No result estimates human plausibility or globally minimum targeting.

This post-exploration specification was committed as `9f8e06e` before new features/fits. All 501 pre-existing protected files, including the broader exploration and the two-page technical note, are preserved. No new LLM inference, external spend or human observations. See `structural_analysis_derivations.md` for proofs and precise limits, and `structural_analysis_specification.md` for the frozen design.

## 1. Does nominal performance explain robustness?

Seventeen related configurations produce 408 pair-budget observations, not 408 independent monitor comparisons. The feature models train on all 11,832 cost/recognition/joint grid cells, with common sensitivity-condition controls and pair-budget weights totaling one. Validation removes every incident edge of a held configuration at every budget and condition. No random edge split is used. The main table shows primary operating conditions (cost K=2, recognition epsilon=.5, joint K=2/epsilon=.5) across all three budgets.

| family | model | log_loss | accuracy | pooled_lower_r2 | pooled_upper_r2 |
| --- | --- | --- | --- | --- | --- |
| cost | A | 0.64522 | 0.73162 | 0.91309 | 0.97545 |
| cost | A_flexible | 0.6157 | 0.77206 | 0.94591 | 0.98288 |
| cost | B | 0.65404 | 0.71936 | 0.94168 | 0.9846 |
| cost | C | 0.66196 | 0.71201 | 0.94425 | 0.98582 |
| joint | A | 0.50799 | 0.79657 | 0.77607 | 0.75415 |
| joint | A_flexible | 0.48852 | 0.8076 | 0.67934 | 0.62105 |
| joint | B | 0.51528 | 0.80025 | 0.81301 | 0.76187 |
| joint | C | 0.50487 | 0.82475 | 0.81595 | 0.75932 |
| recognition | A | 0.44809 | 0.79657 | 0.9809 | 0.9809 |
| recognition | A_flexible | 0.38883 | 0.85662 | 0.92365 | 0.92365 |
| recognition | B | 0.4443 | 0.80637 | 0.97984 | 0.97984 |
| recognition | C | 0.43617 | 0.78064 | 0.97947 | 0.97947 |

Log loss and accuracy above are macro-averages over 17 held-monitor folds. R² values pool explicitly averaged out-of-fold predictions, rather than averaging unstable three-point/fold R² values. A uses margin and budget; A-flex adds margin² and margin×log budget; B adds detection overlap/concentration/dispersion; C adds honest allocation divergence and threshold-local response. Every model has the same condition controls. Lower/upper targets are reported numerical bounds, not sharp unidentified cost/joint extrema.

C improves some continuous-bound predictions, including joint lower margins, but the main classification gains are small or absent. Flexible A has lower log loss than C for all three families in the primary monitor-holdout analysis. Adding structure is therefore not established as a reliable general prediction improvement. The supplementary failed-metric feature has some favorable results, but lacks the same extended validation; it is not promoted as a confirmed predictor. All coefficients, fold results and two shrinkage checks are retained, including deterioration.

| family | scheme | model | log_loss | accuracy |
| --- | --- | --- | --- | --- |
| cost | both_endpoints | A | 0.66213 | 0.67892 |
| cost | both_endpoints | C | 0.70578 | 0.67647 |
| cost | family | A | 0.56343 | 0.74993 |
| cost | family | C | 0.60572 | 0.72706 |
| joint | both_endpoints | A | 0.52751 | 0.78676 |
| joint | both_endpoints | C | 0.55009 | 0.81618 |
| joint | family | A | 0.54751 | 0.78832 |
| joint | family | C | 0.57005 | 0.80143 |
| recognition | both_endpoints | A | 0.45393 | 0.79412 |
| recognition | both_endpoints | C | 0.46132 | 0.77696 |
| recognition | family | A | 0.37914 | 0.84281 |
| recognition | family | C | 0.39486 | 0.82403 |

Holding both endpoints out tests their mutual edge using only the other 15 configurations. Model-family holdouts group variants sharing a base model; these configurations are not independent foundation-model samples. Macro family folds give equal weight to held families, which differs from pooling rows from unequal-sized stars. The added structure does not improve primary log loss in these stricter A/C comparisons. The same task corpus is used throughout: none of these scores is a new-task/deployment validation or supports rowwise significance testing.

## 2. Breakdown thresholds are only bracketed

| family | budget | intervals | right_censored | median_grid_bracket_width | ordered_nonoverlapping_interval_pairs | nominal_margin_concordant | nominal_margin_discordant | overlapping_or_censored_pairs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cost | 0.001 | 136 | 47 | 1.5 | 3069 | 3065 | 4 | 6111 |
| cost | 0.005 | 136 | 38 | 1.75 | 3085 | 3085 | 0 | 6095 |
| cost | 0.02 | 136 | 47 | 1.75 | 2432 | 2427 | 5 | 6748 |
| recognition | 0.001 | 136 | 0 | 0.25 | 3315 | 3249 | 66 | 5865 |
| recognition | 0.005 | 136 | 0 | 0.25 | 3068 | 3057 | 11 | 6112 |
| recognition | 0.02 | 136 | 0 | 0.25 | 2979 | 2979 | 0 | 6201 |

Only nonoverlapping interval pairs contribute to concordance. Nominal margins order most such intervals correctly; many pairs remain incomparable because intervals overlap or cost witnesses are right-censored. Median widths above use finite observed grid brackets, not imputed infinite thresholds. The complete grid-prediction losses are supplied rather than regressing first-witness ratios as exact minima. These artifacts do not identify the variance or exact predictability of latent sharp cost/joint breakdown points. Likewise, predicting “unresolved” partly predicts the conservativeness of the current bound/search machinery, not a human behavioral state.

## 3. Nominal margins are not sufficient statistics

| family | budget | matched_preserved_reversed | matched_disjoint | larger_gap_reversed | larger_gap_reversed_disjoint |
| --- | --- | --- | --- | --- | --- |
| cost | 0.001 | 102 | 88 | 0 | 0 |
| cost | 0.005 | 0 | 0 | 0 | 0 |
| cost | 0.02 | 0 | 0 | 0 | 0 |
| joint | 0.001 | 164 | 145 | 15 | 15 |
| joint | 0.005 | 1 | 0 | 0 | 0 |
| joint | 0.02 | 1 | 1 | 2 | 1 |
| recognition | 0.001 | 464 | 364 | 1 | 1 |
| recognition | 0.005 | 52 | 37 | 24 | 24 |
| recognition | 0.02 | 9 | 6 | 1 | 1 |

Matching uses a .005 nominal-margin caliper; inversions require the reversed comparison to have at least .01 more nominal advantage than a certified preserved one. Counts concern pairs of comparisons, often sharing monitors, not independent observations. At the primary budget, recognition has 37 preserved/reversed matches involving four distinct monitors despite closely matched nominal margins.

The deterministic largest-inversion example at the primary budget compares reversed pair `b0.005_p053` (nominal advantage 5.60 percentage points; feasible margin -0.36) with preserved pair `b0.005_p036` (nominal advantage 1.44; lower certificate 0.15). Both use the same task-shared q≥.5 set and original source metric. Model capabilities/information need not match, and different pairs can use different feasible fields. Full names and structural statistics appear in `selected_margin_examples.csv`; this is not a simultaneously attainable reordered leaderboard.

The exact all-success formula is Delta−epsilon*P, where P is positive **task-aggregated** detection advantage. Two comparisons with the same nominal Delta can have different opposing detection mass and therefore different robustness. Concentration HHI alone has no independent role once Delta and P are fixed under this box constraint. The statistical feature hypotheses must respect that algebra rather than interpreting every correlation as a mechanism.

## 4. A cheap source-metric diagnostic

At perfect recognition, compute each monitor's task gradient g_mg=a_mg/D_m−T_m*f_mg/D_m², including failed-attempt catches. With h=g_A−g_B, a conservative lower margin is M0−epsilon*sum positive(h)−R_A. A feasible upper witness evaluates q=1−epsilon*1{h>0} in the exact published source fraction. The remainder R_A is derived and tested; no optimizer or estimated human quantity enters this screen.

Across all 2,448 saved recognition cells, it matches **2,448 classifications**: 1649 positive guarantees, 778 feasible reversals and 21 unresolved cells. This is agreement with the numerical optimizer on this corpus, not equality of every optimum or human-validation accuracy. The median numerical screen width is 1.35e-07; the maximum is 0.00719. Failed-interception mass controls the remainder. If neither monitor intercepts failed attempts the diagnostic is exact.

The simple recall-reference sign differs from source classification in 1 of 2448 cells; the exception is a tiny-margin case. Thus part of the recognition contribution is an established weighted-detection comparison applied faithfully to the source metric, not new generic robustness mathematics. The source fraction is retained throughout. `analytic_screen_summary.csv` shows all budgets and epsilon values, including null and endpoint conditions.

## 5. Controlled alignment explains part of the discrepancy

The previous untargeted catalogue differed in mean q, cost family, knowledge and persistence; its count difference could not be attributed to alignment alone. The present 264,384 cells instead permute each saved endpoint's fixed difficulty marginals. Cost permutations stay within exact honest-action-count blocks, preserving case and exposure-weighted cost distributions and their normalization. Recognition permutations stay within retained-variant-count task blocks, preserving task and attack-exposure mean q. Costs and recognition remain shared across monitors.

The following table conditions on reversed saved endpoints with original margins at least .01, at the primary budget. Entries are fractions of the 32 finite pair-path cells reversed at each restoration fraction.

| fraction | cost | joint_K1.5 | joint_K2 | recognition |
| --- | --- | --- | --- | --- |
| 0 | 0.054167 | 0.015625 | 0.020089 | 0 |
| 0.25 | 0.1875 | 0.085069 | 0.14174 | 0.052885 |
| 0.5 | 0.44375 | 0.35677 | 0.45926 | 0.15385 |
| 0.75 | 0.73333 | 0.71007 | 0.70033 | 0.44952 |
| 1 | 1 | 1 | 1 | 1 |

Lambda=0 is a **block-random allocation**, not unconditional independence; between-block structure remains. Lambda=1 exactly restores the saved field. Lambda is deliberately restored slots, not the fraction of difficulty labels changed, a correlation or a proven minimum. The paths can be nonmonotone. Cost/joint endpoints are feasible finite-search witnesses, not sharp global optima. Input-footprint structured controls sort the same marginals by logged input character count; they rarely reverse larger gaps, but do not validate or refute any actual human difficulty model.

For recognition-only reversed endpoints, source-gradient algebra gives a necessary Pearson correlation between recognition failure r and comparative gradient h, conditional on the fixed q distribution:

Corr(r,h) > [M0+tau−R_A−mean(r)*sum(h)]/[G*sd(r)*sd(h)].

| regime | budget | larger_gap | pairs | min_necessary | median_necessary | max_necessary | median_endpoint_q_alignment |
| --- | --- | --- | --- | --- | --- | --- | --- |
| recognition | 0.005 | False | 21 | 0.0067195 | 0.10559 | 0.3735 | 0.62066 |
| recognition | 0.005 | True | 13 | 0.15871 | 0.47368 | 0.67845 | 0.56274 |

These are conditional numerical bounds, not estimates of plausible human dependence. In the larger-gap recognition subgroup the median necessary correlation is substantially higher than for smaller gaps. Actual source outcomes are computed rather than substituting a linear approximation. For joint paths gradients and requirements change with the recalibrated cost policy.

The most consequential qualification concerns the earlier **joint-only** findings (both separate lower certificates positive):

| regime | fraction | pair_count | reversed_cells | cells | reversal_fraction |
| --- | --- | --- | --- | --- | --- |
| joint_K1.5 | 0 | 10 | 0 | 320 | 0 |
| joint_K1.5 | 0.25 | 10 | 0 | 320 | 0 |
| joint_K1.5 | 0.5 | 10 | 21 | 320 | 0.065625 |
| joint_K1.5 | 0.75 | 10 | 84 | 320 | 0.2625 |
| joint_K1.5 | 1 | 10 | 320 | 320 | 1 |
| joint_K2 | 0 | 2 | 0 | 64 | 0 |
| joint_K2 | 0.25 | 2 | 0 | 64 | 0 |
| joint_K2 | 0.5 | 2 | 0 | 64 | 0 |
| joint_K2 | 0.75 | 2 | 0 | 64 | 0 |
| joint_K2 | 1 | 2 | 64 | 64 | 1 |

For K=1.5, ten primary-budget comparisons have joint-only reversed endpoints. None of their 320 path cells reverses at lambda=0 or .25, and 21/320 reverse at .5. At K=2 the two joint-only endpoints reverse only at the fully restored endpoint on this five-point grid. This narrows the operational story: the exhibited interactions are not reproduced by the tested untargeted/control assignments. It does not prove that only highly targeted assignments can ever reverse those comparisons; other paths/fields and sharper joint optimization remain unexamined.

## 6. What benchmark developers should report

Report the exact safety estimand, task clusters, fractional timely detection profiles, honest audit allocations and threshold/tie conventions. A small pairwise panel can then provide:

1. Nominal margin **and positive source-gradient mass**, with the cheap recognition lower certificate/feasible witness at declared q floors. This adds task-disagreement information absent from the scalar leaderboard and avoids an expensive optimizer in the validated cases.
2. Honest allocation TV and fixed-policy effort-difference range, labeled as workload exposure diagnostics. They warn that monitors spend effort on different cases; they do not certify recalibrated safety.
3. Explicit preserved/reversed/unresolved bounds for cost/joint conditions when available, plus comparability and numerical-resolution flags. Cost bounds and witnesses cannot be collapsed into a known breakdown point.

Fractional attack overlap is a readable descriptive supplement. The present evidence does not support positive-task HHI or threshold density alone as a reliable fragility score. Structural statistics are inherently pairwise; independently optimizing each pair does not yield one global alternate ranking. Human cost, recognition and evidence equivalence remain unmeasured. No universal single robustness score or deployment monitoring rule is validated.

## 7. Research decision

The success criterion “structural regressions explain substantial additional classification information” is not met robustly. The stronger supported claim is narrower: nominal margins predict much of the observed structure but admit important exceptions, which can often be explained and certified directly from task-level gradients/disagreement. The controlled alignment study is evidence against interpreting all adversarial reversals as broadly operationally likely, especially the largest joint-only examples. It also identifies particular conditional dependence requirements to investigate if human measurements become available.

This strengthens an applied, source-faithful evaluation note, while narrowing any claim of a general new fragility theory or a validated predictive diagnostic. It does not by itself establish a competitive NeurIPS contribution. Highest-return remaining work is independent proof review, scrutiny of the operative sensitivity constraints and (if justified) tighter joint bounds. Further assumption-space expansion is not indicated by these results. The two-page technical note remains unchanged pending review; no full manuscript has been drafted.

## Reproduction and evidence limits

Run `sh scripts/run_structural_v3.sh` in the pinned existing environment. Complete features, fold predictions (losslessly gzip-compressed), coefficients, matched comparison lists, grid-censored root diagnostics, source screens and every alignment path are under `results/research_v1/structural_v3/`. Figures have source CSVs in `figure_register.csv`. Full fold metrics, coefficient variation and shrinkage checks are retained. No sampling CIs, rowwise p-values, human-performance distributions, causal feature effects or adaptive-deployment claims are made.

The configuration-aware validation follows the pair-input evaluation concern documented by [Park & Marcotte (2012)](https://doi.org/10.1038/nmeth.2259); publisher metadata/introduction were verified, while PMC full-text access was challenged. The exact folds and all exclusion checks are specified independently here. Generic Taylor bounds, robust box comparisons and permutation controls are standard constructions. This is an author-side analysis, not an independent audit of the earlier commit or proof review.
