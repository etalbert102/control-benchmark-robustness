#!/usr/bin/env python3
"""Refine valid lower-radius certificates and known common-field upper witnesses."""

import json

import numpy as np
import pandas as pd

from research_v1.exploration import safety
from research_v1.measurement_v4 import policy_envelope
from research_v1.polytope_v4 import solve
from research_v1.study_v4 import ROOT, T, load, options


def main():
    cfg, h, attacks, hg, ag, tasks, inv, pairs, ms = load()
    b = cfg["primary_budget"]
    pairs = pairs[pairs.budget == b]
    names = sorted(ms)
    tau = cfg["strict_reversal_margin"]
    cache = {}
    points = []

    def possible(radius):
        if radius in cache:
            return cache[radius]
        env = {
            name: policy_envelope(
                m, b, 2.0, np.full(len(h), max(0.5, 1 - radius)), np.full(len(h), 1 + radius)
            )
            for name, m in ms.items()
        }
        count = 0
        for p in pairs.itertuples():
            r = solve(
                env[p.A][0],
                env[p.B][1],
                ms[p.A].y,
                ag,
                0.75 - 0.25 * radius,
                0.75 + 0.25 * radius,
                **options(cfg),
            )
            count += r["lower"] <= -tau
        cache[radius] = count
        points.append(dict(radius=radius, not_excluded_reversals=count))
        return count

    archive = np.load(ROOT / "shared_fields.npz")
    field_ids = list(archive["field_ids"])
    paths = pd.read_csv(T / "shared_field_paths.csv")
    ai = np.array([names.index(p.A) for p in pairs.itertuples()])
    bi = np.array([names.index(p.B) for p in pairs.itertuples()])

    def count_reversals(c, q):
        # ms insertion order is sorted by load(); explicit name lookup avoids implicit reliance.
        values = np.array([safety(ms[name].catch(b, c) * q[inv], ms[name].y) for name in names])
        return int(np.sum(values[ai] - values[bi] < -tau))

    output = []
    for k in cfg["simultaneous_reversal_counts"]:
        low, high = 0.0, 1.0
        if possible(0.0) >= k:
            low = 0.0
        elif possible(1.0) < k:
            low = 1.0
        else:
            while high - low > cfg["root_tolerance"]:
                mid = (low + high) / 2
                if possible(mid) < k:
                    low = mid
                else:
                    high = mid
        feasible = paths[paths.reversals >= k].sort_values(["joint_radius", "field"], kind="stable")
        upper = np.inf
        witness = ""
        fraction = np.nan
        if len(feasible):
            row = feasible.iloc[0]
            j = field_ids.index(row.field)
            c, q = archive["costs"][j], archive["q"][j]
            left, right = 0.0, float(row.fraction)
            while right - left > cfg["root_tolerance"]:
                mid = (left + right) / 2
                if count_reversals(1 + mid * (c - 1), 0.75 + mid * (q - 0.75)) >= k:
                    right = mid
                else:
                    left = mid
            upper = right * max(float(np.max(np.abs(c - 1))), float(4 * np.max(np.abs(q - 0.75))))
            witness = row.field
            fraction = right
        output.append(
            dict(
                simultaneous_reversals=k,
                certified_radius_lower=low,
                feasible_radius_upper=upper,
                witness=witness,
                witness_fraction=fraction,
                interpretation="outer lower and feasible upper; no global minimum or maximum-count claim",
            )
        )
        print(f"refined {k} simultaneous reversals: [{low:g},{upper:g}]", flush=True)
    pd.DataFrame(output).to_csv(T / "simultaneous_targeting_refined.csv", index=False)
    pd.DataFrame(points).to_csv(T / "shared_radius_refinement_probes.csv", index=False)
    (ROOT / "shared_radius_refinement.json").write_text(
        json.dumps(dict(radius_probes=len(points)), indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
