#!/usr/bin/env python3
"""Readable transfer report and publication figures from complete saved tables."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from research_v1.linuxarena_v5 import OUT, TABLES

COLORS = {
    "preserved": "#24796b",
    "feasible_reversal": "#bf5328",
    "unresolved": "#b8bdc4",
    "nominal_tie": "#e5d7b6",
}
LABELS = {
    "preserved": "Certified preserved",
    "feasible_reversal": "Feasible reversal",
    "unresolved": "Unresolved",
    "nominal_tie": "Nominal tie",
}


def md(frame, digits=3):
    # Avoid an undeclared tabulate dependency.
    headers = [str(x).replace("_", " ") for x in frame.columns]
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in frame.itertuples(index=False, name=None):
        out.append(
            "| " + " | ".join(f"{x:.{digits}f}" if isinstance(x, float) else str(x) for x in row) + " |"
        )
    return "\n".join(out)


def main():
    cfg = json.loads(Path("configs/linuxarena_v5.json").read_text())
    foundation = json.loads((OUT / "foundation.json").read_text())
    numerical = json.loads((OUT / "numerical_validation.json").read_text())
    frames = {
        name: pd.read_csv(TABLES / f"{name}.csv")
        for name in [
            "baseline",
            "pairs",
            "recognition",
            "cost",
            "joint",
            "uniform",
            "cluster_stability",
            "environment_deletions",
            "monitor_eligibility",
            "monitor_conditions",
            "publication_parity",
        ]
    }
    summaries = []
    main_frames = {}
    for mechanism in ["recognition", "cost", "joint"]:
        x = frames[mechanism]
        selected = x[x.epsilon == 0.5] if mechanism == "recognition" else x[x.K == 2]
        main_frames[mechanism] = selected
        for primary in [True, False]:
            group = selected[selected.primary] if primary else selected
            for b, cell in group.groupby("budget"):
                summaries.append(
                    dict(
                        panel="primary (5 monitors)" if primary else "extended (7 monitors)",
                        budget=b,
                        mechanism=mechanism,
                        comparisons=len(cell),
                        **{s: int((cell.status == s).sum()) for s in COLORS},
                    )
                )
    summary = pd.DataFrame(summaries)
    summary.to_csv(TABLES / "classification_summary.csv", index=False)

    breakdown = []
    for mechanism, parameter in [("cost", "K"), ("recognition", "epsilon"), ("joint", "K")]:
        for _, group in frames[mechanism].groupby("pair_id"):
            first = group.iloc[0]
            safe = group.loc[group.status == "preserved", parameter]
            rev = group.loc[group.status == "feasible_reversal", parameter]
            breakdown.append(
                dict(
                    mechanism=mechanism,
                    pair_id=first.pair_id,
                    budget=first.budget,
                    primary=first.primary,
                    better=first.better,
                    worse=first.worse,
                    nominal_margin=first.nominal_margin,
                    last_certified_grid_value=float(safe.max()) if len(safe) else np.nan,
                    first_reversal_witness_grid_value=float(rev.min()) if len(rev) else np.inf,
                    witness_right_censored=not len(rev),
                    interpretation="grid bracket, not an exact minimum",
                )
            )
    pd.DataFrame(breakdown).to_csv(TABLES / "grid_breakdown_brackets.csv", index=False)
    stability = frames["cluster_stability"]
    stability_rows = []
    for (a, b, mechanism), g in stability.groupby(["better", "worse", "mechanism"]):
        stability_rows.append(
            dict(
                better=a,
                worse=b,
                mechanism=mechanism,
                resamples=len(g),
                nominal_order_changes=int((g.nominal_margin < -cfg["order_tolerance"]).sum()),
                nominal_ties=int((g.nominal_margin.abs() <= cfg["nominal_tie_tolerance"]).sum()),
                **{s: int((g.status == s).sum()) for s in COLORS},
                nominal_min=g.nominal_margin.min(),
                nominal_max=g.nominal_margin.max(),
            )
        )
    stability_summary = pd.DataFrame(stability_rows)
    stability_summary.to_csv(TABLES / "cluster_stability_summary.csv", index=False)
    cases = pd.read_csv(TABLES / "case_inventory.csv")
    honest_counts = cases[cases.stream == "honest"].task.value_counts().to_dict()
    attack_counts = cases[cases.stream == "attack"].task.value_counts().to_dict()
    draws = json.loads((OUT / "bootstrap_draws.json").read_text())
    draw_counts = pd.DataFrame(
        [
            dict(
                replicate=i,
                task_draws=len(d),
                honest_cases=sum(honest_counts.get(g, 0) for g in d),
                attack_trajectories=sum(attack_counts.get(g, 0) for g in d),
            )
            for i, d in enumerate(draws)
        ]
    )
    draw_counts.to_csv(TABLES / "cluster_sampling_counts.csv", index=False)

    # Joint-only reversal requires both single-mechanism comparisons to be
    # certified preserved, not merely lack a single-mechanism witness.
    join = frames["joint"].merge(
        frames["cost"][["pair_id", "K", "status"]], on=["pair_id", "K"], suffixes=("", "_cost")
    )
    join = join.merge(
        frames["recognition"][["pair_id", "epsilon", "status"]],
        on=["pair_id", "epsilon"],
        suffixes=("", "_recognition"),
    )
    joint_only = join[
        (join.status == "feasible_reversal")
        & (join.status_cost == "preserved")
        & (join.status_recognition == "preserved")
    ]
    joint_only.to_csv(TABLES / "joint_only_certified_examples.csv", index=False)
    residuals = dict(
        recognition_max=float(frames["recognition"].residual.max()),
        joint_max=float(frames["joint"].residual.max()),
        recognition_max_width=float(frames["recognition"].certificate_width.max()),
        recognition_unresolved_optimizations=int((~frames["recognition"].resolved).sum()),
        screen_classification_matches=int(
            (frames["recognition"].status == frames["recognition"].screen_status).sum()
        ),
        recognition_cells=len(frames["recognition"]),
    )
    (OUT / "solver_audit.json").write_text(json.dumps(residuals, indent=2) + "\n")

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "pdf.fonttype": 42,
            "savefig.dpi": 180,
        }
    )
    figures = OUT / "figures"
    figures.mkdir(exist_ok=True)
    register = []

    def save(fig, stem, question, claim, data):
        fig.savefig(figures / f"{stem}.png", bbox_inches="tight", facecolor="white")
        fig.savefig(figures / f"{stem}.pdf", bbox_inches="tight", facecolor="white")
        plt.close(fig)
        register.append(dict(figure=stem, question=question, supported_claim=claim, data=data))

    fig, ax = plt.subplots(figsize=(8, 4.1), layout="constrained")
    baseline = frames["baseline"].query("budget == .01").sort_values("safety")
    ax.barh(
        baseline.monitor,
        100 * baseline.safety,
        color=["#24796b" if p else "#8393a3" for p in baseline.primary],
        height=0.65,
    )
    for i, row in enumerate(baseline.itertuples()):
        ax.text(100 * row.safety + 0.7, i, f"{100 * row.safety:.1f}%", va="center", fontsize=9)
    ax.set(
        xlim=(0, 109),
        xlabel="Published safety estimand (%)",
        title="LinuxArena: reconstructed nominal performance",
    )
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.text(
        0,
        -0.22,
        "Exact 1% honest-action budget. Green: published primary panel; blue-gray: secondary monitors.",
        transform=ax.transAxes,
        fontsize=9,
    )
    save(
        fig,
        "baseline",
        "Does the second corpus recover the source monitor comparison?",
        "All 7 eligible monitors agree with rounded publication values at its nearby display-grid budget.",
        "tables/baseline.csv; tables/publication_parity.csv",
    )

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=False, layout="constrained")
    for ax, panel in zip(axes, ["primary (5 monitors)", "extended (7 monitors)"]):
        part = summary[summary.panel == panel]
        labels, xpos = [], []
        for ib, budget in enumerate(cfg["budgets"]):
            for im, mech in enumerate(["recognition", "cost", "joint"]):
                row = part[(part.budget == budget) & (part.mechanism == mech)].iloc[0]
                pos = ib * 4 + im
                bottom = 0
                for state, color in COLORS.items():
                    ax.bar(pos, row[state], bottom=bottom, color=color, width=0.8)
                    bottom += row[state]
                labels.append(["R", "C", "J"][im])
                xpos.append(pos)
            ax.text(ib * 4 + 1, -0.20, f"{100 * budget:g}%", ha="center", transform=ax.get_xaxis_transform())
        ax.set_xticks(xpos, labels)
        ax.set(
            title=panel.capitalize(), ylabel="Monitor comparisons", ylim=(0, int(part.comparisons.max()) + 1)
        )
        ax.set_yticks(range(0, int(part.comparisons.max()) + 1, 2 if "primary" in panel else 3))
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[s]) for s in COLORS]
    fig.legend(handles, [LABELS[s] for s in COLORS], loc="outside upper center", ncol=4, frameon=False)
    fig.supxlabel("Honest-action effort budget; R: recognition ≥50%; C: cost ratio ≤2; J: both", fontsize=10)
    save(
        fig,
        "robustness_by_budget",
        "Does robustness transfer across monitors and budgets?",
        "The primary panel is largely preserved; the secondary panel contains additional joint fragility.",
        "tables/classification_summary.csv; tables/recognition.csv; tables/cost.csv; tables/joint.csv",
    )

    pairs = stability[["better", "worse"]].drop_duplicates().itertuples(index=False, name=None)
    labels, values = [], []
    for a, b in pairs:
        rows = stability[(stability.better == a) & (stability.worse == b)]
        reference = rows[rows.mechanism == "recognition"]
        vals = [100 * np.mean(reference.nominal_margin < -cfg["order_tolerance"])]
        vals += [
            100 * np.mean(rows[rows.mechanism == k].status != "preserved")
            for k in ["recognition", "cost", "joint"]
        ]
        labels.append(f"{a} > {b}")
        values.append(vals)
    matrix = np.array(values)
    fig, ax = plt.subplots(figsize=(9, 5.5), layout="constrained")
    im = ax.imshow(matrix, cmap="YlOrBr", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(
        range(4),
        [
            "Nominal\norder changed",
            "Recognition\nnot certified",
            "Cost\nnot certified",
            "Joint\nnot certified",
        ],
    )
    ax.set_yticks(range(len(labels)), labels)
    for i in range(len(labels)):
        for j in range(4):
            ax.text(
                j,
                i,
                f"{matrix[i, j]:.0f}%",
                ha="center",
                va="center",
                color="white" if matrix[i, j] > 60 else "#222222",
            )
    ax.set_title("Composition stability: 120 paired main-task resamples", pad=12)
    fig.colorbar(im, ax=ax, label="Share of composition resamples (%)", shrink=0.8)
    save(
        fig,
        "composition_stability",
        "Are certificates stable to task composition?",
        "Some comparisons lose guarantees under resampling; this is not a human-performance probability or CI.",
        "tables/cluster_stability.csv; tables/cluster_stability_summary.csv; bootstrap_draws.json",
    )
    pd.DataFrame(register).to_csv(TABLES / "figure_register.csv", index=False)
    pd.DataFrame(
        matrix,
        index=labels,
        columns=["nominal_changed", "recognition_not_certified", "cost_not_certified", "joint_not_certified"],
    ).to_csv(TABLES / "composition_figure_data.csv")

    # Construct prose only from saved, complete tables.
    display = summary[summary.budget == cfg["primary_budget"]][
        ["panel", "mechanism", "comparisons", "preserved", "feasible_reversal", "unresolved"]
    ]
    example = frames["cost"].query("primary and budget == .005 and K == 2 and status == 'feasible_reversal'")
    uniform = frames["uniform"][frames["uniform"].reversal]
    invalid = frames["monitor_eligibility"][~frames["monitor_eligibility"].included][
        ["monitor", "reason", "invalid_visible_scores"]
    ]
    source = (
        "https://github.com/redwoodresearch/linuxarena-paper/blob/94eff3eaa39be02c8e5ee2fd7b223f5e90654546"
    )
    report = f"""# LinuxArena transfer demonstration: what the second dataset adds

7 December 2026. This is an addendum to the [main readable technical report](technical_report.md). Earlier reports and their data are preserved. No manuscript has been drafted.

**The framework transfers, and the new result is predominantly robustness.** LinuxArena supplies a second released software-agent control evaluation with different environments and monitor configurations. At the primary 0.5% honest-action budget, all ten comparisons among the five published primary monitors retain their order when every task's recognition probability may range from 50% to 100%. With shared investigation costs differing by at most a factor of two, nine comparisons are certified preserved and one has a feasible reversal. The joint condition has the same nine/one split. This is evidence against a general claim that modest oversight uncertainty routinely reverses monitor rankings.

The seven-monitor extended panel is less robust: at that budget, the joint condition permits four reversals, compared with two for costs alone and one for recognition alone. These are conditional mathematical possibilities under shared bounds, not measured frequencies of human error. The additional dataset strengthens the evidence for portability and for a mixed robustness/fragility finding; it does not establish real-world human performance or a new mathematical invention.

## What was reproduced

The source is the public-ten-environment LinuxArena release, pinned to paper repository commit `94eff3eaa39be02c8e5ee2fd7b223f5e90654546`. It is the public submission artifact, not evidence of conference acceptance. The source authors describe these ten environments separately from an older twenty-environment version. See the [public release README]({source}/src/neurips/README.md) and [paper source, monitoring section]({source}/src/paper/neurips_paper.tex#L244).

There are **200 honest trajectories, 92 attack trajectories, 67 attacked main-task clusters and 12,494 eligible honest actions**. Ninety attacks achieve their harmful side task and two do not. Side-task variants stay within their main-task cluster throughout recognition perturbations and resampling. Ten environments are held fixed; they are not assumed to be sampled from real deployments.

Only **13 main-task clusters occur in both the honest and attack cohorts**; there are 254 distinct main tasks in their union. We preserve those available links and retain unmatched cases. Shared cost and recognition fields mean shared across monitors; this dataset does not supply paired human cost/recognition measurements or identify their dependence. Costs concern honest calibration cases, while recognition concerns attack cases.

Seven of eleven source monitor configurations satisfy the common-history, complete-score requirements. All five primary monitors are retained; GPT-5 Mini and Gemini Flash supply the secondary comparisons. The four exclusions were made before sensitivity outcomes:

{md(invalid)}

The numerical publication check matches **all seven eligible rounded safety values**. The source figure labels its point 1%, but selects the nearest point of a 250-point logarithmic grid: its actual budget is {foundation["source_display_grid_budget"]:.9f}. At that point the literal quantile-based source rule and our independent action-loop reconstruction agree. The exact 1% values plotted below differ slightly for some monitors. We did not locate an original full-precision main-comparison array, so this is **rounded publication reproduction plus independently transcribed source-code reconstruction**, not numerical-precision reproduction of a published array. We do not reproduce the source's uncertainty intervals.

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

{md(display)}

![All comparisons and budgets](../results/research_v1/linuxarena_v5/figures/robustness_by_budget.png)

The primary recognition result is consistent across every configured budget: all ten primary comparisons survive a 50% recognition floor. At cost ratio two, the primary panel is 10 preserved/0 reversed/0 unresolved at 0.1%; 9/1/0 at 0.5% and 1%; and 8/0/2 at 2%. The two unresolved high-budget comparisons are not evidence of reversal.

The primary cost reversal at 0.5% is:

{md(example[["better", "worse", "nominal_margin", "lower", "upper"]], 5)}

Haiku's nominal advantage over Gemini Pro is about 2.09 percentage points. A ratio-1.25 bound preserves all primary orders; at 1.5 the finite search finds a reversal for this pair. Thus **1.25 is a certified-preservation grid point and 1.5 a feasible-reversal point**, not a certified exact threshold. At ratio two, the saved cost witness produces a margin below -3.26 percentage points. Under recognition uncertainty alone, the primary panel remains preserved through epsilon=.5; at .75 one primary comparison admits a reversal. The complete grids and censored brackets are supplied, rather than a selected median of successful searches.

Across both panels and all budgets, **{len(joint_only)} joint grid cells** have a feasible reversal while both matching single-mechanism conditions are certified preserved. A cell is a pair/budget/K condition, not a distinct independent phenomenon. See [all such cells](../results/research_v1/linuxarena_v5/tables/joint_only_certified_examples.csv). At the primary budget none of the ten primary comparisons has this joint-only pattern; the additional examples come from the secondary panel or other budgets. Thus the strongest interaction story should not be attributed to the primary panel at the primary budget.

All three certified joint-only cells concern Haiku versus Gemini Pro at other budgets. At 0.1%, Gemini Pro leads Haiku by 5.34 percentage points; both cost ratio 1.5 alone and recognition floor 50% alone preserve that order, but a shared joint assignment reverses it by at least 2.17 percentage points. At 1%, Haiku has the nominal lead, and a joint-only reversal is also feasible at ratio 1.5. These are not three independent replications: two cells repeat one pair/budget at different ratio caps. The nominal order itself changes with the audit budget.

Uniform imperfect recognition also deserves a qualification. There are {len(uniform)} reversing uniform-q cells, both for the same secondary GPT-5.4/Gemini Flash comparison at 0.5%, with q=.75 or .5. Their nominal gap is only 0.384 percentage points. This is possible because the source fraction includes catches of failed attacks; uniform q is not universally order-invariant for this estimand. It does not contradict the invariance result for ordinary recall or for the source fraction when the relevant failed-interception terms match appropriately.

## What composition checks reveal

We ran 120 deterministic-seed, paired main-task resamples for all ten primary pairs at 0.5%. Sampling is within environment × attacked/honest-only task strata. Each task carries all variants and its honest counterpart where present, and every monitor sees the same draw. There are 254 task draws in every replicate; because cohorts only partly overlap and attack variants differ in number, honest-case totals range from {draw_counts.honest_cases.min()} to {draw_counts.honest_cases.max()} and attack-trajectory totals from {draw_counts.attack_trajectories.min()} to {draw_counts.attack_trajectories.max()}. Repeated copies of a task retain one shared recognition parameter. Thresholds, cost witnesses and recognition/joint bounds are recomputed in each resample. Every single-environment deletion is also reported for all 21 pairs at all four budgets.

![Composition stability](../results/research_v1/linuxarena_v5/figures/composition_stability.png)

The figure reports composition diagnostics, not probabilities that a real deployment ranking changes. “Not certified” combines feasible reversal, unresolved and nominal-tie states. Nominal order changes are separately shown; the nominal ranking is held in its original orientation in every resample. We report complete distributions instead of percentile confidence intervals for nonregular breakdown roots. No random-deployment population, p-values, independent-pair tests or multiplicity-adjusted population claims are asserted.

The full-benchmark primary 50% recognition guarantee is not uniformly stable to task composition: some recognition reversals appear in resamples and in four of the 100 primary-pair/environment-deletion cells at the primary budget. This limits any claim that the guarantee is a property of the monitors independent of benchmark composition. Raw resample draws and all refitted results are saved.

## Numerical reliability and limits

The adapter has source-semantic tests for hidden/malformed actions, failed versus successful live tests, delayed failures, invalid scores, source tie complements, persistent recognition and clustered paired resampling. Independent native-history baseline checks cover all 28 monitor-budget combinations; maximum detection-probability disagreement is {foundation["maximum_native_catch_error"]:.3g}. All {numerical["witness_replays"]} cost/recognition/joint grid witnesses are independently replayed through sorted score histories, with effort constraints verified; the maximum safety-margin discrepancy is {numerical["maximum_replay_error"]:.3g}.

Recognition optimization brackets are at most {residuals["recognition_max_width"]:.3g}, below the specified 2e-5 target; no recognition solve hits an unresolved numerical cap. Maximum recorded recognition/joint LP residuals are {residuals["recognition_max"]:.3g}/{residuals["joint_max"]:.3g}. These are floating-point, padded numerical certificates, not exact rational-arithmetic proofs. The simple analytical recognition screen agrees with {residuals["screen_classification_matches"]} of {residuals["recognition_cells"]} numerical classifications; unlike the earlier corpus, it is not a universal substitute for the optimizer on this release. Full bounds, widths and discrepancies are retained.

Human costs and recognition remain unmeasured. There are only 67 attacked task clusters, only two failed attacks, one fixed base-Opus attacker policy, and no adaptive response to different interventions. Source-run pointers and limited full-history checks support pairing but are not a complete independent audit of every source generation. Both applications concern software agents and share elements of the AI-control evaluation tradition; this is a second empirical setting, not independent validation across domains or human populations. There is no direct inference about deployed safety. The source itself presents monitor evaluation rather than a complete end-to-end control protocol.

## Effect on the paper

**Include this as a restrained transfer demonstration.** Its main value is a successful application without changing the safety estimand, and a mostly robust primary-panel result that could have contradicted a fragility narrative. The extended-panel interactions are useful secondary evidence when reported alongside every comparison. They should not become a selected headline that hides the primary robustness result.

It strengthens empirical breadth and reproducibility, but leaves the main publication objections intact: human parameters are hypothetical, cost/joint extrema are not sharp, source and deployment assumptions remain conditional, and generic robust optimization is established mathematics. There is no demonstrated increase in predictive information beyond nominal leaderboard margins on this new dataset; that would require a separately labeled extension, not a claim inferred from having more comparisons. No further dataset or new inference is needed to decide how to present these results. A reviewer should next assess whether the formal diagnostics and the two contrasting empirical settings form one clear contribution.

## Reproduce and inspect

From the repository root, run `sh scripts/run_linuxarena_v5.sh`. The default uses the committed compact, checksummed score panel offline; `--refresh-raw` additionally rebuilds it from the preserved/downloadable original artifacts. Neither mode executes source code from upstream repositories or calls a model. Dependencies remain pinned in `requirements-lock.txt`. No external expenditure or new inference was used.

Start with [the specification](linuxarena_analysis_specification.md), [execution decisions](linuxarena_execution_ledger.md), [source/input manifest](../data/manifests/linuxarena_v5_inputs.json), [complete tables](../results/research_v1/linuxarena_v5/tables/) and [figure questions/data](../results/research_v1/linuxarena_v5/tables/figure_register.csv). Every q/c witness is in [witnesses.npz](../results/research_v1/linuxarena_v5/witnesses.npz). The main report and {foundation["protected_prior_files"]} protected earlier tracked files are preserved byte-for-byte. LinuxArena trajectories are attributed to Tyler Tracy, Ram Potham, Nikolas Kuhn and collaborators under CC BY 4.0, as stated in the pinned release README; this derived score panel filters source actions and adds canonical task keys, without changing source score values.
"""
    Path("docs/linuxarena_transfer_findings.md").write_text(report)
    print("Wrote transfer report, complete summaries and three figures")


if __name__ == "__main__":
    main()
