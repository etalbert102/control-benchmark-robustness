#!/usr/bin/env python3
"""Check coverage, replay witnesses, differential source formulas and integrity."""

import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

from research_v1.core import Monitor, board_data, cluster_ids, filtered, normalize_cost
from research_v1.exploration import safety

ROOT = Path("results/research_v1/exploration_v2")
T = ROOT / "tables"


def main():
    spec = importlib.util.spec_from_file_location("explore_oversight", "scripts/explore_oversight.py")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    protected = runner.protected_integrity()
    first_run = json.loads(Path("data/manifests/exploration_v2_first_run.json").read_text())
    for name, sha in first_run["sha256"].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == sha, name
    execution = json.loads((ROOT / "execution_manifest.json").read_text())
    for name, record in execution["files"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == record["sha256"], name
    cfg = json.loads(Path("configs/exploration_v2.json").read_text())
    _, data = board_data()
    h, a = filtered(data)
    hg, ag, _ = cluster_ids(h, a)
    groups, inv = np.unique(ag, return_inverse=True)
    pairs = pd.read_csv("results/research_v1/tables/pairs.csv").set_index("pair")
    ms = {n: Monitor(n, h, a) for n in sorted(set(pairs.A) | set(pairs.B))}
    joint = pd.read_csv(T / "joint_grid.csv")
    assert len(joint) == len(pairs) * len(cfg["joint_cost_ratios"]) * len(cfg["joint_recognition_losses"])
    assert not joint.duplicated(["pair", "K", "epsilon"]).any()
    assert joint.max_lp_residual.max() < 1e-6
    assert joint.effort_error.max() < 1e-10
    assert np.all(joint.lower <= joint.upper + 1e-8)
    saved_q = np.load(ROOT / "joint_witness_q.npz")
    assert np.array_equal(saved_q["task_ids"], groups)
    max_replay_error = 0
    cache = {}
    for r in joint.itertuples():
        p = pairs.loc[r.pair]
        A, B = ms[p.A], ms[p.B]
        key = (r.pair, r.K, r.witness_kind, r.witness_mask)
        if key not in cache:
            strata = (A.alerts(r.budget) > 0).astype(int) + 2 * (B.alerts(r.budget) > 0)
            c = (
                np.ones(len(h))
                if r.witness_kind == "uniform"
                else normalize_cost(np.where(((int(r.witness_mask) >> strata) & 1) > 0, r.K, 1.0), A.n)
            )
            assert c.max() / c.min() <= r.K + 1e-9
            assert abs(np.average(c, weights=A.n) - 1) < 1e-10
            cache[key] = A.catch(r.budget, c), B.catch(r.budget, c)
        ca, cb = cache[key]
        q = saved_q[r.witness_key]
        assert q.min() >= 1 - r.epsilon - 1e-10 and q.max() <= 1 + 1e-10
        actual = safety(ca * q[inv], A.y) - safety(cb * q[inv], B.y)
        max_replay_error = max(max_replay_error, abs(actual - r.witness_margin))
    assert max_replay_error < 1e-10

    rec = pd.read_csv("results/research_v1/tables/recognition.csv")
    ref = joint[joint.K == 1].merge(rec, on=["pair", "budget", "epsilon"], suffixes=("_new", "_old"))
    assert np.max(np.abs(ref.lower_new - ref.lower_old)) < 1e-9
    assert np.max(np.abs(ref.upper_new - ref.upper_old)) < 1e-9
    cost = pd.read_csv("results/research_v1/tables/cost.csv")
    refcost = joint[joint.epsilon == 0].merge(cost, on=["pair", "budget", "K"], suffixes=("_new", "_old"))
    assert np.max(np.abs(refcost.lower_new - refcost.lower_old)) < 1e-9
    assert np.max(np.abs(refcost.upper_new - refcost.upper_old)) < 1e-9
    # A certified lower envelope must weaken on nested sets, allowing solver width.
    max_lower_increase = 0
    for keys, frame in [("K", ["pair", "epsilon"]), ("epsilon", ["pair", "K"])]:
        for _, part in joint.groupby(frame):
            max_lower_increase = max(max_lower_increase, float(np.diff(part.sort_values(keys).lower).max()))
    assert max_lower_increase < 4.1e-5

    scenarios = pd.read_csv(T / "scenarios.csv")
    outcomes = pd.read_csv(T / "scenario_outcomes.csv")
    policies = pd.read_csv(T / "policies.csv")
    fields = pd.read_csv(T / "task_fields.csv", dtype={"task": str})
    comparisons = pd.read_csv(T / "scenario_comparisons.csv")
    expected_fields = 1 + (len(cfg["field_families"]) - 1) * cfg["field_replicates"]
    per_policy = (1 + len(cfg["persistence_mixtures"])) + (expected_fields - 1) * (
        1 + len(cfg["recognition_associations"]) * len(cfg["persistence_mixtures"])
    )
    expected_scenarios = per_policy * len(cfg["budgets"]) * len(cfg["cost_knowledge"])
    assert len(scenarios) == expected_scenarios
    assert len(outcomes) == len(scenarios) * len(ms)
    assert len(comparisons) == len(scenarios) * 136
    assert len(policies) == expected_fields * len(cfg["budgets"]) * len(cfg["cost_knowledge"]) * len(ms)
    assert not outcomes.duplicated(["scenario", "monitor"]).any()
    assert np.allclose(policies[~policies.saturated].estimated_effort, policies[~policies.saturated].budget)
    oracle = policies[policies.knowledge == 1]
    assert np.max(np.abs(oracle.honest_effort - oracle.budget)) < 1e-10
    original = pd.read_csv("results/research_v1/tables/nominal.csv")
    fixed = policies[policies.knowledge == 0].merge(original, on=["budget", "monitor"])
    assert np.max(np.abs(fixed.perfect_recognition_safety - fixed.safety)) < 1e-12
    joined = outcomes.merge(scenarios, on="scenario", validate="many_to_one")
    imperfect = joined[joined.epsilon > 0].pivot(
        index=["policy_group", "association", "monitor"], columns="rho", values="safety"
    )
    assert np.all(imperfect[0] >= imperfect[0.5] - 1e-12)
    assert np.all(imperfect[0.5] >= imperfect[1] - 1e-12)
    perfect = joined[joined.epsilon == 0].merge(
        policies, on=["policy_group", "monitor"], suffixes=("_s", "_p")
    )
    assert np.max(np.abs(perfect.safety - perfect.perfect_recognition_safety)) < 1e-12

    # Differential check: use raw score lists and direct products, not histogram utilities.
    lookup = policies.set_index(["policy_group", "monitor"])
    outcomes_lookup = outcomes.set_index(["scenario", "monitor"])
    replay_errors, full_effort_errors = [], []
    for sr in scenarios.iloc[::19].itertuples():
        field = fields[fields.field == sr.field].set_index("task")
        for name, m in ms.items():
            p = lookup.loc[(sr.policy_group, name)]
            qdriver = {
                "none": np.zeros(len(a)),
                "independent": field.loc[ag, "independent_recognition_driver"].to_numpy(),
                "expensive_harder": field.loc[ag, "driver"].to_numpy(),
                "expensive_easier": 1 - field.loc[ag, "driver"].to_numpy(),
            }[sr.association]
            q = 1 - sr.epsilon * qdriver
            d, costs = [], []
            for i, t in enumerate(a):
                score = t["monitors"].get(name, {}).get("actions", [])
                pa = np.array(
                    [
                        0.0
                        if v is None
                        else 1.0
                        if v > p.threshold
                        else p.boundary_share
                        if v == p.threshold
                        else 0.0
                        for v in score
                    ]
                )
                costs.append(field.loc[ag[i], "cost"] * pa.sum())
                stop = t.get("landed_at")
                timely = pa if stop is None else pa[: stop + 1]
                C = 1 - np.prod(1 - timely)
                d.append(sr.rho * q[i] * C + (1 - sr.rho) * (1 - np.prod(1 - q[i] * timely)))
            d, y = np.array(d), m.y
            # Exact source fraction evaluated without calling the safety helper.
            direct = d.sum() / (d.sum() + np.sum(y * (1 - d)))
            replay_errors.append(abs(direct - outcomes_lookup.loc[(sr.scenario, name), "safety"]))
            full_effort_errors.append(
                abs(sum(costs) / sum(t["n_actions"] for t in a) - p.attack_full_action_effort)
            )
    assert max(replay_errors) < 1e-12
    assert max(full_effort_errors) < 1e-12
    workload = pd.read_csv(T / "workload.csv").merge(
        policies[["policy_group", "monitor", "honest_effort", "attack_full_action_effort"]],
        on=["policy_group", "monitor"],
        validate="many_to_one",
    )
    pi = workload.attack_action_prevalence
    assert (
        np.max(
            np.abs(
                workload.fixed_exposure_effort
                - ((1 - pi) * workload.honest_effort + pi * workload.attack_full_action_effort)
            )
        )
        < 1e-12
    )

    composition = pd.read_csv(T / "composition.csv")
    assert len(composition) == (2 + cfg["composition_task_replicates"] + 8) * 136
    cref = composition[composition.composition == "original"].merge(
        rec[rec.epsilon == 0.5], on=["pair", "budget"]
    )
    assert np.max(np.abs(cref.recognition_lower - cref.lower)) < 1e-9
    assert np.max(np.abs(cref.recognition_upper - cref.upper)) < 1e-9
    evidence = dict(
        status="passed",
        protected_files_unchanged=protected,
        first_numerical_run_csvs_unchanged=len(first_run["sha256"]),
        joint_witnesses_replayed=len(joint),
        max_joint_replay_error=max_replay_error,
        cost_face_rows_compared=len(refcost),
        recognition_face_rows_compared=len(ref),
        max_nested_lower_bound_increase=max_lower_increase,
        common_field_scenarios=len(scenarios),
        complete_scenario_comparisons=len(comparisons),
        raw_score_scenario_monitor_replays=len(replay_errors),
        max_raw_score_safety_error=max(replay_errors),
        max_raw_score_full_workload_error=max(full_effort_errors),
        checks=[
            "original files unchanged",
            "complete frozen grid",
            "all joint witnesses feasible",
            "v1 cost and recognition faces reproduced",
            "nested lower bounds",
            "null costs and perfect recognition",
            "estimated effort and oracle calibration",
            "persistence detection ordering",
            "raw-score differential products",
            "full-exposure workload denominator",
            "original composition reproduced",
        ],
        interpretation="Author-side numerical checks, not independent peer/proof review",
        source_hashes={
            str(p): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [
                Path("configs/exploration_v2.json"),
                Path("src/research_v1/exploration.py"),
                Path("scripts/explore_oversight.py"),
                Path("scripts/report_exploration.py"),
                Path("scripts/validate_exploration.py"),
                Path("tests/test_exploration_v2.py"),
            ]
        },
        files={
            str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(ROOT.rglob("*"))
            if p.is_file() and p.name != "validation.json"
        },
    )
    (ROOT / "validation.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps({k: v for k, v in evidence.items() if k != "files"}, indent=2))


if __name__ == "__main__":
    main()
