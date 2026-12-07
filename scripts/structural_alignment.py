#!/usr/bin/env python3
"""Matched-marginal alignment paths toward saved witnesses, not new humans."""

import csv
import json
import subprocess
import time
from contextlib import ExitStack
from pathlib import Path

import numpy as np
import pandas as pd

from research_v1.core import Monitor, board_data, cluster_ids, filtered, normalize_cost
from research_v1.exploration import safety
from research_v1.structure import (
    alignment_requirements,
    correlation,
    input_lengths,
    permutation_path,
    structured_assignment,
)

ROOT = Path("results/research_v1/structural_v3")
T = ROOT / "tables"


def cost_field(A, B, b, K, kind, mask):
    if kind == "uniform":
        return np.ones(len(A.n))
    strata = (A.alerts(b) > 0).astype(int) + 2 * (B.alerts(b) > 0)
    return normalize_cost(np.where(((int(mask) >> strata) & 1) > 0, K, 1.0), A.n)


def main():
    start = time.time()
    T.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(Path("configs/structural_v3.json").read_text())
    _, data = board_data()
    h, a = filtered(data)
    hg, ag, _ = cluster_ids(h, a)
    groups, inv = np.unique(ag, return_inverse=True)
    qblocks = np.bincount(inv)
    pairs = pd.read_csv("results/research_v1/tables/pairs.csv")
    names = sorted(set(pairs.A) | set(pairs.B))
    ms = {n: Monitor(n, h, a) for n in names}
    n = next(iter(ms.values())).n
    hchars, qchars, achars = input_lengths(h, a, hg, ag)
    input_rows = [
        dict(
            kind="honest",
            position=i,
            sample_id=t["sample_id"],
            task=g,
            input_characters=x,
            action_exposure=t["n_actions"],
        )
        for i, (t, g, x) in enumerate(zip(h, hg, hchars))
    ]
    input_rows += [
        dict(
            kind="attack",
            position=i,
            sample_id=t["sample_id"],
            task=g,
            input_characters=x,
            action_exposure=t["n_actions"],
        )
        for i, (t, g, x) in enumerate(zip(a, ag, achars))
    ]
    pd.DataFrame(input_rows).to_csv(T / "task_input_footprint.csv", index=False)
    pd.DataFrame(dict(task=groups, retained_variants=qblocks, structured_input_characters=qchars)).to_csv(
        T / "attack_allocation_blocks.csv", index=False
    )
    rec = np.load("results/research_v1/recognition_witnesses.npz")
    joint_q = np.load("results/research_v1/exploration_v2/joint_witness_q.npz")
    assert np.array_equal(rec["task_ids"], groups)
    assert np.array_equal(joint_q["task_ids"], groups)
    rec_table = (
        pd.read_csv("results/research_v1/tables/recognition.csv").query("epsilon==.5").set_index("pair")
    )
    costs = pd.read_csv("results/research_v1/tables/cost.csv").query("K==2").set_index("pair")
    joints = (
        pd.read_csv("results/research_v1/exploration_v2/tables/joint_grid.csv")
        .query("epsilon==.5 and K.isin([1.5,2])")
        .set_index(["pair", "K"])
    )
    regimes = ["recognition", "cost", "joint_K1.5", "joint_K2"]
    endpoints, max_errors, counts = [], dict(cost_mean=0.0, q_exposure_mean=0.0, effort=0.0, endpoint=0.0), {}
    columns = [
        "pair",
        "budget",
        "regime",
        "kind",
        "replicate",
        "fraction",
        "margin",
        "A_safety",
        "B_safety",
        "cost_alignment",
        "q_alignment",
        "cost_distance",
        "q_distance",
        "cost_changed_fraction",
        "q_changed_fraction",
        "q_necessary_correlation",
        "q_sufficient_correlation",
        "effort_error",
    ]
    with ExitStack() as stack:
        writers = {}
        for regime in regimes:
            file = stack.enter_context((T / f"alignment_{regime}.csv").open("w", newline=""))
            writers[regime] = csv.DictWriter(file, fieldnames=columns)
            writers[regime].writeheader()
            counts[regime] = 0
        for pi, p in enumerate(pairs.itertuples()):
            A, B, b = ms[p.A], ms[p.B], p.budget
            effort_profile = A.alerts(b) - B.alerts(b)
            for ri, regime in enumerate(regimes):
                if regime == "recognition":
                    K, epsilon, kind, mask = 1.0, 0.5, "uniform", -1
                    cq = np.ones(len(n))
                    qq = np.clip(rec[f"{p.pair}_e0.5"], 0.5, 1)
                    saved_upper = rec_table.loc[p.pair, "upper"]
                    qkey = f"{p.pair}_e0.5"
                elif regime == "cost":
                    K, epsilon, kind = 2.0, 0.0, "stratum"
                    mask = int(costs.loc[p.pair, "witness_mask"])
                    cq = cost_field(A, B, b, K, kind, mask)
                    qq = np.ones(len(groups))
                    saved_upper = costs.loc[p.pair, "upper"]
                    qkey = "perfect_recognition"
                else:
                    K, epsilon = float(regime.removeprefix("joint_K")), 0.5
                    row = joints.loc[(p.pair, K)]
                    kind, mask, qkey = row.witness_kind, int(row.witness_mask), row.witness_key
                    cq = cost_field(A, B, b, K, kind, mask)
                    qq = np.clip(joint_q[qkey], 0.5, 1)
                    saved_upper = row.upper
                nominal_endpoint = safety(A.catch(b, cq) * qq[inv], A.y) - safety(
                    B.catch(b, cq) * qq[inv], B.y
                )
                endpoint_error = abs(nominal_endpoint - saved_upper + 1e-8)
                max_errors["endpoint"] = max(max_errors["endpoint"], endpoint_error)
                assert endpoint_error < 2e-8
                cache = {}
                target_q_mean = np.average(qq, weights=qblocks)
                target_c_mean = np.average(cq, weights=n)
                cost_scale, q_scale = max(np.ptp(cq), 1e-15), max(np.ptp(qq), 1e-15)

                def evaluate(c, q, allocation_kind, replicate, fraction):
                    key = c.tobytes()
                    if key not in cache:
                        ja, ga = A.rule(b, c)
                        jb, gb = B.rule(b, c)
                        ca, cb = A.catch_rule(ja, ga), B.catch_rule(jb, gb)
                        va = A.cumhist[:, ja] + ga * A.hist[:, ja]
                        vb = B.cumhist[:, jb] + gb * B.hist[:, jb]
                        effort_error = max(abs(c @ va / A.N - b), abs(c @ vb / B.N - b))
                        limits, gradient = alignment_requirements(ca, cb, A.y, ag, qq, epsilon)
                        cache[key] = ca, cb, effort_error, limits, gradient, correlation(c, effort_profile)
                    ca, cb, effort_error, limits, gradient, cost_corr = cache[key]
                    sa, sb = safety(ca * q[inv], A.y), safety(cb * q[inv], B.y)
                    cmerr = abs(np.average(c, weights=n) - target_c_mean)
                    qmerr = abs(np.average(q, weights=qblocks) - target_q_mean)
                    max_errors["cost_mean"] = max(max_errors["cost_mean"], cmerr)
                    max_errors["q_exposure_mean"] = max(max_errors["q_exposure_mean"], qmerr)
                    max_errors["effort"] = max(max_errors["effort"], effort_error)
                    assert cmerr < 1e-10 and qmerr < 1e-10 and effort_error < 1e-10
                    writers[regime].writerow(
                        dict(
                            pair=p.pair,
                            budget=b,
                            regime=regime,
                            kind=allocation_kind,
                            replicate=replicate,
                            fraction=fraction,
                            margin=sa - sb,
                            A_safety=sa,
                            B_safety=sb,
                            cost_alignment=cost_corr,
                            q_alignment=correlation(1 - q, gradient),
                            cost_distance=float(np.mean(np.abs(c - cq)) / cost_scale),
                            q_distance=float(np.mean(np.abs(q - qq)) / q_scale),
                            cost_changed_fraction=float(np.mean(np.abs(c - cq) > 1e-10)),
                            q_changed_fraction=float(np.mean(np.abs(q - qq) > 1e-10)),
                            q_necessary_correlation=limits["q_necessary_correlation"],
                            q_sufficient_correlation=limits["q_sufficient_correlation"],
                            effort_error=effort_error,
                        )
                    )
                    counts[regime] += 1

                for rep in range(cfg["alignment_replicates"]):
                    seed = cfg["seed"] + 100000 * ri + 100 * pi + rep
                    cp = permutation_path(cq, n, seed, cfg["alignment_steps"])
                    qp = permutation_path(qq, qblocks, seed + 10000000, cfg["alignment_steps"])
                    for (fraction, c), (fraction_q, q) in zip(cp, qp):
                        assert fraction == fraction_q
                        evaluate(c, q, "restoration_path", rep, fraction)
                for sign, name in [(True, "input_longer_harder"), (False, "input_longer_easier")]:
                    c = structured_assignment(cq, n, hchars, ascending=sign)
                    q = structured_assignment(qq, qblocks, qchars, ascending=not sign)
                    evaluate(c, q, name, -1, np.nan)
                endpoints.append(
                    dict(
                        pair=p.pair,
                        budget=b,
                        regime=regime,
                        K=K,
                        epsilon=epsilon,
                        cost_kind=kind,
                        cost_mask=mask,
                        q_key=qkey,
                        endpoint_margin=nominal_endpoint,
                        saved_upper=saved_upper,
                        cost_ratio=float(cq.max() / cq.min()),
                        mean_task_q=float(qq.mean()),
                        mean_attack_q=float(target_q_mean),
                        nominal_margin=p.nominal_margin,
                    )
                )
            if (pi + 1) % 68 == 0:
                print(
                    f"alignment {pi + 1}/{len(pairs)} comparisons; elapsed {time.time() - start:.1f}s",
                    flush=True,
                )
    pd.DataFrame(endpoints).to_csv(T / "alignment_endpoints.csv", index=False)
    report = dict(
        execution_commit=subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip(),
        specification_commit="9f8e06e",
        rows=counts,
        pair_budgets=len(pairs),
        replicates=cfg["alignment_replicates"],
        max_errors=max_errors,
        elapsed_seconds=time.time() - start,
        cost_permutable_exposure=float(n[np.array([np.sum(n == x) > 1 for x in n])].sum() / n.sum()),
        recognition_blocks=np.unique(qblocks).tolist(),
        input_feature="logged input character count; unvalidated exposure control",
    )
    (ROOT / "alignment_execution.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()
