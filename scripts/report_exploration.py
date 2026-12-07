#!/usr/bin/env python3
"""Summarize the full exploratory grid; no effect-based selection of pairs."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path("results/research_v1/exploration_v2")
T = ROOT / "tables"
F = ROOT / "figures"
TOL = 1e-6


def markdown(df):
    def cell(v):
        return f"{v:.5g}" if isinstance(v, float) else str(v)

    return "\n".join(
        ["| " + " | ".join(map(str, df.columns)) + " |", "| " + " | ".join(["---"] * len(df.columns)) + " |"]
        + ["| " + " | ".join(map(cell, row)) + " |" for row in df.itertuples(index=False, name=None)]
    )


def save(fig, name):
    fig.savefig(F / f"{name}.png", dpi=180, bbox_inches="tight")
    fig.savefig(F / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def main():
    F.mkdir(exist_ok=True)
    plt.rcParams.update(
        {
            "font.size": 9,
            "font.family": "DejaVu Sans",
            "pdf.fonttype": 42,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )
    pairs = pd.read_csv("results/research_v1/tables/pairs.csv")
    joint = pd.read_csv(T / "joint_grid.csv").merge(pairs, on=["pair", "budget"], validate="many_to_one")
    costface = joint[joint.epsilon == 0][["pair", "K", "lower"]].rename(columns={"lower": "cost_only_lower"})
    recface = joint[joint.K == 1][["pair", "epsilon", "lower"]].rename(
        columns={"lower": "recognition_only_lower"}
    )
    joint = joint.merge(costface, on=["pair", "K"], validate="many_to_one").merge(
        recface, on=["pair", "epsilon"], validate="many_to_one"
    )
    joint["robust"] = (joint.lower > TOL) & ~joint.nominal_tie
    joint["reversal"] = (joint.upper < -TOL) & ~joint.nominal_tie
    joint["separately_robust"] = (joint.cost_only_lower > TOL) & (joint.recognition_only_lower > TOL)
    joint["joint_only_reversal"] = joint.reversal & joint.separately_robust
    joint["unresolved"] = ~joint.robust & ~joint.reversal
    joint.to_csv(T / "joint_classifications.csv", index=False)
    counts = (
        joint.groupby(["budget", "K", "epsilon"])
        .agg(
            pairs=("pair", "size"),
            robust=("robust", "sum"),
            reversal=("reversal", "sum"),
            unresolved=("unresolved", "sum"),
            separately_robust=("separately_robust", "sum"),
            joint_only_reversal=("joint_only_reversal", "sum"),
        )
        .reset_index()
    )
    counts.to_csv(T / "joint_summary.csv", index=False)
    subgroups = []
    for label, select in [
        ("all", np.ones(len(joint), bool)),
        ("same_model", joint.same_model),
        ("same_model_and_information", joint.same_model & joint.equal_monitor_information),
        ("nominal_margin_ge_001", joint.nominal_margin >= 0.01),
    ]:
        part = joint[select]
        summary = (
            part.groupby(["budget", "K", "epsilon"])[
                ["robust", "reversal", "unresolved", "joint_only_reversal"]
            ]
            .sum()
            .reset_index()
        )
        summary["subgroup"] = label
        summary["pairs"] = part.groupby(["budget", "K", "epsilon"]).size().values
        subgroups.append(summary)
    pd.concat(subgroups).to_csv(T / "joint_subgroups.csv", index=False)

    scenarios = pd.read_csv(T / "scenarios.csv")
    comparisons = pd.read_csv(T / "scenario_comparisons.csv").merge(
        pairs[["pair", "nominal_margin", "nominal_tie"]], on="pair", validate="many_to_one"
    )
    comparisons["reversed"] = (comparisons.margin < -TOL) & ~comparisons.nominal_tie
    comparisons["larger_gap_reversed"] = comparisons.reversed & (comparisons.nominal_margin >= 0.01)
    scenario_summary = (
        comparisons.groupby("scenario")
        .agg(
            pairs=("pair", "size"),
            reversals=("reversed", "sum"),
            larger_gap_reversals=("larger_gap_reversed", "sum"),
            median_margin=("margin", "median"),
        )
        .reset_index()
        .merge(scenarios, on="scenario", validate="one_to_one")
    )
    scenario_summary.to_csv(T / "scenario_summary.csv", index=False)
    policies = pd.read_csv(T / "policies.csv")
    policies["effort_ratio"] = policies.honest_effort / policies.budget
    effort = (
        policies.groupby(["family", "budget", "knowledge"])
        .effort_ratio.agg(["min", "median", "max"])
        .reset_index()
    )
    effort.to_csv(T / "calibration_effort_summary.csv", index=False)
    workload = pd.read_csv(T / "workload.csv").merge(
        policies[["policy_group", "monitor", "honest_effort", "family", "budget", "knowledge"]],
        on=["policy_group", "monitor"],
        validate="many_to_one",
    )
    workload["relative_to_honest_effort"] = workload.fixed_exposure_effort / workload.honest_effort
    worksummary = (
        workload.groupby(["family", "budget", "knowledge", "attack_action_prevalence"])
        .relative_to_honest_effort.agg(["min", "median", "max"])
        .reset_index()
    )
    worksummary.to_csv(T / "workload_summary.csv", index=False)
    composition = pd.read_csv(T / "composition.csv")
    comp_summary = (
        composition.groupby("composition")
        .agg(
            pairs=("pair", "size"),
            nominal_reversals=("nominal_margin", lambda x: int((x < -TOL).sum())),
            recognition_robust=("recognition_lower", lambda x: int((x > TOL).sum())),
            recognition_reversals=("recognition_upper", lambda x: int((x < -TOL).sum())),
        )
        .reset_index()
    )
    comp_summary.to_csv(T / "composition_summary.csv", index=False)

    primary = counts[counts.budget == 0.005]
    fig, axes = plt.subplots(1, 3, figsize=(10.4, 3.5))
    for ax, column, title in zip(
        axes,
        ["robust", "reversal", "joint_only_reversal"],
        ["Guaranteed preserved", "Feasible reversal", "Reversal despite separate guarantees"],
    ):
        grid = primary.pivot(index="epsilon", columns="K", values=column).sort_index(ascending=False)
        ax.imshow(
            grid,
            cmap="Blues",
            vmin=0,
            vmax=136 if column != "joint_only_reversal" else max(1, grid.max().max()),
        )
        for i in range(len(grid)):
            for j in range(len(grid.columns)):
                val = int(grid.iloc[i, j])
                ax.text(
                    j,
                    i,
                    str(val),
                    ha="center",
                    va="center",
                    color="white"
                    if val > (0.55 * (136 if column != "joint_only_reversal" else max(1, grid.max().max())))
                    else "black",
                )
        ax.set(
            xticks=range(len(grid.columns)),
            xticklabels=[f"{x:g}" for x in grid.columns],
            yticks=range(len(grid.index)),
            yticklabels=[f"{x:g}" for x in grid.index],
            xlabel="Cost ratio bound K",
            ylabel="Recognition loss bound ε",
            title=title,
        )
        ax.title.set_fontsize(9)
    fig.suptitle("Joint bounded-set results: all 136 pairs at 0.5% honest-effort budget", y=1.03)
    fig.text(
        0.04,
        -0.04,
        "Counts are conditional certificates/witnesses, not estimated human effects. Unresolved = 136 − preserved − reversal.",
        fontsize=8,
    )
    fig.tight_layout()
    save(fig, "01_joint_coverage")

    families = list(policies.family.drop_duplicates())
    fig, ax = plt.subplots(figsize=(9, 3.6))
    palette = ["#b25c2c", "#75869b", "#197d86"]
    ep = effort[effort.budget == 0.005]
    for k, knowledge in enumerate([0, 0.5, 1]):
        part = ep[ep.knowledge == knowledge].set_index("family").loc[families]
        x = np.arange(len(families)) + (k - 1) * 0.22
        ax.errorbar(
            x,
            part["median"],
            yerr=[part["median"] - part["min"], part["max"] - part["median"]],
            fmt="o",
            color=palette[k],
            capsize=3,
            label=f"Cost knowledge λ={knowledge:g}",
            markersize=4,
        )
    ax.axhline(1, color="black", linewidth=0.7)
    ax.set(
        xticks=range(len(families)),
        xticklabels=[x.replace("_", "\n") for x in families],
        ylabel="Realized honest effort / nominal budget",
        title="Fixed or estimated-cost thresholds generally spend different true effort",
    )
    ax.legend(fontsize=8, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.25))
    fig.text(
        0.02,
        -0.04,
        "Points: median; whiskers: full range over monitors and three stipulated fields (uniform has one). Not confidence intervals.",
        fontsize=8,
    )
    fig.tight_layout()
    save(fig, "02_calibration_effort")

    selected = scenario_summary[(scenario_summary.budget == 0.005) & (scenario_summary.epsilon == 0.5)]
    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.6), sharey=True)
    persistence_summary = []
    for ax, knowledge in zip(axes, [0, 0.5, 1]):
        frame = selected[selected.knowledge == knowledge]
        for association, color in [
            ("independent", "#75869b"),
            ("expensive_harder", "#b25c2c"),
            ("expensive_easier", "#197d86"),
        ]:
            part = (
                frame[frame.association == association]
                .groupby("rho")
                .reversals.agg(["min", "median", "max"])
                .reset_index()
            )
            ax.plot(
                part.rho,
                part["median"],
                "o-",
                label={
                    "independent": "Separate ranks",
                    "expensive_harder": "Expensive → harder",
                    "expensive_easier": "Expensive → easier",
                }[association],
                color=color,
            )
            ax.fill_between(part.rho, part["min"], part["max"], alpha=0.12, color=color)
            part["knowledge"] = knowledge
            part["association"] = association
            persistence_summary.append(part)
        ax.set(
            xlabel="Persistent-mode mixture probability ρ",
            title=f"Cost knowledge λ={knowledge:g}",
            xticks=[0, 0.5, 1],
        )
    axes[0].set_ylabel("Reversed original pairs (out of 136)")
    axes[1].legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, 1.29), ncol=3)
    fig.text(
        0.03,
        -0.04,
        "Lines: median; shading: full range across declared fields. Different effort across λ. All recognition fields are hypothetical.",
        fontsize=8,
    )
    fig.tight_layout()
    save(fig, "03_recognition_models")
    pd.concat(persistence_summary).to_csv(T / "persistence_figure_data.csv", index=False)

    leverage = primary[
        ((primary.K == 2) & (primary.epsilon == 0.5))
        | ((primary.K == 1.5) & (primary.epsilon == 0.5))
        | ((primary.K == 2) & (primary.epsilon == 0.25))
        | ((primary.K == 1.5) & (primary.epsilon == 0.25))
    ]
    leverage.to_csv(T / "assumption_leverage.csv", index=False)
    model_ranges = (
        selected.groupby(["knowledge", "association", "rho"])
        .reversals.agg(["min", "median", "max"])
        .reset_index()
    )
    model_ranges.to_csv(T / "recognition_model_summary.csv", index=False)
    chosen = primary[(primary.K.isin([1, 1.5, 2, 4])) & primary.epsilon.isin([0, 0.5])]
    count_joint = int(joint.joint_only_reversal.sum())
    unique_joint = joint[joint.joint_only_reversal].pair.nunique()
    jpoint = primary[(primary.K == 2) & (primary.epsilon == 0.5)].iloc[0]
    execution = json.loads((ROOT / "execution_manifest.json").read_text())
    headline = dict(
        joint_rows=len(joint),
        joint_only_reversal_cells=count_joint,
        joint_only_reversal_pair_budgets=unique_joint,
        primary_K2_e05={
            k: int(jpoint[k]) for k in ["robust", "reversal", "unresolved", "joint_only_reversal"]
        },
        common_field_scenarios=len(scenarios),
        scenario_pair_rows=len(comparisons),
        policy_rows=len(policies),
        composition_rows=len(composition),
        max_lp_residual=float(joint.max_lp_residual.max()),
        max_outer_optimization_width=float(joint.outer_optimization_width.max()),
        max_budget_error=float(joint.effort_error.max()),
        max_fixed_threshold_effort_ratio=float(policies[policies.knowledge == 0].effort_ratio.max()),
    )
    (ROOT / "summary.json").write_text(json.dumps(headline, indent=2) + "\n")
    joint_only_primary = joint[(joint.budget == 0.005) & joint.joint_only_reversal][
        ["pair", "K", "epsilon", "nominal_margin", "cost_only_lower", "recognition_only_lower", "upper"]
    ]
    joint[joint.joint_only_reversal].to_csv(T / "all_joint_only_reversals.csv", index=False)
    primary_scenarios = scenario_summary[scenario_summary.budget == 0.005]
    comp_with_base = composition.merge(
        pairs[["pair", "nominal_margin"]].rename(columns={"nominal_margin": "original_margin"}), on="pair"
    )
    max_composition_flipped_gap = comp_with_base.loc[
        comp_with_base.nominal_margin < -TOL, "original_margin"
    ].max()
    findings = f"""# Broader oversight exploration: findings

Exploratory extension v2, authorized 6 December 2026. Specification commit `0598113`; numerical execution commit `{execution["execution_commit"][:7]}`. The prior primary study and technical note are unchanged. This report describes a fixed benchmark under stipulated oversight models. It adds no human measurements, new trajectories or independent confirmation of mathematical proofs.

## What was run

All 408 original pair-budget comparisons received a 4×4 joint cost/recognition grid: **{len(joint):,} cells**. A separate monitor-independent catalogue covers **{len(scenarios):,} scenarios**, **{len(comparisons):,} paired comparisons** and **{len(policies):,} policies**. Eighteen composition scenarios cover **{len(composition):,} comparisons**. The catalogue uses six cost families, three seeds for nonuniform costs, three cost-knowledge conditions, three recognition couplings and three persistence modes where applicable. These scenario counts describe design coverage, not a frequency distribution over actual human behavior.

## Joint robustness

At budget 0.005, K≤2 and task q≥0.5, **{int(jpoint.robust)} comparisons have positive conservative guarantees, {int(jpoint.reversal)} have feasible reversals, and {int(jpoint.unresolved)} remain unresolved**. Across the full grid, {count_joint} cells spanning {unique_joint} distinct pair-budget comparisons admit a joint reversal despite positive separate certificates. This generalizes the question posed by the already-observed example across every pair; it is still conditional on the persistent-recognition and recalibrated-policy model.

{markdown(chosen[["budget", "K", "epsilon", "robust", "reversal", "unresolved", "joint_only_reversal"]])}

The joint-only criterion requires positive *cost-only* and *recognition-only* lower certificates at the same respective bounds, plus a negative feasible joint witness. It does not estimate an empirical correlation or a statistical interaction. Bounds may be conservative; the number of unrecognized joint reversals is unknown. A pair-specific field does not define a single global reordered leaderboard. Subgroup tables retain same-model/information flags.

Here are **all** primary-budget joint-only reversal cells, rather than a selected strongest example. Margins use the source safety scale (multiply by 100 for percentage points). The nominal margins include advantages well above the descriptive .01 cutoff; these particular joint results cannot all be explained as near-ties. The larger bounded sets can remove a separate certificate, so the joint-only count need not increase with K even when overall feasible reversals increase.

{markdown(joint_only_primary)}

## Calibration changes the resource comparison

{markdown(ep[["family", "knowledge", "min", "median", "max"]])}

Numbers above are realized honest effort divided by b; ranges are over configurations and declared fields, not confidence intervals. Lambda=0 fixes the original action-count threshold. Its perfect-recognition safety is unchanged by costs while its true effort changes. Lambda=1 recalibrates to true effort b in every unsaturated case. Lambda=.5 uses the explicitly stipulated interpolation between uniform and true costs; it is not an estimated human cost predictor. Comparing safety across these modes without displaying effort would confound resources and policy. Normalizing mean effort is also advance knowledge; this extension isolates allocation error, not unknown absolute seconds.

## Repeated recognition and cost coupling

{markdown(model_ranges)}

Rows show numbers of original pairwise orders reversed at the primary budget and epsilon=.5, with min/median/max over declared fields. Each independent-review, persistent and mixture calculation uses the same marginal q for a case. More independent recognition opportunities weakly improve each monitor's detection under this model, but need not preserve comparative rankings. The effect is partly mechanical: monitors flag different numbers of pre-harm actions. No evidence shows that repeat human reviews provide independent judgments or equivalent information. Expensive-harder/easier fields couple latent task ranks to costs and q; capped/concentrated costs create ties. Actual rank correlations are retained. These are constructed common-case hypotheses, not measurements of cost–difficulty dependence.

Across all primary-budget catalogue scenarios, reversal counts range from **{int(primary_scenarios.reversals.min())} to {int(primary_scenarios.reversals.max())}**, with a design-dependent median of {primary_scenarios.reversals.median():g}. At most {int(primary_scenarios.larger_gap_reversals.max())} larger-gap comparison reverses in any one scenario. Thus most original orders survive these particular untargeted finite fields, despite the much larger adversarial witness counts. This is evidence that field selection matters. It does not estimate typical human behavior: the fields, q profiles and catalogue weights are stipulated, and the catalogue includes different cost bounds up to 8 and unequal effort conditions. Its aggregate counts are not directly interchangeable with the K=2 adversarial table.

## Composition and action prevalence

{markdown(comp_summary)}

Composition weights preserve task linkage or explicitly tilt a side variant. The weighted source numerator and denominator are recomputed, as are honest thresholds. Recognition optimization retains shared main-task q. The equal-task scenario corrects differences in retained variant counts, not missing-outcome bias. Original direction is retained even if reweighting alone reverses it. These are finite-corpus composition diagnostics, not estimates of a deployment task distribution.

The largest original nominal margin reversed by any composition change alone is {max_composition_flipped_gap:.6g} (approximately {100 * max_composition_flipped_gap:.2f} percentage points). Composition affects several close comparisons here. These composition scenarios do not reproduce the largest joint oversight reversals.

The workload table reports four hypothetical attack **action** prevalences for every catalogue policy. It uses all recorded actions, including post-harm exposure, and charges repeated flags. Recognition and pre-harm detection are computed separately. No early termination, attacker adaptation, concurrent queue or usefulness outcome is identified. Sharing task costs from honest to attack cases is an explicit extra assumption. These workload numbers cannot be substituted into the published stationary safety fraction as though it identified a prevalence-dependent deployment model.

## Assumption leverage, not value of information

{markdown(leverage[["K", "epsilon", "robust", "reversal", "unresolved"]])}

Narrower sets can certify additional comparisons. This shows which *hypothetical restrictions* change conclusions; it is not the benefit of measuring an unknown field. Measurement could reveal nonuniform costs or imperfect recognition. A defensible measurement-priority claim requires knowing whether a feasible study could establish the relevant ratio/floor, its precision and which monitor decision matters. No expected value or universal recommendation to measure cost rather than recognition is warranted by counts alone.

## Unfavorable findings and identification limits

Broad computation does not supply human construct validation or generic methodological novelty. Near-ties, conservative cost bounds, targeted adversarial assignments, score ties and selected task composition remain alternative explanations. The full distributions and same-model/larger-gap subgroup tables are supplied rather than choosing a dramatic pair. The common-field catalogue tests a finite set of monitor-independent hypotheses and is not an optimizer: absence of a reversal certifies nothing beyond those exact fields. Conversely, separate/joint guarantees apply only to the bounded sets and evidence conventions actually defined.

The previous two-page note remains the latest shareable note; this longer exploratory report is not a manuscript or a replacement primary specification. No new literature-priority claim is made; the v1 application-only novelty review still governs. Recognition persistence, cross-prefix evidence equivalence, calibrated cost knowledge and source race stationarity remain unmeasured. Independent proof review and operationally useful constraint selection remain necessary before an archival submission.

## Reproduction and evidence

Run `scripts/run_exploration_v2.sh` after installing the pinned existing environment. Model inference and external expenditure are zero. The execution manifest records {execution["protected_files_unchanged"]} unchanged protected pre-existing files, with nominal safety error {execution["nominal_max_error"]:.3g}. Tables and retained q/latent task fields are under `results/research_v1/exploration_v2/`. Numerical LP maximum residual is {headline["max_lp_residual"]:.3g}; maximum outer-optimization bracket width is {headline["max_outer_optimization_width"]:.3g}. These widths concern the recognition subproblems, not tightness of the joint cost bounds. All figures have underlying CSV tables; no sampling confidence intervals are claimed.

Figures: `01_joint_coverage` asks how joint certificates/witnesses cover the complete grid; `02_calibration_effort` shows why knowledge modes are not equal-effort comparisons; `03_recognition_models` shows ranking sensitivity to persistence and coupling within the stipulated catalogue. See `figure_register.csv` for precise data sources and claim limits.
"""
    Path("docs/broad_exploration_findings.md").write_text(findings)
    (ROOT / "README.md").write_text(
        "# Broader exploration v2\n\nSee [findings](../../../../docs/broad_exploration_findings.md) and [frozen specification](../../../../docs/broad_exploration_plan.md).\n\nTables are complete fixed-benchmark scenario outputs, not human performance estimates. The previous technical note and all v1 scientific tables remain unchanged.\n"
    )
    register = [
        dict(
            figure="01_joint_coverage",
            question="Which joint comparisons are certified or reversed?",
            sources="joint_summary.csv;joint_classifications.csv",
            limitation="Bounds conservative; unresolved regions retained",
        ),
        dict(
            figure="02_calibration_effort",
            question="Do knowledge modes spend the same true effort?",
            sources="calibration_effort_summary.csv;policies.csv",
            limitation="Finite hypothetical fields; ranges are not CIs",
        ),
        dict(
            figure="03_recognition_models",
            question="Do rankings depend on repeated-review assumptions and coupling?",
            sources="persistence_figure_data.csv;scenario_summary.csv;scenarios.csv",
            limitation="Constructed models; effort differs across knowledge modes",
        ),
    ]
    pd.DataFrame(register).to_csv(T / "figure_register.csv", index=False)
    coverage = [
        (
            "investigation_cost",
            "joint_grid.csv;task_fields.csv",
            "bounded, concentrated, capped-tail fields",
            "unmeasured per-flag costs",
        ),
        (
            "recognition_effectiveness",
            "joint_grid.csv;scenarios.csv",
            "perfect, heterogeneous; v1 uniform reference",
            "unmeasured recognition and evidence equivalence",
        ),
        (
            "cost_recognition_dependence",
            "scenarios.csv;task_fields.csv",
            "separate ranks and two monotone couplings",
            "not an estimated correlation",
        ),
        (
            "recognition_persistence",
            "scenario_outcomes.csv",
            "persistent, independent review, 50/50 mixture",
            "not measured repeated judgments",
        ),
        (
            "audit_budget",
            "policies.csv;joint_grid.csv",
            "expected honest action count versus effort at three budgets",
            "no hard count or clock-time cap",
        ),
        (
            "threshold_calibration",
            "policies.csv",
            "fixed, interpolated-cost, true-cost",
            "known normalized mean; no learned estimator",
        ),
        (
            "attack_prevalence",
            "workload.csv",
            "four recorded-action prevalence scenarios",
            "accounting only, no new deployment safety estimand",
        ),
        (
            "task_composition",
            "composition.csv;composition_weights.csv",
            "18 weighted distributions with shared-q optimization",
            "uniform costs; no estimated population shift",
        ),
    ]
    pd.DataFrame(coverage, columns=["dimension", "source_tables", "computed_conditions", "limit"]).to_csv(
        T / "dimension_coverage.csv", index=False
    )
    print(json.dumps(headline, indent=2))


if __name__ == "__main__":
    main()
