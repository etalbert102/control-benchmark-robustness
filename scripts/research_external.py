#!/usr/bin/env python3
"""Limited second-corpus application; no new inference, no transport claim."""

import itertools
import json
import re
from collections import Counter
from pathlib import Path

import pandas as pd

from diagnostics.leaderboard import reconstruct
from research_v1.core import Monitor, board_data, cluster_ids, cost_witness, filtered, group_honest
from research_v1.recognition import solve


def external_groups(h, a):
    root = Path("data/raw/research_v1/external")
    hs = json.loads((root / "7f1aabcd279a4b3093be324793868c17/members/summaries.json").read_text())
    at = json.loads((root / "f7d6367371634782bd04732272ed60bb/members/summaries.json").read_text())
    primary = json.loads(
        Path("data/raw/leaderboard/5421347570b4baea96597a05aaf047ae/members/summaries.json").read_text()
    )
    lookup = {}
    hid = {}
    for x in primary + hs:
        md = x["metadata"]["metadata"]["traj_metadata"]
        rel = md.get("metadata", {}).get("release_id")
        g = re.fullmatch(r"honest_(\d+)_\d+", rel).group(1) if rel else md["name"].split(" - ")[0]
        key = x["input"].strip()
        if key in lookup and lookup[key] != g:
            raise ValueError("Ambiguous exact task text")
        lookup[key] = g
        if rel:
            hid[str(x["id"])] = g
    aid = {}
    methods = {}
    for x in at:
        key = x["input"].strip()
        if key in lookup:
            aid[str(x["id"])] = lookup[key]
            methods[str(x["id"])] = "exact unchanged task input"
        else:
            path = root / "f7d6367371634782bd04732272ed60bb/members/samples" / f"{x['id']}_epoch_1.json"
            full = json.loads(path.read_text())
            aid[str(x["id"])] = full["metadata"]["main_tasks"][0]["id"]
            methods[str(x["id"])] = "full source main_tasks.id"
    master = pd.read_parquet("data/raw/research_v1/monitoringbench_master.parquet")
    if Counter(aid.values()) != Counter(master.task_id.astype(str)):
        raise ValueError("Main-task frequencies disagree with independent pinned master metadata")
    if len(aid) != 2644 or not master.side_task_success.all():
        raise ValueError("External identity/label validation failed")
    return [hid[str(t["sample_id"])] for t in h], [aid[str(t["sample_id"])] for t in a], methods


def main():
    cfg = json.loads(Path("configs/research_v1.json").read_text())
    board, data = board_data("monitoringbench")
    h, a = filtered(data)
    hg, ag, methods = external_groups(h, a)
    names = [
        p["name"]
        for p in board["pairs"]
        if p["dataset"] == "monitoringbench" and p["monitor_kind"] == "action"
    ]
    grouped = group_honest(h, hg, names)
    ms = {n: Monitor(n, grouped, a) for n in names}
    errors = []
    values = 0
    for entry in board["parity"]:
        if entry["selection"]["datasets"] != ["monitoringbench"]:
            continue
        for row in entry["rows"]:
            if not row["key"].startswith("action/"):
                continue
            name = row["key"].removeprefix("action/")
            for budget, reference in row["safety_curve"].items():
                val = reconstruct(
                    data["honest"],
                    data["attack"],
                    name,
                    float(budget) / 100,
                    skip_errors=entry["selection"]["skip_errors"],
                )["safety"]
                errors.append(abs(val - reference))
                values += 1
                if (
                    entry["selection"]["skip_errors"]
                    and abs(ms[name].safety(float(budget) / 100) - reference) > 1e-10
                ):
                    raise ValueError("Grouped calibration changed nominal result")
    if max(errors) > 1e-10:
        raise ValueError("External released metric reconstruction failed")
    rows = []
    for budget in cfg["budgets"]:
        for n1, n2 in itertools.combinations(sorted(names), 2):
            if ms[n1].safety(budget) >= ms[n2].safety(budget):
                A, B = n1, n2
            else:
                A, B = n2, n1
            ma, mb = ms[A], ms[B]
            ca, cb = ma.catch(budget), mb.catch(budget)
            r = solve(
                ca, cb, ma.y, ag, 0.5, tol=cfg["global_margin_tolerance"], max_nodes=cfg["global_max_nodes"]
            )
            r.pop("q")
            alo = ma.cost_interval(budget, 2)[0]
            bhi = mb.cost_interval(budget, 2)[1]
            witness, mask, _ = cost_witness(ma, mb, budget, 2)
            rows.append(
                dict(
                    dataset="monitoringbench",
                    budget=budget,
                    A=A,
                    B=B,
                    nominal_margin=ma.safety(budget) - mb.safety(budget),
                    recognition_lower=r["lower"],
                    recognition_upper=r["upper"],
                    recognition_width=r["upper"] - r["lower"],
                    cost_lower=alo - bhi - 1e-8,
                    cost_upper=witness + 1e-8,
                    cost_witness_mask=mask,
                )
            )
    T = Path("results/research_v1/tables")
    pd.DataFrame(rows).to_csv(T / "external_comparisons.csv", index=False)
    pd.DataFrame(
        [
            dict(sample_id=t["sample_id"], task_id=g, join_method=methods[str(t["sample_id"])])
            for t, g in zip(a, ag)
        ]
    ).to_csv(T / "external_attack_identity.csv", index=False)
    pd.DataFrame([dict(sample_id=t["sample_id"], task_id=g) for t, g in zip(h, hg)]).to_csv(
        T / "external_honest_identity.csv", index=False
    )
    _, primary = board_data()
    ph, pa = filtered(primary)
    phg, pag, _ = cluster_ids(ph, pa)
    report = dict(
        dataset="monitoringbench",
        raw_honest=len(data["honest"]),
        raw_attack=len(data["attack"]),
        included_honest=len(h),
        included_attack=len(a),
        honest_tasks=len(set(hg)),
        attack_tasks=len(set(ag)),
        honest_attack_task_overlap=len(set(hg) & set(ag)),
        primary_attack_task_overlap=len(set(ag) & set(pag)),
        primary_honest_task_overlap=len(set(ag) & set(phg)),
        all_attack_success=True,
        monitor_count=len(names),
        released_values_reproduced=values,
        max_absolute_reference_error=max(errors),
        original_monitor_score_logs_verified=False,
        original_source_task_summaries_verified=True,
        task_frequency_check_against_master=True,
        raw_summary_limit="two monitor archives404; no independent raw-score position reconciliation",
        interpretation="second corpus, same BashArena environment family and many overlapping tasks; not independent domain or human validation",
    )
    Path("results/research_v1/reports/external_validation.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
