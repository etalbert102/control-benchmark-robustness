#!/usr/bin/env python3
"""Release checks for complete coverage, saved witness feasibility and integrity."""

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from research_v1.linuxarena_v5 import OUT, TABLES, integrity, load


def main():
    cfg, panel, monitors, hg, ag = load()
    expected = dict(
        pairs=84,
        cost=588,
        recognition=504,
        joint=168,
        uniform=252,
        cluster_stability=3600,
        environment_deletions=2520,
    )
    frames = {name: pd.read_csv(TABLES / f"{name}.csv") for name in expected}
    for name, count in expected.items():
        assert len(frames[name]) == count, (name, len(frames[name]), count)
    assert len(monitors) == 7 and len(panel["honest"]) == 200 and len(panel["attack"]) == 92
    assert len(set(ag)) == 67 and len(set(hg)) == 200
    assert len(set(ag) & set(hg)) == 13
    assert sum(t["side_task_success"] for t in panel["attack"]) == 90
    for _, group in frames["pairs"].groupby("budget"):
        assert len(group) == 21 and group.primary.sum() == 10
    witnesses = np.load(OUT / "witnesses.npz")
    np.testing.assert_array_equal(witnesses["q_task_order"], np.unique(ag))
    np.testing.assert_array_equal(witnesses["cost_task_order"], hg)
    witness_count = 0
    for mechanism, parameter in [("cost", "K"), ("recognition", "epsilon"), ("joint", "K")]:
        frame = frames[mechanism]
        assert np.all(frame.lower <= frame.upper + 1e-10)
        for _, group in frame.groupby("pair_id"):
            group = group.sort_values(parameter)
            assert np.all(np.diff(group.lower) < cfg["global_tolerance"])
            assert np.all(np.diff(group.upper) < cfg["global_tolerance"])
        for row in frame.itertuples():
            c = witnesses[row.witness_key + "_cost"]
            q = witnesses[row.witness_key + "_q"]
            K = row.K if mechanism != "recognition" else 1
            eps = row.epsilon if mechanism != "cost" else 0
            assert min(c) > 0 and max(c) / min(c) <= K + 1e-9
            assert abs(np.average(c, weights=monitors[row.better].n) - 1) < 1e-10
            assert len(q) == len(set(ag)) and np.min(q) >= 1 - eps - 1e-8 and np.max(q) <= 1 + 1e-8
            inv = np.unique(ag, return_inverse=True)[1]
            actual = monitors[row.better].safety(row.budget, c, q[inv]) - monitors[row.worse].safety(
                row.budget, c, q[inv]
            )
            assert abs(actual + cfg["numerical_padding"] - row.upper) < 1e-8
            if row.status == "feasible_reversal":
                assert actual < -cfg["order_tolerance"]
            if row.status == "preserved":
                assert row.lower > cfg["order_tolerance"]
            witness_count += 1
    cost_zero = frames["cost"].query("K==1")
    q_zero = frames["recognition"].query("epsilon==0")
    for frame in [cost_zero, q_zero]:
        assert np.max(abs(frame.upper - frame.nominal_margin)) < 2e-8
        assert np.max(abs(frame.lower - frame.nominal_margin)) < 2e-8
    draws = json.loads((OUT / "bootstrap_draws.json").read_text())
    assert len(draws) == 120 and all(len(d) == len(set(hg) | set(ag)) for d in draws)
    for (_, _, mechanism), group in frames["cluster_stability"].groupby(["better", "worse", "mechanism"]):
        assert len(group) == 120 and group.replicate.nunique() == 120
    assert frames["environment_deletions"].deleted_environment.nunique() == 10
    parity = pd.read_csv(TABLES / "publication_parity.csv")
    assert len(parity) == 7 and parity.agrees.all()
    # Guard the readable headline against an accidental table/report mismatch.
    recognition = frames["recognition"].query("primary and budget==.005 and epsilon==.5")
    assert len(recognition) == 10 and (recognition.status == "preserved").all()
    for mech in ["cost", "joint"]:
        selected = frames[mech].query("primary and budget==.005 and K==2")
        assert (selected.status == "preserved").sum() == 9
        assert (selected.status == "feasible_reversal").sum() == 1
    for doc in [Path("docs/linuxarena_transfer_findings.md")]:
        for target in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
            if not target.startswith(("https:", "http:", "#")):
                assert (doc.parent / target.split("#")[0]).exists(), target
    report = dict(
        status="passed",
        checked_table_rows={n: len(x) for n, x in frames.items()},
        saved_witnesses_verified=witness_count,
        prior_files_unchanged=integrity(),
        all_declared_pairs_and_budgets=True,
        special_cases=True,
        monotone_bound_envelopes=True,
        report_links=True,
        scientific_scope="conditional fixed recorded trajectories, not human estimates",
    )
    (OUT / "release_validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
