#!/usr/bin/env python3
"""Complete structural evidence, including unfavorable model/targeting results."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path("results/research_v1/structural_v3")
T, F = ROOT / "tables", ROOT / "figures"
TOL = 1e-6


def md(frame):
    def cell(x):
        return f"{x:.5g}" if isinstance(x, float) else str(x)

    return "\n".join(
        ["| " + " | ".join(frame.columns) + " |", "| " + " | ".join(["---"] * len(frame.columns)) + " |"]
        + ["| " + " | ".join(map(cell, row)) + " |" for row in frame.itertuples(index=False, name=None)]
    )


def save(fig, name):
    fig.savefig(F / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(F / f"{name}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    F.mkdir(exist_ok=True)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "pdf.fonttype": 42,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )
    folds = pd.read_csv(T / "fold_metrics.csv")
    macro = (
        folds.groupby(["family", "scheme", "model", "setting", "scope"])
        .agg(
            folds=("fold", "size"),
            log_loss=("log_loss", "mean"),
            brier=("brier", "mean"),
            accuracy=("accuracy", "mean"),
            lower_mae=("lower_mae", "mean"),
            upper_mae=("upper_mae", "mean"),
        )
        .reset_index()
    )
    pooled = pd.read_csv(T / "prediction_metrics.csv")
    macro = macro.merge(
        pooled[["family", "scheme", "model", "setting", "scope", "lower_r2", "upper_r2"]],
        on=["family", "scheme", "model", "setting", "scope"],
        validate="one_to_one",
    ).rename(columns={"lower_r2": "pooled_lower_r2", "upper_r2": "pooled_upper_r2"})
    macro.to_csv(T / "cv_summary.csv", index=False)
    increments = []
    for reference, alternative in [
        ("A", "B"),
        ("B", "C"),
        ("A", "C"),
        ("A_flexible", "C"),
        ("C", "D_failed"),
    ]:
        a = folds[folds.model == reference]
        z = folds[folds.model == alternative]
        joint = a.merge(z, on=["family", "scheme", "setting", "scope", "fold"], suffixes=("_a", "_z"))
        joint["loss_gain"] = joint.log_loss_a - joint.log_loss_z
        for key, frame in joint.groupby(["family", "scheme", "setting", "scope"]):
            increments.append(
                dict(zip(["family", "scheme", "setting", "scope"], key))
                | dict(
                    reference=reference,
                    alternative=alternative,
                    folds=len(frame),
                    mean_loss_gain=frame.loss_gain.mean(),
                    median_loss_gain=frame.loss_gain.median(),
                    min_loss_gain=frame.loss_gain.min(),
                    max_loss_gain=frame.loss_gain.max(),
                    improved_folds=int((frame.loss_gain > 0).sum()),
                )
            )
    pd.DataFrame(increments).to_csv(T / "incremental_information.csv", index=False)
    coef = pd.read_csv(T / "coefficients.csv.gz")
    coefficients = (
        coef.groupby(["family", "scheme", "model", "setting", "component", "target", "feature"])
        .coefficient.agg(["mean", "median", "min", "max", lambda x: float((x > 0).mean())])
        .reset_index()
        .rename(columns={"<lambda_0>": "positive_fraction"})
    )
    coefficients.to_csv(T / "coefficient_summary.csv", index=False)
    screen = pd.read_csv(T / "analytic_recognition_screen.csv")
    screen["agreement"] = screen.global_label == screen.screen_label
    screen["recall_sign_difference"] = (screen.recall_reference < -TOL) != (screen.global_label == 1)
    screen_summary = (
        screen.groupby(["budget", "epsilon"])
        .agg(
            comparisons=("pair", "size"),
            matching_labels=("agreement", "sum"),
            preserved=("screen_label", lambda x: int((x == 0).sum())),
            reversed=("screen_label", lambda x: int((x == 1).sum())),
            unresolved=("screen_label", lambda x: int((x == 2).sum())),
            recall_sign_differences=("recall_sign_difference", "sum"),
        )
        .reset_index()
    )
    screen_summary.to_csv(T / "analytic_screen_summary.csv", index=False)

    endpoints = pd.read_csv(T / "alignment_endpoints.csv")
    old_joint = pd.read_csv("results/research_v1/exploration_v2/tables/joint_classifications.csv")
    alignment_rows, pair_rows, conditional_rows = [], [], []
    for regime in endpoints.regime.unique():
        frame = pd.read_csv(T / f"alignment_{regime}.csv").merge(
            endpoints[["pair", "regime", "endpoint_margin", "nominal_margin"]],
            on=["pair", "regime"],
            validate="many_to_one",
        )
        frame["reversed"] = frame.margin < -TOL
        flags = []
        if regime.startswith("joint_K"):
            K = float(regime.removeprefix("joint_K"))
            flags = old_joint[
                (old_joint.K == K) & (old_joint.epsilon == 0.5) & old_joint.joint_only_reversal
            ].pair.tolist()
        subsets = {
            "all": np.ones(len(frame), bool),
            "endpoint_reversed": frame.endpoint_margin < -TOL,
            "endpoint_reversed_small_gap": (frame.endpoint_margin < -TOL) & (frame.nominal_margin < 0.01),
            "endpoint_reversed_larger_gap": (frame.endpoint_margin < -TOL) & (frame.nominal_margin >= 0.01),
            "joint_only": frame.pair.isin(flags),
        }
        for subgroup, mask in subsets.items():
            selected = frame[mask]
            for (budget, kind, fraction), part in selected.groupby(
                ["budget", "kind", "fraction"], dropna=False
            ):
                alignment_rows.append(
                    dict(
                        regime=regime,
                        subgroup=subgroup,
                        budget=budget,
                        kind=kind,
                        fraction=fraction,
                        pair_count=part.pair.nunique(),
                        cells=len(part),
                        reversed_cells=int(part.reversed.sum()),
                        reversal_fraction=float(part.reversed.mean()),
                        median_q_alignment=part.q_alignment.median(),
                        median_cost_alignment=part.cost_alignment.median(),
                        median_cost_changed_fraction=part.cost_changed_fraction.median(),
                        median_q_changed_fraction=part.q_changed_fraction.median(),
                        median_q_necessary=part.q_necessary_correlation.median(),
                    )
                )
        for (pair, kind), part in frame.groupby(["pair", "kind"]):
            for fraction, values in part.groupby("fraction", dropna=False):
                pair_rows.append(
                    dict(
                        regime=regime,
                        pair=pair,
                        kind=kind,
                        fraction=fraction,
                        budget=values.budget.iloc[0],
                        reversal_fraction=float(values.reversed.mean()),
                        endpoint_margin=values.endpoint_margin.iloc[0],
                        nominal_margin=values.nominal_margin.iloc[0],
                    )
                )
        # One endpoint row per pair avoids pretending the 32 identical endpoints are independent.
        end = frame[(frame.kind == "restoration_path") & (frame.fraction == 1)].drop_duplicates("pair")
        for (b, large), part in end[end.endpoint_margin < -TOL].groupby(
            ["budget", end.nominal_margin >= 0.01]
        ):
            conditional_rows.append(
                dict(
                    regime=regime,
                    budget=b,
                    larger_gap=large,
                    pairs=len(part),
                    min_necessary=part.q_necessary_correlation.min(),
                    median_necessary=part.q_necessary_correlation.median(),
                    max_necessary=part.q_necessary_correlation.max(),
                    median_endpoint_q_alignment=part.q_alignment.median(),
                )
            )
    alignment = pd.DataFrame(alignment_rows)
    alignment.to_csv(T / "alignment_summary.csv", index=False)
    pd.DataFrame(pair_rows).to_csv(T / "alignment_pair_summary.csv", index=False)
    pd.DataFrame(conditional_rows).to_csv(T / "alignment_correlation_requirements.csv", index=False)

    main_cv = macro.query('setting=="main" and scope=="primary_condition"')
    fig, axes = plt.subplots(1, 3, figsize=(10.1, 3.7))
    for ax, family in zip(axes, ["cost", "recognition", "joint"]):
        for scheme, marker, names in [
            ("monitor", "o", ["A", "A_flexible", "B", "C", "D_failed"]),
            ("both_endpoints", "s", ["A", "C"]),
            ("family", "^", ["A", "C"]),
        ]:
            sub = (
                main_cv[(main_cv.family == family) & (main_cv.scheme == scheme)].set_index("model").loc[names]
            )
            positions = [["A", "A_flexible", "B", "C", "D_failed"].index(n) for n in names]
            ax.plot(
                positions,
                sub.log_loss,
                marker=marker,
                label=scheme.replace("_", " "),
                linewidth=1,
                alpha=0.85,
            )
        ax.set(
            xticks=range(5),
            xticklabels=["A", "A-flex", "B", "C", "D-fail"],
            ylabel="Mean held-out log loss (lower is better)",
            title=family.capitalize(),
        )
        ax.grid(axis="y", alpha=0.15)
    axes[1].legend(ncol=3, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, 1.29))
    fig.text(
        0.02,
        -0.025,
        "Primary sensitivity conditions; all three budgets. Star/family folds averaged equally.\nNo confidence intervals or independent-edge inference.",
        fontsize=8,
    )
    fig.tight_layout()
    save(fig, "01_predictive_increment")

    features = pd.read_csv(T / "nominal_features.csv")
    primary = screen.query("budget==.005 and epsilon==.5").merge(
        features, on=["pair", "budget"], suffixes=("", "_feature")
    )
    counter = pd.read_csv(T / "all_margin_counterexamples.csv")
    selected_examples = (
        counter[counter.inverted]
        .sort_values(["margin_gap", "reversed_pair", "preserved_pair"], ascending=[False, True, True])
        .drop_duplicates(["family", "budget"])
    )
    selected_examples.to_csv(T / "selected_margin_examples.csv", index=False)
    example = (
        counter.query('family=="recognition" and budget==.005 and inverted')
        .sort_values(["margin_gap", "reversed_pair", "preserved_pair"], ascending=[False, True, True])
        .iloc[0]
    )
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.9))
    zoom = primary[primary.nominal_margin <= 0.1]
    dots = axes[0].scatter(
        100 * zoom.nominal_margin,
        100 * zoom.global_upper,
        c=zoom.positive_source_gradient,
        cmap="viridis",
        s=22,
    )
    axes[0].axhline(0, color="black", linewidth=0.7)
    for prefix, offset in [("reversed", (15, -30)), ("preserved", (15, 25))]:
        row = primary[primary.pair == example[f"{prefix}_pair"]].iloc[0]
        axes[0].annotate(
            row.pair.split("_")[-1],
            (100 * row.nominal_margin, 100 * row.global_upper),
            xytext=offset,
            textcoords="offset points",
            fontsize=8,
            arrowprops=dict(arrowstyle="->", linewidth=0.6),
        )
    axes[0].set(
        xlabel="Nominal safety advantage (percentage points)",
        ylabel="Optimized recognition margin (percentage points)",
        title="Recognition robustness: nominal gap ≤10pp",
    )
    fig.colorbar(dots, ax=axes[0], shrink=0.8, label="Positive source-gradient mass")
    axes[1].scatter(100 * primary.global_upper, 100 * primary.lower, s=20, color="#247e87")
    lim = [min(100 * primary.global_upper.min(), 100 * primary.lower.min()), 100 * primary.global_upper.max()]
    axes[1].plot(lim, lim, color="gray", linewidth=0.7)
    axes[1].set(
        xlabel="Global numerical optimum upper (percentage points)",
        ylabel="Cheap source lower certificate (percentage points)",
        title="Analytical screen preserves the classifications",
    )
    fig.text(
        0.02,
        -0.035,
        "0.5% budget, persistent task q≥0.5. Left: zoom ≤10pp; right: all 136 pairs.\nThe inversion follows the committed largest-gap rule; margins retain the source safety metric.",
        fontsize=8,
    )
    fig.tight_layout()
    save(fig, "02_source_structure")

    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.9), sharey=True)
    for ax, subgroup, title in zip(
        axes,
        ["endpoint_reversed_small_gap", "endpoint_reversed_larger_gap"],
        ["Nominal gap <1 percentage point", "Nominal gap ≥1 percentage point"],
    ):
        for regime, color in zip(
            ["recognition", "cost", "joint_K1.5", "joint_K2"], ["#247e87", "#aa5e32", "#7e73a4", "#394d67"]
        ):
            part = alignment[
                (alignment.budget == 0.005)
                & (alignment.subgroup == subgroup)
                & (alignment.kind == "restoration_path")
                & (alignment.regime == regime)
            ]
            n = int(part.pair_count.iloc[0])
            ax.plot(
                part.fraction,
                100 * part.reversal_fraction,
                "o-",
                color=color,
                label=f"{regime} (n={n})",
                markersize=4,
            )
        ax.set(
            xlabel="Fraction of target slots deliberately restored",
            title=title,
            xticks=[0, 0.25, 0.5, 0.75, 1],
            ylim=(-2, 103),
        )
        ax.legend(fontsize=7, loc="upper left")
    axes[0].set_ylabel("Reversed pair–path cells (%)")
    fig.text(
        0.02,
        -0.04,
        "0.5% budget; q≥0.5, cost K=2, joint K=1.5/2. Reversed saved endpoints only; 32 blocked paths each.\nMarginals fixed. Restoration fractions are not human probabilities or minimal targeting.",
        fontsize=8,
    )
    fig.tight_layout()
    save(fig, "03_alignment_paths")

    joint_only = alignment.query('budget==.005 and subgroup=="joint_only" and kind=="restoration_path"')
    fig, ax = plt.subplots(figsize=(6.9, 3.5))
    for regime, part in joint_only.groupby("regime"):
        ax.plot(
            part.fraction,
            100 * part.reversal_fraction,
            "o-",
            label=f"{regime}; {int(part.pair_count.iloc[0])} comparisons",
        )
    ax.set(
        xlabel="Fraction of target slots deliberately restored",
        ylabel="Reversed pair–path cells (%)",
        title="Joint-only witnesses need substantial restoration in these paths",
        xticks=[0, 0.25, 0.5, 0.75, 1],
        ylim=(-2, 103),
    )
    ax.legend(fontsize=8)
    fig.text(
        0.02,
        -0.045,
        "q≥0.5, 0.5% budget. This path family cannot rule out other less-targeted joint witnesses.\nNo human plausibility threshold is estimated.",
        fontsize=8,
    )
    fig.tight_layout()
    save(fig, "04_joint_only_alignment")

    register = [
        (
            "01_predictive_increment",
            "Does structure improve held-out predictions?",
            "cv_summary.csv;fold_metrics.csv",
            "Gains not consistent against flexible A and stricter folds",
        ),
        (
            "02_source_structure",
            "What information does a nominal mean omit?",
            "nominal_features.csv;analytic_recognition_screen.csv;selected_margin_examples.csv",
            "Source-gradient mass gives a conditional certificate; no human calibration",
        ),
        (
            "03_alignment_paths",
            "Do fixed-marginal allocations need targeting?",
            "alignment_summary.csv",
            "Finite blocked paths; larger-gap reversals less common at random starts",
        ),
        (
            "04_joint_only_alignment",
            "How targeted are the previously central interactions?",
            "alignment_summary.csv",
            "Endpoint family, not a minimum-targeting proof",
        ),
    ]
    pd.DataFrame(register, columns=["figure", "question", "source_tables", "claim_limit"]).to_csv(
        T / "figure_register.csv", index=False
    )
    main_table = main_cv[(main_cv.scheme == "monitor") & main_cv.model.isin(["A", "A_flexible", "B", "C"])][
        ["family", "model", "log_loss", "accuracy", "pooled_lower_r2", "pooled_upper_r2"]
    ]
    cold_table = main_cv[(main_cv.scheme != "monitor") & main_cv.model.isin(["A", "C"])][
        ["family", "scheme", "model", "log_loss", "accuracy"]
    ]
    paths = alignment.query(
        'budget==.005 and subgroup=="endpoint_reversed_larger_gap" and kind=="restoration_path"'
    )
    joint_only_table = joint_only[
        ["regime", "fraction", "pair_count", "reversed_cells", "cells", "reversal_fraction"]
    ]
    comparison_counts = pd.read_csv(T / "margin_comparison_counts.csv")
    brackets = pd.read_csv(T / "censored_breakdown_summary.csv")
    primary_path = paths.pivot(index="fraction", columns="regime", values="reversal_fraction").reset_index()
    requirements = pd.read_csv(T / "alignment_correlation_requirements.csv").query(
        'budget==.005 and regime=="recognition"'
    )
    headline = dict(
        specification_commit="9f8e06e",
        pair_budgets=len(features),
        model_grid_rows=11832,
        recognition_screen_cells=len(screen),
        screen_matches=int(screen.agreement.sum()),
        screen_preserved=int((screen.screen_label == 0).sum()),
        screen_reversed=int((screen.screen_label == 1).sum()),
        screen_unresolved=int((screen.screen_label == 2).sum()),
        recall_sign_differences=int(screen.recall_sign_difference.sum()),
        primary_recognition_matched_disjoint=int(
            comparison_counts.query('family=="recognition" and budget==.005').matched_disjoint.iloc[0]
        ),
        alignment_cells=264384,
        evidence_scope="fixed corpus, unmeasured human parameters, descriptive out-of-fold prediction",
    )
    (ROOT / "summary.json").write_text(json.dumps(headline, indent=2) + "\n")
    findings = f"""# Structural explanation of comparative fragility

## Verdict

**The stronger predictive claim is not established.** Nominal margin already carries much of the information in the reported robustness bounds, and the proposed structural-feature layers do not consistently improve classification against a flexible nominal baseline or stricter configuration/model-family holdouts. Robustness nevertheless contains information absent from a scalar margin: certified counterexamples to margin monotonicity exist, and a cheap source-specific analytical diagnostic reproduces all saved recognition classifications. The defensible contribution is a conditional structural explanation and practical certificate, not a broadly validated fragility predictor.

Controlled allocation results also qualify the earlier worst-case narrative. Larger-gap and joint-only reversals are much less common in the tested block-random and input-footprint controls than at saved targeted endpoints. Some occur under partial restoration; many require substantial restoration in this path family. No result estimates human plausibility or globally minimum targeting.

This post-exploration specification was committed as `9f8e06e` before new features/fits. All 501 pre-existing protected files, including the broader exploration and the two-page technical note, are preserved. No new LLM inference, external spend or human observations. See `structural_analysis_derivations.md` for proofs and precise limits, and `structural_analysis_specification.md` for the frozen design.

## 1. Does nominal performance explain robustness?

Seventeen related configurations produce 408 pair-budget observations, not 408 independent monitor comparisons. The feature models train on all {headline["model_grid_rows"]:,} cost/recognition/joint grid cells, with common sensitivity-condition controls and pair-budget weights totaling one. Validation removes every incident edge of a held configuration at every budget and condition. No random edge split is used. The main table shows primary operating conditions (cost K=2, recognition epsilon=.5, joint K=2/epsilon=.5) across all three budgets.

{md(main_table)}

Log loss and accuracy above are macro-averages over 17 held-monitor folds. R² values pool explicitly averaged out-of-fold predictions, rather than averaging unstable three-point/fold R² values. A uses margin and budget; A-flex adds margin² and margin×log budget; B adds detection overlap/concentration/dispersion; C adds honest allocation divergence and threshold-local response. Every model has the same condition controls. Lower/upper targets are reported numerical bounds, not sharp unidentified cost/joint extrema.

C improves some continuous-bound predictions, including joint lower margins, but the main classification gains are small or absent. Flexible A has lower log loss than C for all three families in the primary monitor-holdout analysis. Adding structure is therefore not established as a reliable general prediction improvement. The supplementary failed-metric feature has some favorable results, but lacks the same extended validation; it is not promoted as a confirmed predictor. All coefficients, fold results and two shrinkage checks are retained, including deterioration.

{md(cold_table)}

Holding both endpoints out tests their mutual edge using only the other 15 configurations. Model-family holdouts group variants sharing a base model; these configurations are not independent foundation-model samples. Macro family folds give equal weight to held families, which differs from pooling rows from unequal-sized stars. The added structure does not improve primary log loss in these stricter A/C comparisons. The same task corpus is used throughout: none of these scores is a new-task/deployment validation or supports rowwise significance testing.

## 2. Breakdown thresholds are only bracketed

{md(brackets)}

Only nonoverlapping interval pairs contribute to concordance. Nominal margins order most such intervals correctly; many pairs remain incomparable because intervals overlap or cost witnesses are right-censored. Median widths above use finite observed grid brackets, not imputed infinite thresholds. The complete grid-prediction losses are supplied rather than regressing first-witness ratios as exact minima. These artifacts do not identify the variance or exact predictability of latent sharp cost/joint breakdown points. Likewise, predicting “unresolved” partly predicts the conservativeness of the current bound/search machinery, not a human behavioral state.

## 3. Nominal margins are not sufficient statistics

{md(comparison_counts)}

Matching uses a .005 nominal-margin caliper; inversions require the reversed comparison to have at least .01 more nominal advantage than a certified preserved one. Counts concern pairs of comparisons, often sharing monitors, not independent observations. At the primary budget, recognition has {headline["primary_recognition_matched_disjoint"]} preserved/reversed matches involving four distinct monitors despite closely matched nominal margins.

The deterministic largest-inversion example at the primary budget compares reversed pair `{example.reversed_pair}` (nominal advantage {100 * example.reversed_nominal_margin:.2f} percentage points; feasible margin {100 * example.reversed_upper:.2f}) with preserved pair `{example.preserved_pair}` (nominal advantage {100 * example.preserved_nominal_margin:.2f}; lower certificate {100 * example.preserved_lower:.2f}). Both use the same task-shared q≥.5 set and original source metric. Model capabilities/information need not match, and different pairs can use different feasible fields. Full names and structural statistics appear in `selected_margin_examples.csv`; this is not a simultaneously attainable reordered leaderboard.

The exact all-success formula is Delta−epsilon*P, where P is positive **task-aggregated** detection advantage. Two comparisons with the same nominal Delta can have different opposing detection mass and therefore different robustness. Concentration HHI alone has no independent role once Delta and P are fixed under this box constraint. The statistical feature hypotheses must respect that algebra rather than interpreting every correlation as a mechanism.

## 4. A cheap source-metric diagnostic

At perfect recognition, compute each monitor's task gradient g_mg=a_mg/D_m−T_m*f_mg/D_m², including failed-attempt catches. With h=g_A−g_B, a conservative lower margin is M0−epsilon*sum positive(h)−R_A. A feasible upper witness evaluates q=1−epsilon*1{{h>0}} in the exact published source fraction. The remainder R_A is derived and tested; no optimizer or estimated human quantity enters this screen.

Across all {len(screen):,} saved recognition cells, it matches **{int(screen.agreement.sum()):,} classifications**: {headline["screen_preserved"]} positive guarantees, {headline["screen_reversed"]} feasible reversals and {headline["screen_unresolved"]} unresolved cells. This is agreement with the numerical optimizer on this corpus, not equality of every optimum or human-validation accuracy. The median numerical screen width is {(screen.upper - screen.lower).median():.3g}; the maximum is {(screen.upper - screen.lower).max():.3g}. Failed-interception mass controls the remainder. If neither monitor intercepts failed attempts the diagnostic is exact.

The simple recall-reference sign differs from source classification in {headline["recall_sign_differences"]} of {len(screen)} cells; the exception is a tiny-margin case. Thus part of the recognition contribution is an established weighted-detection comparison applied faithfully to the source metric, not new generic robustness mathematics. The source fraction is retained throughout. `analytic_screen_summary.csv` shows all budgets and epsilon values, including null and endpoint conditions.

## 5. Controlled alignment explains part of the discrepancy

The previous untargeted catalogue differed in mean q, cost family, knowledge and persistence; its count difference could not be attributed to alignment alone. The present {headline["alignment_cells"]:,} cells instead permute each saved endpoint's fixed difficulty marginals. Cost permutations stay within exact honest-action-count blocks, preserving case and exposure-weighted cost distributions and their normalization. Recognition permutations stay within retained-variant-count task blocks, preserving task and attack-exposure mean q. Costs and recognition remain shared across monitors.

The following table conditions on reversed saved endpoints with original margins at least .01, at the primary budget. Entries are fractions of the 32 finite pair-path cells reversed at each restoration fraction.

{md(primary_path)}

Lambda=0 is a **block-random allocation**, not unconditional independence; between-block structure remains. Lambda=1 exactly restores the saved field. Lambda is deliberately restored slots, not the fraction of difficulty labels changed, a correlation or a proven minimum. The paths can be nonmonotone. Cost/joint endpoints are feasible finite-search witnesses, not sharp global optima. Input-footprint structured controls sort the same marginals by logged input character count; they rarely reverse larger gaps, but do not validate or refute any actual human difficulty model.

For recognition-only reversed endpoints, source-gradient algebra gives a necessary Pearson correlation between recognition failure r and comparative gradient h, conditional on the fixed q distribution:

Corr(r,h) > [M0+tau−R_A−mean(r)*sum(h)]/[G*sd(r)*sd(h)].

{md(requirements)}

These are conditional numerical bounds, not estimates of plausible human dependence. In the larger-gap recognition subgroup the median necessary correlation is substantially higher than for smaller gaps. Actual source outcomes are computed rather than substituting a linear approximation. For joint paths gradients and requirements change with the recalibrated cost policy.

The most consequential qualification concerns the earlier **joint-only** findings (both separate lower certificates positive):

{md(joint_only_table)}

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
"""
    Path("docs/structural_analysis_findings.md").write_text(findings)
    (ROOT / "README.md").write_text(
        "# Structural analysis v3\n\nStart with [findings](../../../../docs/structural_analysis_findings.md), [derivations](../../../../docs/structural_analysis_derivations.md) and [specification](../../../../docs/structural_analysis_specification.md).\n\nRaw CSV/gzip tables give every fitted prediction and controlled allocation. Human parameters remain unmeasured. Original primary results, broad exploration and technical note are unchanged.\n"
    )
    print(json.dumps(headline, indent=2))


if __name__ == "__main__":
    main()
