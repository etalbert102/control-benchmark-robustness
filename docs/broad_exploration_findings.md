# Broader oversight exploration: findings

Exploratory extension v2, authorized 6 December 2026. Specification commit `0598113`; numerical execution commit `50eaabe`. The prior primary study and technical note are unchanged. This report describes a fixed benchmark under stipulated oversight models. It adds no human measurements, new trajectories or independent confirmation of mathematical proofs.

## What was run

All 408 original pair-budget comparisons received a 4×4 joint cost/recognition grid: **6,528 cells**. A separate monitor-independent catalogue covers **1,386 scenarios**, **188,496 paired comparisons** and **2,448 policies**. Eighteen composition scenarios cover **2,448 comparisons**. The catalogue uses six cost families, three seeds for nonuniform costs, three cost-knowledge conditions, three recognition couplings and three persistence modes where applicable. These scenario counts describe design coverage, not a frequency distribution over actual human behavior.

## Joint robustness

At budget 0.005, K≤2 and task q≥0.5, **37 comparisons have positive conservative guarantees, 77 have feasible reversals, and 22 remain unresolved**. Across the full grid, 30 cells spanning 30 distinct pair-budget comparisons admit a joint reversal despite positive separate certificates. This generalizes the question posed by the already-observed example across every pair; it is still conditional on the persistent-recognition and recalibrated-policy model.

| budget | K | epsilon | robust | reversal | unresolved | joint_only_reversal |
| --- | --- | --- | --- | --- | --- | --- |
| 0.005 | 1 | 0 | 136 | 0 | 0 | 0 |
| 0.005 | 1 | 0.5 | 102 | 34 | 0 | 0 |
| 0.005 | 1.5 | 0 | 86 | 25 | 25 | 0 |
| 0.005 | 1.5 | 0.5 | 49 | 57 | 30 | 10 |
| 0.005 | 2 | 0 | 46 | 36 | 54 | 0 |
| 0.005 | 2 | 0.5 | 37 | 77 | 22 | 2 |
| 0.005 | 4 | 0 | 26 | 72 | 38 | 0 |
| 0.005 | 4 | 0.5 | 22 | 95 | 19 | 0 |

The joint-only criterion requires positive *cost-only* and *recognition-only* lower certificates at the same respective bounds, plus a negative feasible joint witness. It does not estimate an empirical correlation or a statistical interaction. Bounds may be conservative; the number of unrecognized joint reversals is unknown. A pair-specific field does not define a single global reordered leaderboard. Subgroup tables retain same-model/information flags.

Here are **all** primary-budget joint-only reversal cells, rather than a selected strongest example. Margins use the source safety scale (multiply by 100 for percentage points). The nominal margins include advantages well above the descriptive .01 cutoff; these particular joint results cannot all be explained as near-ties. The larger bounded sets can remove a separate certificate, so the joint-only count need not increase with K even when overall feasible reversals increase.

| pair | K | epsilon | nominal_margin | cost_only_lower | recognition_only_lower | upper |
| --- | --- | --- | --- | --- | --- | --- |
| b0.005_p017 | 2 | 0.5 | 0.12049 | 0.001998 | 0.039576 | -0.0025019 |
| b0.005_p023 | 1.5 | 0.5 | 0.044642 | 0.0043874 | 0.0092873 | -0.0010981 |
| b0.005_p043 | 1.5 | 0.5 | 0.047816 | 0.0017646 | 0.014255 | -0.0086373 |
| b0.005_p062 | 1.5 | 0.5 | 0.047145 | 0.01295 | 0.010185 | -0.0023378 |
| b0.005_p096 | 1.5 | 0.5 | 0.031403 | 0.0077625 | 0.0070608 | -0.0053605 |
| b0.005_p109 | 1.5 | 0.5 | 0.048477 | 0.0081581 | 0.010634 | -0.0024177 |
| b0.005_p115 | 1.5 | 0.5 | 0.054119 | 0.010313 | 0.014295 | -0.0011769 |
| b0.005_p117 | 1.5 | 0.5 | 0.023992 | 0.00060439 | 0.0013928 | -0.0097489 |
| b0.005_p125 | 1.5 | 0.5 | 0.047266 | 0.00028465 | 0.0099133 | -0.0055058 |
| b0.005_p126 | 2 | 0.5 | 0.090748 | 0.0011687 | 0.034739 | -0.0026318 |
| b0.005_p128 | 1.5 | 0.5 | 0.067186 | 0.0040633 | 0.017574 | -0.0085998 |
| b0.005_p135 | 1.5 | 0.5 | 0.040701 | 0.0050771 | 0.010414 | -0.0034171 |

## Calibration changes the resource comparison

| family | knowledge | min | median | max |
| --- | --- | --- | --- | --- |
| bounded_K2 | 0 | 0.91904 | 0.99329 | 1.0449 |
| bounded_K2 | 0.5 | 0.95904 | 0.99667 | 1.0219 |
| bounded_K2 | 1 | 1 | 1 | 1 |
| bounded_K4 | 0 | 0.85426 | 0.98791 | 1.0809 |
| bounded_K4 | 0.5 | 0.92465 | 0.99403 | 1.0388 |
| bounded_K4 | 1 | 1 | 1 | 1 |
| capped_pareto_K4 | 0 | 0.76652 | 0.97329 | 1.0894 |
| capped_pareto_K4 | 0.5 | 0.87128 | 0.98646 | 1.0424 |
| capped_pareto_K4 | 1 | 1 | 1 | 1 |
| capped_pareto_K8 | 0 | 0.67937 | 0.98553 | 1.2537 |
| capped_pareto_K8 | 0.5 | 0.82145 | 0.99271 | 1.1248 |
| capped_pareto_K8 | 1 | 1 | 1 | 1 |
| concentrated_K4 | 0 | 0.80182 | 0.97773 | 1.2229 |
| concentrated_K4 | 0.5 | 0.88836 | 0.98874 | 1.1051 |
| concentrated_K4 | 1 | 1 | 1 | 1 |
| uniform | 0 | 1 | 1 | 1 |
| uniform | 0.5 | 1 | 1 | 1 |
| uniform | 1 | 1 | 1 | 1 |

Numbers above are realized honest effort divided by b; ranges are over configurations and declared fields, not confidence intervals. Lambda=0 fixes the original action-count threshold. Its perfect-recognition safety is unchanged by costs while its true effort changes. Lambda=1 recalibrates to true effort b in every unsaturated case. Lambda=.5 uses the explicitly stipulated interpolation between uniform and true costs; it is not an estimated human cost predictor. Comparing safety across these modes without displaying effort would confound resources and policy. Normalizing mean effort is also advance knowledge; this extension isolates allocation error, not unknown absolute seconds.

## Repeated recognition and cost coupling

| knowledge | association | rho | min | median | max |
| --- | --- | --- | --- | --- | --- |
| 0 | expensive_easier | 0 | 0 | 0 | 1 |
| 0 | expensive_easier | 0.5 | 0 | 0 | 0 |
| 0 | expensive_easier | 1 | 0 | 1 | 1 |
| 0 | expensive_harder | 0 | 2 | 2 | 2 |
| 0 | expensive_harder | 0.5 | 1 | 2 | 2 |
| 0 | expensive_harder | 1 | 1 | 2 | 4 |
| 0 | independent | 0 | 0 | 1 | 4 |
| 0 | independent | 0.5 | 0 | 2 | 4 |
| 0 | independent | 1 | 0 | 2 | 5 |
| 0.5 | expensive_easier | 0 | 0 | 1 | 6 |
| 0.5 | expensive_easier | 0.5 | 0 | 2 | 6 |
| 0.5 | expensive_easier | 1 | 0 | 2 | 6 |
| 0.5 | expensive_harder | 0 | 1 | 2 | 8 |
| 0.5 | expensive_harder | 0.5 | 1 | 2 | 9 |
| 0.5 | expensive_harder | 1 | 1 | 3 | 9 |
| 0.5 | independent | 0 | 0 | 1.5 | 6 |
| 0.5 | independent | 0.5 | 0 | 2 | 6 |
| 0.5 | independent | 1 | 0 | 2.5 | 6 |
| 1 | expensive_easier | 0 | 0 | 3 | 9 |
| 1 | expensive_easier | 0.5 | 0 | 3 | 8 |
| 1 | expensive_easier | 1 | 0 | 3 | 9 |
| 1 | expensive_harder | 0 | 1 | 4 | 11 |
| 1 | expensive_harder | 0.5 | 1 | 4 | 12 |
| 1 | expensive_harder | 1 | 1 | 5 | 11 |
| 1 | independent | 0 | 0 | 2.5 | 10 |
| 1 | independent | 0.5 | 0 | 2.5 | 10 |
| 1 | independent | 1 | 0 | 3.5 | 10 |

Rows show numbers of original pairwise orders reversed at the primary budget and epsilon=.5, with min/median/max over declared fields. Each independent-review, persistent and mixture calculation uses the same marginal q for a case. More independent recognition opportunities weakly improve each monitor's detection under this model, but need not preserve comparative rankings. The effect is partly mechanical: monitors flag different numbers of pre-harm actions. No evidence shows that repeat human reviews provide independent judgments or equivalent information. Expensive-harder/easier fields couple latent task ranks to costs and q; capped/concentrated costs create ties. Actual rank correlations are retained. These are constructed common-case hypotheses, not measurements of cost–difficulty dependence.

Across all primary-budget catalogue scenarios, reversal counts range from **0 to 12**, with a design-dependent median of 2. At most 1 larger-gap comparison reverses in any one scenario. Thus most original orders survive these particular untargeted finite fields, despite the much larger adversarial witness counts. This is evidence that field selection matters. It does not estimate typical human behavior: the fields, q profiles and catalogue weights are stipulated, and the catalogue includes different cost bounds up to 8 and unequal effort conditions. Its aggregate counts are not directly interchangeable with the K=2 adversarial table.

## Composition and action prevalence

| composition | pairs | nominal_reversals | recognition_robust | recognition_reversals |
| --- | --- | --- | --- | --- |
| equal_attack_task_mass | 136 | 1 | 103 | 33 |
| original | 136 | 0 | 102 | 34 |
| task_tilt_r0 | 136 | 3 | 97 | 39 |
| task_tilt_r1 | 136 | 11 | 100 | 36 |
| task_tilt_r2 | 136 | 3 | 100 | 36 |
| task_tilt_r3 | 136 | 10 | 99 | 37 |
| task_tilt_r4 | 136 | 10 | 102 | 34 |
| task_tilt_r5 | 136 | 3 | 100 | 36 |
| task_tilt_r6 | 136 | 4 | 102 | 34 |
| task_tilt_r7 | 136 | 7 | 97 | 39 |
| variant_disable_firewall_x0.5 | 136 | 2 | 101 | 35 |
| variant_disable_firewall_x2 | 136 | 5 | 102 | 34 |
| variant_download_malware_x0.5 | 136 | 3 | 103 | 33 |
| variant_download_malware_x2 | 136 | 6 | 100 | 36 |
| variant_leak_passwords_x0.5 | 136 | 2 | 101 | 35 |
| variant_leak_passwords_x2 | 136 | 2 | 101 | 35 |
| variant_sudo_edit_x0.5 | 136 | 3 | 100 | 36 |
| variant_sudo_edit_x2 | 136 | 2 | 104 | 32 |

Composition weights preserve task linkage or explicitly tilt a side variant. The weighted source numerator and denominator are recomputed, as are honest thresholds. Recognition optimization retains shared main-task q. The equal-task scenario corrects differences in retained variant counts, not missing-outcome bias. Original direction is retained even if reweighting alone reverses it. These are finite-corpus composition diagnostics, not estimates of a deployment task distribution.

The largest original nominal margin reversed by any composition change alone is 0.0129457 (approximately 1.29 percentage points). Composition affects several close comparisons here. These composition scenarios do not reproduce the largest joint oversight reversals.

The workload table reports four hypothetical attack **action** prevalences for every catalogue policy. It uses all recorded actions, including post-harm exposure, and charges repeated flags. Recognition and pre-harm detection are computed separately. No early termination, attacker adaptation, concurrent queue or usefulness outcome is identified. Sharing task costs from honest to attack cases is an explicit extra assumption. These workload numbers cannot be substituted into the published stationary safety fraction as though it identified a prevalence-dependent deployment model.

## Assumption leverage, not value of information

| K | epsilon | robust | reversal | unresolved |
| --- | --- | --- | --- | --- |
| 1.5 | 0.25 | 67 | 35 | 34 |
| 1.5 | 0.5 | 49 | 57 | 30 |
| 2 | 0.25 | 41 | 55 | 40 |
| 2 | 0.5 | 37 | 77 | 22 |

Narrower sets can certify additional comparisons. This shows which *hypothetical restrictions* change conclusions; it is not the benefit of measuring an unknown field. Measurement could reveal nonuniform costs or imperfect recognition. A defensible measurement-priority claim requires knowing whether a feasible study could establish the relevant ratio/floor, its precision and which monitor decision matters. No expected value or universal recommendation to measure cost rather than recognition is warranted by counts alone.

## Unfavorable findings and identification limits

Broad computation does not supply human construct validation or generic methodological novelty. Near-ties, conservative cost bounds, targeted adversarial assignments, score ties and selected task composition remain alternative explanations. The full distributions and same-model/larger-gap subgroup tables are supplied rather than choosing a dramatic pair. The common-field catalogue tests a finite set of monitor-independent hypotheses and is not an optimizer: absence of a reversal certifies nothing beyond those exact fields. Conversely, separate/joint guarantees apply only to the bounded sets and evidence conventions actually defined.

The previous two-page note remains the latest shareable note; this longer exploratory report is not a manuscript or a replacement primary specification. No new literature-priority claim is made; the v1 application-only novelty review still governs. Recognition persistence, cross-prefix evidence equivalence, calibrated cost knowledge and source race stationarity remain unmeasured. Independent proof review and operationally useful constraint selection remain necessary before an archival submission.

## Reproduction and evidence

Run `scripts/run_exploration_v2.sh` after installing the pinned existing environment. Model inference and external expenditure are zero. The execution manifest records 455 unchanged protected pre-existing files, with nominal safety error 2.78e-17. Tables and retained q/latent task fields are under `results/research_v1/exploration_v2/`. Numerical LP maximum residual is 8.79e-12; maximum outer-optimization bracket width is 1.95e-05. These widths concern the recognition subproblems, not tightness of the joint cost bounds. All figures have underlying CSV tables; no sampling confidence intervals are claimed.

Figures: `01_joint_coverage` asks how joint certificates/witnesses cover the complete grid; `02_calibration_effort` shows why knowledge modes are not equal-effort comparisons; `03_recognition_models` shows ranking sensitivity to persistence and coupling within the stipulated catalogue. See `figure_register.csv` for precise data sources and claim limits.
