import itertools

import numpy as np
import pytest

from research_v1.core import normalize_cost
from research_v1.exploration import safety
from research_v1.structure import (
    effort_contrast_extrema,
    model_family,
    monitor_folds,
    permutation_path,
    recognition_screen,
    source_gradient,
    structured_assignment,
)


def test_source_gradient_matches_finite_differences():
    c = np.array([0.9, 0.3, 0.7, 0.2])
    y = np.array([1, 0, 1, 0])
    groups = np.array(["a", "a", "b", "c"])
    gradient, stats = source_gradient(c, y, groups)
    inv = np.unique(groups, return_inverse=True)[1]
    for j in range(len(gradient)):
        q = np.ones(len(gradient))
        q[j] -= 1e-6
        numeric = (safety(c, y) - safety(c * q[inv], y)) / 1e-6
        assert gradient[j] == pytest.approx(numeric, abs=1e-7)
    assert np.all(gradient >= -1e-15)
    assert stats["G"] == pytest.approx(stats["T"] * stats["Y"] / stats["D"] ** 2)


@pytest.mark.parametrize("epsilon", [0, 0.25, 0.5, 1])
def test_screen_is_exact_all_success_and_valid_mixed(epsilon):
    a, b = np.array([0.9, 0.1, 0.7]), np.array([0.2, 0.7, 0.4])
    groups = np.array(["a", "b", "c"])
    for y in [np.ones(3), np.array([1, 0, 1])]:
        result = recognition_screen(a, b, y, groups, epsilon)
        for q in map(np.array, itertools.product(np.linspace(1 - epsilon, 1, 7), repeat=3)):
            actual = safety(a * q, y) - safety(b * q, y)
            assert actual >= result["lower"] - 1e-12
        q = result["q"]
        witness = safety(a * q, y) - safety(b * q, y)
        assert result["upper"] == pytest.approx(witness + 1e-8)
        if np.all(y):
            exact = np.mean(a - b) - epsilon * np.maximum(a - b, 0).sum() / 3
            assert result["lower"] + 1e-8 == pytest.approx(exact)
            assert result["upper"] - 1e-8 == pytest.approx(exact)


def test_mixed_screen_many_random_small_instances():
    rng = np.random.default_rng(228)
    for _ in range(35):
        a, b = rng.uniform(size=(2, 5))
        y = np.r_[1, rng.integers(0, 2, 4)]
        groups = np.array(["a", "a", "b", "c", "c"])
        epsilon = rng.uniform()
        r = recognition_screen(a, b, y, groups, epsilon)
        for q in map(np.array, itertools.product([1 - epsilon, 1], repeat=3)):
            full = q[np.unique(groups, return_inverse=True)[1]]
            assert safety(a * full, y) - safety(b * full, y) >= r["lower"] - 1e-12


def test_fixed_policy_effort_extrema_and_tv_bound_by_exhaustion():
    n = np.array([2.0, 3.0, 5.0, 1.0])
    a, b = np.array([1.0, 0.6, 0.3, 0.1]), np.array([0.2, 0.3, 1.0, 0.5])
    assert a.sum() == pytest.approx(b.sum())
    for K in [1, 1.5, 2, 4]:
        lo, hi = effort_contrast_extrema(a, b, n, K)
        values = []
        for bits in itertools.product([1, K], repeat=4):
            c = normalize_cost(bits, n)
            values.append((a - b) @ c / n.sum())
        assert lo == pytest.approx(min(values))
        assert hi == pytest.approx(max(values))
        rate = a.sum() / n.sum()
        tv = np.abs(a - b).sum() / (2 * a.sum())
        assert max(abs(lo), abs(hi)) <= rate * (K - 1) * tv + 1e-12


def test_permutation_paths_preserve_blocks_marginals_and_mean():
    n = np.array([2, 2, 2, 3, 3, 5, 5, 5])
    target = normalize_cost([1, 2, 1, 2, 1, 1, 2, 2], n)
    paths = list(permutation_path(target, n, 79, [0, 0.25, 0.5, 0.75, 1]))
    for _, current in paths:
        for block in np.unique(n):
            assert np.array_equal(np.sort(current[n == block]), np.sort(target[n == block]))
        assert np.average(current, weights=n) == pytest.approx(1)
    assert np.array_equal(paths[-1][1], target)
    assert all(
        np.array_equal(x[1], y[1])
        for x, y in zip(paths, permutation_path(target, n, 79, [0, 0.25, 0.5, 0.75, 1]))
    )
    structured = structured_assignment(target, n, np.arange(len(n)), ascending=True)
    for block in np.unique(n):
        assert np.all(np.diff(structured[n == block]) >= 0)


def test_monitor_and_endpoint_folds_remove_every_incident_edge():
    names = ["m@a-none", "m@a-high", "m@b-none", "m@c-none", "m@d-none"]
    edges = list(itertools.combinations(names, 2)) * 3
    A, B = np.array([e[0] for e in edges]), np.array([e[1] for e in edges])
    for scheme in ["monitor", "both_endpoints", "family"]:
        test_count = np.zeros(len(edges), int)
        for _, train, test, held in monitor_folds(A, B, scheme):
            assert not (set(A[train]) | set(B[train])) & held
            assert not set(train) & set(test)
            test_count[test] += 1
            if scheme == "both_endpoints":
                assert set(A[test]) | set(B[test]) == held
        if scheme == "monitor":
            assert np.all(test_count == 2)
        if scheme == "both_endpoints":
            assert np.all(test_count == 1)
    assert model_family("simple@gpt-5.4-nano-high") == "gpt-5.4-nano"


def test_prediction_scaling_uses_training_only_and_handles_degenerate_classes():
    import pandas as pd

    from research_v1.structure_models import fit_predict

    train = pd.DataFrame(
        dict(
            x=[0.0, 1.0, 2.0, 3.0],
            label=[0, 0, 1, 1],
            lower=[0.0, 0.1, 0.2, 0.3],
            upper=[0.1, 0.2, 0.3, 0.4],
            fit_weight=[1.0] * 4,
        )
    )
    test = pd.DataFrame(dict(x=[999.0]))
    p, pred, _, mean, scale = fit_predict(train, test, ["x"])
    assert mean[0] == pytest.approx(1.5)
    assert scale[0] == pytest.approx(np.std(train.x))
    assert p.shape == (1, 3) and np.allclose(p.sum(axis=1), 1)
    assert p[0, 2] == 0 and pred.shape == (1, 2)
    train.label = 2
    p, _, _, _, _ = fit_predict(train, test, ["x"])
    assert np.array_equal(p, [[0.0, 0.0, 1.0]])


def test_alignment_correlation_bounds_against_all_permutations():
    from research_v1.structure import alignment_requirements, correlation

    a, b, y = np.array([0.9, 0.5, 0.2, 0.3]), np.array([0.2, 0.6, 0.7, 0.2]), np.array([1, 1, 1, 0])
    groups, target = np.arange(4), np.array([0.5, 0.5, 1, 1])
    limits, gradient = alignment_requirements(a, b, y, groups, target)
    for q in map(np.array, set(itertools.permutations(target))):
        rho = correlation(1 - q, gradient)
        actual = safety(a * q, y) - safety(b * q, y)
        if actual < -1e-6:
            assert rho > limits["q_necessary_correlation"] - 1e-12
        if rho > limits["q_sufficient_correlation"] + 1e-12:
            assert actual < -1e-6 + 1e-12
