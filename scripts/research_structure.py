#!/usr/bin/env python3
"""Descriptive structure and analytical reference cases; no causal/p-value claims."""

from pathlib import Path

import numpy as np
import pandas as pd

from research_v1.core import Monitor, board_data, cluster_ids, filtered


def main():
    T = Path("results/research_v1/tables")
    p = pd.read_csv(T / "pairs.csv")
    _, data = board_data()
    h, a = filtered(data)
    _, groups, _ = cluster_ids(h, a)
    names = sorted(set(p.A) | set(p.B))
    ms = {n: Monitor(n, h, a) for n in names}
    rows = []
    references = []
    for pair in p.itertuples():
        A, B = ms[pair.A], ms[pair.B]
        b = pair.budget
        va, vb = A.alerts(b), B.alerts(b)
        ca, cb = A.catch(b), B.catch(b)
        groupdiff = np.array([np.sum((ca - cb)[np.array(groups) == g]) for g in sorted(set(groups))]) / len(a)
        unscaled = np.array([np.sum(np.abs(ca - cb)[np.array(groups) == g]) for g in sorted(set(groups))])
        share = unscaled / unscaled.sum() if unscaled.sum() else unscaled
        ja, _ = A.rule(b)
        jb, _ = B.rule(b)
        same = (va > 0) & (vb > 0)
        union = (va > 0) | (vb > 0)
        rows.append(
            dict(
                pair=pair.pair,
                budget=b,
                honest_alert_case_overlap=float(same.sum() / max(union.sum(), 1)),
                honest_alert_count_l1=float(np.sum(np.abs(va - vb)) / A.N),
                A_boundary_action_fraction=float(A.mass[ja] / A.N),
                B_boundary_action_fraction=float(B.mass[jb] / B.N),
                max_boundary_action_fraction=float(max(A.mass[ja], B.mass[jb]) / A.N),
                A_attack_partial_catch_fraction=float(np.mean((ca > 0) & (ca < 1))),
                B_attack_partial_catch_fraction=float(np.mean((cb > 0) & (cb < 1))),
                A_unique_honest_scores=len(A.levels),
                B_unique_honest_scores=len(B.levels),
                disagreement_task_hhi=float(share @ share),
            )
        )
        for e in [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]:
            references.append(
                dict(
                    pair=pair.pair,
                    budget=b,
                    epsilon=e,
                    linear_recall_reference_margin=float(
                        groupdiff.sum() - e * np.maximum(groupdiff, 0).sum()
                    ),
                    original_nominal_orientation=pair.A + " > " + pair.B,
                    interpretation="distinct recall estimand; analytical reference only, never substituted for source safety",
                )
            )
    features = p.merge(pd.DataFrame(rows), on=["pair", "budget"])
    breaks = pd.read_csv(T / "breakdown_brackets.csv")
    features = features.merge(breaks, on="pair")
    features.to_csv(T / "structural_features.csv", index=False)
    ref = pd.DataFrame(references).merge(
        pd.read_csv(T / "recognition.csv")[["pair", "epsilon", "lower", "upper"]], on=["pair", "epsilon"]
    )
    ref.to_csv(T / "analytical_reference.csv", index=False)
    primary = features.query("budget==.005")
    rec = pd.read_csv(T / "recognition.csv").query("budget==.005 and epsilon==.5")
    cost = pd.read_csv(T / "cost.csv").query("budget==.005 and K==2")
    x = (
        primary.merge(rec[["pair", "lower", "upper"]], on="pair")
        .rename(columns={"lower": "recognition_lower", "upper": "recognition_upper"})
        .merge(cost[["pair", "lower", "upper"]], on="pair")
        .rename(columns={"lower": "cost_lower", "upper": "cost_upper"})
    )
    x["recognition_reversal"] = (x.recognition_upper < -1e-6).astype(int)
    x["cost_reversal"] = (x.cost_upper < -1e-6).astype(int)
    cols = [
        "nominal_margin",
        "fractional_overlap",
        "largest_task_disagreement_share",
        "honest_alert_case_overlap",
        "honest_alert_count_l1",
        "max_boundary_action_fraction",
        "disagreement_task_hhi",
        "recognition_reversal",
        "cost_reversal",
    ]
    corr = x[cols].corr(method="spearman")
    corr.to_csv(T / "descriptive_spearman.csv", index_label="feature")
    summaries = []
    for mech in ["cost", "recognition"]:
        for flag, g in x.groupby(f"{mech}_reversal"):
            row = dict(mechanism=mech, feasible_reversal=bool(flag), pairs=len(g))
            row.update({f"median_{col}": g[col].median() for col in cols[:-2]})
            summaries.append(row)
    pd.DataFrame(summaries).to_csv(T / "structural_group_summary.csv", index=False)
    print(
        "Source vs recall reference classification differences at primary epsilon .5:",
        int(
            (
                (ref.query("budget==.005 and epsilon==.5").linear_recall_reference_margin < -1e-6)
                != (ref.query("budget==.005 and epsilon==.5").upper < -1e-6)
            ).sum()
        ),
    )


if __name__ == "__main__":
    main()
