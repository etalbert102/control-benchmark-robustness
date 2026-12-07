import itertools

import numpy as np
import pytest
from scipy.optimize import linprog

from research_v1.core import Monitor, normalize_cost
from research_v1.exploration import safety
from research_v1.measurement_v4 import (
    apply_query_intervals,
    box_effort_extrema,
    optimal_linear_queries,
    policy_envelope,
)
from research_v1.polytope_v4 import PolyRecognition, mean_rows, solve
from research_v1.recognition import solve as old_solve
from research_v1.targeting_v4 import breakdown, min_square_failure


def test_general_polytope_recovers_old_solver_and_known_mean_case():
    ca, cb, y = np.array([0.9, 0.4, 0.3]), np.array([0.2, 0.8, 0.7]), np.array([1, 1, 0])
    groups = np.arange(3)
    r = solve(ca, cb, y, groups, 0.5, 1.0, tol=1e-7)
    previous = old_solve(ca, cb, y, groups, 0.5, tol=1e-7)
    assert r["feasible"] and r["residual"] < 1e-7
    assert r["lower"] <= previous["upper"] and previous["lower"] <= r["upper"]
    A, rhs = mean_rows(np.ones(3), 0.75, 0.75)
    constrained = solve(ca, cb, y, groups, [0.6, 0.5, 0.7], [1.0, 0.9, 1.0], A, rhs, tol=1e-7)
    assert np.mean(constrained["q"]) == pytest.approx(0.75, abs=1e-8)
    for a, b in itertools.product(np.linspace(0.6, 1.0, 12), np.linspace(0.5, 0.9, 12)):
        q = np.array([a, b, 2.25 - a - b])
        if 0.7 <= q[2] <= 1:
            assert constrained["lower"] <= safety(ca * q, y) - safety(cb * q, y) + 1e-8


def test_all_success_general_constraints_match_linear_program():
    a, b = np.array([0.9, 0.2, 0.7]), np.array([0.1, 0.8, 0.3])
    lower, upper = np.array([0.5, 0.6, 0.7]), np.array([1.0, 0.95, 0.9])
    A, rhs = mean_rows(np.ones(3), 0.72, 0.82)
    expected = linprog((a - b) / 3, A_ub=A, b_ub=rhs, bounds=list(zip(lower, upper)), method="highs")
    r = solve(a, b, np.ones(3), np.arange(3), lower, upper, A, rhs, tol=1e-7)
    assert r["lower"] - 1e-8 <= expected.fun <= r["upper"] + 1e-8
    assert r["upper"] - r["lower"] < 1e-7
    impossible = solve(a, b, np.ones(3), np.arange(3), 0.5, 1.0, [[1.0, 1.0, 1.0]], [1.0])
    assert not impossible["feasible"]


def test_fixed_recognition_and_missing_side_constraint_inputs():
    a, b, y = np.array([0.8, 0.4]), np.array([0.2, 0.7]), np.array([1, 0])
    q = np.array([0.7, 0.9])
    r = solve(a, b, y, np.arange(2), q, q, tol=1e-7)
    truth = safety(a * q, y) - safety(b * q, y)
    assert r["lower"] <= truth <= r["upper"]
    with pytest.raises(ValueError):
        solve(a, b, y, np.arange(2), 0.8, 0.7)


def test_waterfill_qp_duality_and_exhaustive_reference():
    h = np.array([0.9, 0.4, -0.1, -0.3])
    result = min_square_failure(h, 1.0, 0.35)
    assert result["feasible"] and result["residual"] < 1e-7
    assert result["gap"] < 1e-6
    assert abs(result["r"].sum() - 1) < 1e-8
    assert h @ result["r"] >= 0.35 - 1e-9
    candidates = []
    for x in itertools.product(np.linspace(0, 0.5, 21), repeat=3):
        r = np.r_[x, 1 - sum(x)]
        if 0 <= r[-1] <= 0.5 and h @ r >= 0.35:
            candidates.append(r @ r)
    assert result["lower_objective"] <= min(candidates) + 1e-8
    assert result["upper_objective"] <= min(candidates) + 1e-8
    assert not min_square_failure(h, 1.0, 2.0)["feasible"]
    flat = min_square_failure(np.ones(4), 1.0, 0.9)
    assert np.allclose(flat["r"], 0.25)


def test_box_mean_effort_extrema_match_lp_and_truth_policy():
    n, v = np.array([2.0, 4.0, 3.0]), np.array([0.5, 0.2, 1.0])
    lo, hi = np.array([0.5, 0.7, 0.6]), np.array([1.8, 1.5, 1.7])
    low, high = box_effort_extrema(v, n, lo, hi)
    exact_lo = linprog(v / n.sum(), A_eq=[n], b_eq=[n.sum()], bounds=list(zip(lo, hi)))
    exact_hi = linprog(-v / n.sum(), A_eq=[n], b_eq=[n.sum()], bounds=list(zip(lo, hi)))
    assert low == pytest.approx(exact_lo.fun) and high == pytest.approx(-exact_hi.fun)

    def tr(values):
        return dict(
            n_actions=len(values), landed_at=None, side_task_success=1, monitors={"m": {"actions": values}}
        )

    m = Monitor("m", [tr([3, 2]), tr([3, 1]), tr([2, 0])], [tr([3]), tr([2]), tr([1])])
    for bits in itertools.product([1.0, 2.0], repeat=3):
        cost = normalize_cost(bits, m.n)
        clo, chi = np.maximum(cost - 0.1, 0.5), np.minimum(cost + 0.1, 2.0)
        low, high, _, _ = policy_envelope(m, 0.2, 2, clo, chi)
        caught = m.catch(0.2, cost)
        assert np.all(low <= caught + 1e-7) and np.all(high >= caught - 1e-7)


def test_additive_query_optimality_by_exhaustion():
    gradients = np.array([[0.1, -0.8, 0.4, 0.2], [0.7, 0.1, -0.3, 0.2]])
    order, score = optimal_linear_queries(gradients)
    for k in [1, 2, 3]:
        expected = max(sum(score[list(ids)]) for ids in itertools.combinations(range(4), k))
        assert sum(score[order[:k]]) == pytest.approx(expected)


def test_nested_breakdown_brackets_and_censoring():
    def evaluate(x):
        value = 0.1 - 0.5 * x
        return dict(feasible=True, lower=value - 1e-8, upper=value + 1e-8, q=np.array([1 - x]))

    r = breakdown(evaluate, 1.0, tau=0.0001)
    assert r["lower"] <= 0.2002 <= r["upper"]
    censored = breakdown(evaluate, 0.1)
    assert np.isinf(censored["upper"]) and censored["status"] == "no_reversal_certified_in_domain"


def test_large_success_mass_tiny_moment_and_fixed_coordinate_scaling():
    a, f = np.array([100.0, 200.0, 50.0]), np.array([2.0, 3.0, 1.0])
    b, g = np.array([90.0, 190.0, 55.0]), np.array([1.0, 4.0, 2.0])
    lower, upper = np.array([0.75, 0.5, 0.75]), np.array([0.75, 1.0, 0.75])
    A = np.array([[1e-4, -2e-4, 1e-4], [-1e-4, 2e-4, -1e-4]])
    values = []
    for scale in [1.0, 1000.0]:
        p = PolyRecognition(
            scale * a, scale * f, scale * b, scale * g, scale * 569, lower, upper, A, [0.0, 0.0]
        )
        r = p.solve(tol=1e-7)
        assert r["residual"] < 1e-7
        assert np.allclose(r["q"], 0.75, atol=1e-8)
        values.append([r["lower"], r["upper"]])
    assert np.allclose(values[0], values[1], atol=1e-9)


def test_parameter_revelations_preserve_fractional_precision_with_integer_bounds():
    truth = np.array([1.2, 0.8])
    lo, hi = apply_query_intervals(truth, [0], np.array([0, 0]), np.array([2, 2]), 0.1)
    assert lo[0] == pytest.approx(1.1) and hi[0] == pytest.approx(1.3)
    assert lo[0] <= truth[0] <= hi[0]
