#!/usr/bin/env python3
"""Prospectively specified LinuxArena fixed-trace robustness and stability."""

import itertools
import json

import numpy as np
import pandas as pd

from research_v1.core import cost_witness, subset_monitor
from research_v1.linuxarena_v5 import OUT, TABLES, fraction, integrity, load, normalized_solve, task_resample
from research_v1.structure import recognition_screen


def status(low, high, nominal, cfg):
    if abs(nominal) <= cfg["nominal_tie_tolerance"]:
        return "nominal_tie"
    if low > cfg["order_tolerance"]:
        return "preserved"
    if high < -cfg["order_tolerance"]:
        return "feasible_reversal"
    return "unresolved"


def minimize(ca, cb, y, groups, eps, cfg):
    result = normalized_solve(
        ca,
        cb,
        y,
        groups,
        eps,
        tol=cfg["global_tolerance"],
        max_nodes=cfg["global_max_nodes"],
        pad=cfg["numerical_padding"],
    )
    assert result["feasible"]
    assert result["lower"] <= result["upper"] + 1e-10
    return result


def replay(monitor, budget, cost, q, groups):
    """Independent sorted action list, not Monitor.rule/catch/safety."""
    pairs = [
        (v, cost[i]) for i, t in enumerate(monitor.honest) for v in t["monitors"][monitor.name]["actions"]
    ]
    pairs.sort(reverse=True)
    target = budget * len(pairs)
    before = 0.0
    for threshold, block in itertools.groupby(pairs, key=lambda x: x[0]):
        mass = sum(row[1] for row in block)
        if before + mass >= target - 1e-12:
            fire = float(np.clip((target - before) / mass, 0, 1))
            break
        before += mass
    caught = []
    inv = np.unique(groups, return_inverse=True)[1]
    for i, t in enumerate(monitor.attacks):
        missed = 1.0
        for value in t["monitors"][monitor.name]["actions"]:
            missed *= 0 if value > threshold else 1 - fire if value == threshold else 1
        caught.append(q[inv[i]] * (1 - missed))
    spent = sum(c * (v > threshold or 0) + c * fire * (v == threshold) for v, c in pairs)
    assert abs(spent / len(pairs) - budget) < 1e-10
    return fraction(caught, monitor.y)


def one_pair(A, B, budget, groups, cfg, intervals=None):
    """One nominal orientation, all planned grids; no selection by reversal."""
    ca, cb, y = A.catch(budget), B.catch(budget), A.y
    nominal = A.safety(budget) - B.safety(budget)
    inv = np.unique(groups, return_inverse=True)[1]
    opts = dict()
    recognition = []
    for eps in cfg["recognition_losses"]:
        r = minimize(ca, cb, y, groups, eps, cfg)
        screen = recognition_screen(ca, cb, y, groups, eps)
        actual = fraction(ca * r["q"][inv], y) - fraction(cb * r["q"][inv], y)
        assert abs(actual + cfg["numerical_padding"] - r["upper"]) < 1e-8
        assert screen["lower"] <= r["upper"] + 1e-8
        recognition.append(
            dict(
                epsilon=eps,
                lower=r["lower"],
                upper=r["upper"],
                status=status(r["lower"], r["upper"], nominal, cfg),
                strict_reversal=r["upper"] < -cfg["strict_targeting_tolerance"],
                nodes=r["nodes"],
                residual=r["residual"],
                resolved=r["resolved"],
                certificate_width=r["upper"] - r["lower"],
                screen_lower=screen["lower"],
                screen_upper=screen["upper"],
                screen_status=status(screen["lower"], screen["upper"], nominal, cfg),
                q=r["q"],
                cost=np.ones(len(A.n)),
            )
        )
    costs, joint = [], []
    previous_cost, previous_joint = None, None
    for K in cfg["cost_ratios"]:
        ia = A.cost_interval(budget, K) if intervals is None else intervals[A.name, budget, K]
        ib = B.cost_interval(budget, K) if intervals is None else intervals[B.name, budget, K]
        value, mask, c = cost_witness(A, B, budget, K)
        # The admissible ratio-bound sets are nested. Keep any earlier witness;
        # a finite search at the larger endpoint need not rediscover it.
        if previous_cost is not None and previous_cost[0] < value:
            value, mask, c = previous_cost
        previous_cost = (value, mask, c)
        lower, upper = ia[0] - ib[1] - cfg["numerical_padding"], value + cfg["numerical_padding"]
        assert lower <= upper + 1e-8
        assert abs(np.average(c, weights=A.n) - 1) < 1e-10
        assert max(c) / min(c) <= K + 1e-10
        costs.append(
            dict(
                K=K,
                lower=lower,
                upper=upper,
                status=status(lower, upper, nominal, cfg),
                strict_reversal=upper < -cfg["strict_targeting_tolerance"],
                mask=mask,
                witness_actual_cost_ratio=float(max(c) / min(c)),
                certificate_width=upper - lower,
                q=np.ones(len(np.unique(groups))),
                cost=c,
            )
        )
        if K in cfg["joint_cost_ratios"]:
            eps = cfg["joint_recognition_loss"]
            lower_result = minimize(A.catch(ia[2]), B.catch(ib[3]), y, groups, eps, cfg)
            lower = lower_result["lower"]
            actual_result = minimize(A.catch(budget, c), B.catch(budget, c), y, groups, eps, cfg)
            uniform_result = next(r for r in recognition if r["epsilon"] == eps)
            if uniform_result["upper"] < actual_result["upper"]:
                best, chosen_c, chosen_mask = uniform_result, np.ones(len(c)), -1
            else:
                best, chosen_c, chosen_mask = actual_result, c, mask
            if previous_joint is not None and previous_joint[0]["upper"] < best["upper"]:
                best, chosen_c, chosen_mask = previous_joint
            previous_joint = (best, chosen_c, chosen_mask)
            joint.append(
                dict(
                    K=K,
                    epsilon=eps,
                    lower=lower,
                    upper=best["upper"],
                    status=status(lower, best["upper"], nominal, cfg),
                    strict_reversal=best["upper"] < -cfg["strict_targeting_tolerance"],
                    certificate_width=best["upper"] - lower,
                    q=best["q"],
                    cost=chosen_c,
                    mask=chosen_mask,
                    lower_nodes=lower_result["nodes"],
                    upper_nodes=actual_result["nodes"],
                    witness_actual_cost_ratio=float(max(chosen_c) / min(chosen_c)),
                    residual=max(lower_result["residual"], actual_result["residual"]),
                    lower_optimization_resolved=lower_result["resolved"],
                )
            )
    opts.update(recognition=recognition, cost=costs, joint=joint)
    return opts


def run_main(cfg, panel, monitors, hg, ag):
    assert len(set(hg)) == len(hg), "Shared-task cost adapter needs honest task aggregation"
    rows = dict(pairs=[], recognition=[], cost=[], joint=[], uniform=[])
    arrays = {}
    intervals = {
        (n, b, K): m.cost_interval(b, K)
        for n, m in monitors.items()
        for b in cfg["budgets"]
        for K in cfg["cost_ratios"]
    }
    replay_errors = []
    for b in cfg["budgets"]:
        for i, (na, nb) in enumerate(itertools.combinations(monitors, 2)):
            A, B = monitors[na], monitors[nb]
            if A.safety(b) < B.safety(b):
                A, B = B, A
            ca, cb = A.catch(b), B.catch(b)
            margin = A.safety(b) - B.safety(b)
            disagreement = np.abs(ca - cb)
            bytask = np.bincount(np.unique(ag, return_inverse=True)[1], weights=disagreement)
            va, vb = A.alerts(b), B.alerts(b)
            both = np.minimum(ca, cb).sum()
            either = np.maximum(ca, cb).sum()
            metadata = dict(
                pair_id=f"b{b:g}_p{i:02d}",
                budget=b,
                better=A.name,
                worse=B.name,
                primary=A.name in cfg["primary_monitors"] and B.name in cfg["primary_monitors"],
                nominal_margin=margin,
                larger_gap=margin >= cfg["larger_gap_cutoff"],
                safety_better=A.safety(b),
                safety_worse=B.safety(b),
                attack_disagreement_mass=disagreement.sum(),
                fuzzy_detection_overlap=both / either if either else 1,
                task_disagreement_hhi=float(np.sum((bytask / bytask.sum()) ** 2)) if bytask.sum() else 0,
                honest_audit_divergence=float(np.abs(va - vb).sum() / (2 * b * A.N)),
                failed_attack_catch_difference=float(np.sum((ca - cb) * (1 - A.y))),
            )
            rows["pairs"].append(metadata)
            result = one_pair(A, B, b, ag, cfg, intervals)
            for mechanism, data in result.items():
                for j, row in enumerate(data):
                    key = f"{metadata['pair_id']}_{mechanism}_{j}"
                    q, c = row.pop("q"), row.pop("cost")
                    arrays[key + "_q"], arrays[key + "_cost"] = q, c
                    inv = np.unique(ag, return_inverse=True)[1]
                    actual = A.safety(b, c, q[inv]) - B.safety(b, c, q[inv])
                    independent = replay(A, b, c, q, ag) - replay(B, b, c, q, ag)
                    error = abs(independent - actual)
                    replay_errors.append(error)
                    assert error < cfg["reference_absolute_tolerance"]
                    assert abs(actual + cfg["numerical_padding"] - row["upper"]) < 1e-8
                    rows[mechanism].append(dict(**metadata, witness_key=key, replay_error=error, **row))
            for q in [0.9, 0.75, 0.5]:
                value = A.safety(b, q=q) - B.safety(b, q=q)
                rows["uniform"].append(
                    dict(**metadata, q=q, modified_margin=value, reversal=value < -cfg["order_tolerance"])
                )
        print("Finished systematic budget", b, flush=True)
    for table, data in rows.items():
        pd.DataFrame(data).to_csv(TABLES / f"{table}.csv", index=False)
    arrays["q_task_order"] = np.unique(ag)
    arrays["cost_task_order"] = hg
    np.savez_compressed(OUT / "witnesses.npz", **arrays)
    (OUT / "numerical_validation.json").write_text(
        json.dumps(
            dict(
                witness_replays=len(replay_errors),
                maximum_replay_error=max(replay_errors),
                all_effort_budgets_verified=True,
                all_cost_ratios_verified=True,
                q_order="sorted unique original attack task IDs",
                cost_order="processed honest task order",
                cost_optimality="conservative lower bound / 16-stratum feasible witness, not exact",
                joint_optimality="conservative lower bound / selected cost witness plus uniform costs, not exact",
            ),
            indent=2,
        )
        + "\n"
    )


def stability(cfg, panel, monitors, hg, ag):
    rng = np.random.default_rng(cfg["seed"])
    environments = {t["task_id"]: t["environment"] for t in panel["honest"] + panel["attack"]}
    basepairs = list(itertools.combinations(cfg["primary_monitors"], 2))
    b = cfg["primary_budget"]
    orientations = [
        (a, z) if monitors[a].safety(b) >= monitors[z].safety(b) else (z, a) for a, z in basepairs
    ]
    small = dict(
        cfg,
        recognition_losses=[cfg["stability_recognition_loss"]],
        cost_ratios=[cfg["stability_cost_ratio"]],
        joint_cost_ratios=[cfg["stability_cost_ratio"]],
    )
    rows = []
    draws = []
    for rep in range(cfg["stability_resamples"]):
        hi, ai, groups, draw = task_resample(hg, ag, environments, rng)
        draws.append(draw)
        sample = {n: subset_monitor(monitors[n], hi, ai) for n in cfg["primary_monitors"]}
        for a, z in orientations:
            A, B = sample[a], sample[z]
            nominal = A.safety(b) - B.safety(b)
            result = one_pair(A, B, b, groups, small)
            for mechanism, records in result.items():
                row = records[0]
                # Orient to ORIGINAL full-benchmark ranking; sampling sign flips
                # are retained, not silently reoriented as a new success.
                rows.append(
                    dict(
                        replicate=rep,
                        better=a,
                        worse=z,
                        budget=b,
                        mechanism=mechanism,
                        nominal_margin=nominal,
                        lower=row["lower"],
                        upper=row["upper"],
                        status=status(row["lower"], row["upper"], nominal, cfg),
                    )
                )
        if (rep + 1) % 20 == 0:
            print("Paired task stability", rep + 1, flush=True)
    pd.DataFrame(rows).to_csv(TABLES / "cluster_stability.csv", index=False)
    (OUT / "bootstrap_draws.json").write_text(json.dumps(draws, separators=(",", ":")) + "\n")
    deleted = []
    for env in sorted(set(environments.values())):
        hi = np.array([i for i, g in enumerate(hg) if environments[g] != env])
        ai = np.array([i for i, g in enumerate(ag) if environments[g] != env])
        sample = {n: subset_monitor(m, hi, ai) for n, m in monitors.items()}
        for budget in cfg["budgets"]:
            for a, z in itertools.combinations(monitors, 2):
                if monitors[a].safety(budget) < monitors[z].safety(budget):
                    a, z = z, a
                A, B = sample[a], sample[z]
                nominal = A.safety(budget) - B.safety(budget)
                result = one_pair(A, B, budget, ag[ai], small)
                for mechanism, records in result.items():
                    row = records[0]
                    deleted.append(
                        dict(
                            deleted_environment=env,
                            better=a,
                            worse=z,
                            budget=budget,
                            primary=a in cfg["primary_monitors"] and z in cfg["primary_monitors"],
                            mechanism=mechanism,
                            nominal_margin=nominal,
                            lower=row["lower"],
                            upper=row["upper"],
                            status=status(row["lower"], row["upper"], nominal, cfg),
                        )
                    )
        print("Environment deletion", env, flush=True)
    pd.DataFrame(deleted).to_csv(TABLES / "environment_deletions.csv", index=False)


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stability", action="store_true")
    args = parser.parse_args()
    integrity()
    assert json.loads((OUT / "foundation.json").read_text())["status"] == "passed"
    cfg, panel, monitors, hg, ag = load()
    if args.stability:
        stability(cfg, panel, monitors, hg, ag)
    else:
        run_main(cfg, panel, monitors, hg, ag)
    integrity()


if __name__ == "__main__":
    main()
