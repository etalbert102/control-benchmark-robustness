#!/usr/bin/env python3
"""Execute the committed broad exploration, offline and without overwriting v1."""

import hashlib
import itertools
import json
import os
import subprocess
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from research_v1.core import Monitor, board_data, cluster_ids, cost_witness, filtered
from research_v1.exploration import (
    calibration,
    composition_fields,
    detection,
    full_attack_histogram,
    honest_alerts,
    make_fields,
    safety,
    weighted_monitor,
    weighted_recognition,
)
from research_v1.recognition import solve

ROOT = Path("results/research_v1/exploration_v2")
TABLES = ROOT / "tables"
NUMERICAL_FILES = {
    "joint_grid.csv",
    "policies.csv",
    "scenario_outcomes.csv",
    "workload.csv",
    "task_fields.csv",
    "scenarios.csv",
    "scenario_comparisons.csv",
    "composition.csv",
    "composition_weights.csv",
    "joint_witness_q.npz",
}


def protected_integrity():
    manifest = json.loads(Path("data/manifests/exploration_v2_baseline.json").read_text())
    for name, record in manifest["protected_files"].items():
        p = Path(name)
        raw = os.readlink(p).encode() if record["kind"] == "symlink" else p.read_bytes()
        if hashlib.sha256(raw).hexdigest() != record["sha256"]:
            raise RuntimeError(f"Pre-existing protected artifact changed: {name}")
    return len(manifest["protected_files"])


def joint_grid(ms, pairs, groups, cfg):
    rows, qs = [], {}
    options = dict(tol=cfg["global_margin_tolerance"], max_nodes=cfg["global_max_nodes"])
    for b in cfg["budgets"]:
        env = {n: {k: m.cost_interval(b, k) for k in cfg["joint_cost_ratios"]} for n, m in ms.items()}
        for p in pairs[pairs.budget == b].itertuples():
            A, B = ms[p.A], ms[p.B]
            for K in cfg["joint_cost_ratios"]:
                alo = A.catch(env[p.A][K][2])
                bhi = B.catch(env[p.B][K][3])
                _, mask, c = cost_witness(A, B, b, K)
                ca, cb = A.catch(b, c), B.catch(b, c)
                ua, ub = A.catch(b), B.catch(b)
                for e in cfg["joint_recognition_losses"]:
                    lower = solve(alo, bhi, A.y, groups, e, **options)
                    candidates = [
                        ("stratum", mask, solve(ca, cb, A.y, groups, e, **options)),
                        ("uniform", -1, solve(ua, ub, A.y, groups, e, **options)),
                    ]
                    kind, chosen_mask, upper = min(candidates, key=lambda v: v[2]["upper"])
                    key = f"{p.pair}_K{K:g}_e{e:g}"
                    q = np.clip(upper["q"], 1 - e, 1)
                    cuse = c if kind == "stratum" else np.ones(len(c))
                    qfull = q[np.unique(groups, return_inverse=True)[1]]
                    actual = safety(A.catch(b, cuse) * qfull, A.y) - safety(B.catch(b, cuse) * qfull, B.y)
                    assert abs(actual - upper["upper"]) < 1.1e-8
                    assert lower["lower"] <= actual + 1e-7
                    qs[key] = q
                    rows.append(
                        dict(
                            pair=p.pair,
                            budget=b,
                            K=K,
                            epsilon=e,
                            lower=lower["lower"],
                            upper=actual + cfg["certificate_padding"],
                            witness_margin=actual,
                            witness_kind=kind,
                            witness_mask=chosen_mask,
                            outer_optimization_width=lower["upper"] - lower["lower"],
                            witness_optimization_width=upper["upper"] - upper["lower"],
                            max_lp_residual=max(lower["residual"], upper["residual"]),
                            outer_resolved=lower["resolved"],
                            witness_q_resolved=upper["resolved"],
                            witness_ratio=float(cuse.max() / cuse.min()),
                            witness_mean=float(np.average(cuse, weights=A.n)),
                            effort_error=max(
                                abs(cuse @ A.alerts(b, cuse) / A.N - b),
                                abs(cuse @ B.alerts(b, cuse) / B.N - b),
                            ),
                            witness_key=key,
                        )
                    )
        print(f"joint grid budget {b:g}: {len(rows)} rows", flush=True)
    pd.DataFrame(rows).to_csv(TABLES / "joint_grid.csv", index=False)
    np.savez_compressed(ROOT / "joint_witness_q.npz", **qs, task_ids=np.unique(groups))


def catalogue(ms, pairs, hg, ag, cfg):
    policies, outcomes, workloads, fields, scenarios = [], [], [], [], []
    names = sorted(ms)
    first = ms[names[0]]
    full = {n: full_attack_histogram(m) for n, m in ms.items()}
    attack_N = sum(t["n_actions"] for t in first.attacks)
    for f in make_fields(hg, ag, first.n, cfg):
        for j, task in enumerate(f["tasks"]):
            fields.append(
                dict(
                    field=f["field"],
                    family=f["family"],
                    replicate=f["replicate"],
                    task=task,
                    cost=f["cost"][j],
                    driver=f["driver"][j],
                    independent_recognition_driver=f["independent"][j],
                )
            )
        for b, knowledge in itertools.product(cfg["budgets"], cfg["cost_knowledge"]):
            policy_group = f"{f['field']}_b{b:g}_lambda{knowledge:g}"
            cached = {}
            estimate = 1 - knowledge + knowledge * f["hcost"]
            for name, m in ms.items():
                rule = calibration(m, b, estimate)
                alerts = honest_alerts(m, rule)
                effort = float(f["hcost"] @ alerts / m.N)
                j, gamma, saturated = rule
                above, equal = full[name]
                attack_alerts = above[:, j] + gamma * equal[:, j]
                attack_effort = float(f["acost"] @ attack_alerts / attack_N)
                estimated = float(estimate @ alerts / m.N)
                perfect = safety(detection(m, rule), m.y)
                cached[name] = (rule, effort)
                policies.append(
                    dict(
                        policy_group=policy_group,
                        field=f["field"],
                        family=f["family"],
                        budget=b,
                        knowledge=knowledge,
                        monitor=name,
                        threshold=m.levels[j],
                        boundary_share=gamma,
                        perfect_recognition_safety=perfect,
                        honest_effort=effort,
                        honest_alert_rate=float(alerts.sum() / m.N),
                        estimated_effort=estimated,
                        saturated=saturated,
                        attack_full_action_effort=attack_effort,
                        attack_full_action_alert_rate=float(attack_alerts.sum() / attack_N),
                        actual_cost_ratio=float(f["cost"].max() / f["cost"].min()),
                    )
                )
                if not saturated:
                    assert abs(estimated - b) < 1e-10
                for pi in cfg["attack_action_prevalence"]:
                    workloads.append(
                        dict(
                            policy_group=policy_group,
                            monitor=name,
                            attack_action_prevalence=pi,
                            fixed_exposure_effort=(1 - pi) * effort + pi * attack_effort,
                        )
                    )
            for e in cfg["recognition_losses"]:
                associations = (
                    ["none"]
                    if e == 0
                    else (["independent"] if f["family"] == "uniform" else cfg["recognition_associations"])
                )
                for association in associations:
                    driver = {
                        "none": np.zeros(len(f["tasks"])),
                        "independent": f["independent"],
                        "expensive_harder": f["driver"],
                        "expensive_easier": 1 - f["driver"],
                    }[association]
                    qtask = 1 - e * driver
                    q = qtask[f["aindex"]]
                    rhos = [1] if e == 0 else cfg["persistence_mixtures"]
                    corr = (
                        float(spearmanr(f["cost"], qtask).statistic)
                        if e and f["family"] != "uniform"
                        else np.nan
                    )
                    for rho in rhos:
                        scenario = f"{policy_group}_e{e:g}_{association}_rho{rho:g}"
                        scenarios.append(
                            dict(
                                scenario=scenario,
                                policy_group=policy_group,
                                field=f["field"],
                                family=f["family"],
                                budget=b,
                                knowledge=knowledge,
                                epsilon=e,
                                association=association,
                                rho=rho,
                                cost_q_task_spearman=corr,
                                mean_attack_q=float(np.mean(q)),
                                min_attack_q=float(q.min()),
                            )
                        )
                        for name, m in ms.items():
                            rule, effort = cached[name]
                            d = detection(m, rule, q, rho)
                            outcomes.append(
                                dict(
                                    scenario=scenario,
                                    monitor=name,
                                    safety=safety(d, m.y),
                                    attack_recall=float(d.mean()),
                                    honest_effort=effort,
                                )
                            )
        print(f"common-field catalogue: {f['field']}", flush=True)
    for name, data in [
        ("policies", policies),
        ("scenario_outcomes", outcomes),
        ("workload", workloads),
        ("task_fields", fields),
        ("scenarios", scenarios),
    ]:
        pd.DataFrame(data).to_csv(TABLES / f"{name}.csv", index=False)
    outcome = pd.DataFrame(outcomes).set_index(["scenario", "monitor"])
    comparisons = []
    for s in scenarios:
        view = outcome.loc[s["scenario"]]
        for p in pairs[pairs.budget == s["budget"]].itertuples():
            comparisons.append(
                dict(
                    scenario=s["scenario"],
                    pair=p.pair,
                    margin=view.loc[p.A, "safety"] - view.loc[p.B, "safety"],
                    A_effort=view.loc[p.A, "honest_effort"],
                    B_effort=view.loc[p.B, "honest_effort"],
                )
            )
    pd.DataFrame(comparisons).to_csv(TABLES / "scenario_comparisons.csv", index=False)


def composition(ms, pairs, hg, ag, variants, cfg):
    rows, weights = [], []
    b = cfg["primary_budget"]
    eps = cfg["composition_recognition_loss"]
    for label, wh, wa in composition_fields(hg, ag, variants, cfg):
        for kind, group, w in [("honest", hg, wh), ("attack", ag, wa)]:
            weights.extend(
                dict(composition=label, kind=kind, position=i, task=g, weight=x)
                for i, (g, x) in enumerate(zip(group, w))
            )
        catches = {}
        for name, m in ms.items():
            rule = calibration(m, b, weights=wh)
            catches[name] = detection(m, rule)
            direct = weighted_monitor(m, wh).catch(b)
            assert np.allclose(direct, catches[name], atol=1e-10)
        for p in pairs[pairs.budget == b].itertuples():
            A = ms[p.A]
            ca, cb = catches[p.A], catches[p.B]
            r = weighted_recognition(
                ca,
                cb,
                A.y,
                ag,
                eps,
                weights=wa,
                tol=cfg["global_margin_tolerance"],
                max_nodes=cfg["global_max_nodes"],
            )
            q = r.pop("q")
            fullq = q[np.unique(ag, return_inverse=True)[1]]
            check = safety(ca * fullq, A.y, wa) - safety(cb * fullq, A.y, wa)
            assert abs(check - r["upper"]) < 1.1e-8
            rows.append(
                dict(
                    composition=label,
                    pair=p.pair,
                    budget=b,
                    nominal_margin=safety(ca, A.y, wa) - safety(cb, A.y, wa),
                    recognition_lower=r["lower"],
                    recognition_upper=r["upper"],
                    recognition_residual=r["residual"],
                    recognition_resolved=r["resolved"],
                )
            )
        print(f"composition: {label}", flush=True)
    pd.DataFrame(rows).to_csv(TABLES / "composition.csv", index=False)
    pd.DataFrame(weights).to_csv(TABLES / "composition_weights.csv", index=False)


def main():
    start = time.time()
    cfg = json.loads(Path("configs/exploration_v2.json").read_text())
    count = protected_integrity()
    TABLES.mkdir(parents=True, exist_ok=True)
    _, data = board_data()
    h, a = filtered(data)
    hg, ag, variants = cluster_ids(h, a)
    pairs = pd.read_csv("results/research_v1/tables/pairs.csv")
    names = sorted(set(pairs.A) | set(pairs.B))
    ms = {n: Monitor(n, h, a) for n in names}
    nominal = pd.read_csv("results/research_v1/tables/nominal.csv")
    errors = []
    for row in nominal.itertuples():
        m = ms[row.monitor]
        value = safety(detection(m, calibration(m, row.budget)), m.y)
        errors.append(abs(value - row.safety))
    assert max(errors) < 1e-12
    joint_grid(ms, pairs, ag, cfg)
    catalogue(ms, pairs, hg, ag, cfg)
    composition(ms, pairs, hg, ag, variants, cfg)
    manifest = dict(
        config=cfg,
        specification_commit="0598113",
        execution_commit=subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip(),
        protected_files_unchanged=protected_integrity(),
        protected_files_at_start=count,
        nominal_max_error=max(errors),
        honest=len(h),
        attacks=len(a),
        attack_tasks=len(set(ag)),
        monitor_count=len(ms),
        elapsed_seconds=time.time() - start,
        external_spend=0,
        model_inference=False,
        human_parameters_measured=False,
        files={
            str(p.relative_to(ROOT)): dict(
                bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest()
            )
            for p in sorted(ROOT.rglob("*"))
            if p.is_file() and p.name in NUMERICAL_FILES
        },
    )
    (ROOT / "execution_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Complete: {time.time() - start:.1f}s; protected files unchanged: {count}", flush=True)


if __name__ == "__main__":
    main()
