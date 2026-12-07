#!/usr/bin/env python3
"""Separate targeting and conditional-measurement reports with full tables."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from research_v1.study_v4 import ROOT, T


def md(df):
    def cell(x):
        if isinstance(x, float):
            return "not found" if np.isposinf(x) else f"{x:.5g}"
        return str(x)

    return "\n".join(
        ["| " + " | ".join(df.columns) + " |", "| " + " | ".join(["---"] * len(df.columns)) + " |"]
        + ["| " + " | ".join(map(cell, row)) + " |" for row in df.itertuples(index=False, name=None)]
    )


def save(fig, name):
    F = ROOT / "figures"
    F.mkdir(exist_ok=True)
    fig.savefig(F / f"{name}.png", dpi=180, bbox_inches="tight")
    fig.savefig(F / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def main():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "pdf.fonttype": 42,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )
    roots = pd.read_csv(T / "recognition_targeting_roots.csv")
    root_summary = []
    for (b, stat), d in roots.groupby(["budget", "statistic"]):
        feasible = d[np.isfinite(d.upper)]
        root_summary.append(
            dict(
                budget=b,
                statistic=stat,
                pairs=len(d),
                feasible_roots=len(feasible),
                no_reversal_certified=int((d.status == "no_reversal_certified_in_domain").sum()),
                median_lower=feasible.lower.median(),
                median_upper=feasible.upper.median(),
                max_finite_width=(feasible.upper - feasible.lower).max(),
            )
        )
    root_summary = pd.DataFrame(root_summary)
    root_summary.to_csv(T / "targeting_root_summary.csv", index=False)
    concentration = pd.read_csv(T / "failure_concentration.csv")
    support = concentration[np.isfinite(concentration.support_upper)]
    conc_summary = []
    for b, d in concentration.groupby("budget"):
        finite = d[np.isfinite(d.upper_hhi)]
        sf = d[np.isfinite(d.support_upper)]
        conc_summary.append(
            dict(
                budget=b,
                support_witness_pairs=len(sf),
                support_bounds_meet=int((sf.support_lower == sf.support_upper).sum()),
                median_min_support=sf.support_upper.median(),
                hhi_witness_pairs=len(finite),
                median_hhi_lower_relative_uniform=150 * finite.lower_hhi.median(),
                median_hhi_upper_relative_uniform=150 * finite.upper_hhi.median(),
                max_qp_residual=d.qp_max_residual.max(),
                max_qp_duality_gap=d.qp_max_gap.max(),
            )
        )
    conc_summary = pd.DataFrame(conc_summary)
    conc_summary.to_csv(T / "concentration_summary.csv", index=False)
    deps = pd.read_csv(T / "dependence_bounds.csv")
    old = pd.read_csv("results/research_v1/exploration_v2/tables/joint_grid.csv").query(
        "budget==.005 and epsilon==.5 and K.isin([1.5,2])"
    )
    dep = deps.merge(old[["pair", "K", "upper"]], on=["pair", "K"])
    dep["endpoint_reversal"] = dep.upper < -0.0001
    dep["zero_covariance_reversal"] = dep.zero_covariance_upper < -0.0001
    dep["unmatched_fixed_reversal"] = dep.unmatched_fixed_upper < -0.0001
    dep_summary = (
        dep.groupby("K")[["endpoint_reversal", "zero_covariance_reversal", "unmatched_fixed_reversal"]]
        .sum()
        .reset_index()
    )
    dep_summary.to_csv(T / "dependence_summary.csv", index=False)
    shared = pd.read_csv(T / "shared_field_summary.csv")
    best_all = shared.sort_values(
        ["reversals", "larger_gap_reversals", "field"], ascending=[False, False, True]
    ).iloc[0]
    best_large = shared.sort_values(
        ["larger_gap_reversals", "reversals", "field"], ascending=[False, False, True]
    ).iloc[0]
    common = pd.DataFrame(
        [
            dict(objective="all reversals", **best_all.to_dict()),
            dict(objective="larger-gap reversals", **best_large.to_dict()),
        ]
    )
    common.to_csv(T / "shared_field_selected_examples.csv", index=False)
    radii = pd.read_csv(T / "simultaneous_targeting_refined.csv")

    states = pd.read_csv(T / "measurement_states.csv")
    intervals = pd.read_csv(T / "measurement_intervals.csv")
    intervals["width"] = intervals.upper - intervals.lower
    grouped = (
        intervals.groupby("state")
        .agg(
            pairs=("pair", "size"),
            certified_original=("certified_order", lambda x: int((x == 1).sum())),
            certified_reversed=("certified_order", lambda x: int((x == -1).sum())),
            unresolved=("certified_order", lambda x: int((x == 0).sum())),
            mean_outer_width=("width", "mean"),
            max_outer_width=("width", "max"),
        )
        .reset_index()
    )
    summary = states.merge(grouped, on="state", validate="one_to_one")
    summary["resolved"] = summary.certified_original + summary.certified_reversed
    summary.to_csv(T / "measurement_summary.csv", index=False)
    comparisons = []
    query = summary[summary.label == "case_intervals"]
    keys = ["truth", "prior_cost_ratio", "allocation", "parameter_queries"]
    for key, d in query.groupby(keys):
        targeted = d[d.strategy == "disagreement"].iloc[0]
        random = d[d.strategy.str.startswith("random_")]
        comparisons.append(
            dict(zip(keys, key))
            | dict(
                targeted_resolved=int(targeted.resolved),
                random_mean_resolved=random.resolved.mean(),
                random_min_resolved=int(random.resolved.min()),
                random_max_resolved=int(random.resolved.max()),
                resolved_gain=targeted.resolved - random.resolved.mean(),
                targeted_width=targeted.mean_outer_width,
                random_mean_width=random.mean_outer_width.mean(),
                width_reduction=1 - targeted.mean_outer_width / random.mean_outer_width.mean(),
            )
        )
    comparisons = pd.DataFrame(comparisons)
    comparisons.to_csv(T / "measurement_strategy_comparison.csv", index=False)
    allocations = (
        query.groupby(["truth", "prior_cost_ratio", "parameter_queries"])
        .apply(
            lambda d: (
                d[d.strategy == "disagreement"]
                .sort_values(["resolved", "mean_outer_width"], ascending=[False, True])
                .iloc[0]
            ),
            include_groups=False,
        )
        .reset_index()
    )
    allocations.to_csv(T / "hindsight_best_tested_allocation.csv", index=False)
    global_steps = summary[summary.label != "case_intervals"]
    global_steps.to_csv(T / "global_measurement_steps.csv", index=False)
    precision = pd.read_csv(T / "human_measurement_precision_gap.csv")
    primary_roots = root_summary[root_summary.budget == 0.005]
    primary_conc = conc_summary[conc_summary.budget == 0.005].iloc[0]
    top50 = query[(query.parameter_queries == 50) & (query.strategy == "disagreement")][
        ["truth", "prior_cost_ratio", "allocation", "resolved", "unresolved", "mean_outer_width"]
    ]
    verification = json.loads(Path("results/research_v1/verification_v4/independent_checks.json").read_text())
    headline = dict(
        recognition_roots=len(roots),
        support_bounds_meet=int((support.support_lower == support.support_upper).sum()),
        finite_support_witnesses=len(support),
        primary_support_bounds_meet=int(primary_conc.support_bounds_meet),
        shared_max_all=int(best_all.reversals),
        shared_max_all_larger=int(best_all.larger_gap_reversals),
        shared_best_larger_all=int(best_large.reversals),
        shared_best_larger=int(best_large.larger_gap_reversals),
        measurement_states=len(states),
        measurement_pair_intervals=len(intervals),
        targeted_width_better=int((comparisons.width_reduction > 1e-10).sum()),
        comparison_settings=len(comparisons),
        targeted_resolved_better=int((comparisons.resolved_gain > 1e-9).sum()),
        targeted_resolved_ties=int((comparisons.resolved_gain.abs() <= 1e-9).sum()),
        targeted_resolved_worse=int((comparisons.resolved_gain < -1e-9).sum()),
        actual_human_investigations=0,
    )
    (ROOT / "summary.json").write_text(json.dumps(headline, indent=2) + "\n")

    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.5))
    f = concentration[(concentration.budget == 0.005) & np.isfinite(concentration.support_upper)]
    axes[0].hist(f.support_upper, bins=np.arange(0, 71, 5), color="#277e88", edgecolor="white")
    axes[0].set(
        xlabel="Tasks with any recognition failure required",
        ylabel="Comparisons",
        title="Minimum support: primary budget",
    )
    f = concentration[(concentration.budget == 0.005) & np.isfinite(concentration.upper_hhi)]
    axes[1].scatter(150 * f.lower_hhi, 150 * f.upper_hhi, s=24, color="#a55e32")
    axes[1].plot([1, 1.75], [1, 1.75], color="gray", linewidth=0.7)
    axes[1].set(
        xlabel="Required HHI lower / uniform HHI",
        ylabel="Feasible HHI upper / uniform HHI",
        title="Fixed task-mean failure 0.25",
    )
    fig.text(
        0.02,
        -0.06,
        "q≥0.5; strict reversal margin 0.0001. Support and HHI use different constraints.\nOnly pairs with a feasible upper witness are plotted; censored cases remain in the tables.",
        fontsize=8,
    )
    fig.tight_layout()
    save(fig, "01_targeting_concentration")

    fig, ax = plt.subplots(figsize=(7.1, 3.7))
    for j, r in enumerate(radii.itertuples()):
        ax.scatter(r.certified_radius_lower, j, color="#277e88", marker="|")
        if np.isfinite(r.feasible_radius_upper):
            ax.plot([r.certified_radius_lower, r.feasible_radius_upper], [j, j], color="#277e88")
            ax.scatter(r.feasible_radius_upper, j, color="#a55e32", s=25)
        else:
            ax.plot([r.certified_radius_lower, 1], [j, j], color="#bfc5cc", linestyle="--")
            ax.text(0.98, j + 0.1, "upper not found", ha="right", fontsize=8)
    ax.set(
        yticks=range(len(radii)),
        yticklabels=radii.simultaneous_reversals.astype(str),
        xlabel="Joint sup-norm radius from (c=1, q=0.75)",
        ylabel="Simultaneous reversals required",
        title="One common field: lower certificates and feasible upper bounds",
        xlim=(-0.02, 1.02),
    )
    fig.text(
        0.02,
        -0.06,
        "D=max(||c−1||∞,4||q−0.75||∞), within C₂×Q₀.₅. Lower bounds are conservative.\nNo upper witness found does not establish impossibility. Supplementary numerical refinement.",
        fontsize=8,
    )
    fig.tight_layout()
    save(fig, "02_simultaneous_radius")

    labels = [
        "baseline",
        "normalized_mean_cost",
        "cost_heterogeneity",
        "mean_recognition",
        "recognition_heterogeneity",
        "full_cost_field_known",
        "matched_mean_recognition",
        "conditional_cost_recognition_crossmoment",
    ]
    tick = ["Prior", "Mean c", "Cost ratio", "Mean q", "q range", "Full c", "Matched q", "c–q moment"]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.7), sharey=True)
    for ax, truth in zip(axes, ["uniform", "untargeted", "shared_adverse"]):
        for K in [1.5, 2]:
            part = (
                global_steps[(global_steps.truth == truth) & (global_steps.prior_cost_ratio == K)]
                .set_index("label")
                .loc[labels]
            )
            ax.plot(range(len(labels)), part.resolved, "o-", label=f"Prior K={K:g}", markersize=4)
        ax.set(xticks=range(len(labels)), xticklabels=tick, title=truth.replace("_", " "), ylim=(0, 140))
        ax.tick_params(axis="x", labelrotation=45)
        ax.legend(fontsize=8)
    axes[0].set_ylabel("Certified orders / 136\n(all admissible fields agree)")
    fig.text(
        0.02,
        -0.11,
        "Hypothetical global parameter restrictions, not a fixed investigation budget.\nFull-cost knowledge is an unbudgeted oracle condition; human parameters remain unmeasured.",
        fontsize=8,
    )
    fig.tight_layout()
    save(fig, "03_global_measurement")

    fig, axes = plt.subplots(1, 3, figsize=(10.3, 3.6), sharey=True)
    palette = {"uniform": "#277e88", "untargeted": "#a55e32", "shared_adverse": "#776aa2"}
    for ax, allocation in zip(axes, ["recognition_only", "cost_only", "split"]):
        for (truth, K), d in comparisons[comparisons.allocation == allocation].groupby(
            ["truth", "prior_cost_ratio"]
        ):
            ax.plot(
                d.parameter_queries,
                d.resolved_gain,
                marker="o",
                linestyle="-" if K == 1.5 else "--",
                color=palette[truth],
                label=f"{truth}, K={K:g}",
                markersize=3,
            )
        ax.axhline(0, color="gray", linewidth=0.7)
        ax.set(
            title=allocation.replace("_", " "),
            xticks=[10, 25, 50],
            xlabel="Scalar parameter interval revelations",
        )
    axes[0].set_ylabel("Extra certified orders\n(targeted − random mean)")
    axes[1].legend(fontsize=6.4, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.47))
    fig.text(
        0.02,
        -0.07,
        "q intervals ±0.05; normalized c intervals ±0.1. Three random orders per setting.\nThese are hypothetical information units, not 10/25/50 human investigations; no confidence intervals.",
        fontsize=8,
    )
    fig.tight_layout()
    save(fig, "04_targeted_measurement")
    register = [
        (
            "01_targeting_concentration",
            "How much task support versus fixed-mean concentration is required?",
            "failure_concentration.csv;concentration_summary.csv",
        ),
        (
            "02_simultaneous_radius",
            "Can one common field reverse many orders?",
            "simultaneous_targeting_refined.csv;shared_radius_refinement_probes.csv",
        ),
        (
            "03_global_measurement",
            "Which hypothetical parameter restrictions resolve comparisons?",
            "global_measurement_steps.csv",
        ),
        (
            "04_targeted_measurement",
            "Do targeted interval revelations outperform random ones?",
            "measurement_strategy_comparison.csv",
        ),
    ]
    pd.DataFrame(register, columns=["figure", "question", "source_tables"]).to_csv(
        T / "figure_register.csv", index=False
    )

    targeting = f"""# Minimum targeting requirements: v4

All results are conditional on fixed recorded trajectories, the published source safety fraction and task-shared persistent recognition. The strict reversal target is a negative comparative margin exceeding 0.0001 (0.01 percentage points), not the earlier 1e-6 reporting cutoff. Distances, mean failure, support, HHI, alignment and cost–q covariance are separate quantities.

## Numerical recognition breakdowns

{md(primary_roots)}

These are all 136 primary-budget comparisons. Medians and maximum widths use only finite feasible upper bounds; counts retain nonreversible/censored cases. `distance_from_perfect` varies q in [1−epsilon,1] through epsilon=1. `heterogeneity_at_mean_075` holds attack-exposure mean q exactly .75 and varies L-infinity distance from uniform .75, intersecting [.5,1]. `attack_exposure_failure_mass` minimizes weighted average failure subject to q≥.5. These are numerical lower/upper brackets, not values fitted to human performance. Uniformity is a point reference; it is not the same construct as exchangeability of a random allocation law.

## Failure concentration is not alignment

{md(conc_summary)}

At the primary budget, the necessary support lower and feasible upper agree in {int(primary_conc.support_bounds_meet)} of {int(primary_conc.support_witness_pairs)} feasible comparisons; their median minimum support is {primary_conc.median_min_support:g} of 150 tasks. Across budgets the bounds meet in {headline["support_bounds_meet"]} of {headline["finite_support_witnesses"]} feasible cases. Counts above 150 in raw lower bounds indicate a certificate excluding a reversal within the support domain, not a literal requirement for an extra task.

HHI is analyzed under a **different condition**, unweighted task-mean failure fixed at .25. Its primary median bracket is {primary_conc.median_hhi_lower_relative_uniform:.5g}–{primary_conc.median_hhi_upper_relative_uniform:.5g} times uniform HHI. A field can therefore be only slightly more concentrated than uniform yet aligned with comparative monitor advantages. It is invalid to equate a small HHI departure with untargeted behavior. The lower HHI bound comes from a necessary-condition convex QP and its feasible dual; upper values are actual source-reversal witnesses. These become exact in certain linear cases but are not a general exact nonlinear optimizer.

The new `alignment_bounds.csv` combines necessary Pearson-alignment lower bounds with feasible correlations from the earlier fixed-marginal path family. Its q mean/variance and permutation blocks are held fixed; an unobserved, less-targeted field remains possible inside the bracket. Cost-only ratio brackets retain the original conservative envelope and finite-stratum search limits. Negative lower bounds and missing witnesses are never called exact breakdowns.

## Minimum cost–recognition dependence

{md(dep_summary)}

Rows count primary saved joint endpoints meeting the stricter target and the number that also admit a feasible q with near-zero centered cost–q covariance. Costs are fixed to each saved shared cost field; q varies in [.5,1]. The moment uses the 147 included honest/attack task matches. The unmatched diagnostic fixes the remaining three q values at .75. Zero covariance is not statistical independence. Constant-field correlations are undefined, and a positive fixed-cost minimum would not prove a positive minimum when costs can also change.

These results refute the claim that positive global cost–recognition covariance is necessary for all exhibited joint fragility. They do not estimate actual human dependence. A global scalar covariance can miss alignment with monitor disagreement. The full variable-cost joint dependence optimum remains bounded rather than solved sharply.

## One perturbation across all monitors

{md(common[["objective", "field", "reversals", "larger_gap_reversals", "cost_ratio"]])}

Every listed field is applied simultaneously to all 17 configurations with one common c and q. The best total-count field and best larger-gap field differ: do not combine their maxima. The 544-candidate pool establishes existence, not a global maximum. Larger-gap means original nominal advantage ≥.01. The complete field arrays, every monitor's safety, threshold and effort, all candidate counts and 3264 path fields are retained.

{md(radii[["simultaneous_reversals", "certified_radius_lower", "feasible_radius_upper"]])}

Joint radius D=max(||c−1||∞,4||q−.75||∞) is defined within C₂×Q_.5. Lower bounds count comparisons individually protected against the specified strict reversal throughout the radius ball. Upper bounds use an actual common field. The finer bisection is a supplementary numerical refinement of the original six-point grid, not a sharp optimization or preregistered result. The refinement was written before execution but not separately committed before that execution. Unknown upper bounds for 25/50 reversals do not prove that they are impossible. Nor does an endpoint path establish a globally minimum targeting level.

## Scope and stopping criterion

Recognition roots, support/HHI bounds and simultaneous common-field examples are informative under their specified sets. Exact general cost/joint optima are not established because recalibration, shared attainability and cross-moments introduce coupled/nonconvex structure. The retained bounds, witnesses and explicit gaps satisfy the feasibility stopping criterion; broadening the assumption space or running new agents is unnecessary. Nothing identifies real operator fragility or adaptive-deployment safety.
"""
    Path("docs/minimum_targeting_v4.md").write_text(targeting)
    measurement = f"""# Conditional measurement priorities: v4

## Verdict and unit

Targeted parameter revelations reduce outer-interval width more than the three seeded random controls in **{headline["targeted_width_better"]} of {headline["comparison_settings"]}** tested truth/prior/allocation/budget settings. They certify more orders than the random mean in {headline["targeted_resolved_better"]}, tie in {headline["targeted_resolved_ties"]}, and do worse in {headline["targeted_resolved_worse"]}. This supports a conditional case-selection principle, not a validated human study allocation or expected value of information.

The 10/25/50 budgets are **scalar case-parameter interval revelations**: one q known within ±.05, or one normalized honest-case cost known within ±.1. They are not that many human investigations. One binary human judgment cannot reveal a case's recognition probability to ±.05. Costs and recognition also concern different evidence/behaviors; their assumed equal query prices are information-unit bookkeeping, not measured human effort.

There are {len(states)} states and {len(intervals):,} pairwise outer intervals. The three truths are uniform c=1/q=.75, a seeded untargeted bounded field, and a selected common adverse K≤1.5 field. No truth is an empirical human estimate or probability distribution over human behavior. Priors K=1.5 and 2 both contain every truth; q remains in [.5,1]. The actual truth margins are checked inside every computed enclosure.

## Global parameter knowledge

{md(global_steps[["truth", "prior_cost_ratio", "label", "resolved", "unresolved", "mean_outer_width"]])}

Learning the normalized mean cost adds zero information because that mean is already one. This does not make average investigation time unimportant for deployment: absolute seconds would require an external absolute-time budget and a different budget-axis interpretation. A cost-ratio bound can help greatly when the truth is near uniform, and little when its ratio lies at the prior boundary. Mean q narrows intervals even when no additional sign is certified. A global q range helps only when it is narrower than the prior. Finite samples cannot establish a global range without further assumptions; these are best-case informational probes.

The dependence probe is explicitly conditional on the full cost field being known, and additionally conditions on matched-task mean q before its centered cross-moment. At the specified ±.025 moment precision it provides no additional certified orders in these scenarios. This is not a general finding that dependence measurements are useless. When both fields are unknown the moment is bilinear, and these calculations do not claim its sharp information value.

## Case selection at 50 scalar revelations

{md(top50)}

The matching random-control comparisons, all budgets and full interval results are in `measurement_strategy_comparison.csv` and `measurement_intervals.csv`. Targeting uses only nominal source-gradient disagreement for q and audit-allocation disagreement for c. It never uses the hidden hypothetical truth values. Queried sets are nested. Original and reverse orders are counted as certified only if the whole admissible set agrees; a feasible counterexample alone is not resolution. In these experiments no newly certified reversed order appears, even though the adverse truth reverses some orders. The remaining unresolved region is substantive, and conservative envelopes may contribute to it.

The best cost/q split varies by truth and prior. The file `hindsight_best_tested_allocation.csv` is a comparison of the three tested allocations, not a globally optimal policy. All priors, precisions and random seeds are explicit, with no deployment confidence intervals or inferred distribution of measurement outcomes.

## What is actually optimized

For a frozen linear contrast the sum of pairwise uncertainty widths is sum_g width_g*sum_pairs |h_pg|. With equal query prices and guaranteed residual width at most .1, choose the largest additive guaranteed width reductions. An exchange argument proves this ranking globally optimal for the **independent-box linear minimax width surrogate**. Exhaustive small subset tests verify it. Outcome-known surrogate selections give a best-case comparison, not an implementable design using unknown outcomes.

The nonlinear source fraction, ratio/mean coupling, actual human time and the number of resolved decisions are different objectives. No claim of global optimality for them is made. Equal weighting of all 136 comparisons is a declared reporting objective, not a measured deployment utility. Which monitor decision matters and the achievable precision/cost of an investigation must be specified before recommending an actual study allocation.

## Why this is not 50 human audits

{md(precision)}

The table gives conditional, optimistic independent-Bernoulli precision illustrations. A one-sided simultaneous 95% lower bound after one success in each of m cases is .05/m, below the assumed .5 floor. Even with all successes, establishing a .9 floor for 50 cases would require 66 independent judgments per case, not 50 judgments total. The Hoeffding column concerns an independently sampled mean; its conservative ±.025 guarantee is attained with 2952 observations. This is a sufficient bound, not a lower bound on necessary sample size or an optimal sample-size recommendation. Persistent within-attempt reviews are not fresh independent trials, and human/auditor heterogeneity could invalidate simple sampling assumptions.

## Practical conclusion

The highest-return conditional design is to measure case-level effort and recognition on tasks that distinguish monitors, while retaining random coverage and validating evidence conventions. The computations support this *under the declared parameter-precision model*. They do not establish that 10, 25 or 50 participants/audits can deliver those intervals, that the split is optimal, or that any parameter should universally be measured first. Mean-only and scalar-dependence summaries can leave substantial comparative ambiguity. A real study needs an explicit observation model, repeated judgments/measurement error, representative task selection and a time budget. No human outcomes, priors, participants or paid inference were generated here.
"""
    Path("docs/measurement_priorities_v4.md").write_text(measurement)
    combined = f"""# Verification, targeting and measurement: combined findings

All three analyses are complete as separate modules. They strengthen rigor and conditional guidance while narrowing claims of generic methodological invention or known real-world human effects.

1. **Fresh-context AI mathematical verification:** no invalidity found in the conservative recognition certificate. The reviewer derived independently before reading prior derivations, established necessary/sufficient equality conditions for its unpadded lower bound, and supplied interior/tie counterexamples to general exactness of the witness. {verification["exact_checks"]["cases"]:,} exact-rational configurations and {verification["exact_checks"]["vertices"]:,} vertices passed, plus 5000 interior and 500 production comparisons. Established fractional/robust optimization mathematics remains the appropriate framing. [Verification](verification_v4_review.md).
2. **Minimum targeting:** numerical recognition roots, support/HHI and alignment bounds are available. At the primary budget, all {int(primary_conc.support_witness_pairs)} feasible task-support brackets meet; this is an integer minimum within the stated q≥.5 model, not a generic exact nonlinear certificate. One common field reverses {int(best_all.reversals)} comparisons, including {int(best_all.larger_gap_reversals)} larger gaps. A different field reverses {int(best_large.reversals)}, including {int(best_large.larger_gap_reversals)} larger gaps. Zero covariance is compatible with many joint reversals, but is not independence. [Targeting report](minimum_targeting_v4.md).
3. **Conditional measurement priorities:** targeted interval revelations narrow widths more than the random mean in {headline["targeted_width_better"]}/{headline["comparison_settings"]} settings. This is not a result about {50} actual human audits. The tested strategy is exactly optimal only for a declared linear minimax width surrogate; actual nonlinear design/human effort remains unoptimized. [Measurement report](measurement_priorities_v4.md).

The new information is the separation of mathematical possibility, targeting requirements and achievable measurement precision. The current evidence supports an applied source-specific framework and useful diagnostics; it does not establish a new generic optimization theory or empirically calibrated human oversight model. Cost/joint minima and actual optimal human-study allocation remain bounded or unidentified. Independent human peer review is still outstanding. The previous technical note and all earlier result artifacts are unchanged; no full manuscript has been drafted.

Reproduce using `sh scripts/run_targeting_measurement_v4.sh` in the pinned environment. All tables, bounds, witnesses, hypothetical truths, query rankings and figure data are under `results/research_v1/targeting_measurement_v4/`. New benchmark trajectories, human investigations and paid services: zero.
"""
    Path("docs/targeting_measurement_v4_findings.md").write_text(combined)
    (ROOT / "README.md").write_text(
        "# Targeting and conditional measurement v4\n\nSee [combined findings](../../../../docs/targeting_measurement_v4_findings.md), [targeting](../../../../docs/minimum_targeting_v4.md) and [measurement priorities](../../../../docs/measurement_priorities_v4.md). All human values are hypothetical; scalar interval revelations are not human audits.\n"
    )
    print(json.dumps(headline, indent=2))


if __name__ == "__main__":
    main()
