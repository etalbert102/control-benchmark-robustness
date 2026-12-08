# Final monitor-selection decision-value gate

7 December 2026. **Verdict: FAILS the specified stronger practical-value gate.** The results support narrowing to a technical note and reusable evaluation tool. Stop computational expansion; no further dataset or assumption family is added.

The decision question is whether sensitivity analysis selects a better monitor than nominal safety or ordinary safety–budget curves. This is more demanding than finding reversible monitor pairs. The specification was committed as `567e87f` before this analysis; prior rankings and sensitivity findings were already known. It is a post-exploration specification, not a blinded validation.

## Main finding in plain language

**All five selection procedures choose the same monitor in both primary menus at every tested budget and uncertainty specification.** The nominal selection is Apollo Watcher for the 17-monitor BashArena menu and Opus for the five-monitor LinuxArena menu. At the primary 0.5% budget under cost ratio≤2 and task recognition≥50%, both nominal choices have certified worst-case regret zero: no other available monitor does better under any admissible common oversight assignment. Robust selection cannot improve on zero regret.

This is an informative negative result for the proposed paper framing. Pairwise fragility is present, but it often concerns alternatives that a safety-maximizing user would not select from these menus. The framework can certify the nominal choice; these data do not show that using it improves that choice. Assurance and decision improvement are different benefits.

The primary-budget nominal choices and regret brackets are:

| corpus | selected | worst regret lower | worst regret upper |
| --- | --- | --- | --- |
| basharena | apollo-watcher@no-model | 0.00000 | 0.00000 |
| linuxarena | Opus | 0.00000 | 0.00000 |

![Regret bounds for all five procedures and menus](../results/research_v1/decision_value_v6/figures/decision_regret.png)

At the 0.1% budget, LinuxArena Opus has regret between zero and about 0.004 source-safety units under the primary set; it is not certified uniformly best there. Nevertheless, it is the certified minimax-regret choice among that menu. A unique robust choice and a zero-regret choice are different statements. All complete intervals are retained, including other sets where widths remain unresolved.

## What was compared

The five rules maximize nominal safety, worst nominal safety over neighboring budgets, worst recognition-only safety, worst joint safety, or minimize worst regret. Budgets are 0.1%, 0.5% and 2%. Each is crossed with five uncertainty sets: primary K=2/q≥.5; K=1.5/q≥.5; K=2/q≥.75; K=4/q≥.5; and K=2/q≥.5 with attack-exposure mean q≥.9. These are hypothetical bounds, not human measurements.

The primary menus retain all 17 BashArena monitors and the five published-primary LinuxArena monitors, even though their compute/capability differs. Secondary menus use pre-existing metadata: BashArena full-history LLMs, its same-model GPT-5.4 Nano/no-reasoning configurations, and all seven eligible LinuxArena monitors. No leading monitor was removed to manufacture decision value. Inference dollars are not part of the objective, so a realistic equal-total-resource decision is not identified.

There are 375 procedure recommendations in 75 menu/budget/set problems. All 150 primary-menu procedure rows retain the nominal choice. Across all menus, 12 of 300 non-nominal procedure rows change it; these repetitions share models, budgets and cases and are not independent observations.

The budget-robust rule uses b×{.5,1,2}. Since source safety is monotone in budget, its worst point is .5b. Recognition-only maximin safety with just a q floor is attained by assigning that floor uniformly: the source fraction is coordinatewise increasing. These simplifications are derived properties, not new optimization methods. The mean-q alternative uses linear-fractional optimization.

That monotonicity also applies at any fixed cost field. Under the rectangular box sets, the joint single-monitor maximin problem therefore puts recognition at its floor on every task and optimizes costs. Heterogeneous recognition can reverse a comparison without improving the maximin selection problem. Minimax regret is a different objective and still depends on shared disagreement patterns.

The source safety fraction, live-harm timing and tie conventions are preserved. Costs are shared positive honest-case quantities with action-weighted mean one and bounded max/min ratio. Recognition is shared across underlying attack-task variants and monitors, persisting within an attempt. All comparisons condition on fixed recorded trajectories and equivalent reviewer evidence.

## Restricted-menu changes do not establish the primary claim

The same-model BashArena menu contains a useful secondary example. At 0.5%, nominal selection favors Checklist, while both ordinary budget robustness and joint worst-case safety select Simple. Recognition robustness retains Checklist. The provisional minimax-regret choice also returns Checklist, but all four monitors remain optimization-compatible; this is not a certified minimax preference. Thus switching under joint maximin does not establish an advantage beyond the budget-curve baseline, and maximin safety need not minimize regret. The overlapping regret brackets do not establish a better true worst-regret choice in this restricted menu.

| procedure | selected | nominal sacrifice | worst regret lower | worst regret upper | candidate count |
| --- | --- | --- | --- | --- | --- |
| nominal | checklist@gpt-5.4-nano-none | 0.00000 | 0.04542 | 0.08046 | 1 |
| budget_robust | simple@gpt-5.4-nano-none | 0.00273 | 0.05288 | 0.08792 | 1 |
| recognition_robust | checklist@gpt-5.4-nano-none | 0.00000 | 0.04542 | 0.08046 | 1 |
| joint_robust | simple@gpt-5.4-nano-none | 0.00273 | 0.05288 | 0.08792 | 1 |
| minimax_regret | checklist@gpt-5.4-nano-none | 0.00000 | 0.04542 | 0.08046 | 4 |

The additional selection change occurs in this same restricted menu at the 2% budget under the more severe K=4 set. It is secondary evidence and cannot satisfy the prespecified two-primary-dataset gate. Full scenario gains are reported whether positive or negative; changing a choice alone is not counted as improvement.

## Pairwise fragility versus decision relevance

![Pairwise reversals and changes in primary selection](../results/research_v1/decision_value_v6/figures/pairwise_vs_selection.png)

The orange counts concern nominally ordered monitor pairs with an admissible reversal witness; green counts concern the three robustness-informed procedures selecting a different leading monitor. Their denominators differ. Neither is a probability of human behavior. The plot shows why large pairwise reversal counts do not establish monitor-selection value.

These are witnesses found in the current decision-directed run, not an exhaustive count of all reversible pairs. Earlier all-pair joint searches can find additional witnesses. Limiting refinement to comparisons relevant to the selection problem does not change the zero-regret guarantees for the two primary winners.

A monitor is excluded from the outer possible-winner set only when another monitor is certified better throughout the uncertainty set. An inner set requires a single common field where the monitor actually wins. Undominated monitors without such a witness remain unresolved; they are not automatically proven possible winners. The complete frontier table identifies which alternatives survive and which comparisons can still obstruct selection.

Worst regret is `R_m = sup_theta [max_j S_j(theta)-S_m(theta)]`. For finitely many monitors, max and sup commute, so `R_m=max_j -inf_theta[S_m-S_j]`. This identity uses one shared field for each comparison and does not require all worst cases to occur simultaneously. Differences of separately minimized safety values would give the wrong regret. Every saved field is evaluated across all monitors before computing its best available alternative.

## Evaluation away from optimized fields

Selection is computed before evaluating 11730 new designed fields. Each setting has 391 fields: three uniform references; 64 replicates for each linear/binary family and independent/same/opposed task driver; four action-exposure-structured controls. The binary cutoff is at the midpoint of the union-task driver ranks; cohort fractions can differ from one half. Exposure controls describe logged action exposure, not validated human effort. Optimized cost/q witnesses never determine these assignments. Their generation depends on stable task identities and recorded exposure, not monitor scores.

All five rules are evaluated on identical fields, at the target budget and at separate half/double budget shocks. The catalogue contains 439,875 procedure-field-budget observations. Its means, quartiles and maxima describe this finite design, not an estimated human distribution or deployment probability. Association strata are retained rather than hidden in a pooled mean. For the primary menus, all procedures choose the same monitor, so their scenario regrets are identical field by field, including budget shocks. This establishes no incremental selection benefit even in the independent evaluation catalogue.

Cross-set sensitivity, selection frequencies, nominal sacrifice and confidence in the optimization are separately reported. The prespecified set-sensitivity flag is triggered in 0 menu/budget/procedure cases. Those conditional restricted-menu changes do not identify how real human measurements would affect recommendations.

## Stopping criterion and publication consequence

The primary gate required a robustness-informed rule to reduce worst regret versus both nominal and budget-robust selection by at least one safety percentage point at two of three budgets in each primary dataset, plus a 0.1-point designed mean-regret gain in both untargeted families at the primary budget, without more than one point of nominal sacrifice. These are research-screening conventions, not validated utility thresholds.

**No rule passes.** The conclusion also fails under the prespecified half-point and two-point consequence thresholds. In both primary target-budget problems, nominal regret is already zero and independent-field regrets are exactly the same across rules; this is not a marginal failure caused by the one-point cutoff. More optimization cannot establish positive regret improvement over these zero-regret primary choices within the same set.

The contribution should therefore be narrowed to an auditable robustness/assurance procedure, its limits, and the distinction between ranking fragility and selection fragility. A short technical note or benchmark-tool contribution is the better-supported next product. The current evidence does not support upgrading the paper on demonstrated monitor-selection improvement. Do not exclude the winners, add hypothetical compute constraints or search additional datasets to change that verdict. Operational selection with measured human/model resource constraints would be a separate research question.

## Numerical and identification limits

Joint single-monitor minima and regret extrema are bracketed with conservative cost-policy envelopes and feasible shared fields; finite cost searches are not sharp optima. Q-only subproblems have explicit LP residual checks and numerical widths. A provisional highest-lower-bound or lowest-upper-bound choice is labeled separately from a certified optimum. At most 12 decision-relevant cost-field refinements are attempted per menu/setting; unresolved intervals remain.

The run performed 7,754 recognition contrast optimizations and 218 directed field refinements. Maximum recorded LP residual is 3.63e-12; maximum saved pair-witness replay discrepancy is 1.55e-15. These are floating-point numerical bounds with padding, not exact-arithmetic proofs. No claim concerns adapting attackers, usefulness after changed interventions, human performance or a sampled deployment population. No p-values or population confidence intervals are produced.

Thresholds are recalibrated with each hypothetical cost field, retaining the earlier model's advance-cost-knowledge assumption. Fixed nominal thresholds often exceed the oversight effort budget under the same fields; the budget-compliance table reports the extent, rather than treating them as feasible equal-effort policies. The monitor decision is made under uncertainty, but operational feasibility with unknown costs at threshold-calibration time remains unestablished.

## Reproduce and inspect

Run `sh scripts/run_decision_value_v6.sh` from the repository root. It is offline from committed checksummed score/task panels and pinned dependencies. New results are isolated under `results/research_v1/decision_value_v6/`; all 719 protected prior files, earlier reports and PDFs remain unchanged. No new model inference, datasets, human experiments, paid services, outreach or manuscript was used.

Read the [committed specification](decision_value_v6_specification.md), [gate components](../results/research_v1/decision_value_v6/tables/publication_gate.csv), [all recommendations](../results/research_v1/decision_value_v6/tables/decisions.csv), [frontiers](../results/research_v1/decision_value_v6/tables/frontier_summary.csv), [scenario summaries](../results/research_v1/decision_value_v6/tables/scenario_summary.csv), [complete scenario regrets](../results/research_v1/decision_value_v6/tables/scenario_regret.csv.gz) and [field/witness arrays](../results/research_v1/decision_value_v6/fields/). Earlier source provenance and licenses continue to apply; the BashArena compact panel is a filtered derivative under the recorded CC BY-SA 4.0 terms, and LinuxArena is CC BY 4.0.
