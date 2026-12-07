# Minimum targeting requirements: v4

All results are conditional on fixed recorded trajectories, the published source safety fraction and task-shared persistent recognition. The strict reversal target is a negative comparative margin exceeding 0.0001 (0.01 percentage points), not the earlier 1e-6 reporting cutoff. Distances, mean failure, support, HHI, alignment and cost–q covariance are separate quantities.

## Numerical recognition breakdowns

| budget | statistic | pairs | feasible_roots | no_reversal_certified | median_lower | median_upper | max_finite_width |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.005 | attack_exposure_failure_mass | 136 | 34 | 102 | 0.021484 | 0.022461 | 0.00097656 |
| 0.005 | distance_from_perfect | 136 | 129 | 7 | 0.71289 | 0.71387 | 0.00097656 |
| 0.005 | heterogeneity_at_mean_075 | 136 | 34 | 102 | 0.091309 | 0.092285 | 0.00097656 |

These are all 136 primary-budget comparisons. Medians and maximum widths use only finite feasible upper bounds; counts retain nonreversible/censored cases. `distance_from_perfect` varies q in [1−epsilon,1] through epsilon=1. `heterogeneity_at_mean_075` holds attack-exposure mean q exactly .75 and varies L-infinity distance from uniform .75, intersecting [.5,1]. `attack_exposure_failure_mass` minimizes weighted average failure subject to q≥.5. These are numerical lower/upper brackets, not values fitted to human performance. Uniformity is a point reference; it is not the same construct as exchangeability of a random allocation law.

## Failure concentration is not alignment

| budget | support_witness_pairs | support_bounds_meet | median_min_support | hhi_witness_pairs | median_hhi_lower_relative_uniform | median_hhi_upper_relative_uniform | max_qp_residual | max_qp_duality_gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.001 | 40 | 40 | 7 | 40 | 1.0286 | 1.0287 | 1.4211e-14 | 1.2434e-14 |
| 0.005 | 34 | 34 | 7 | 34 | 1.0304 | 1.0304 | 1.4211e-14 | 1.0658e-14 |
| 0.02 | 33 | 29 | 17 | 33 | 1.0864 | 1.0892 | 2.1316e-14 | 7.1054e-15 |

At the primary budget, the necessary support lower and feasible upper agree in 34 of 34 feasible comparisons; their median minimum support is 7 of 150 tasks. Across budgets the bounds meet in 103 of 107 feasible cases. Counts above 150 in raw lower bounds indicate a certificate excluding a reversal within the support domain, not a literal requirement for an extra task.

HHI is analyzed under a **different condition**, unweighted task-mean failure fixed at .25. Its primary median bracket is 1.0304–1.0304 times uniform HHI. A field can therefore be only slightly more concentrated than uniform yet aligned with comparative monitor advantages. It is invalid to equate a small HHI departure with untargeted behavior. The lower HHI bound comes from a necessary-condition convex QP and its feasible dual; upper values are actual source-reversal witnesses. These become exact in certain linear cases but are not a general exact nonlinear optimizer.

The new `alignment_bounds.csv` combines necessary Pearson-alignment lower bounds with feasible correlations from the earlier fixed-marginal path family. Its q mean/variance and permutation blocks are held fixed; an unobserved, less-targeted field remains possible inside the bracket. Cost-only ratio brackets retain the original conservative envelope and finite-stratum search limits. Negative lower bounds and missing witnesses are never called exact breakdowns.

## Minimum cost–recognition dependence

| K | endpoint_reversal | zero_covariance_reversal | unmatched_fixed_reversal |
| --- | --- | --- | --- |
| 1.5 | 57 | 57 | 57 |
| 2 | 77 | 76 | 75 |

Rows count primary saved joint endpoints meeting the stricter target and the number that also admit a feasible q with near-zero centered cost–q covariance. Costs are fixed to each saved shared cost field; q varies in [.5,1]. The moment uses the 147 included honest/attack task matches. The unmatched diagnostic fixes the remaining three q values at .75. Zero covariance is not statistical independence. Constant-field correlations are undefined, and a positive fixed-cost minimum would not prove a positive minimum when costs can also change.

These results refute the claim that positive global cost–recognition covariance is necessary for all exhibited joint fragility. They do not estimate actual human dependence. A global scalar covariance can miss alignment with monitor disagreement. The full variable-cost joint dependence optimum remains bounded rather than solved sharply.

## One perturbation across all monitors

| objective | field | reversals | larger_gap_reversals | cost_ratio |
| --- | --- | --- | --- | --- |
| all reversals | joint_K2_b0.005_p034 | 17 | 7 | 2 |
| larger-gap reversals | joint_K2_b0.005_p126 | 15 | 9 | 2 |

Every listed field is applied simultaneously to all 17 configurations with one common c and q. The best total-count field and best larger-gap field differ: do not combine their maxima. The 544-candidate pool establishes existence, not a global maximum. Larger-gap means original nominal advantage ≥.01. The complete field arrays, every monitor's safety, threshold and effort, all candidate counts and 3264 path fields are retained.

| simultaneous_reversals | certified_radius_lower | feasible_radius_upper |
| --- | --- | --- |
| 1 | 0.0029297 | 0.021875 |
| 5 | 0.017578 | 0.20312 |
| 10 | 0.030273 | 0.49902 |
| 25 | 0.13672 | not found |
| 50 | 0.27734 | not found |

Joint radius D=max(||c−1||∞,4||q−.75||∞) is defined within C₂×Q_.5. Lower bounds count comparisons individually protected against the specified strict reversal throughout the radius ball. Upper bounds use an actual common field. The finer bisection is a supplementary numerical refinement of the original six-point grid, not a sharp optimization or preregistered result. The refinement was written before execution but not separately committed before that execution. Unknown upper bounds for 25/50 reversals do not prove that they are impossible. Nor does an endpoint path establish a globally minimum targeting level.

## Scope and stopping criterion

Recognition roots, support/HHI bounds and simultaneous common-field examples are informative under their specified sets. Exact general cost/joint optima are not established because recalibration, shared attainability and cross-moments introduce coupled/nonconvex structure. The retained bounds, witnesses and explicit gaps satisfy the feasibility stopping criterion; broadening the assumption space or running new agents is unnecessary. Nothing identifies real operator fragility or adaptive-deployment safety.
