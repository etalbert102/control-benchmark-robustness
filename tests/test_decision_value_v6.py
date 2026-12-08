"""Selection/regret semantics, feasible shared fields and mathematical nulls."""

import itertools
from types import SimpleNamespace

import numpy as np
import pytest

from research_v1.core import Monitor
from research_v1.decision_value_v6 import (
    extreme_effort_cost,
    feasible_q,
    finite_regret,
    frontier,
    objective_choices,
    q_min,
    regret_intervals,
    scenario_fields,
)


def test_regret_identity_uses_common_scenario_not_separate_minima():
    performance = np.array([[1.0, 0.0, 0.6], [0.0, 1.0, 0.6]])
    contrast = performance[:, :, None] - performance[:, None, :]
    minimum = contrast.min(axis=0)
    lower, upper = regret_intervals(minimum, minimum)
    np.testing.assert_allclose(lower, [1, 1, 0.4])
    np.testing.assert_allclose(upper, finite_regret(performance).max(axis=0))
    # Differences of marginal minima would incorrectly give C zero regret.
    separate = performance.min(axis=0).max() - performance.min(axis=0)
    assert separate[2] == 0 and lower[2] == pytest.approx(0.4)


def test_non_dominated_does_not_mean_potentially_optimal():
    actual = np.array([[1.0, 0.0, 0.6], [0.0, 1.0, 0.6]])
    minimum = (actual[:, :, None] - actual[:, None, :]).min(axis=0)
    outer, inner = frontier(minimum, actual)
    np.testing.assert_array_equal(outer, [True, True, True])
    np.testing.assert_array_equal(inner, [True, True, False])


def test_uniform_dominance_proves_zero_regret_and_removes_alternatives():
    performance = np.array([[0.9, 0.7, 0.3], [0.8, 0.7, 0.6]])
    minimum = (performance[:, :, None] - performance[:, None, :]).min(axis=0)
    low, high = regret_intervals(minimum, minimum)
    assert high[0] == 0
    np.testing.assert_array_equal(frontier(minimum, performance)[0], [True, False, False])
    assert np.all(low[1:] > 0)


def test_choice_ties_are_order_invariant_and_bounds_remain_ambiguous():
    for order in itertools.permutations(["a", "b", "c"]):
        chosen, compatible, gap = objective_choices(order, [0.5] * 3, [0.7] * 3, True)
        assert chosen == "a" and set(compatible) == set(order) and gap == pytest.approx(0.2)
    chosen, compatible, gap = objective_choices(["a", "b"], [0.4, 0.3], [0.41, 0.35], True)
    assert chosen == "a" and compatible == ["a"] and gap == 0


def test_single_source_fraction_recognition_minimum_is_uniform_floor():
    c = np.array([0.9, 0.3, 0.7])
    y = np.array([1, 1, 0])
    groups = np.array(["a", "a", "b"])
    value, q, _ = q_min(c, y, groups, dict(epsilon=0.5, mean_q_floor=None))
    assert np.all(q == 0.5)
    from research_v1.linuxarena_v5 import fraction

    assert value == pytest.approx(fraction(c * 0.5, y))
    for qa, qb in itertools.product(np.linspace(0.5, 1, 9), repeat=2):
        assert fraction(c * np.array([qa, qa, qb]), y) >= value - 1e-12


def test_mean_recognition_constraint_preserves_task_weighting():
    condition = dict(epsilon=0.5, mean_q_floor=0.9)
    value, q, residual = q_min(np.array([1.0, 0.2]), np.ones(2), ["a", "b"], condition)
    assert value == pytest.approx(0.5, abs=1e-9)
    np.testing.assert_allclose(q, [0.8, 1], atol=1e-9)
    feasible_q(q, np.array(["a", "b"]), condition)
    assert residual < 1e-7
    with pytest.raises(AssertionError):
        feasible_q(np.array([0.5, 0.5]), np.array(["a", "b"]), condition)


def test_maximum_effort_witness_matches_exact_marginal_extremum():
    def record(v):
        return dict(n_actions=1, landed_at=None, side_task_success=True, monitors=dict(x=dict(actions=[v])))

    m = Monitor("x", [record(9), record(1)], [record(8)])
    for K in [1, 1.5, 2, 4]:
        c = extreme_effort_cost(m, 0.25, K)
        assert np.average(c, weights=m.n) == pytest.approx(1)
        assert max(c) / min(c) <= K + 1e-12
        actual = c @ m.alerts(0.25) / m.N
        assert actual == pytest.approx(m.effort_extrema(0.25, K)[1])
        assert c @ m.alerts(0.25, c) / m.N == pytest.approx(0.25)


def test_untargeted_fields_preserve_ids_pairing_and_exposure_ties_under_permutation():
    def panel(hi, ai):
        hg = np.array(["a", "b", "c"])[hi]
        ag = np.array(["a", "c", "c"])[ai]
        tasks, inv = np.unique(ag, return_inverse=True)
        attack = [dict(n_actions=x) for x in np.array([2, 1, 3])[ai]]
        return dict(
            hg=hg,
            ag=ag,
            tasks=tasks,
            inv=inv,
            attack=attack,
            ms=dict(dummy=SimpleNamespace(n=np.array([1.0, 1.0, 2.0])[hi])),
        )

    first = panel([0, 1, 2], [0, 1, 2])
    permuted = panel([2, 0, 1], [2, 0, 1])
    cfg = dict(
        seed=27,
        untargeted_replicates=2,
        untargeted_families=["linear", "binary"],
        associations=["independent", "same_driver", "opposed_driver"],
    )
    condition = dict(K=2, epsilon=0.5, mean_q_floor=0.9)
    left = list(scenario_fields(first, condition, cfg))
    right = list(scenario_fields(permuted, condition, cfg))
    assert len(left) == len(right) == 19
    for (info, c, q), (other, cp, qp) in zip(left, right, strict=True):
        assert info == other
        mapping = dict(zip(first["hg"], c))
        np.testing.assert_allclose(cp, [mapping[g] for g in permuted["hg"]], atol=1e-14)
        np.testing.assert_allclose(q, qp, atol=1e-14)
        feasible_q(q, first["ag"], condition)
