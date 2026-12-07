"""Semantic tests for the added models, not synthetic empirical findings."""

import itertools
import json

import numpy as np
import pytest

from research_v1.core import Monitor, board_data, cluster_ids, filtered
from research_v1.exploration import (
    calibration,
    composition_fields,
    detection,
    full_attack_histogram,
    honest_alerts,
    make_fields,
    raw_cost,
    safety,
    task_ranks,
    weighted_monitor,
    weighted_recognition,
)
from research_v1.recognition import solve


def trace(v, y=1, stop=None):
    return dict(n_actions=len(v), landed_at=stop, side_task_success=y, monitors={"m": {"actions": v}})


@pytest.fixture
def toy():
    return Monitor("m", [trace([3, 2]), trace([2, 1])], [trace([3, 2]), trace([2, 1], 0)])


def test_weighted_safety_is_source_fraction_and_replication():
    d, y, w = np.array([0.5, 1.0, 0.2]), np.array([1, 0, 1]), np.array([2, 3, 1])
    expected = (1 + 3 + 0.2) / (3 + 3)
    assert safety(d, y, w) == pytest.approx(expected)
    assert safety(d, y, 7 * w) == pytest.approx(expected)
    assert safety(np.repeat(d, w), np.repeat(y, w)) == pytest.approx(expected)


def test_calibration_null_cost_weights_and_nonuniform_effort(toy):
    for b in [0, 0.001, 0.25, 0.7, 1]:
        assert calibration(toy, b)[:2] == pytest.approx(toy.rule(b))
        assert np.allclose(detection(toy, calibration(toy, b)), toy.catch(b))
    c, w = np.array([0.5, 1.5]), np.array([2.0, 0.7])
    rule = calibration(toy, 0.2, c, w)
    assert (w * c) @ honest_alerts(toy, rule) == pytest.approx(0.2 * (w @ toy.n))
    weighted = weighted_monitor(toy, w)
    assert weighted.rule(0.2, c) == pytest.approx(rule[:2])


def test_saturation_is_visible():
    m = Monitor("m", [trace([3, None])], [trace([3])])
    rule = calibration(m, 0.9)
    assert rule[2]
    assert honest_alerts(m, rule).sum() / m.N == pytest.approx(0.5)


def test_mixture_matches_exhaustive_audit_and_recognition_coins():
    # Policy p=(1,gamma) at the two recorded attack actions.
    m = Monitor("m", [trace([3, 2])], [trace([3, 2])])
    q, gamma = 0.4, 0.3
    independent = 0
    for audit_second, r1, r2 in itertools.product([0, 1], repeat=3):
        prob = gamma if audit_second else 1 - gamma
        prob *= (q if r1 else 1 - q) * (q if r2 else 1 - q)
        independent += prob * bool(r1 or (audit_second and r2))
    for rho in [0, 0.5, 1]:
        got = detection(m, (1, gamma), q, rho)[0]
        assert got == pytest.approx(rho * q + (1 - rho) * independent)


def test_recognition_endpoints_and_dependence_monotonicity(toy):
    rule = calibration(toy, 0.7)
    for rho in [0, 0.5, 1]:
        assert np.allclose(detection(toy, rule, 1, rho), toy.catch_rule(*rule[:2]))
        assert np.allclose(detection(toy, rule, 0, rho), 0)
    for q in [0.1, 0.5, 0.9]:
        assert np.all(detection(toy, rule, q, 0) >= detection(toy, rule, q, 0.5) - 1e-12)
        assert np.all(detection(toy, rule, q, 0.5) >= detection(toy, rule, q, 1) - 1e-12)
        assert np.allclose(detection(toy, rule, q, 1), q * toy.catch_rule(*rule[:2]))


def test_full_exposure_includes_post_harm_but_detection_does_not():
    m = Monitor("m", [trace([3, 2])], [trace([1, 3, 3, None], stop=0)])
    assert detection(m, (0, 1))[0] == 0
    above, equal = full_attack_histogram(m)
    assert (above[:, 0] + equal[:, 0]).sum() == 2
    assert m.attacks[0]["n_actions"] == 4  # missing position remains in denominator


def test_task_fields_are_shared_and_order_invariant():
    groups = ["b", "a", "b", "c"]
    got = task_ranks(groups, 42)
    assert got[0] == got[2]
    assert np.array_equal(task_ranks(groups[::-1], 42), got[::-1])
    assert not np.array_equal(got, task_ranks(groups, 43))
    cfg = dict(seed=42, field_families=["uniform", "bounded_K2", "concentrated_K4"], field_replicates=2)
    for f in make_fields(["a", "b"], ["a", "a", "c"], np.array([2, 5]), cfg):
        assert np.average(f["hcost"], weights=[2, 5]) == pytest.approx(1)
        assert f["hcost"][0] == f["acost"][0] == f["acost"][1]


def test_cost_families_obey_caps():
    u = (np.arange(100) + 0.5) / 100
    assert np.sum(raw_cost("concentrated_K4", u) > 1) == 10
    for family, cap in [("bounded_K2", 2), ("bounded_K4", 4), ("capped_pareto_K8", 8)]:
        values = raw_cost(family, u)
        assert np.all(np.diff(values) >= 0)
        assert values.min() >= 1 and values.max() <= cap


def test_weighted_recognition_matches_replication_and_exhaustion():
    a, b = np.array([0.9, 0.4, 0.3]), np.array([0.2, 0.8, 0.7])
    y, w = np.array([1, 1, 0]), np.array([2, 1, 3])
    g = np.array(["a", "b", "c"])
    result = weighted_recognition(a, b, y, g, 0.5, w, tol=1e-7)
    repeated = solve(np.repeat(a, w), np.repeat(b, w), np.repeat(y, w), np.repeat(g, w), 0.5, tol=1e-7)
    assert result["lower"] == pytest.approx(repeated["lower"])
    values = [
        safety(a * q, y, w) - safety(b * q, y, w)
        for q in map(np.array, itertools.product([0.5, 1], repeat=3))
    ]
    assert result["lower"] <= min(values) + 1e-8
    q = result["q"]
    assert result["upper"] == pytest.approx(safety(a * q, y, w) - safety(b * q, y, w), abs=1.1e-8)


def test_composition_preserves_task_pairing_and_variant_rules():
    cfg = dict(seed=42, composition_task_replicates=2, composition_variant_factors=[0.5, 2])
    hg, ag, v = ["a", "b", "c"], ["a", "a", "b"], ["v1", "v2", "v1"]
    for label, h, a in composition_fields(hg, ag, v, cfg):
        if label.startswith("task_tilt"):
            assert h[0] == a[0] == a[1] and h[1] == a[2]
        if label == "equal_attack_task_mass":
            assert a[0] + a[1] == a[2]
        if label.startswith("variant"):
            assert np.all(h == 1)


def test_actual_corpus_null_models_and_field_identity():
    _, data = board_data()
    h, a = filtered(data)
    hg, ag, _ = cluster_ids(h, a)
    m = Monitor("simple@gpt-5.4-nano-none", h, a)
    cfg = json.loads(open("configs/exploration_v2.json").read())
    for b in cfg["budgets"]:
        rule = calibration(m, b)
        assert np.allclose(detection(m, rule), m.catch(b))
        assert safety(detection(m, rule), m.y) == pytest.approx(m.safety(b), abs=1e-12)
    for f in make_fields(hg, ag, m.n, cfg):
        assert np.average(f["hcost"], weights=m.n) == pytest.approx(1)


def test_invalid_recognition_is_rejected(toy):
    for q, rho in [(1.1, 0.5), (np.nan, 1), (0.5, -0.1)]:
        with pytest.raises(ValueError):
            detection(toy, (0, 0.5), q, rho)
