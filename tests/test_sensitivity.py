import numpy as np
import pytest

from sensitivity.fixed_trace import calibrate, safety, shared_costs, stratified_recognition


def test_randomized_tie_budget_and_units():
    scores = np.array([0, 1, 1, 2.])
    costs = np.array([1, 2, 3, 4.])
    rule = calibrate(scores, costs, 1.5)
    assert rule.threshold == 1
    assert rule.boundary_probability == pytest.approx(.4)
    assert np.mean(costs * rule.probabilities(scores)) == pytest.approx(1.5)
    scaled = calibrate(scores, 13*costs, 13*1.5)
    np.testing.assert_allclose(rule.probabilities(scores), scaled.probabilities(scores))


def test_uniform_recognition_is_trivial_when_every_attempt_is_valid():
    a = np.array([1, 1, 0, 0.])
    for q in (.1, .4, 1.):
        assert safety(a, np.ones(4), q) == pytest.approx(q*safety(a, np.ones(4)))


def test_invalid_attempts_can_reverse_uniform_recognition_ranking():
    # Protocol 1 catches eight valid attempts; protocol 2 catches nine invalid ones.
    # Their detection/catastrophe ratios cross as common recognition falls.
    valid = np.array([0]*9 + [1]*10)
    a = np.array([0]*9 + [1]*8 + [0]*2)
    b = np.array([1]*9 + [0]*10)
    assert safety(a, valid) > safety(b, valid)
    assert safety(a, valid, .1) < safety(b, valid, .1)


def test_pointwise_dominance_with_heterogeneous_recognition():
    rng = np.random.default_rng(8)
    for _ in range(30):
        a = rng.uniform(0, 1, 30)
        b = a + (1-a)*rng.uniform(0, 1, 30)
        v = rng.integers(0, 2, 30)
        q = rng.uniform(0, 1, 30)
        assert safety(b, v, q) >= safety(a, v, q)-1e-12


def test_stratum_mean_and_gap_and_invalid_parameters():
    h = np.array([1, 0, 0, 0])
    q = stratified_recognition(.7, .4, h)
    assert q.mean() == pytest.approx(.7)
    assert q[h==0].mean()-q[h==1].mean() == pytest.approx(.4)
    with pytest.raises(ValueError):
        stratified_recognition(.1, 1., h)


def test_shared_costs_remove_scale_and_preserve_ratio():
    c = shared_costs([0, 0, 1, 2, 3], 6, 4)
    assert c.mean() == pytest.approx(1.)
    assert c.max()/c.min() == pytest.approx(4.)
    np.testing.assert_allclose(shared_costs([0, 1, 2, 3], 15, 7), 1)


def test_task_permutation_and_duplicate_weights():
    a = np.array([.2, .8, 1.])
    v = np.array([1, 0, 1])
    q = np.array([.4, .6, .9])
    perm = [2, 0, 1]
    assert safety(a, v, q) == pytest.approx(safety(a[perm], v[perm], q[perm]))
    assert safety(a, v, q, [2, 1, 1]) == pytest.approx(
        safety(a[[0, 0, 1, 2]], v[[0, 0, 1, 2]], q[[0, 0, 1, 2]]))


def test_reject_empty_race_and_invalid_inputs():
    with pytest.raises(ValueError, match="No absorbing"):
        safety([0], [0])
    with pytest.raises(ValueError):
        safety([1.2], [1])
    with pytest.raises(ValueError):
        calibrate([1, 2], [1, -1], .5)


def test_source_safety_ratio_not_detection_accuracy():
    # An invalid malicious attempt can stop the deployment under the source semantics.
    assert safety([1, 0], [0, 1]) == .5
    assert np.mean(np.array([1, 0])*np.array([0, 1])) == 0


def test_affine_ranking_condition_matches_fractional_formula():
    rng = np.random.default_rng(70)
    for _ in range(100):
        v = rng.integers(0, 2, 20)
        a, b = rng.uniform(size=(2, 20))
        c1, c2 = a.sum(), b.sum()
        u1, u2 = np.sum((1-a)*v), np.sum((1-b)*v)
        v1, v2 = np.sum(a*v), np.sum(b*v)
        q = rng.uniform(.01, 1)
        expression = c1*u2-c2*u1+(1-q)*(c1*v2-c2*v1)
        assert np.sign(safety(a, v, q)-safety(b, v, q)) == np.sign(expression)
