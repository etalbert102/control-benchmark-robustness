#!/usr/bin/env python3
"""Analytical continuous-uniform recognition invariance on the source metric."""

from pathlib import Path

import pandas as pd

from research_v1.core import Monitor, board_data, filtered


def main():
    T = Path("results/research_v1/tables")
    _, data = board_data()
    h, a = filtered(data)
    pairs = pd.read_csv(T / "pairs.csv")
    names = sorted(set(pairs.A) | set(pairs.B))
    ms = {n: Monitor(n, h, a) for n in names}
    rows = []
    for p in pairs.itertuples():
        A, B = ms[p.A], ms[p.B]
        ca, cb = A.catch(p.budget), B.catch(p.budget)
        Y = A.y.sum()
        ta, tb = ca.sum(), cb.sum()
        fa = (ca * (1 - A.y)).sum()
        fb = (cb * (1 - A.y)).sum()
        intercept = Y * (ta - tb)
        slope = ta * fb - tb * fa
        crossing = -intercept / slope if slope else float("nan")
        rows.append(
            dict(
                pair=p.pair,
                budget=p.budget,
                sign_intercept=intercept,
                sign_slope=slope,
                ranking_preserved_every_uniform_q_in_0_1=bool(
                    intercept >= -1e-9 and intercept + slope >= -1e-9
                ),
                possible_crossing_in_0_1=float(crossing) if 0 < crossing < 1 else float("nan"),
                q0_is_always_tie=True,
            )
        )
    out = pd.DataFrame(rows)
    out.to_csv(T / "uniform_recognition_invariance.csv", index=False)
    print(
        "Continuous uniform recognition invariant pairs:",
        out.ranking_preserved_every_uniform_q_in_0_1.sum(),
        "/",
        len(out),
    )


if __name__ == "__main__":
    main()
