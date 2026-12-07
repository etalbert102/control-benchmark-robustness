#!/usr/bin/env python3
"""Strengthen the conservative selected joint grid, retaining original bounds."""

import json
from pathlib import Path

import pandas as pd

from research_v1.core import Monitor, board_data, cluster_ids, filtered
from research_v1.joint import lower_certificate


def main():
    T = Path("results/research_v1/tables")
    cfg = json.loads(Path("configs/research_v1.json").read_text())
    _, data = board_data()
    h, a = filtered(data)
    _, groups, _ = cluster_ids(h, a)
    old = pd.read_csv(T / "joint_frontiers.csv")
    ms = {n: Monitor(n, h, a) for n in set(old.A) | set(old.B)}
    rows = []
    for row in old.to_dict("records"):
        A, B = ms[row["A"]], ms[row["B"]]
        K = row["K"]
        e = row["epsilon"]
        b = cfg["primary_budget"]
        plo = A.cost_interval(b, K)[2]
        phi = B.cost_interval(b, K)[3]
        r = lower_certificate(
            A.catch(plo),
            B.catch(phi),
            A.y,
            groups,
            e,
            tol=cfg["global_margin_tolerance"],
            max_nodes=cfg["global_max_nodes"],
        )
        row["lower_marginal_certificate"] = row["lower_certificate"]
        row["lower_certificate"] = max(row["lower_certificate"] - 1e-8, r["lower"])
        row["outer_optimization_width"] = r["upper"] - r["lower"]
        rows.append(row)
    pd.DataFrame(rows).to_csv(T / "joint_shared_q_frontiers.csv", index=False)


if __name__ == "__main__":
    main()
