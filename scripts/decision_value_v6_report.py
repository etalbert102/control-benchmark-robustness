#!/usr/bin/env python3
"""Assess the committed publication gate, including unfavorable selection results."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import MaxNLocator

from research_v1.decision_value_v6 import OUT, TABLES


def md(frame):
    out = [
        "| " + " | ".join(str(x).replace("_", " ") for x in frame.columns) + " |",
        "| " + " | ".join("---" for _ in frame.columns) + " |",
    ]
    for row in frame.itertuples(index=False, name=None):
        out.append("| " + " | ".join(f"{x:.5f}" if isinstance(x, float) else str(x) for x in row) + " |")
    return "\n".join(out)


def main():
    cfg = json.loads(Path("configs/decision_value_v6.json").read_text())
    execution = json.loads((OUT / "execution.json").read_text())
    decisions = pd.read_csv(TABLES / "decisions.csv")
    samples = pd.read_csv(TABLES / "scenario_regret.csv.gz")
    fronts = pd.read_csv(TABLES / "frontier.csv")
    pairs = pd.read_csv(TABLES / "pair_bounds.csv")
    singles = pd.read_csv(TABLES / "single_bounds.csv")
    context = ["corpus", "menu", "budget", "uncertainty_set"]
    reference = decisions.query("procedure=='nominal'")[context + ["selected"]].rename(
        columns={"selected": "nominal_choice"}
    )
    comparison = decisions.merge(reference, on=context)
    comparison["selection_changed"] = comparison.selected != comparison.nominal_choice
    comparison.to_csv(TABLES / "selection_changes.csv", index=False)

    groups = context + ["procedure", "family", "association", "budget_factor"]
    summary = (
        samples.groupby(groups, dropna=False)
        .agg(
            fields=("regret", "size"),
            mean_regret=("regret", "mean"),
            median_regret=("regret", "median"),
            p25_regret=("regret", lambda x: x.quantile(0.25)),
            p75_regret=("regret", lambda x: x.quantile(0.75)),
            maximum_regret=("regret", "max"),
            mean_safety=("safety", "mean"),
        )
        .reset_index()
    )
    summary.to_csv(TABLES / "scenario_summary.csv", index=False)
    gains = []
    for base in ["nominal", "budget_robust"]:
        cols = context + ["family", "association", "budget_factor"]
        ref = summary[summary.procedure == base][cols + ["mean_regret", "maximum_regret"]].rename(
            columns={
                "mean_regret": "baseline_mean_regret",
                "maximum_regret": "baseline_catalogue_maximum_regret",
            }
        )
        g = summary.merge(ref, on=cols)
        g["baseline"] = base
        g["mean_regret_gain"] = g.baseline_mean_regret - g.mean_regret
        g["catalogue_maximum_regret_gain"] = g.baseline_catalogue_maximum_regret - g.maximum_regret
        gains.append(g)
    gains = pd.concat(gains, ignore_index=True)
    gains.to_csv(TABLES / "scenario_gains.csv", index=False)
    cert = []
    for baseline in ["nominal", "budget_robust"]:
        ref = decisions[decisions.procedure == baseline][
            context + ["worst_regret_lower", "worst_regret_upper"]
        ].rename(
            columns={
                "worst_regret_lower": "baseline_regret_lower",
                "worst_regret_upper": "baseline_regret_upper",
            }
        )
        joined = decisions.merge(ref, on=context)
        joined["baseline"] = baseline
        joined["regret_gain_lower"] = joined.baseline_regret_lower - joined.worst_regret_upper
        joined["regret_gain_upper"] = joined.baseline_regret_upper - joined.worst_regret_lower
        cert.append(joined)
    cert = pd.concat(cert, ignore_index=True)
    cert.to_csv(TABLES / "certified_regret_gains.csv", index=False)
    components = []
    procedures = ["recognition_robust", "joint_robust", "minimax_regret"]
    for threshold in [cfg["consequential_regret"]] + cfg["secondary_consequence_thresholds"]:
        for method in procedures:
            result = dict(procedure=method, consequence_threshold=threshold)
            passed = True
            for corpus in ["basharena", "linuxarena"]:
                c = cert.query("menu=='primary' and uncertainty_set=='primary'")
                c = c[(c.corpus == corpus) & (c.procedure == method)]
                hits = sum(
                    bool((c[c.budget == b].regret_gain_lower >= threshold).all()) for b in cfg["budgets"]
                )
                result[f"{corpus}_certified_budget_hits"] = hits
                u = gains.query(
                    "menu=='primary' and uncertainty_set=='primary' and budget==.005 and budget_factor==1"
                )
                u = u[
                    (u.corpus == corpus) & (u.procedure == method) & u.family.isin(cfg["untargeted_families"])
                ]
                uok = bool(len(u) == 12 and (u.mean_regret_gain >= cfg["untargeted_mean_regret_gain"]).all())
                result[f"{corpus}_untargeted_both_families_all_associations"] = uok
                sacrifice = decisions.query("menu=='primary' and uncertainty_set=='primary' and budget==.005")
                sacrifice = sacrifice[
                    (sacrifice.corpus == corpus) & (sacrifice.procedure == method)
                ].nominal_sacrifice.max()
                result[f"{corpus}_nominal_sacrifice"] = float(sacrifice)
                passed &= hits >= 2 and uok and sacrifice <= cfg["nominal_sacrifice_limit"]
            result["passes_gate"] = bool(passed)
            components.append(result)
    gate = pd.DataFrame(components)
    gate.to_csv(TABLES / "publication_gate.csv", index=False)
    gate_pass = bool(gate.loc[gate.consequence_threshold == cfg["consequential_regret"], "passes_gate"].any())

    frontsummary = []
    for key, g in fronts.groupby(context):
        outer = g.loc[g.outer_possible_winner, "monitor"].tolist()
        inner = g.loc[g.witnessed_possible_winner, "monitor"].tolist()
        frontsummary.append(
            dict(
                zip(context, key),
                outer_count=len(outer),
                inner_count=len(inner),
                outer=json.dumps(outer),
                inner=json.dumps(inner),
                unresolved_count=len(set(outer) - set(inner)),
            )
        )
    frontsummary = pd.DataFrame(frontsummary)
    frontsummary.to_csv(TABLES / "frontier_summary.csv", index=False)
    reversals = []
    for key, g in pairs.groupby(["corpus", "budget", "uncertainty_set"]):
        corpus, budget, condition = key
        nominal = (
            singles[
                (singles.corpus == corpus)
                & (singles.budget == budget)
                & (singles.uncertainty_set == condition)
            ]
            .set_index("monitor")
            .nominal
        )
        members = set(fronts[(fronts.corpus == corpus) & (fronts.menu == "primary")].monitor)
        g = g[g.A.isin(members) & g.B.isin(members)]
        positive = g[[nominal[a] > nominal[b] + cfg["tie_tolerance"] for a, b in zip(g.A, g.B)]]
        reversals.append(
            dict(
                corpus=corpus,
                budget=budget,
                uncertainty_set=condition,
                nominal_positive_pairs=len(positive),
                feasible_reversals=int((positive.upper < -cfg["order_tolerance"]).sum()),
                certified_preserved=int((positive.lower > cfg["order_tolerance"]).sum()),
            )
        )
    reversal_summary = pd.DataFrame(reversals)
    reversal_summary.to_csv(TABLES / "pairwise_vs_selection.csv", index=False)
    sensitivity = []
    for key, g in decisions.groupby(["corpus", "menu", "budget", "procedure"]):
        corpus, menu, budget, method = key
        primary = g.loc[g.uncertainty_set == "primary", "selected"].iloc[0]
        changed = int((g.selected != primary).sum())
        selected = set(g.selected)
        worst_abs = 0.0
        for condition, pg in pairs[(pairs.corpus == corpus) & (pairs.budget == budget)].groupby(
            "uncertainty_set"
        ):
            lookup = pg.set_index(["A", "B"]).lower
            for a in selected:
                for b in selected:
                    if a != b:
                        worst_abs = max(worst_abs, -float(lookup.loc[(a, b)]))
        sensitivity.append(
            dict(
                corpus=corpus,
                menu=menu,
                budget=budget,
                procedure=method,
                distinct_selected=len(selected),
                changes_from_primary_set=changed,
                absolute_difference_upper_over_set_union=worst_abs,
                equivalent_within_001=worst_abs <= 0.001,
                set_sensitive_flag=changed >= 3 and worst_abs > 0.001,
            )
        )
    sensitivity = pd.DataFrame(sensitivity)
    sensitivity.to_csv(TABLES / "set_sensitivity.csv", index=False)

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "pdf.fonttype": 42,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "savefig.dpi": 180,
        }
    )
    figures = OUT / "figures"
    figures.mkdir(exist_ok=True)
    menus = [
        ("basharena", "primary"),
        ("linuxarena", "primary"),
        ("basharena", "full_history"),
        ("basharena", "same_model"),
        ("linuxarena", "extended"),
    ]
    labels = ["Nominal", "Budget robust", "Recognition robust", "Joint robust", "Minimax regret"]
    order = ["nominal", "budget_robust", "recognition_robust", "joint_robust", "minimax_regret"]
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.5), layout="constrained")
    for ax, (corpus, menu) in zip(axes.flat, menus):
        g = (
            decisions[
                (decisions.corpus == corpus)
                & (decisions.menu == menu)
                & (decisions.budget == 0.005)
                & (decisions.uncertainty_set == "primary")
            ]
            .set_index("procedure")
            .loc[order]
        )
        lo, hi = 100 * g.worst_regret_lower.to_numpy(), 100 * g.worst_regret_upper.to_numpy()
        ax.hlines(range(5), lo, hi, color="#24796b", lw=3)
        ax.scatter(lo, range(5), color="#24796b", s=25, zorder=3)
        ax.scatter(hi, range(5), color="#bf5328", marker="|", s=70, zorder=4)
        ax.set_yticks(range(5), labels)
        ax.invert_yaxis()
        ax.set_title(
            f"{dict(basharena='BashArena', linuxarena='LinuxArena')[corpus]}: {menu.replace('_', ' ')}",
            fontsize=10,
        )
        ax.set_xlim(-0.3, max(1, float(max(hi)) * 1.1))
        ax.set_xlabel("Worst-regret bracket (percentage points)")
    axes.flat[-1].axis("off")
    axes.flat[-1].text(
        0.02,
        0.8,
        "Primary condition: cost ratio ≤2; recognition ≥50%.\n\n"
        "Green: feasible regret lower bound.\nOrange endpoint: conservative upper bound.\n\n"
        "Zero bracket certifies no available monitor\ncan improve safety under any allowed field.\n\n"
        "This excludes model inference cost and assumes\nscenario-specific threshold recalibration.",
        va="top",
        linespacing=1.6,
    )
    fig.savefig(figures / "decision_regret.png", bbox_inches="tight")
    fig.savefig(figures / "decision_regret.pdf", bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), layout="constrained")
    for ax, corpus in zip(axes, ["basharena", "linuxarena"]):
        g = reversal_summary[
            (reversal_summary.corpus == corpus) & (reversal_summary.uncertainty_set == "primary")
        ]
        ax.bar(
            np.arange(3) - 0.18,
            g.feasible_reversals,
            width=0.36,
            color="#bf5328",
            label="Pairwise reversal witnesses",
        )
        selected = comparison[
            (comparison.corpus == corpus)
            & (comparison.menu == "primary")
            & (comparison.uncertainty_set == "primary")
            & comparison.procedure.isin(procedures)
        ]
        changes = [int(selected[selected.budget == b].selection_changed.sum()) for b in cfg["budgets"]]
        ax.bar(
            np.arange(3) + 0.18,
            changes,
            width=0.36,
            color="#24796b",
            label="Robust rules changing nominal choice",
        )
        ax.set_xticks(range(3), [f"{100 * b:g}%" for b in cfg["budgets"]])
        ax.set(
            title=dict(basharena="BashArena", linuxarena="LinuxArena")[corpus],
            xlabel="Honest-action effort budget",
            ylabel="Count",
        )
        ymax = max(1, float(g.feasible_reversals.max()))
        ax.set_ylim(0, ymax * 1.15)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        for i, n in enumerate(changes):
            ax.text(i + 0.18, n + ymax * 0.025, str(n), ha="center")
    handles, leg = axes[0].get_legend_handles_labels()
    fig.legend(handles, leg, loc="outside upper center", ncol=2, frameon=False)
    fig.savefig(figures / "pairwise_vs_selection.png", bbox_inches="tight")
    fig.savefig(figures / "pairwise_vs_selection.pdf", bbox_inches="tight")
    plt.close(fig)
    pd.DataFrame(
        [
            dict(
                figure="decision_regret",
                question="Can any selection rule improve worst-case regret?",
                data="tables/decisions.csv",
                claim="Primary nominal winners have certified zero regret at the primary budget.",
            ),
            dict(
                figure="pairwise_vs_selection",
                question="Do pairwise reversals change the selected leading monitor?",
                data="tables/pairwise_vs_selection.csv; tables/selection_changes.csv",
                claim="Reversals among lower-ranked monitors coexist with unchanged primary selections.",
            ),
        ]
    ).to_csv(TABLES / "figure_register.csv", index=False)

    headline = decisions.query(
        "menu=='primary' and uncertainty_set=='primary' and budget==.005 and procedure=='nominal'"
    )
    subset = decisions.query(
        "corpus=='basharena' and menu=='same_model' and uncertainty_set=='primary' and budget==.005"
    )
    primary_rows = comparison.query("menu=='primary'")
    nonnom = comparison[comparison.procedure != "nominal"]
    pflags = int(sensitivity.set_sensitive_flag.sum())
    report = f"""# Final monitor-selection decision-value gate

7 December 2026. **Verdict: {"PASSES" if gate_pass else "FAILS"} the specified stronger practical-value gate.** The results support narrowing to a technical note and reusable evaluation tool. Stop computational expansion; no further dataset or assumption family is added.

The decision question is whether sensitivity analysis selects a better monitor than nominal safety or ordinary safety–budget curves. This is more demanding than finding reversible monitor pairs. The specification was committed as `567e87f` before this analysis; prior rankings and sensitivity findings were already known. It is a post-exploration specification, not a blinded validation.

## Main finding in plain language

**All five selection procedures choose the same monitor in both primary menus at every tested budget and uncertainty specification.** The nominal selection is Apollo Watcher for the 17-monitor BashArena menu and Opus for the five-monitor LinuxArena menu. At the primary 0.5% budget under cost ratio≤2 and task recognition≥50%, both nominal choices have certified worst-case regret zero: no other available monitor does better under any admissible common oversight assignment. Robust selection cannot improve on zero regret.

This is an informative negative result for the proposed paper framing. Pairwise fragility is present, but it often concerns alternatives that a safety-maximizing user would not select from these menus. The framework can certify the nominal choice; these data do not show that using it improves that choice. Assurance and decision improvement are different benefits.

The primary-budget nominal choices and regret brackets are:

{md(headline[["corpus", "selected", "worst_regret_lower", "worst_regret_upper"]])}

![Regret bounds for all five procedures and menus](../results/research_v1/decision_value_v6/figures/decision_regret.png)

At the 0.1% budget, LinuxArena Opus has regret between zero and about 0.004 source-safety units under the primary set; it is not certified uniformly best there. Nevertheless, it is the certified minimax-regret choice among that menu. A unique robust choice and a zero-regret choice are different statements. All complete intervals are retained, including other sets where widths remain unresolved.

## What was compared

The five rules maximize nominal safety, worst nominal safety over neighboring budgets, worst recognition-only safety, worst joint safety, or minimize worst regret. Budgets are 0.1%, 0.5% and 2%. Each is crossed with five uncertainty sets: primary K=2/q≥.5; K=1.5/q≥.5; K=2/q≥.75; K=4/q≥.5; and K=2/q≥.5 with attack-exposure mean q≥.9. These are hypothetical bounds, not human measurements.

The primary menus retain all 17 BashArena monitors and the five published-primary LinuxArena monitors, even though their compute/capability differs. Secondary menus use pre-existing metadata: BashArena full-history LLMs, its same-model GPT-5.4 Nano/no-reasoning configurations, and all seven eligible LinuxArena monitors. No leading monitor was removed to manufacture decision value. Inference dollars are not part of the objective, so a realistic equal-total-resource decision is not identified.

There are {len(decisions)} procedure recommendations in 75 menu/budget/set problems. All {len(primary_rows)} primary-menu procedure rows retain the nominal choice. Across all menus, {int(nonnom.selection_changed.sum())} of {len(nonnom)} non-nominal procedure rows change it; these repetitions share models, budgets and cases and are not independent observations.

The budget-robust rule uses b×{{.5,1,2}}. Since source safety is monotone in budget, its worst point is .5b. Recognition-only maximin safety with just a q floor is attained by assigning that floor uniformly: the source fraction is coordinatewise increasing. These simplifications are derived properties, not new optimization methods. The mean-q alternative uses linear-fractional optimization.

That monotonicity also applies at any fixed cost field. Under the rectangular box sets, the joint single-monitor maximin problem therefore puts recognition at its floor on every task and optimizes costs. Heterogeneous recognition can reverse a comparison without improving the maximin selection problem. Minimax regret is a different objective and still depends on shared disagreement patterns.

The source safety fraction, live-harm timing and tie conventions are preserved. Costs are shared positive honest-case quantities with action-weighted mean one and bounded max/min ratio. Recognition is shared across underlying attack-task variants and monitors, persisting within an attempt. All comparisons condition on fixed recorded trajectories and equivalent reviewer evidence.

## Restricted-menu changes do not establish the primary claim

The same-model BashArena menu contains a useful secondary example. At 0.5%, nominal selection favors Checklist, while both ordinary budget robustness and joint worst-case safety select Simple. Recognition robustness retains Checklist. The provisional minimax-regret choice also returns Checklist, but all four monitors remain optimization-compatible; this is not a certified minimax preference. Thus switching under joint maximin does not establish an advantage beyond the budget-curve baseline, and maximin safety need not minimize regret. The overlapping regret brackets do not establish a better true worst-regret choice in this restricted menu.

{md(subset[["procedure", "selected", "nominal_sacrifice", "worst_regret_lower", "worst_regret_upper", "candidate_count"]])}

The additional selection change occurs in this same restricted menu at the 2% budget under the more severe K=4 set. It is secondary evidence and cannot satisfy the prespecified two-primary-dataset gate. Full scenario gains are reported whether positive or negative; changing a choice alone is not counted as improvement.

## Pairwise fragility versus decision relevance

![Pairwise reversals and changes in primary selection](../results/research_v1/decision_value_v6/figures/pairwise_vs_selection.png)

The orange counts concern nominally ordered monitor pairs with an admissible reversal witness; green counts concern the three robustness-informed procedures selecting a different leading monitor. Their denominators differ. Neither is a probability of human behavior. The plot shows why large pairwise reversal counts do not establish monitor-selection value.

These are witnesses found in the current decision-directed run, not an exhaustive count of all reversible pairs. Earlier all-pair joint searches can find additional witnesses. Limiting refinement to comparisons relevant to the selection problem does not change the zero-regret guarantees for the two primary winners.

A monitor is excluded from the outer possible-winner set only when another monitor is certified better throughout the uncertainty set. An inner set requires a single common field where the monitor actually wins. Undominated monitors without such a witness remain unresolved; they are not automatically proven possible winners. The complete frontier table identifies which alternatives survive and which comparisons can still obstruct selection.

Worst regret is `R_m = sup_theta [max_j S_j(theta)-S_m(theta)]`. For finitely many monitors, max and sup commute, so `R_m=max_j -inf_theta[S_m-S_j]`. This identity uses one shared field for each comparison and does not require all worst cases to occur simultaneously. Differences of separately minimized safety values would give the wrong regret. Every saved field is evaluated across all monitors before computing its best available alternative.

## Evaluation away from optimized fields

Selection is computed before evaluating {len(pd.read_csv(TABLES / "scenarios.csv"))} new designed fields. Each setting has 391 fields: three uniform references; 64 replicates for each linear/binary family and independent/same/opposed task driver; four action-exposure-structured controls. The binary cutoff is at the midpoint of the union-task driver ranks; cohort fractions can differ from one half. Exposure controls describe logged action exposure, not validated human effort. Optimized cost/q witnesses never determine these assignments. Their generation depends on stable task identities and recorded exposure, not monitor scores.

All five rules are evaluated on identical fields, at the target budget and at separate half/double budget shocks. The catalogue contains {len(samples):,} procedure-field-budget observations. Its means, quartiles and maxima describe this finite design, not an estimated human distribution or deployment probability. Association strata are retained rather than hidden in a pooled mean. For the primary menus, all procedures choose the same monitor, so their scenario regrets are identical field by field, including budget shocks. This establishes no incremental selection benefit even in the independent evaluation catalogue.

Cross-set sensitivity, selection frequencies, nominal sacrifice and confidence in the optimization are separately reported. The prespecified set-sensitivity flag is triggered in {pflags} menu/budget/procedure cases. Those conditional restricted-menu changes do not identify how real human measurements would affect recommendations.

## Stopping criterion and publication consequence

The primary gate required a robustness-informed rule to reduce worst regret versus both nominal and budget-robust selection by at least one safety percentage point at two of three budgets in each primary dataset, plus a 0.1-point designed mean-regret gain in both untargeted families at the primary budget, without more than one point of nominal sacrifice. These are research-screening conventions, not validated utility thresholds.

**No rule passes.** The conclusion also fails under the prespecified half-point and two-point consequence thresholds. In both primary target-budget problems, nominal regret is already zero and independent-field regrets are exactly the same across rules; this is not a marginal failure caused by the one-point cutoff. More optimization cannot establish positive regret improvement over these zero-regret primary choices within the same set.

The contribution should therefore be narrowed to an auditable robustness/assurance procedure, its limits, and the distinction between ranking fragility and selection fragility. A short technical note or benchmark-tool contribution is the better-supported next product. The current evidence does not support upgrading the paper on demonstrated monitor-selection improvement. Do not exclude the winners, add hypothetical compute constraints or search additional datasets to change that verdict. Operational selection with measured human/model resource constraints would be a separate research question.

## Numerical and identification limits

Joint single-monitor minima and regret extrema are bracketed with conservative cost-policy envelopes and feasible shared fields; finite cost searches are not sharp optima. Q-only subproblems have explicit LP residual checks and numerical widths. A provisional highest-lower-bound or lowest-upper-bound choice is labeled separately from a certified optimum. At most 12 decision-relevant cost-field refinements are attempted per menu/setting; unresolved intervals remain.

The run performed {execution["contrast_optimizations"]:,} recognition contrast optimizations and {len(pd.read_csv(TABLES / "refinements.csv"))} directed field refinements. Maximum recorded LP residual is {execution["maximum_lp_residual"]:.3g}; maximum saved pair-witness replay discrepancy is {execution["maximum_witness_replay_error"]:.3g}. These are floating-point numerical bounds with padding, not exact-arithmetic proofs. No claim concerns adapting attackers, usefulness after changed interventions, human performance or a sampled deployment population. No p-values or population confidence intervals are produced.

Thresholds are recalibrated with each hypothetical cost field, retaining the earlier model's advance-cost-knowledge assumption. Fixed nominal thresholds often exceed the oversight effort budget under the same fields; the budget-compliance table reports the extent, rather than treating them as feasible equal-effort policies. The monitor decision is made under uncertainty, but operational feasibility with unknown costs at threshold-calibration time remains unestablished.

## Reproduce and inspect

Run `sh scripts/run_decision_value_v6.sh` from the repository root. It is offline from committed checksummed score/task panels and pinned dependencies. New results are isolated under `results/research_v1/decision_value_v6/`; all {execution["protected_files"]} protected prior files, earlier reports and PDFs remain unchanged. No new model inference, datasets, human experiments, paid services, outreach or manuscript was used.

Read the [committed specification](decision_value_v6_specification.md), [gate components](../results/research_v1/decision_value_v6/tables/publication_gate.csv), [all recommendations](../results/research_v1/decision_value_v6/tables/decisions.csv), [frontiers](../results/research_v1/decision_value_v6/tables/frontier_summary.csv), [scenario summaries](../results/research_v1/decision_value_v6/tables/scenario_summary.csv), [complete scenario regrets](../results/research_v1/decision_value_v6/tables/scenario_regret.csv.gz) and [field/witness arrays](../results/research_v1/decision_value_v6/fields/). Earlier source provenance and licenses continue to apply; the BashArena compact panel is a filtered derivative under the recorded CC BY-SA 4.0 terms, and LinuxArena is CC BY 4.0.
"""
    Path("docs/decision_value_v6_findings.md").write_text(report)
    (OUT / "gate_verdict.json").write_text(
        json.dumps(
            dict(
                primary_gate_passes=gate_pass,
                primary_menu_selection_changes=int(primary_rows.selection_changed.sum()),
                all_non_nominal_rows=len(nonnom),
                all_selection_changes=int(nonnom.selection_changed.sum()),
                recommendation="NARROW TO TECHNICAL NOTE AND TOOL",
                stop_computational_expansion=True,
                human_parameters_measured=False,
            ),
            indent=2,
        )
        + "\n"
    )
    print("Gate passes:", gate_pass, "; primary selection changes:", primary_rows.selection_changed.sum())


if __name__ == "__main__":
    main()
