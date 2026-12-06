#!/usr/bin/env python3
"""Check substantive reproduction references and pilot invariants, not file existence."""

import json

import numpy as np
import pandas as pd


def main():
    reproduction = json.load(open("results/reports/reproduction.json"))
    assert all(r["matches_three_decimal_rounding"] for r in reproduction["bcb"].values())
    splits = pd.read_csv("results/tables/bcb_reproduction_splits.csv")
    assert splits.groupby("policy").size().to_dict() == {"gepa_selective":50, "random_always":50}
    nonempty = (splits.caught+splits.escaped)>0
    assert (~nonempty).sum() == 1  # source convention: no absorbing event counts as safe
    assert (splits.loc[~nonempty, "safety"] == 1).all()
    np.testing.assert_allclose(splits.loc[nonempty, "safety"],
                               splits.loc[nonempty, "caught"] /
                               (splits.loc[nonempty, "caught"]+splits.loc[nonempty, "escaped"]))
    decision = pd.read_csv("results/tables/bcb_reproduction_decisions.csv")
    assert not decision.duplicated(["split", "policy", "pid"]).any()
    assert (decision.flagged == (decision.monitor >= decision.audit_threshold)).all()
    costs = pd.read_csv("results/tables/shared_cost_sensitivity.csv")
    config = json.load(open("configs/pilot.json"))
    for col in ("workload_nano", "workload_gemini"):
        np.testing.assert_allclose(costs[col], config["audit_budget"], atol=1e-12, rtol=0)
    unit = costs[np.isclose(costs.ratio, 1)]
    assert unit.nano.nunique() == unit.gemini.nunique() == 1
    allocation = pd.read_csv("results/tables/recognition_allocation.csv")
    assert allocation[["nano", "gemini"]].ge(0).all().all()
    assert allocation[["nano", "gemini"]].le(1).all().all()
    summary = json.load(open("results/reports/pilot.json"))
    # A data-certified dominance result must agree with every shared-recognition scenario.
    if summary["pointwise_dominance"]:
        assert allocation.advantage.min() >= -1e-12
    assert len(pd.read_csv("results/tables/task_bootstrap.csv")) == config["bootstrap_replicates"]
    print("Reference numbers, joins, source decisions, exact effort, shared-cost null, and dominance validated.")


if __name__ == "__main__":
    main()
