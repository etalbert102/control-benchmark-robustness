#!/usr/bin/env python3
"""Validate saved minima/witnesses, common rankings and conditional knowledge sets."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from research_v1.exploration import safety
from research_v1.measurement_v4 import apply_query_intervals, policy_envelope
from research_v1.polytope_v4 import mean_rows, solve
from research_v1.structure import recognition_screen, source_gradient
from research_v1.study_v4 import ROOT, T, field_cost, integrity, load, options


def main():
    cfg, h, attacks, hg, ag, tasks, inv, pairs, ms = load()
    protected = integrity()
    tau = cfg["strict_reversal_margin"]
    opts = options(cfg)
    independent = json.loads(Path("results/research_v1/verification_v4/independent_checks.json").read_text())
    assert independent["exact_checks"]["cases"] == 30618 and independent["exact_checks"]["vertices"] == 142884
    assert independent["random_checks"]["cases"] == 5000
    roots = pd.read_csv(T / "recognition_targeting_roots.csv")
    assert len(roots) == 1224 and not roots.duplicated(["pair", "statistic"]).any()
    witness = np.load(ROOT / "targeting_witnesses.npz")
    assert np.array_equal(witness["task_ids"], tasks)
    lookup = pairs.set_index("pair")
    w = np.bincount(inv).astype(float)
    checked_witnesses = 0
    max_error = 0.0
    catches = {(name, b): m.catch(b) for name, m in ms.items() for b in cfg["budgets"]}
    for r in roots.itertuples():
        p = lookup.loc[r.pair]
        A, B = ms[p.A], ms[p.B]
        ca, cb = catches[p.A, p.budget], catches[p.B, p.budget]
        x = float(r.lower)
        if r.statistic == "distance_from_perfect":
            lo, hi, mat, rhs = 1 - x, 1.0, None, None
        elif r.statistic == "heterogeneity_at_mean_075":
            lo, hi = max(0.5, 0.75 - x), min(1.0, 0.75 + x)
            mat, rhs = mean_rows(w, 0.75, 0.75)
        else:
            lo, hi = 0.5, 1.0
            mat, rhs = mean_rows(w, 1 - x, 1.0)
        bound = solve(ca, cb, A.y, ag, lo, hi, mat, rhs, **opts)
        assert bound["feasible"] and bound["lower"] > -tau - 1e-8
        if np.isfinite(r.upper):
            q = witness[f"{r.pair}_{r.statistic}"]
            assert np.all(q >= -1e-8) and np.all(q <= 1 + 1e-8)
            if r.statistic == "distance_from_perfect":
                assert q.min() >= 1 - r.upper - 1e-7
            elif r.statistic == "heterogeneity_at_mean_075":
                assert (
                    np.max(np.abs(q - 0.75)) <= r.upper + 1e-7 and abs(np.average(q, weights=w) - 0.75) < 1e-7
                )
                assert q.min() >= 0.5 - 1e-7
            else:
                assert np.average(1 - q, weights=w) <= r.upper + 1e-7 and q.min() >= 0.5 - 1e-7
            actual = safety(ca * q[inv], A.y) - safety(cb * q[inv], B.y)
            assert actual < -tau + 1e-8 and r.upper >= r.lower
            checked_witnesses += 1
    concentration = pd.read_csv(T / "failure_concentration.csv")
    assert len(concentration) == 408
    for r in concentration.itertuples():
        p = lookup.loc[r.pair]
        A, B = ms[p.A], ms[p.B]
        ca, cb = catches[p.A, p.budget], catches[p.B, p.budget]
        ga, _ = source_gradient(ca, A.y, ag)
        gb, _ = source_gradient(cb, B.y, ag)
        s = recognition_screen(ca, cb, A.y, ag, 0.5)
        k = max(int(r.support_lower) - 1, 0)
        lower = s["nominal"] - 0.5 * np.sort(np.maximum(ga - gb, 0))[::-1][:k].sum() - s["remainder_A"]
        assert lower > -tau - 1e-8
        for kind, upper in [("support_q", r.support_upper), ("hhi_q", r.upper_hhi)]:
            if not np.isfinite(upper):
                continue
            q = witness[f"{r.pair}_{kind}"]
            actual = safety(ca * q[inv], A.y) - safety(cb * q[inv], B.y)
            assert actual < -tau + 1e-8 and q.min() >= 0.5 - 1e-7 and q.max() <= 1 + 1e-7
            if kind == "support_q":
                assert int(np.sum(q < 1 - 1e-8)) <= upper
            else:
                failure = 1 - q
                assert abs(failure.mean() - 0.25) < 1e-7
                assert failure @ failure / failure.sum() ** 2 <= upper + 1e-7 and r.lower_hhi <= upper + 1e-7
            checked_witnesses += 1
    joint = pd.read_csv("results/research_v1/exploration_v2/tables/joint_grid.csv").query(
        "budget==.005 and epsilon==.5"
    )
    deps = pd.read_csv(T / "dependence_bounds.csv")
    dw = np.load(ROOT / "dependence_witnesses.npz")
    matched = np.array([g in set(hg) for g in tasks])
    hlookup = {g: i for i, g in enumerate(hg)}
    for r in deps.itertuples():
        if not np.isfinite(r.minimum_absolute_covariance_upper):
            continue
        p = lookup.loc[r.pair]
        A, B = ms[p.A], ms[p.B]
        old = joint[(joint.pair == r.pair) & (joint.K == r.K)].iloc[0]
        c = field_cost(A, B, p.budget, r.K, old.witness_kind, old.witness_mask)
        q = dw[f"{r.pair}_K{r.K:g}"]
        lc = np.array([c[hlookup[g]] for g in tasks[matched]])
        covariance = float(np.mean((lc - lc.mean()) * (1 - q[matched])))
        assert abs(covariance) <= r.minimum_absolute_covariance_upper + 1e-8
        assert (
            safety(A.catch(p.budget, c) * q[inv], A.y) - safety(B.catch(p.budget, c) * q[inv], B.y)
            < -tau + 1e-8
        )
        checked_witnesses += 1

    b = cfg["primary_budget"]
    primary = pairs[pairs.budget == b]
    names = sorted(ms)
    ai = np.array([names.index(p.A) for p in primary.itertuples()])
    bi = np.array([names.index(p.B) for p in primary.itertuples()])
    larger = primary.nominal_margin.to_numpy() >= 0.01
    fields = np.load(ROOT / "shared_fields.npz")
    summary = pd.read_csv(T / "shared_field_summary.csv").set_index("field")
    assert len(summary) == 544

    def field_values(c, q):
        return np.array([safety(ms[n].catch(b, c) * q[inv], ms[n].y) for n in names])

    for name, c, q in zip(fields["field_ids"], fields["costs"], fields["q"]):
        assert abs(np.average(c, weights=ms[names[0]].n) - 1) < 1e-9 and c.max() / c.min() <= 2 + 1e-8
        assert q.min() >= 0.5 - 1e-8 and q.max() <= 1 + 1e-8
        value = field_values(c, q)
        reverse = value[ai] - value[bi] < -tau
        assert int(reverse.sum()) == summary.loc[name, "reversals"]
        assert int((reverse & larger).sum()) == summary.loc[name, "larger_gap_reversals"]
    refined = pd.read_csv(T / "simultaneous_targeting_refined.csv")
    for r in refined.itertuples():
        radius = r.certified_radius_lower
        not_protected = 0
        env = {
            name: policy_envelope(m, b, 2, np.full(len(h), max(0.5, 1 - radius)), np.full(len(h), 1 + radius))
            for name, m in ms.items()
        }
        for p in primary.itertuples():
            res = solve(
                env[p.A][0], env[p.B][1], ms[p.A].y, ag, 0.75 - 0.25 * radius, 0.75 + 0.25 * radius, **opts
            )
            not_protected += res["lower"] <= -tau
        assert not_protected < r.simultaneous_reversals
        if np.isfinite(r.feasible_radius_upper):
            j = list(fields["field_ids"]).index(r.witness)
            fraction = r.witness_fraction
            c = 1 + fraction * (fields["costs"][j] - 1)
            q = 0.75 + fraction * (fields["q"][j] - 0.75)
            values = field_values(c, q)
            assert np.sum(values[ai] - values[bi] < -tau) >= r.simultaneous_reversals
            radius = max(np.max(np.abs(c - 1)), 4 * np.max(np.abs(q - 0.75)))
            assert abs(radius - r.feasible_radius_upper) < 1e-9

    states = pd.read_csv(T / "measurement_states.csv").fillna({"parent": ""})
    intervals = pd.read_csv(T / "measurement_intervals.csv")
    assert len(states) == 264 and len(intervals) == 264 * 136
    truth = np.load(ROOT / "measurement_truths.npz")
    truths = list(truth["truth_ids"])
    actual = {}
    for i, name in enumerate(truths):
        actual[name] = field_values(truth["costs"][i], truth["q"][i])
    indexed = {k: d.set_index("pair").loc[primary.pair] for k, d in intervals.groupby("state")}
    for s in states.itertuples():
        d = indexed[s.state]
        value = actual[s.truth][ai] - actual[s.truth][bi]
        assert np.all(d.lower <= value + 1e-7) and np.all(d.upper >= value - 1e-7)
        assert np.all(d.lower <= d.upper + 1e-7)
        if s.parent:
            parent = indexed[s.parent]
            assert np.all(d.lower >= parent.lower - 1e-10) and np.all(d.upper <= parent.upper + 1e-10)
        if s.label == "normalized_mean_cost":
            parent = indexed[s.parent]
            assert np.array_equal(d.lower, parent.lower) and np.array_equal(d.upper, parent.upper)
    rankings = pd.read_csv(T / "measurement_query_rankings.csv")
    refits = 0
    for s in states[
        (states.label == "case_intervals")
        & (states.parameter_queries == 50)
        & states.strategy.isin(["disagreement", "random_0"])
    ].itertuples():
        i = truths.index(s.truth)
        c0, q0 = truth["costs"][i], truth["q"][i]
        K = s.prior_cost_ratio
        nq = 50 if s.allocation == "recognition_only" else 0 if s.allocation == "cost_only" else 25
        nc = 50 - nq
        qr = (
            rankings[(rankings.strategy == s.strategy) & (rankings.parameter == "recognition")]
            .sort_values("rank")
            .position.to_numpy(int)
        )
        cr = (
            rankings[(rankings.strategy == s.strategy) & (rankings.parameter == "cost")]
            .sort_values("rank")
            .position.to_numpy(int)
        )
        cl, ch = apply_query_intervals(c0, cr[:nc], np.full(len(h), 1 / K), np.full(len(h), K), 0.1)
        ql, qh = apply_query_intervals(q0, qr[:nq], np.full(len(tasks), 0.5), np.ones(len(tasks)), 0.05)
        for p in primary.iloc[[0, 68, 135]].itertuples():
            la, ha, *_ = policy_envelope(ms[p.A], b, K, cl, ch)
            lb, hb, *_ = policy_envelope(ms[p.B], b, K, cl, ch)
            lo = solve(la, hb, ms[p.A].y, ag, ql, qh, **opts)
            hi = solve(lb, ha, ms[p.A].y, ag, ql, qh, **opts)
            stored = indexed[s.state].loc[p.pair]
            max_error = max(
                max_error, abs(lo["lower"] - stored.raw_lower), abs(-hi["lower"] - stored.raw_upper)
            )
            refits += 1
    assert max_error < 1e-8
    surrogate = pd.read_csv(T / "measurement_surrogate_optimality.csv")
    assert np.all(surrogate.actual_linear_width_reduction <= surrogate.outcome_known_surrogate_upper + 1e-10)
    precision = pd.read_csv(T / "human_measurement_precision_gap.csv")
    assert list(precision.repeated_successes_per_case_for_floor_09) == [51, 59, 66]
    assert np.all(precision.mean_samples_for_halfwidth_0025 == 2952)
    verification = dict(
        status="passed",
        protected_prior_files=protected,
        targeting_roots_checked=len(roots),
        feasible_targeting_witnesses_checked=checked_witnesses,
        shared_fields_replayed=len(summary),
        simultaneous_lower_and_upper_bounds_checked=len(refined),
        measurement_states_checked=len(states),
        measurement_intervals_contain_truth=len(intervals),
        measurement_pair_refits=refits,
        max_measurement_refit_error=max_error,
        independent_rational_cases=30618,
        scope="fresh-context AI plus numerical checks, not human peer review or actual human observations",
        source_hashes={
            str(p): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [
                Path("configs/targeting_measurement_v4.json"),
                *sorted(Path("src/research_v1").glob("*v4.py")),
                *sorted(Path("scripts").glob("*v4.py")),
            ]
        },
        files={
            str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(ROOT.rglob("*"))
            if p.is_file() and p.name != "validation.json"
        },
    )
    (ROOT / "validation.json").write_text(json.dumps(verification, indent=2) + "\n")
    print(
        json.dumps({k: v for k, v in verification.items() if k not in {"files", "source_hashes"}}, indent=2)
    )


if __name__ == "__main__":
    main()
