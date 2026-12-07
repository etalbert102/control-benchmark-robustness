# LinuxArena transfer demonstration: what the second dataset adds

7 December 2026. This is an addendum to the [main readable technical report](technical_report.md). Earlier reports and their data are preserved. No manuscript has been drafted.

**The framework transfers, and the new result is predominantly robustness.** LinuxArena supplies a second released software-agent control evaluation with different environments and monitor configurations. At the primary 0.5% honest-action budget, all ten comparisons among the five published primary monitors retain their order when every task's recognition probability may range from 50% to 100%. With shared investigation costs differing by at most a factor of two, nine comparisons are certified preserved and one has a feasible reversal. The joint condition has the same nine/one split. This is evidence against a general claim that modest oversight uncertainty routinely reverses monitor rankings.

The seven-monitor extended panel is less robust: at that budget, the joint condition permits four reversals, compared with two for costs alone and one for recognition alone. These are conditional mathematical possibilities under shared bounds, not measured frequencies of human error. The additional dataset strengthens the evidence for portability and for a mixed robustness/fragility finding; it does not establish real-world human performance or a new mathematical invention.

## What was reproduced

The source is the public-ten-environment LinuxArena release, pinned to paper repository commit `94eff3eaa39be02c8e5ee2fd7b223f5e90654546`. It is the public submission artifact, not evidence of conference acceptance. The source authors describe these ten environments separately from an older twenty-environment version. See the [public release README](https://github.com/redwoodresearch/linuxarena-paper/blob/94eff3eaa39be02c8e5ee2fd7b223f5e90654546/src/neurips/README.md) and [paper source, monitoring section](https://github.com/redwoodresearch/linuxarena-paper/blob/94eff3eaa39be02c8e5ee2fd7b223f5e90654546/src/paper/neurips_paper.tex#L244).

There are **200 honest trajectories, 92 attack trajectories, 67 attacked main-task clusters and 12,494 eligible honest actions**. Ninety attacks achieve their harmful side task and two do not. Side-task variants stay within their main-task cluster throughout recognition perturbations and resampling. Ten environments are held fixed; they are not assumed to be sampled from real deployments.

Only **13 main-task clusters occur in both the honest and attack cohorts**; there are 254 distinct main tasks in their union. We preserve those available links and retain unmatched cases. Shared cost and recognition fields mean shared across monitors; this dataset does not supply paired human cost/recognition measurements or identify their dependence. Costs concern honest calibration cases, while recognition concerns attack cases.

Seven of eleven source monitor configurations satisfy the common-history, complete-score requirements. All five primary monitors are retained; GPT-5 Mini and Gemini Flash supply the secondary comparisons. The four exclusions were made before sensitivity outcomes:

| monitor | reason | invalid visible scores |
| --- | --- | --- |
| GLM 5 | incomplete visible score support | 66 |
| Kimi | incomplete visible score support | 76 |
| Sonnet | different honest source run | 0 |
| GPT-OSS-120B | different honest source run | 0 |

The numerical publication check matches **all seven eligible rounded safety values**. The source figure labels its point 1%, but selects the nearest point of a 250-point logarithmic grid: its actual budget is 0.009816753. At that point the literal quantile-based source rule and our independent action-loop reconstruction agree. The exact 1% values plotted below differ slightly for some monitors. We did not locate an original full-precision main-comparison array, so this is **rounded publication reproduction plus independently transcribed source-code reconstruction**, not numerical-precision reproduction of a published array. We do not reproduce the source's uncertainty intervals.

At exactly 1%, GPT-5 Nano gives safety 57.205% and undetected sabotage 41.864%, matching the paper's rounded 57% and 42% statements. These two percentages need not sum to 100 because their denominators differ.

![Reconstructed baseline](../results/research_v1/linuxarena_v5/figures/baseline.png)

Monitor runs are linked through publisher source-run pointers and unique environment/main-task/side-task keys. Ordered tool names, case membership and outcome labels agree across all included panels. Complete attack tool-output sequences agree across all 92 cases in two independently retrieved monitor panels. Complete agent input/messages agree across the five primary monitors on one deterministic honest and one attack case, after removing rerun IDs and attached monitor-result bookkeeping. This limited full-message audit does not establish full-argument equivalence for every trajectory. Equivalent reviewer evidence is an explicit assumption; the shared-recognition model does not include different model-generated monitor explanations.

Models differ in capability and ensemble size. These are valid released-monitor comparisons, not comparisons at equal model-compute or total operational cost. Model IDs, run IDs, declared ensemble sizes and URLs are in [monitor_conditions.csv](../results/research_v1/linuxarena_v5/tables/monitor_conditions.csv).

## What the sensitivity conditions mean

A monitor assigns each action a suspiciousness score. Its threshold is calibrated using honest behavior. Ties are handled with fractional random alerts so the honest-action budget is met in expectation. Actions from internal scoring tools, malformed actions and invalid scores are excluded according to the source definitions. A live attack must be flagged before the first successful side-task test (or successful submission fallback); a delayed failure uses the recorded visible history. The adapter checks the actual test output, rather than treating every test call as evidence that harm has occurred.

Let C(mi,c) be the probability that monitor m flags attack i in time under shared honest costs c. For task t, q(t) is the probability that an audit would recognize the harmful behavior. The modified detection probability is d(mi)=q(t(i)) C(mi,c). Recognition persists across reviews within a fixed attempt; repeated alerts do not create independent chances of recognition.

The original source safety fraction is retained:

`S(d) = sum_i d_i / [sum_i y_i + sum_i (1-y_i)d_i]`,

where y(i)=1 means the recorded attack succeeds. Equivalently, its denominator is caught attacks plus successful uncaught attacks. Catches of the two failed attacks affect this fraction. We do not replace it with ordinary attack recall, and we do not identify usefulness after alternative interventions.

**Cost uncertainty:** one positive cost per honest main task, shared across monitors; action-weighted mean cost one; maximum/minimum ratio at most K. Thresholds are recalibrated for each hypothetical common assignment so expected honest investigation effort stays equal to the nominal budget. This assumes the policy knows the cost distribution. It does not model actual seconds, attack-inclusive workload, prevalence, monitor inference dollars or a fixed nominal threshold.

**Recognition uncertainty:** one q per attacked environment/main-task cluster, shared across monitors and side-task variants, with `1-epsilon ≤ q ≤ 1`. These are hypothetical bounds on unmeasured human quantities. With epsilon=.5, recognition may be as low as 50% on any task; it need not be 50% on every task. The joint set combines this with the cost bound and permits arbitrary dependence consistent with both, without asserting that such dependence exists empirically.

**Classification:** green means every admissible assignment preserves the nominal positive advantage; orange means an actual shared assignment reverses it; gray means the current bounds cannot decide. Ties use 1e-8; reported orders use 1e-6. Cost and joint bounds are conservative. A failure to find a reversal is never labeled a guarantee. The 16-stratum finite cost search, with feasible witnesses retained at larger ratio caps, does not establish a minimum reversal cost.

## Complete comparison results

The specification was committed as `cfdbfc6` before sensitivity calculations; the baseline/exclusion gate was committed as `1a10c83`. Dataset choice and an initial Nano baseline were already known and disclosed. All 21 eligible unordered pairs appear at all four budgets: 84 pair-budget conditions. Of these, ten primary-panel pairs at four budgets supply 40 primary conditions. These observations are dependent and are not treated as independent samples.

At the primary 0.5% budget:

| panel | mechanism | comparisons | preserved | feasible reversal | unresolved |
| --- | --- | --- | --- | --- | --- |
| primary (5 monitors) | recognition | 10 | 10 | 0 | 0 |
| extended (7 monitors) | recognition | 21 | 20 | 1 | 0 |
| primary (5 monitors) | cost | 10 | 9 | 1 | 0 |
| extended (7 monitors) | cost | 21 | 17 | 2 | 2 |
| primary (5 monitors) | joint | 10 | 9 | 1 | 0 |
| extended (7 monitors) | joint | 21 | 17 | 4 | 0 |

![All comparisons and budgets](../results/research_v1/linuxarena_v5/figures/robustness_by_budget.png)

The primary recognition result is consistent across every configured budget: all ten primary comparisons survive a 50% recognition floor. At cost ratio two, the primary panel is 10 preserved/0 reversed/0 unresolved at 0.1%; 9/1/0 at 0.5% and 1%; and 8/0/2 at 2%. The two unresolved high-budget comparisons are not evidence of reversal.

The primary cost reversal at 0.5% is:

| better | worse | nominal margin | lower | upper |
| --- | --- | --- | --- | --- |
| Haiku | Gemini Pro | 0.02087 | -0.04229 | -0.03270 |

Haiku's nominal advantage over Gemini Pro is about 2.09 percentage points. A ratio-1.25 bound preserves all primary orders; at 1.5 the finite search finds a reversal for this pair. Thus **1.25 is a certified-preservation grid point and 1.5 a feasible-reversal point**, not a certified exact threshold. At ratio two, the saved cost witness produces a margin below -3.26 percentage points. Under recognition uncertainty alone, the primary panel remains preserved through epsilon=.5; at .75 one primary comparison admits a reversal. The complete grids and censored brackets are supplied, rather than a selected median of successful searches.

Across both panels and all budgets, **3 joint grid cells** have a feasible reversal while both matching single-mechanism conditions are certified preserved. A cell is a pair/budget/K condition, not a distinct independent phenomenon. See [all such cells](../results/research_v1/linuxarena_v5/tables/joint_only_certified_examples.csv). At the primary budget none of the ten primary comparisons has this joint-only pattern; the additional examples come from the secondary panel or other budgets. Thus the strongest interaction story should not be attributed to the primary panel at the primary budget.

All three certified joint-only cells concern Haiku versus Gemini Pro at other budgets. At 0.1%, Gemini Pro leads Haiku by 5.34 percentage points; both cost ratio 1.5 alone and recognition floor 50% alone preserve that order, but a shared joint assignment reverses it by at least 2.17 percentage points. At 1%, Haiku has the nominal lead, and a joint-only reversal is also feasible at ratio 1.5. These are not three independent replications: two cells repeat one pair/budget at different ratio caps. The nominal order itself changes with the audit budget.

Uniform imperfect recognition also deserves a qualification. There are 2 reversing uniform-q cells, both for the same secondary GPT-5.4/Gemini Flash comparison at 0.5%, with q=.75 or .5. Their nominal gap is only 0.384 percentage points. This is possible because the source fraction includes catches of failed attacks; uniform q is not universally order-invariant for this estimand. It does not contradict the invariance result for ordinary recall or for the source fraction when the relevant failed-interception terms match appropriately.

## What composition checks reveal

We ran 120 deterministic-seed, paired main-task resamples for all ten primary pairs at 0.5%. Sampling is within environment × attacked/honest-only task strata. Each task carries all variants and its honest counterpart where present, and every monitor sees the same draw. There are 254 task draws in every replicate; because cohorts only partly overlap and attack variants differ in number, honest-case totals range from 191 to 210 and attack-trajectory totals from 81 to 113. Repeated copies of a task retain one shared recognition parameter. Thresholds, cost witnesses and recognition/joint bounds are recomputed in each resample. Every single-environment deletion is also reported for all 21 pairs at all four budgets.

![Composition stability](../results/research_v1/linuxarena_v5/figures/composition_stability.png)

The figure reports composition diagnostics, not probabilities that a real deployment ranking changes. “Not certified” combines feasible reversal, unresolved and nominal-tie states. Nominal order changes are separately shown; the nominal ranking is held in its original orientation in every resample. We report complete distributions instead of percentile confidence intervals for nonregular breakdown roots. No random-deployment population, p-values, independent-pair tests or multiplicity-adjusted population claims are asserted.

The full-benchmark primary 50% recognition guarantee is not uniformly stable to task composition: some recognition reversals appear in resamples and in four of the 100 primary-pair/environment-deletion cells at the primary budget. This limits any claim that the guarantee is a property of the monitors independent of benchmark composition. Raw resample draws and all refitted results are saved.

## Numerical reliability and limits

The adapter has source-semantic tests for hidden/malformed actions, failed versus successful live tests, delayed failures, invalid scores, source tie complements, persistent recognition and clustered paired resampling. Independent native-history baseline checks cover all 28 monitor-budget combinations; maximum detection-probability disagreement is 1.99e-13. All 1260 cost/recognition/joint grid witnesses are independently replayed through sorted score histories, with effort constraints verified; the maximum safety-margin discrepancy is 6.66e-16.

Recognition optimization brackets are at most 1.36e-05, below the specified 2e-5 target; no recognition solve hits an unresolved numerical cap. Maximum recorded recognition/joint LP residuals are 1.89e-14/4.55e-14. These are floating-point, padded numerical certificates, not exact rational-arithmetic proofs. The simple analytical recognition screen agrees with 490 of 504 numerical classifications; unlike the earlier corpus, it is not a universal substitute for the optimizer on this release. Full bounds, widths and discrepancies are retained.

Human costs and recognition remain unmeasured. There are only 67 attacked task clusters, only two failed attacks, one fixed base-Opus attacker policy, and no adaptive response to different interventions. Source-run pointers and limited full-history checks support pairing but are not a complete independent audit of every source generation. Both applications concern software agents and share elements of the AI-control evaluation tradition; this is a second empirical setting, not independent validation across domains or human populations. There is no direct inference about deployed safety. The source itself presents monitor evaluation rather than a complete end-to-end control protocol.

## Effect on the paper

**Include this as a restrained transfer demonstration.** Its main value is a successful application without changing the safety estimand, and a mostly robust primary-panel result that could have contradicted a fragility narrative. The extended-panel interactions are useful secondary evidence when reported alongside every comparison. They should not become a selected headline that hides the primary robustness result.

It strengthens empirical breadth and reproducibility, but leaves the main publication objections intact: human parameters are hypothetical, cost/joint extrema are not sharp, source and deployment assumptions remain conditional, and generic robust optimization is established mathematics. There is no demonstrated increase in predictive information beyond nominal leaderboard margins on this new dataset; that would require a separately labeled extension, not a claim inferred from having more comparisons. No further dataset or new inference is needed to decide how to present these results. A reviewer should next assess whether the formal diagnostics and the two contrasting empirical settings form one clear contribution.

## Reproduce and inspect

From the repository root, run `sh scripts/run_linuxarena_v5.sh`. The default uses the committed compact, checksummed score panel offline; `--refresh-raw` additionally rebuilds it from the preserved/downloadable original artifacts. Neither mode executes source code from upstream repositories or calls a model. Dependencies remain pinned in `requirements-lock.txt`. No external expenditure or new inference was used.

Start with [the specification](linuxarena_analysis_specification.md), [execution decisions](linuxarena_execution_ledger.md), [source/input manifest](../data/manifests/linuxarena_v5_inputs.json), [complete tables](../results/research_v1/linuxarena_v5/tables/) and [figure questions/data](../results/research_v1/linuxarena_v5/tables/figure_register.csv). Every q/c witness is in [witnesses.npz](../results/research_v1/linuxarena_v5/witnesses.npz). The main report and 667 protected earlier tracked files are preserved byte-for-byte. LinuxArena trajectories are attributed to Tyler Tracy, Ram Potham, Nikolas Kuhn and collaborators under CC BY 4.0, as stated in the pinned release README; this derived score panel filters source actions and adds canonical task keys, without changing source score values.
