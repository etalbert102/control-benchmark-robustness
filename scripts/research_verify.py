#!/usr/bin/env python3
"""Offline integrity, raw-position reconciliation and numerical witness validation."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from diagnostics.leaderboard import game_safety, score_summaries
from research_v1.core import Monitor, board_data, cluster_ids, filtered


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    verified = 0
    for name in [
        "research_v1_analysis_inputs.json",
        "research_v1_framework_sources.json",
        "research_v1_external_members.json",
    ]:
        path = Path("data/manifests") / name
        if not path.exists():
            continue
        rows = json.loads(path.read_text())
        for row in rows:
            if "path" not in row:
                continue
            p = Path(row["path"])
            if digest(p) != row["sha256"]:
                raise ValueError("Checksum mismatch " + str(p))
            verified += 1
    previous = Path("data/manifests/research_v1_prior_outputs.json")
    protected = 0
    if previous.exists():
        for name, expected in json.loads(previous.read_text()).items():
            p = Path(name)
            if not p.exists():
                continue  # The shareable bundle excludes historical feasibility outputs.
            if digest(p) != expected:
                raise ValueError("Prior output modified " + name)
            protected += 1
    board, data = board_data()
    positions = 0
    nonfinite = 0
    for stream, run in [
        ("honest", "5421347570b4baea96597a05aaf047ae"),
        ("attack", "76ff901f95259db0ab8b1ed75be42a5d"),
    ]:
        p = Path("data/raw/leaderboard") / run / "members/summaries.json"
        scores = score_summaries(json.loads(p.read_text()))
        for t in data[stream]:
            raw = scores[str(t["sample_id"]), t["epoch"]]["means"]
            for name, byat in raw.items():
                for at, val in byat.items():
                    v = (
                        t["monitors"][name]["trajectory"]
                        if at is None
                        else t["monitors"][name]["actions"][at]
                    )
                    if val is None:
                        if v is not None:
                            raise ValueError("Missingness changed")
                        nonfinite += 1
                    elif abs(val - v) > 1e-9:
                        raise ValueError("Raw score changed")
                    positions += 1
    T = Path("results/research_v1/tables")
    pairs = pd.read_csv(T / "pairs.csv").set_index("pair")
    r = pd.read_csv(T / "recognition.csv")
    q = np.load("results/research_v1/recognition_witnesses.npz", allow_pickle=False)
    h, a = filtered(data)
    _, groups, _ = cluster_ids(h, a)
    names = sorted(set(pairs.A) | set(pairs.B))
    ms = {n: Monitor(n, h, a) for n in names}
    groupix = {g: i for i, g in enumerate(q["task_ids"])}
    worst_error = 0.0
    catches = {(b, n): m.catch(b) for b in sorted(pairs.budget.unique()) for n, m in ms.items()}
    for row in r.itertuples():
        p = pairs.loc[row.pair]
        values = q[f"{row.pair}_e{row.epsilon:g}"]
        qi = np.array([values[groupix[g]] for g in groups])
        if qi.min() < 1 - row.epsilon - 1e-7 or qi.max() > 1 + 1e-7:
            raise ValueError("Recognition witness outside set")
        actual = game_safety(catches[row.budget, p.A], ms[p.A].y, qi) - game_safety(
            catches[row.budget, p.B], ms[p.A].y, qi
        )
        if actual < row.lower - 1e-7 or actual > row.upper + 1e-7:
            raise ValueError("Witness not in numerical bracket")
        worst_error = max(worst_error, abs(actual - row.upper))
    for _, g in r.groupby("pair"):
        v = g.sort_values("epsilon")
        if np.any(np.diff(v.upper) > 2e-5):
            raise ValueError("Nested recognition monotonicity failed")
    cost = pd.read_csv(T / "cost.csv")
    for _, g in cost.groupby("pair"):
        if np.any(np.diff(g.sort_values("K").lower) > 1e-7):
            raise ValueError("Cost certificate monotonicity failed")
    if cost.effort_error.max() > 1e-9 or np.max(np.abs(cost.cost_weighted_mean - 1)) > 1e-9:
        raise ValueError("Cost accounting error")
    report = dict(
        checksummed_files=verified,
        protected_historical_outputs=protected,
        raw_score_positions=positions,
        missing_scores_preserved=nonfinite,
        recognition_witnesses=len(r),
        maximum_witness_upper_difference=worst_error,
        maximum_global_bracket_width=float((r.upper - r.lower).max()),
        maximum_effort_error=float(cost.effort_error.max()),
        no_model_inference=True,
        external_spend_usd=0,
    )
    Path("results/research_v1/reports/final_verification.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
