#!/usr/bin/env python3
"""Evaluate actual shared leaderboard perturbations and joint-radius bounds."""

import json
import time

import numpy as np
import pandas as pd

from research_v1.exploration import safety
from research_v1.measurement_v4 import policy_envelope
from research_v1.polytope_v4 import solve
from research_v1.study_v4 import ROOT, T, field_cost, integrity, load, options


def main():
    start = time.time()
    cfg, h, attacks, hg, ag, tasks, inv, pairs, ms = load()
    protected = integrity()
    b = cfg["primary_budget"]
    pairs = pairs[pairs.budget == b]
    names = sorted(ms)
    rec = np.load("results/research_v1/recognition_witnesses.npz")
    jq = np.load("results/research_v1/exploration_v2/joint_witness_q.npz")
    costs = pd.read_csv("results/research_v1/tables/cost.csv").query("budget==@b and K==2").set_index("pair")
    joint = pd.read_csv("results/research_v1/exploration_v2/tables/joint_grid.csv").query(
        "budget==@b and epsilon==.5"
    )
    fields = []
    for p in pairs.itertuples():
        A, B = ms[p.A], ms[p.B]
        fields.append(
            (f"recognition_{p.pair}", "recognition", np.ones(len(h)), np.clip(rec[f"{p.pair}_e0.5"], 0.5, 1))
        )
        fields.append(
            (
                f"cost_{p.pair}",
                "cost",
                field_cost(A, B, b, 2.0, "stratum", costs.loc[p.pair, "witness_mask"]),
                np.ones(len(tasks)),
            )
        )
        for K in cfg["shared_field_cost_ratios"]:
            r = joint[(joint.pair == p.pair) & (joint.K == K)].iloc[0]
            c = field_cost(A, B, b, K, r.witness_kind, r.witness_mask)
            fields.append((f"joint_K{K:g}_{p.pair}", f"joint_K{K:g}", c, np.clip(jq[r.witness_key], 0.5, 1)))
    performance, summaries, pathrows = [], [], []
    tau = cfg["strict_reversal_margin"]
    Aids = np.array([names.index(p.A) for p in pairs.itertuples()])
    Bids = np.array([names.index(p.B) for p in pairs.itertuples()])
    larger = pairs.nominal_margin.to_numpy() >= 0.01

    def evaluate(c, q):
        values = np.array([safety(ms[name].catch(b, c) * q[inv], ms[name].y) for name in names])
        margins = values[Aids] - values[Bids]
        return values, int(np.sum(margins < -tau)), int(np.sum((margins < -tau) & larger))

    for i, (field, kind, c, q) in enumerate(fields):
        values, reversals, big = evaluate(c, q)
        summaries.append(
            dict(
                field=field,
                family=kind,
                reversals=reversals,
                larger_gap_reversals=big,
                cost_ratio=float(c.max() / c.min()),
                mean_task_q=float(q.mean()),
                mean_attack_q=float(np.mean(q[inv])),
            )
        )
        for name, value in zip(names, values):
            m = ms[name]
            j, gamma = m.rule(b, c)
            performance.append(
                dict(
                    field=field,
                    monitor=name,
                    safety=value,
                    threshold=m.levels[j],
                    boundary_share=gamma,
                    effort=float(c @ m.alerts(b, c) / m.N),
                )
            )
        for fraction in cfg["shared_field_path_grid"]:
            cc, qq = 1 + fraction * (c - 1), 0.75 + fraction * (q - 0.75)
            _, changes, bigchanges = evaluate(cc, qq)
            radius = max(float(np.max(np.abs(cc - 1))), float(4 * np.max(np.abs(qq - 0.75))))
            pathrows.append(
                dict(
                    field=field,
                    fraction=fraction,
                    joint_radius=radius,
                    reversals=changes,
                    larger_gap_reversals=bigchanges,
                )
            )
        if (i + 1) % 136 == 0:
            print(f"shared fields {i + 1}/{len(fields)}; {time.time() - start:.1f}s", flush=True)
    pd.DataFrame(summaries).to_csv(T / "shared_field_summary.csv", index=False)
    pd.DataFrame(performance).to_csv(T / "shared_field_performance.csv", index=False)
    pathframe = pd.DataFrame(pathrows)
    pathframe.to_csv(T / "shared_field_paths.csv", index=False)
    np.savez_compressed(
        ROOT / "shared_fields.npz",
        field_ids=np.array([f[0] for f in fields]),
        costs=np.array([f[2] for f in fields]),
        q=np.array([f[3] for f in fields]),
        task_ids=tasks,
        honest_task_ids=hg,
    )
    summary = pd.DataFrame(summaries)
    selection = (
        summary[summary.cost_ratio <= 1.5 + 1e-9]
        .sort_values(["larger_gap_reversals", "reversals", "field"], ascending=[False, False, True])
        .iloc[0]
    )
    (ROOT / "measurement_adverse_truth.json").write_text(json.dumps(selection.to_dict(), indent=2) + "\n")
    certificates = []
    for radius in cfg["shared_field_path_grid"]:
        envelopes = {}
        for name, m in ms.items():
            clo, chi = np.full(len(h), max(0.5, 1 - radius)), np.full(len(h), 1 + radius)
            envelopes[name] = policy_envelope(m, b, 2.0, clo, chi)
        for p in pairs.itertuples():
            low_a, high_a, _, _ = envelopes[p.A]
            low_b, high_b, _, _ = envelopes[p.B]
            r = solve(
                low_a, high_b, ms[p.A].y, ag, 0.75 - 0.25 * radius, 0.75 + 0.25 * radius, **options(cfg)
            )
            certificates.append(
                dict(
                    pair=p.pair,
                    radius=radius,
                    lower=r["lower"],
                    protected_against_tau=bool(r["lower"] > -tau),
                    optimization_width=r["upper"] - r["lower"],
                    residual=r["residual"],
                )
            )
        print(f"shared radius outer certificate {radius:g}", flush=True)
    cert = pd.DataFrame(certificates)
    cert.to_csv(T / "shared_radius_certificates.csv", index=False)
    bounds = []
    possible = cert.groupby("radius").protected_against_tau.apply(lambda x: int((~x).sum()))
    for k in cfg["simultaneous_reversal_counts"]:
        impossible = possible[possible < k]
        feasible = pathframe[pathframe.reversals >= k]
        bounds.append(
            dict(
                simultaneous_reversals=k,
                certified_radius_lower=float(impossible.index.max()) if len(impossible) else 0.0,
                feasible_radius_upper=float(feasible.joint_radius.min()) if len(feasible) else np.inf,
                best_found_count=int(pathframe.reversals.max()),
                interpretation="numerical outer lower and actual common-field upper; not sharp",
            )
        )
    pd.DataFrame(bounds).to_csv(T / "simultaneous_targeting_bounds.csv", index=False)
    report = dict(
        candidate_fields=len(fields),
        path_fields=len(pathframe),
        max_simultaneous_reversals=int(summary.reversals.max()),
        max_simultaneous_larger_gap_reversals=int(summary.larger_gap_reversals.max()),
        measurement_truth=selection.field,
        protected_files_unchanged=integrity(),
        protected_files_at_start=protected,
        elapsed_seconds=time.time() - start,
    )
    (ROOT / "shared_fields_execution.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()
