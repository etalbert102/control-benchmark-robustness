# Conditional measurement priorities: v4

## Verdict and unit

Targeted parameter revelations reduce outer-interval width more than the three seeded random controls in **54 of 54** tested truth/prior/allocation/budget settings. They certify more orders than the random mean in 50, tie in 4, and do worse in 0. This supports a conditional case-selection principle, not a validated human study allocation or expected value of information.

The 10/25/50 budgets are **scalar case-parameter interval revelations**: one q known within ±.05, or one normalized honest-case cost known within ±.1. They are not that many human investigations. One binary human judgment cannot reveal a case's recognition probability to ±.05. Costs and recognition also concern different evidence/behaviors; their assumed equal query prices are information-unit bookkeeping, not measured human effort.

There are 264 states and 35,904 pairwise outer intervals. The three truths are uniform c=1/q=.75, a seeded untargeted bounded field, and a selected common adverse K≤1.5 field. No truth is an empirical human estimate or probability distribution over human behavior. Priors K=1.5 and 2 both contain every truth; q remains in [.5,1]. The actual truth margins are checked inside every computed enclosure.

## Global parameter knowledge

| truth | prior_cost_ratio | label | resolved | unresolved | mean_outer_width |
| --- | --- | --- | --- | --- | --- |
| uniform | 1.5 | baseline | 49 | 87 | 0.17104 |
| uniform | 1.5 | normalized_mean_cost | 49 | 87 | 0.17104 |
| uniform | 1.5 | cost_heterogeneity | 94 | 42 | 0.10353 |
| uniform | 1.5 | mean_recognition | 94 | 42 | 0.073078 |
| uniform | 1.5 | recognition_heterogeneity | 116 | 20 | 0.025506 |
| uniform | 1.5 | full_cost_field_known | 124 | 12 | 0.016641 |
| uniform | 1.5 | matched_mean_recognition | 124 | 12 | 0.016641 |
| uniform | 1.5 | conditional_cost_recognition_crossmoment | 124 | 12 | 0.016641 |
| uniform | 2 | baseline | 37 | 99 | 0.22773 |
| uniform | 2 | normalized_mean_cost | 37 | 99 | 0.22773 |
| uniform | 2 | cost_heterogeneity | 94 | 42 | 0.10353 |
| uniform | 2 | mean_recognition | 94 | 42 | 0.073078 |
| uniform | 2 | recognition_heterogeneity | 116 | 20 | 0.025506 |
| uniform | 2 | full_cost_field_known | 124 | 12 | 0.016641 |
| uniform | 2 | matched_mean_recognition | 124 | 12 | 0.016641 |
| uniform | 2 | conditional_cost_recognition_crossmoment | 124 | 12 | 0.016641 |
| untargeted | 1.5 | baseline | 49 | 87 | 0.17104 |
| untargeted | 1.5 | normalized_mean_cost | 49 | 87 | 0.17104 |
| untargeted | 1.5 | cost_heterogeneity | 49 | 87 | 0.17104 |
| untargeted | 1.5 | mean_recognition | 49 | 87 | 0.14004 |
| untargeted | 1.5 | recognition_heterogeneity | 49 | 87 | 0.14004 |
| untargeted | 1.5 | full_cost_field_known | 101 | 35 | 0.063907 |
| untargeted | 1.5 | matched_mean_recognition | 101 | 35 | 0.063888 |
| untargeted | 1.5 | conditional_cost_recognition_crossmoment | 101 | 35 | 0.063888 |
| untargeted | 2 | baseline | 37 | 99 | 0.22773 |
| untargeted | 2 | normalized_mean_cost | 37 | 99 | 0.22773 |
| untargeted | 2 | cost_heterogeneity | 48 | 88 | 0.17709 |
| untargeted | 2 | mean_recognition | 48 | 88 | 0.14594 |
| untargeted | 2 | recognition_heterogeneity | 48 | 88 | 0.14594 |
| untargeted | 2 | full_cost_field_known | 101 | 35 | 0.063907 |
| untargeted | 2 | matched_mean_recognition | 101 | 35 | 0.063888 |
| untargeted | 2 | conditional_cost_recognition_crossmoment | 101 | 35 | 0.063888 |
| shared_adverse | 1.5 | baseline | 49 | 87 | 0.17104 |
| shared_adverse | 1.5 | normalized_mean_cost | 49 | 87 | 0.17104 |
| shared_adverse | 1.5 | cost_heterogeneity | 49 | 87 | 0.17104 |
| shared_adverse | 1.5 | mean_recognition | 49 | 87 | 0.11638 |
| shared_adverse | 1.5 | recognition_heterogeneity | 49 | 87 | 0.11638 |
| shared_adverse | 1.5 | full_cost_field_known | 96 | 40 | 0.054888 |
| shared_adverse | 1.5 | matched_mean_recognition | 96 | 40 | 0.054349 |
| shared_adverse | 1.5 | conditional_cost_recognition_crossmoment | 96 | 40 | 0.054349 |
| shared_adverse | 2 | baseline | 37 | 99 | 0.22773 |
| shared_adverse | 2 | normalized_mean_cost | 37 | 99 | 0.22773 |
| shared_adverse | 2 | cost_heterogeneity | 48 | 88 | 0.17722 |
| shared_adverse | 2 | mean_recognition | 48 | 88 | 0.12148 |
| shared_adverse | 2 | recognition_heterogeneity | 48 | 88 | 0.12148 |
| shared_adverse | 2 | full_cost_field_known | 96 | 40 | 0.054888 |
| shared_adverse | 2 | matched_mean_recognition | 96 | 40 | 0.054349 |
| shared_adverse | 2 | conditional_cost_recognition_crossmoment | 96 | 40 | 0.054349 |

Learning the normalized mean cost adds zero information because that mean is already one. This does not make average investigation time unimportant for deployment: absolute seconds would require an external absolute-time budget and a different budget-axis interpretation. A cost-ratio bound can help greatly when the truth is near uniform, and little when its ratio lies at the prior boundary. Mean q narrows intervals even when no additional sign is certified. A global q range helps only when it is narrower than the prior. Finite samples cannot establish a global range without further assumptions; these are best-case informational probes.

The dependence probe is explicitly conditional on the full cost field being known, and additionally conditions on matched-task mean q before its centered cross-moment. At the specified ±.025 moment precision it provides no additional certified orders in these scenarios. This is not a general finding that dependence measurements are useless. When both fields are unknown the moment is bilinear, and these calculations do not claim its sharp information value.

## Case selection at 50 scalar revelations

| truth | prior_cost_ratio | allocation | resolved | unresolved | mean_outer_width |
| --- | --- | --- | --- | --- | --- |
| uniform | 1.5 | recognition_only | 61 | 75 | 0.13636 |
| uniform | 1.5 | cost_only | 64 | 72 | 0.14952 |
| uniform | 1.5 | split | 67 | 69 | 0.13736 |
| uniform | 2 | recognition_only | 39 | 97 | 0.19141 |
| uniform | 2 | cost_only | 50 | 86 | 0.18144 |
| uniform | 2 | split | 51 | 85 | 0.17739 |
| untargeted | 1.5 | recognition_only | 62 | 74 | 0.13557 |
| untargeted | 1.5 | cost_only | 64 | 72 | 0.14751 |
| untargeted | 1.5 | split | 67 | 69 | 0.13607 |
| untargeted | 2 | recognition_only | 40 | 96 | 0.19062 |
| untargeted | 2 | cost_only | 50 | 86 | 0.17946 |
| untargeted | 2 | split | 51 | 85 | 0.17585 |
| shared_adverse | 1.5 | recognition_only | 59 | 77 | 0.1278 |
| shared_adverse | 1.5 | cost_only | 61 | 75 | 0.15409 |
| shared_adverse | 1.5 | split | 63 | 73 | 0.13643 |
| shared_adverse | 2 | recognition_only | 39 | 97 | 0.17976 |
| shared_adverse | 2 | cost_only | 45 | 91 | 0.20306 |
| shared_adverse | 2 | split | 44 | 92 | 0.18834 |

The matching random-control comparisons, all budgets and full interval results are in `measurement_strategy_comparison.csv` and `measurement_intervals.csv`. Targeting uses only nominal source-gradient disagreement for q and audit-allocation disagreement for c. It never uses the hidden hypothetical truth values. Queried sets are nested. Original and reverse orders are counted as certified only if the whole admissible set agrees; a feasible counterexample alone is not resolution. In these experiments no newly certified reversed order appears, even though the adverse truth reverses some orders. The remaining unresolved region is substantive, and conservative envelopes may contribute to it.

The best cost/q split varies by truth and prior. The file `hindsight_best_tested_allocation.csv` is a comparison of the three tested allocations, not a globally optimal policy. All priors, precisions and random seeds are explicit, with no deployment confidence intervals or inferred distribution of measurement outcomes.

## What is actually optimized

For a frozen linear contrast the sum of pairwise uncertainty widths is sum_g width_g*sum_pairs |h_pg|. With equal query prices and guaranteed residual width at most .1, choose the largest additive guaranteed width reductions. An exchange argument proves this ranking globally optimal for the **independent-box linear minimax width surrogate**. Exhaustive small subset tests verify it. Outcome-known surrogate selections give a best-case comparison, not an implementable design using unknown outcomes.

The nonlinear source fraction, ratio/mean coupling, actual human time and the number of resolved decisions are different objectives. No claim of global optimality for them is made. Equal weighting of all 136 comparisons is a declared reporting objective, not a measured deployment utility. Which monitor decision matters and the achievable precision/cost of an investigation must be specified before recommending an actual study allocation.

## Why this is not 50 human audits

| total_investigations | distinct_cases_if_one_each | simultaneous_lower_after_one_success | repeated_successes_per_case_for_floor_05 | repeated_successes_per_case_for_floor_09 | hoeffding_mean_radius | mean_samples_for_halfwidth_0025 |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 10 | 0.005 | 8 | 51 | 0.42947 | 2952 |
| 25 | 25 | 0.002 | 9 | 59 | 0.27162 | 2952 |
| 50 | 50 | 0.001 | 10 | 66 | 0.19206 | 2952 |

The table gives conditional, optimistic independent-Bernoulli precision illustrations. A one-sided simultaneous 95% lower bound after one success in each of m cases is .05/m, below the assumed .5 floor. Even with all successes, establishing a .9 floor for 50 cases would require 66 independent judgments per case, not 50 judgments total. The Hoeffding column concerns an independently sampled mean; its conservative ±.025 guarantee is attained with 2952 observations. This is a sufficient bound, not a lower bound on necessary sample size or an optimal sample-size recommendation. Persistent within-attempt reviews are not fresh independent trials, and human/auditor heterogeneity could invalidate simple sampling assumptions.

## Practical conclusion

The highest-return conditional design is to measure case-level effort and recognition on tasks that distinguish monitors, while retaining random coverage and validating evidence conventions. The computations support this *under the declared parameter-precision model*. They do not establish that 10, 25 or 50 participants/audits can deliver those intervals, that the split is optimal, or that any parameter should universally be measured first. Mean-only and scalar-dependence summaries can leave substantial comparative ambiguity. A real study needs an explicit observation model, repeated judgments/measurement error, representative task selection and a time budget. No human outcomes, priors, participants or paid inference were generated here.
