#!/usr/bin/env python3
"""Prespecified restricted-set diagnostics; all pair/field results retained."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from research_v1.core import Monitor, board_data, cluster_ids, filtered, normalize_cost


def main():
    T = Path("results/research_v1/tables")
    cfg = json.loads(Path("configs/research_v1.json").read_text())
    b = cfg["primary_budget"]
    _, data = board_data()
    h, a = filtered(data)
    _, groups, _ = cluster_ids(h, a)
    names = sorted(set.union(*(set(t["monitors"]) for t in h + a)))
    ms = {n: Monitor(n, h, a) for n in names}
    pairs = pd.read_csv(T / "pairs.csv").query("budget==@b")
    rows = []
    failed = []
    for p in pairs.itertuples():
        A, B = ms[p.A], ms[p.B]
        ca, cb = A.catch(b), B.catch(b)
        y = A.y
        Y = y.sum()
        fa = np.sum(ca * (1 - y))
        fb = np.sum(cb * (1 - y))
        # Exact linear optimization when failed attempts remain perfectly recognizable.
        coefficient = np.array(
            [
                np.sum((ca / (Y + fa) - cb / (Y + fb)) * y * (np.array(groups) == g))
                for g in sorted(set(groups))
            ]
        )
        constant = fa / (Y + fa) - fb / (Y + fb)
        failed.append(
            dict(
                pair=p.pair,
                epsilon=0.5,
                lower=float(constant + np.where(coefficient > 0, 0.5 * coefficient, coefficient).sum()),
                interpretation="only successful attempts lose recognition; failed attempts q=1; alternative model",
            )
        )
        strata = (A.alerts(b) > 0).astype(int) + 2 * (B.alerts(b) > 0)
        for K in cfg["cost_ratios"]:
            for cap in [0.1, 0.25, 0.5, 1.0]:
                best = float("inf")
                bestmask = None
                for mask in range(16):
                    c = normalize_cost(np.where(((mask >> strata) & 1) > 0, K, 1.0), A.n)
                    fraction = float(A.n[c > 1 + 1e-8].sum() / A.N)
                    if fraction > cap + 1e-10:
                        continue
                    margin = A.safety(b, c) - B.safety(b, c)
                    if margin < best:
                        best = margin
                        bestmask = mask
                rows.append(
                    dict(
                        pair=p.pair,
                        K=K,
                        max_expensive_action_fraction=cap,
                        witness_margin=best,
                        witness_mask=bestmask,
                        interpretation="restricted feasible witness family, not a global optimum",
                    )
                )
    pd.DataFrame(rows).to_csv(T / "restricted_cost_witnesses.csv", index=False)
    pd.DataFrame(failed).to_csv(T / "failed_attempt_recognition_alternative.csv", index=False)
    # Mean-one box costs are a subset of C_K with K=(1+delta)/(1-delta).
    cost = pd.read_csv(T / "cost.csv").query("budget==@b")
    alt = cost[cost.K.isin([1.0, 1.5, 2.0, 3.0])][["pair", "K", "lower"]].copy()
    alt["box_delta"] = (alt.K - 1) / (alt.K + 1)
    alt["guarantee"] = "valid outer-set certificate; conservative for mean-one box subset"
    alt.to_csv(T / "box_cost_certificates.csv", index=False)


if __name__ == "__main__":
    main()
