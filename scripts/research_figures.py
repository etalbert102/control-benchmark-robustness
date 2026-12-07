#!/usr/bin/env python3
"""Vector research figures; each plot's source table is retained verbatim."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch
from matplotlib.ticker import NullLocator

T = Path("results/research_v1/tables")
F = Path("results/research_v1/figures")
COLORS = ["#237B86", "#D4D8DE", "#BC5D31"]


def save(fig, name):
    fig.savefig(F / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(F / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    F.mkdir(exist_ok=True)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "pdf.fonttype": 42,
        }
    )
    nominal = pd.read_csv(T / "nominal.csv")
    pairs = pd.read_csv(T / "pairs.csv")
    cost = pd.read_csv(T / "cost.csv")
    rec = pd.read_csv(T / "recognition.csv")
    breaks = pd.read_csv(T / "breakdown_brackets.csv")
    primary = nominal.query("budget==.005").sort_values("safety", ascending=False)
    names = primary.monitor.tolist()
    labels = {n: f"M{i + 1:02d}" for i, n in enumerate(names)}
    pd.DataFrame([dict(alias=labels[n], monitor=n) for n in names]).to_csv(
        T / "figure_monitor_aliases.csv", index=False
    )
    fig, ax = plt.subplots(figsize=(8, 5.7))
    y = np.arange(len(primary))
    ax.scatter(primary.safety, y, color=COLORS[0], s=35)
    ax.set_yticks(y, [f"{labels[n]}  {n}" for n in names], fontsize=8)
    ax.invert_yaxis()
    ax.set(
        xlim=(0, 0.85),
        xlabel="Released stationary safety",
        title="Nominal leaderboard at 0.5% honest-action audit budget",
    )
    ax.grid(axis="x", alpha=0.2)
    fig.tight_layout()
    save(fig, "01_nominal_leaderboard")
    # Complete pairwise threshold *brackets*, with witness censoring explicit.
    ps = pairs.query("budget==.005").merge(breaks, on="pair")
    for mechanism in ["cost", "recognition"]:
        mat = np.full((17, 17), np.nan)
        annotations = {}
        for p in ps.itertuples():
            i, j = names.index(p.A), names.index(p.B)
            if mechanism == "cost":
                lo = p.cost_certified_through
                hi = p.cost_reversal_by
                v = hi if np.isfinite(hi) else 9.0
                txt = f"{lo:g}–{hi:g}" if np.isfinite(hi) else f"{lo:g}–?"
            else:
                lo = p.recognition_certified_through
                hi = p.recognition_elimination_by
                v = hi
                txt = f"{lo:g}–{hi:g}"
            mat[i, j] = v
            annotations[i, j] = txt
        fig, ax = plt.subplots(figsize=(10, 8.3))
        cmap = plt.get_cmap("cividis").copy()
        cmap.set_bad("white")
        im = ax.imshow(
            mat, cmap=cmap, vmin=1 if mechanism == "cost" else 0, vmax=9 if mechanism == "cost" else 1
        )
        for (i, j), txt in annotations.items():
            ax.text(
                j,
                i,
                txt,
                ha="center",
                va="center",
                fontsize=5.7,
                color="white" if mat[i, j] < (4 if mechanism == "cost" else 0.45) else "black",
            )
        ax.set_xticks(range(17), [labels[n] for n in names])
        ax.set_yticks(range(17), [labels[n] for n in names])
        ax.set(
            xlabel="Nominally lower monitor",
            ylabel="Nominally higher monitor",
            title=f"{mechanism.capitalize()} breakdown brackets at 0.5% audit budget",
        )
        fig.colorbar(
            im,
            ax=ax,
            shrink=0.7,
            label="Feasible witness K (9 = none through 8)"
            if mechanism == "cost"
            else "Elimination upper bound ε (1 includes all-zero recognition tie)",
        )
        fig.text(
            0.05,
            0.025,
            "Cells: certified-through lower bound – feasible upper bound.\nAliases: figure_monitor_aliases.csv. Each pair may use a different common field.",
            fontsize=8,
        )
        fig.subplots_adjust(bottom=0.13)
        save(fig, "02_cost_breakdown" if mechanism == "cost" else "03_recognition_breakdown")
    # All-budget classification table and primary-budget count curve.
    coverage = []
    for b in sorted(pairs.budget.unique()):
        pp = pairs[pairs.budget == b]
        for typ, df, col in [("cost", cost, "K"), ("recognition", rec, "epsilon")]:
            for value, z in df[df.budget == b].groupby(col):
                z = z.merge(pp[["pair", "nominal_margin", "substantive_nominal_margin"]], on="pair")
                rob = z.lower > 1e-6
                rev = z.upper < -1e-6
                coverage.append(
                    dict(
                        budget=b,
                        mechanism=typ,
                        parameter=value,
                        pairs=len(z),
                        robust=int(rob.sum()),
                        reversal=int(rev.sum()),
                        unresolved=int((~rob & ~rev).sum()),
                        larger_gap_reversals=int((rev & z.substantive_nominal_margin).sum()),
                        max_reversed_nominal_margin=float(z.loc[rev, "nominal_margin"].max())
                        if rev.any()
                        else 0,
                    )
                )
    coverage = pd.DataFrame(coverage)
    coverage.to_csv(T / "coverage_summary.csv", index=False)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    for typ, ax in zip(["cost", "recognition"], axes):
        x = coverage.query("budget==.005 and mechanism==@typ")
        xx = np.arange(len(x))
        bottom = np.zeros(len(x))
        for label, col in zip(["robust", "unresolved", "reversal"], COLORS):
            ax.bar(
                xx,
                x[label],
                bottom=bottom,
                color=col,
                label={
                    "robust": "Guaranteed preserved",
                    "unresolved": "Unresolved",
                    "reversal": "Feasible reversal",
                }[label],
            )
            bottom += x[label].to_numpy()
        ax.set_xticks(xx, [f"{v:g}" for v in x.parameter])
        ax.set(
            ylim=(0, 140),
            ylabel="Monitor pairs (out of 136)",
            xlabel="Maximum/minimum cost ratio K" if typ == "cost" else "Maximum task recognition loss ε",
            title="Shared investigation costs" if typ == "cost" else "Shared task recognition",
        )
    axes[1].legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.4, 1.3), ncol=3)
    fig.tight_layout()
    save(fig, "04_robustness_coverage")
    # Relations are descriptive. Censoring has an explicit marker.
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.5))
    axes[0].scatter(ps.nominal_margin, ps.cost_reversal_by.fillna(9), s=18, alpha=0.7, color=COLORS[2])
    axes[0].set(
        xlabel="Nominal safety advantage",
        ylabel="Cost reversal witness upper bound K",
        yticks=[1, 2, 3, 4, 8, 9],
        yticklabels=["1", "2", "3", "4", "8", "none ≤8"],
    )
    axes[1].scatter(ps.nominal_margin, ps.recognition_elimination_by, s=18, alpha=0.7, color=COLORS[0])
    axes[1].set(xlabel="Nominal safety advantage", ylabel="Recognition elimination upper bound ε")
    fig.tight_layout()
    save(fig, "05_margin_breakdown")
    joint = pd.read_csv(T / "joint_shared_q_frontiers.csv")
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.6))
    for (pair, g), ax in zip(joint.groupby("pair"), axes):
        for _, r in g.iterrows():
            cls = 2 if r.upper_witness < -1e-6 else 0 if r.lower_certificate > 1e-6 else 1
            ax.scatter(r.K, r.epsilon, c=COLORS[cls], s=65, marker="s", edgecolor="white", linewidth=0.6)
        row = g.iloc[0]
        ax.set(
            xscale="log",
            xticks=[1, 2, 4, 8],
            xticklabels=["1", "2", "4", "8"],
            xlabel="Shared investigation-cost ratio K",
            ylabel="Maximum task recognition loss ε",
            title=f"{labels[row.A]} versus {labels[row.B]} (0.5% budget)",
        )
        ax.xaxis.set_minor_locator(NullLocator())
    fig.legend(
        handles=[
            Patch(color=c, label=label)
            for c, label in zip(COLORS, ["Guaranteed preserved", "Unresolved", "Feasible reversal"])
        ],
        loc="upper center",
        ncol=3,
        fontsize=8,
    )
    fig.subplots_adjust(top=0.8, bottom=0.18, wspace=0.3)
    save(fig, "06_joint_grid")
    s = (
        pd.read_csv(T / "cluster_stability_summary.csv")
        .query("method=='bootstrap' and statistic=='nominal_margin'")
        .sort_values("median")
    )
    base = pairs.set_index("pair")
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    for k, row in enumerate(s.itertuples()):
        ax.plot([row.stability_q025, row.stability_q975], [k, k], color=COLORS[0], lw=2)
        ax.scatter(base.loc[row.pair, "nominal_margin"], k, color="black", s=20, zorder=3)
    ax.set_yticks(
        range(len(s)),
        [
            f"{r.pair.split('_')[-1]}: {labels[base.loc[r.pair, 'A']]} vs {labels[base.loc[r.pair, 'B']]}"
            for r in s.itertuples()
        ],
    )
    ax.axvline(0, color="gray", lw=0.7)
    ax.set(
        xlabel="Nominal safety margin; paired task resampling range",
        title="Selected cluster stability diagnostics (120 bootstrap draws)",
    )
    fig.text(
        0.18,
        0.015,
        "Segments: empirical 2.5–97.5% ranges, not confidence intervals. Dots: original corpus.",
        fontsize=8,
    )
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    save(fig, "07_cluster_stability")
    # Plot/data scientific-question register.
    register = [
        (
            "01_nominal_leaderboard",
            "What are the original comparisons?",
            "Nominal performance differs greatly; audit budget excludes model dollars.",
            "nominal.csv",
        ),
        (
            "02_cost_breakdown",
            "How tightly can cost breakdown be located?",
            "Many cost thresholds remain bracketed, not sharply identified.",
            "pairs.csv;breakdown_brackets.csv",
        ),
        (
            "03_recognition_breakdown",
            "How much bounded recognition loss eliminates nominal advantages?",
            "Different comparisons have different global grid brackets.",
            "pairs.csv;breakdown_brackets.csv",
        ),
        (
            "04_robustness_coverage",
            "Are conclusions broadly robust or fragile?",
            "Both guarantees and reversals occur; all136 pairs are counted.",
            "coverage_summary.csv",
        ),
        (
            "05_margin_breakdown",
            "Is fragility confined to negligible gaps?",
            "Descriptive relation; some larger nominal gaps admit reversals.",
            "pairs.csv;breakdown_brackets.csv",
        ),
        (
            "06_joint_grid",
            "How do the two uncertainties interact?",
            "Outer guarantees and witnesses leave an unresolved joint region.",
            "joint_shared_q_frontiers.csv",
        ),
        (
            "07_cluster_stability",
            "Are nominal orders stable to task composition?",
            "Small-gap and large-gap comparisons behave differently in resampling.",
            "cluster_stability_summary.csv;cluster_stability.csv",
        ),
    ]
    pd.DataFrame(
        register, columns=["figure", "scientific_question", "supported_claim", "source_tables"]
    ).to_csv(T / "figure_register.csv", index=False)


if __name__ == "__main__":
    main()
