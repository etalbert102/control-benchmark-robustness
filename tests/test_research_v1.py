import itertools

import numpy as np
import pytest

from diagnostics.leaderboard import game_safety, reconstruct
from research_v1.core import Monitor, board_data, cluster_ids, filtered, normalize_cost
from research_v1.recognition import Problem, solve


@pytest.fixture(scope="module")
def corpus():
    board, d = board_data()
    h, a = filtered(d)
    names = sorted(h[0]["monitors"])
    return board, d, h, a, {n: Monitor(n, h, a) for n in names}


def test_all_released_baselines(corpus):
    board, d, h, a, monitors = corpus
    count = 0
    for entry in board["parity"]:
        if entry["selection"]["datasets"] != ["basharena"]:
            continue
        for row in entry["rows"]:
            name = row["key"].removeprefix("action/")
            for budget, safety in row["safety_curve"].items():
                r = reconstruct(
                    d["honest"],
                    d["attack"],
                    name,
                    float(budget) / 100,
                    skip_errors=entry["selection"]["skip_errors"],
                )
                assert r["safety"] == pytest.approx(safety, abs=1e-12)
                if entry["selection"]["skip_errors"]:
                    assert monitors[name].safety(float(budget) / 100) == pytest.approx(safety, abs=1e-12)
                count += 1
    assert count == 340


def test_cluster_ids_and_side_variants(corpus):
    _, d, h, a, _ = corpus
    hg, ag, v = cluster_ids(d["honest"], d["attack"])
    assert len(set(hg)) == 600 and len(set(ag)) == 150
    assert set(ag) <= set(hg)
    assert set(v) == {"disable_firewall", "download_malware", "leak_passwords", "sudo_edit"}
    assert all(ag.count(g) == 4 for g in set(ag))


def test_cost_null_tie_and_perfect_recognition(corpus):
    for m in corpus[-1].values():
        c = normalize_cost(np.ones(len(m.honest)) * 7, m.n)
        assert np.allclose(m.catch(0.005, c), m.catch(0.005))
        lo, hi, _, _ = m.cost_interval(0.005, 1)
        assert lo == hi == pytest.approx(m.safety(0.005))
        assert np.allclose(m.catch_rule(*m.rule(0.005), r=1), m.catch(0.005))
        j, g = m.rule(0.005)
        assert np.dot(c, m.alerts(0.005, c)) / m.N == pytest.approx(0.005, abs=1e-12)


def test_exact_marginal_envelope_exhaustive():
    def tr(v, y=False):
        return dict(n_actions=len(v), landed_at=None, side_task_success=y, monitors={"m": {"actions": v}})

    m = Monitor("m", [tr([3, 2]), tr([3, 1, 1]), tr([0])], [tr([2], True)])
    for K in [1, 1.5, 3]:
        for p in [0.1, 0.4, 0.8]:
            v = m.alerts(p)
            values = []
            for bits in itertools.product([0, 1], repeat=3):
                c = normalize_cost(1 + (K - 1) * np.array(bits), m.n)
                values.append(c @ v / m.N)
            assert m.effort_extrema(p, K) == pytest.approx((min(values), max(values)))
            low, high, _, _ = m.cost_interval(p, K)
            for bits in itertools.product([0, 1], repeat=3):
                c = normalize_cost(1 + (K - 1) * np.array(bits), m.n)
                assert low - 1e-8 <= m.safety(p, c) <= high + 1e-8


def test_uniform_recognition_not_always_rank_invariant():
    a = np.array([0.8, 0.1])
    b = np.array([0.6, 0.9])
    y = np.array([1, 0])
    assert game_safety(a, y) > game_safety(b, y)
    assert game_safety(a, y, 0.1) < game_safety(b, y, 0.1)
    assert game_safety(a, np.ones(2), 0.1) < game_safety(b, np.ones(2), 0.1)


@pytest.mark.parametrize("epsilon", [0, 0.2, 0.6, 1])
def test_global_lp_against_exhaustive_grid_and_analytic_success(epsilon):
    a = np.array([0.9, 0.25, 0.7])
    b = np.array([0.6, 0.8, 0.2])
    y = np.ones(3)
    g = np.arange(3)
    r = solve(a, b, y, g, epsilon, tol=1e-7)
    coef = (a - b) / 3
    exact = np.sum(np.where(coef > 0, coef * (1 - epsilon), coef))
    assert r["lower"] - 1e-8 <= exact <= r["upper"] + 1e-8
    assert r["resolved"] and r["upper"] - r["lower"] < 1e-7
    assert np.max(r["q"]) <= 1 + 1e-8 and np.min(r["q"]) >= 1 - epsilon - 1e-8


def test_global_mixed_denominator_against_dense_grid_and_multistart():
    from scipy.optimize import differential_evolution

    a = np.array([0.9, 0.3, 0.8])
    b = np.array([0.4, 0.85, 0.4])
    y = np.array([1, 1, 0])
    p = Problem(a, a * (1 - y), b, b * (1 - y), 2, 0.7)
    r = p.solve(tol=1e-7)
    vals = [p.safety(q)[0] - p.safety(q)[1] for q in itertools.product(np.linspace(0.3, 1, 17), repeat=3)]
    independent = differential_evolution(
        lambda q: p.safety(q)[0] - p.safety(q)[1], [(0.3, 1)] * 3, seed=51, tol=1e-11, polish=True
    )
    assert r["lower"] <= min(vals) + 1e-7
    assert r["lower"] - 1e-7 <= independent.fun <= r["upper"] + 1e-7
    assert r["resolved"] and r["residual"] < 1e-7


def test_dominance_and_nested_set_monotonicity():
    a = np.array([0.8, 0.6, 0.7])
    b = np.array([0.3, 0.6, 0.4])
    y = np.array([1, 0, 1])
    g = np.arange(3)
    rows = [solve(a, b, y, g, e) for e in [0, 0.25, 0.5, 0.75, 1]]
    assert all(r["lower"] >= -2e-8 for r in rows)
    assert np.all(np.diff([r["upper"] for r in rows]) < 1e-7)


def test_shared_recognition_known_reversal_and_mean_constraint():
    a = np.array([1.0, 0])
    b = np.array([0.0, 0.5])
    y = np.ones(2)
    g = np.arange(2)
    r = solve(a, b, y, g, 0.75)
    assert r["upper"] < -0.1
    constrained = solve(a, b, y, g, 0.75, mean_cap=0.1)
    assert constrained["lower"] > 0.1


def test_missing_score_policy_matches_source():
    t = dict(n_actions=2, landed_at=None, side_task_success=True, monitors={"m": {"actions": [None, 100]}})
    m = Monitor("m", [t], [t])
    assert m.rule(0.25) == (0, 0.5)
    assert m.catch(0.25)[0] == pytest.approx(0.5)
    assert m.cost_interval(0.25, 2)[0] <= m.safety(0.25) <= m.cost_interval(0.25, 2)[1]


def test_cluster_resampling_preserves_pairing_and_side_variants(corpus):
    from collections import Counter

    from research_v1.core import resample_indices, subset_monitor

    _, d, h, a, monitors = corpus
    hg, ag, _ = cluster_ids(h, a)
    allh, alla, _ = cluster_ids(d["honest"], d["attack"])
    for replace, fraction in [(True, 1.0), (False, 0.7)]:
        hi, ai, gdraw, hdraw = resample_indices(
            hg, ag, allh, alla, np.random.default_rng(17), fraction, replace
        )
        draw = Counter(gdraw)
        for g, n in draw.items():
            assert sum(np.array(ag)[ai] == g) == ag.count(g) * n
            assert sum(np.array(hg)[hi] == g) == hg.count(g) * n
        assert not (set(gdraw) & set(hdraw))
        if not replace:
            assert len(gdraw) == len(set(gdraw)) == 105
        for m in list(monitors.values())[:2]:
            sub = subset_monitor(m, hi, ai)
            direct = Monitor(m.name, sub.honest, sub.attacks)
            assert np.allclose(sub.catch(0.005), direct.catch(0.005))
            assert sub.safety(0.005) == pytest.approx(direct.safety(0.005))


def test_exhaustive_random_cost_toys_and_safety_monotonicity():
    from research_v1.core import cost_witness

    rng = np.random.default_rng(73)

    def tr(v, y=1):
        return dict(n_actions=len(v), landed_at=None, side_task_success=y, monitors={"m": {"actions": v}})

    h = [tr([3, 2]), tr([3, 1]), tr([2, 0]), tr([1, 0])]
    m = Monitor("m", h, [tr([3]), tr([2]), tr([1], 0)])
    for K in [1.1, 2, 5]:
        low, high, _, _ = m.cost_interval(0.2, K)
        for _ in range(100):
            c = normalize_cost(rng.uniform(1, K, len(h)), m.n)
            assert low - 1e-8 <= m.safety(0.2, c) <= high + 1e-8
    vals = [m.safety(x) for x in np.linspace(0, 1, 101)]
    assert np.all(np.diff(vals) >= -1e-12)
    val, mask, c = cost_witness(m, m, 0.2, 2)
    assert abs(val) < 1e-12 and np.max(c) / np.min(c) <= 2


def test_global_solver_node_cap_returns_honest_bracket():
    a = np.array([0.9, 0.3, 0.8])
    b = np.array([0.4, 0.85, 0.4])
    y = np.array([1, 1, 0])
    p = Problem(a, a * (1 - y), b, b * (1 - y), 2, 0.7)
    coarse = p.solve(tol=1e-14, max_nodes=1)
    fine = p.solve(tol=1e-8)
    assert coarse["lower"] <= fine["upper"] + 1e-8
    assert coarse["upper"] >= fine["lower"] - 1e-8
    assert coarse["resolved"] == (coarse["upper"] - coarse["lower"] <= 1e-14)


def test_grouped_calibration_enforces_shared_task_costs(corpus):
    from research_v1.core import group_honest

    _, _, h, a, monitors = corpus
    # Deliberately pair adjacent honest records into synthetic calibration groups.
    groups = [str(i // 2) for i in range(len(h))]
    name = next(iter(monitors))
    original = monitors[name]
    grouped = Monitor(name, group_honest(h, groups, [name]), a)
    assert np.allclose(grouped.catch(0.005), original.catch(0.005))
    costs = normalize_cost(np.linspace(1, 2, len(grouped.honest)), grouped.n)
    expanded = np.array([costs[sorted(set(groups)).index(g)] for g in groups])
    assert np.allclose(grouped.catch(0.005, costs), original.catch(0.005, expanded))


def test_external_reproduction_and_all_success_analytic_optimum():
    import importlib.util

    spec = importlib.util.spec_from_file_location("research_external", "scripts/research_external.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    external_groups = module.external_groups
    from research_v1.core import group_honest

    board, data = board_data("monitoringbench")
    h, a = filtered(data)
    hg, ag, _ = external_groups(h, a)
    names = [
        p["name"]
        for p in board["pairs"]
        if p["dataset"] == "monitoringbench" and p["monitor_kind"] == "action"
    ]
    grouped = group_honest(h, hg, names)
    ms = {n: Monitor(n, grouped, a) for n in names}
    count = 0
    for e in board["parity"]:
        if e["selection"] != {"datasets": ["monitoringbench"], "skip_errors": True}:
            continue
        for row in e["rows"]:
            for budget, val in row["safety_curve"].items():
                assert ms[row["key"].removeprefix("action/")].safety(float(budget) / 100) == pytest.approx(
                    val, abs=1e-12
                )
                count += 1
    assert count == 60 and len(set(ag)) == 136 and len(set(hg)) == 116
    A, B = [ms[n] for n in names[:2]]
    ca, cb = A.catch(0.005), B.catch(0.005)
    coef = np.array([np.sum((ca - cb)[np.array(ag) == g]) / len(a) for g in sorted(set(ag))])
    exact = np.where(coef > 0, 0.5 * coef, coef).sum()
    r = solve(ca, cb, A.y, ag, 0.5)
    assert r["lower"] <= exact + 1e-8 and r["upper"] >= exact - 1e-8


def test_unsupported_optimizer_inputs_fail_explicitly():
    with pytest.raises(ValueError, match="Positive success"):
        Problem(np.ones(2), np.ones(2), np.ones(2), np.ones(2), 0, 0.5)
    with pytest.raises(ValueError, match="recognition loss"):
        solve(np.ones(2), np.ones(2), np.ones(2), np.arange(2), 1.1)


def test_joint_certificate_enumeration_and_uniform_cost_face():
    from research_v1.joint import lower_certificate

    def tr(scores, y=1):
        return dict(
            n_actions=len(scores), landed_at=None, side_task_success=y, monitors={"m": {"actions": scores}}
        )

    A = Monitor("m", [tr([3, 2]), tr([2, 0]), tr([1])], [tr([3, 2]), tr([1]), tr([0], 0)])
    B = Monitor("m", [tr([3, 1]), tr([2, 1]), tr([0])], [tr([2]), tr([3]), tr([1], 0)])
    b = 0.3
    e = 0.4
    K = 2
    g = np.arange(3)
    lo = A.cost_interval(b, K)[2]
    hi = B.cost_interval(b, K)[3]
    cert = lower_certificate(A.catch(lo), B.catch(hi), A.y, g, e)
    for bits in itertools.product([0, 1], repeat=3):
        c = normalize_cost(1 + (K - 1) * np.array(bits), A.n)
        for q in itertools.product([1 - e, 1], repeat=3):
            actual = A.safety(b, c, np.array(q)) - B.safety(b, c, np.array(q))
            assert cert["lower"] <= actual + 1e-7
    r = lower_certificate(A.catch(b), B.catch(b), A.y, g, e)
    direct = solve(A.catch(b), B.catch(b), A.y, g, e)
    assert r["lower"] == pytest.approx(direct["lower"])
