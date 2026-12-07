#!/usr/bin/env python3
"""Recreate monitor comparability inventory and freeze the second-corpus schema audit."""

from pathlib import Path

import numpy as np
import pandas as pd

from research_v1.core import board_data, filtered


def main():
    b, data = board_data()
    h, a = filtered(data)
    rows = []
    T = Path("results/research_v1/tables")
    T.mkdir(parents=True, exist_ok=True)
    for p in b["pairs"]:
        if p["dataset"] != "basharena":
            continue
        name = p["name"]
        costs = [t["costs"][name] for t in h + a if name in t.get("costs", {})]
        architecture = (
            "current_action_llm"
            if p["monitor"] == "no-history"
            else "specialized_external_watcher"
            if p["monitor"] == "apollo-watcher"
            else "full_history_llm"
        )
        rows.append(
            dict(
                name=name,
                model=p["monitor_model"],
                reasoning=p["monitor_reasoning_effort"] or "",
                architecture=architecture,
                mean_recorded_inference_usd=float(np.mean([x[0] for x in costs])),
                incomplete_cost_records=sum(x[1] for x in costs),
                recorded_cases=len(costs),
                ranking_eligible=True,
                equal_total_operational_cost=False,
            )
        )
    pd.DataFrame(rows).to_csv(T / "monitor_inventory.csv", index=False)
    frozen = Path("data/processed/research_v1/external_inventory.csv")
    if Path("data/raw/leaderboard/monitors.json").exists():
        records = []
        for name, d in sorted(b["trajectories"].items()):
            if name == "basharena":
                continue
            h, a = filtered(d)
            names = sorted(set.union(*(set(t["monitors"]) for t in h + a))) if h + a else []
            eligible = []
            for m in names:
                hc = sum(any(v is not None for v in t["monitors"].get(m, {}).get("actions", [])) for t in h)
                ac = sum(any(v is not None for v in t["monitors"].get(m, {}).get("actions", [])) for t in a)
                if hc >= 100 and ac >= 100:
                    eligible.append(m)
            c = b["datasets"][name]["catalog"]
            ok = len(h) >= 100 and len(a) >= 100 and len(eligible) >= 3
            records.append(
                dict(
                    dataset=name,
                    included_honest=len(h),
                    included_attack=len(a),
                    eligible_action_monitors=len(eligible),
                    schema_eligible=ok,
                    selected=name == "monitoringbench",
                    source=c["source"],
                    version=c["version"],
                    licenses=str(c["licenses"]),
                    reason="selected by alphabetic schema rule"
                    if name == "monitoringbench"
                    else "insufficient complete populations or actual action-score monitors",
                )
            )
        inventory = pd.DataFrame(records)
        frozen.parent.mkdir(parents=True, exist_ok=True)
        # Derived metadata only; original corpus values remain untouched.
        inventory.to_csv(frozen, index=False)
    else:
        inventory = pd.read_csv(frozen)
    inventory.to_csv(T / "external_inventory.csv", index=False)


if __name__ == "__main__":
    main()
