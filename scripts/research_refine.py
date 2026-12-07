#!/usr/bin/env python3
"""Exploratory refinement of two prespecified illustration pairs, not primary selection."""

from pathlib import Path

import pandas as pd

from research_v1.core import Monitor, board_data, cluster_ids, filtered
from research_v1.recognition import solve


def main():
    T = Path("results/research_v1/tables")
    pairs = pd.read_csv(T / "pairs.csv").set_index("pair")
    _, data = board_data()
    h, a = filtered(data)
    _, groups, _ = cluster_ids(h, a)
    rows = []
    for pair in ["b0.005_p135", "b0.005_p053"]:
        p = pairs.loc[pair]
        A = Monitor(p.A, h, a)
        B = Monitor(p.B, h, a)
        lo, hi = 0.0, 1.0
        for _ in range(16):
            mid = (lo + hi) / 2
            r = solve(A.catch(0.005), B.catch(0.005), A.y, groups, mid, tol=1e-9, max_nodes=8192, pad=1e-10)
            if r["lower"] > 0:
                lo = mid
            elif r["upper"] < 0:
                hi = mid
            else:
                break
        rows.append(
            dict(
                pair=pair,
                epsilon_lower=lo,
                epsilon_upper=hi,
                interpretation="exploratory refined global recognition breakdown bracket",
            )
        )
    pd.DataFrame(rows).to_csv(T / "recognition_refinement.csv", index=False)


if __name__ == "__main__":
    main()
