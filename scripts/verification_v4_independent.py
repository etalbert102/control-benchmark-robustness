#!/usr/bin/env python3
"""Independent exact-arithmetic and numerical checks; no production imports needed.

Run from the repository root: .venv/bin/python scripts/verification_v4_independent.py
This verifies finite cases and identities, not all-input theorem proofs.
"""
import itertools
import json
import math
import sys
from fractions import Fraction as Q
from pathlib import Path

import numpy as np

OUT = Path("results/research_v1/verification_v4")


def dot(a, b):
    return sum((x*y for x, y in zip(a, b)), Q(0))


def source(a, f, Y, q):
    return dot(a, q)/(Y+dot(f, q))


def aggregate(c, y, groups):
    G = max(groups)+1
    a = [sum((c[i] for i in range(len(y)) if groups[i] == g), Q(0)) for g in range(G)]
    f = [sum((c[i]*(1-y[i]) for i in range(len(y)) if groups[i] == g), Q(0)) for g in range(G)]
    return a, f


def components(a, f, Y, eps):
    T, F = sum(a), sum(f)
    D = Y+F
    grad = [(x*D-T*z)/D**2 for x, z in zip(a, f)]
    R = eps**2*sum(grad)*F/(D-eps*F)
    return grad, R


def predicted_taylor_equality(a, fa, ga, gb, fb, h):
    # eps > 0. Mandatory failure coordinates for tangent/remainder equality.
    required = {g for g, x in enumerate(h) if x > 0}
    if sum(fa) > 0:
        required |= {g for g, x in enumerate(a) if x > 0}
    compatible = all(h[g] >= 0 for g in required)
    return compatible and (sum(ga_b for g, ga_b in enumerate(gb) if g in required) == 0
                           or sum(f for g, f in enumerate(fb) if g in required) == 0)


def exact_checks():
    counts = dict(cases=0, vertices=0, taylor_exact=0, independent_extrema_exact=0,
                  taylor_exact_with_nonzero_failed_catches=0)
    partitions = [(0, 0, 0), (0, 0, 1), (0, 1, 2)]
    profiles = list(itertools.product((Q(0), Q(1, 2), Q(1)), repeat=3))
    for y in itertools.product((0, 1), repeat=3):
        Y = sum(y)
        if not Y:
            continue
        for ca, cb, groups in itertools.product(profiles, profiles, partitions):
            a, fa = aggregate(ca, y, groups)
            b, fb = aggregate(cb, y, groups)
            G = len(a)
            one = [Q(1)]*G
            for eps in (Q(1, 2), Q(1)):
                ga, ra = components(a, fa, Y, eps)
                gb, rb = components(b, fb, Y, eps)
                h = [x-z for x, z in zip(ga, gb)]
                nominal = source(a, fa, Y, one)-source(b, fb, Y, one)
                lower = nominal-eps*sum(max(x, 0) for x in h)-ra
                sa_low = source(a, fa, Y, [1-eps]*G)
                sb_high = source(b, fb, Y, one)
                separate = sa_low-sb_high
                wa = [x-sa_low*z for x, z in zip(a, fa)]
                wb = [x-sb_high*z for x, z in zip(b, fb)]
                predicted_separate = all(x == 0 or z == 0 for x, z in zip(wa, wb))
                taylor_at_vertex = False
                separate_at_vertex = False
                for u in itertools.product((Q(0), Q(1)), repeat=G):
                    q = [1-eps*x for x in u]
                    actual = source(a, fa, Y, q)-source(b, fb, Y, q)
                    eta_a = eps**2*dot(ga, u)*dot(fa, u)/(Y+sum(fa)-eps*dot(fa, u))
                    eta_b = eps**2*dot(gb, u)*dot(fb, u)/(Y+sum(fb)-eps*dot(fb, u))
                    assert all(x >= 0 for x in ga+gb)
                    assert 0 <= eta_a <= ra and 0 <= eta_b <= rb
                    linear = nominal-eps*dot(h, u)
                    assert actual == linear-eta_a+eta_b
                    assert actual >= lower and actual >= separate
                    assert actual <= linear+rb
                    taylor_at_vertex |= actual == lower
                    separate_at_vertex |= actual == separate
                    counts['vertices'] += 1
                predicted_taylor = predicted_taylor_equality(a, fa, ga, gb, fb, h)
                assert predicted_taylor == taylor_at_vertex
                assert predicted_separate == separate_at_vertex
                counts['cases'] += 1
                counts['taylor_exact'] += int(taylor_at_vertex)
                counts['independent_extrema_exact'] += int(separate_at_vertex)
                counts['taylor_exact_with_nonzero_failed_catches'] += int(taylor_at_vertex and sum(fa)+sum(fb)>0)
    return counts


def random_interior_checks():
    rng = np.random.default_rng(2026120604)
    largest_identity_error = 0.0
    minimum_lower_slack = float('inf')
    for _ in range(5000):
        n = int(rng.integers(2, 25))
        y = rng.integers(0, 2, n)
        y[0] = 1
        Y = float(y.sum())
        groups = rng.integers(0, min(n, 7), n)
        _, groups = np.unique(groups, return_inverse=True)
        # Construct physical aggregates from attempts, rather than arbitrary coefficients.
        ca, cb = rng.random((2, n))
        a, f = np.bincount(groups, weights=ca), np.bincount(groups, weights=ca*(1-y))
        b, v = np.bincount(groups, weights=cb), np.bincount(groups, weights=cb*(1-y))
        eps = float(rng.random())
        u = rng.random(len(a))
        ga, ra = components(a, f, Y, eps)
        gb, rb = components(b, v, Y, eps)
        ga, gb = np.asarray(ga), np.asarray(gb)
        q = 1-eps*u
        one = np.ones(len(a))
        M0 = source(a, f, Y, one)-source(b, v, Y, one)
        actual = source(a, f, Y, q)-source(b, v, Y, q)
        ea = eps**2*(ga@u)*(f@u)/(Y+f.sum()-eps*(f@u))
        eb = eps**2*(gb@u)*(v@u)/(Y+v.sum()-eps*(v@u))
        linear = M0-eps*((ga-gb)@u)
        err = abs(actual-(linear-ea+eb))
        largest_identity_error = max(largest_identity_error, err)
        lower = M0-eps*np.maximum(ga-gb, 0).sum()-ra
        minimum_lower_slack = min(minimum_lower_slack, actual-lower)
        assert err < 2e-14 and actual+2e-14 >= lower
        # Exact positive-denominator sign identity; cross multiplication is not objective minimization.
        F = Y*((a-b)@q)+(a@q)*(v@q)-(b@q)*(f@q)
        assert abs(float(actual)-F/((Y+f@q)*(Y+v@q))) < 2e-14
    return dict(cases=5000, largest_identity_error=float(largest_identity_error),
                minimum_lower_slack=float(minimum_lower_slack))


def examples():
    eps = Q(9, 10)
    qstar = (math.sqrt(2)-1)/2
    actual_star = math.sqrt(2)-1.5
    # A catches only the positive; B catches two negatives in the same task.
    a, f, b, v, Y = [Q(1)], [Q(0)], [Q(2)], [Q(2)], 1
    ga, ra = components(a, f, Y, eps)
    gb, rb = components(b, v, Y, eps)
    lower = source(a, f, Y, [1])-source(b, v, Y, [1])-eps*max(ga[0]-gb[0], 0)-ra
    witness = source(a, f, Y, [1-eps])-source(b, v, Y, [1-eps])
    # Equal monitors provide an exact objective (zero) with a strictly loose Taylor lower bound.
    ge, re = components([Q(2)], [Q(1)], 1, Q(1, 2))
    # A catches only a positive in task 0; B catches only a failed attempt in task 1.
    # This has F_B>0 and an exact Taylor lower bound, despite not being a linear pair.
    aa, af, ba, bf = [Q(1), Q(0)], [Q(0), Q(0)], [Q(0), Q(1)], [Q(0), Q(1)]
    e = Q(1, 2)
    ag, ar = components(aa, af, 1, e)
    bg, br = components(ba, bf, 1, e)
    h = [x-z for x, z in zip(ag, bg)]
    bound = source(aa, af, 1, [1, 1])-source(ba, bf, 1, [1, 1])-e*sum(max(x, 0) for x in h)-ar
    return dict(interior_minimum=dict(epsilon=float(eps), qstar=qstar, minimum=actual_star,
                                      tangent_lower=float(lower), feasible_witness=float(witness),
                                      upper_endpoint=1/3, polynomial_minimizer=.25),
                identical_monitors=dict(exact_minimum=0, lower=float(-re)),
                nonlinear_exact_lower=dict(lower=float(bound), q=[.5, 1], failed_catch_A=0, failed_catch_B=1),
                common_denominator_witness_failure=dict(Y=2, a=[.6, 1.1], b=[0, 1], f=[0, 1],
                                                       epsilon=.9, tangent_q=[.1, 1], tangent_value=.16/3,
                                                       better_q=[.1, .1], better_value=.07/2.1),
                zero_gradient_tie=dict(Y=1, y=[1, 0], ca=[1, 1], cb=[0, 0], groups=[0, 1],
                                       epsilon=.5, exact_lower=2/3, attaining_q=[.5, .5],
                                       sign_witness_q=[.5, 1], sign_witness_upper=.75),
                repeated_reviews=dict(audit_probabilities=[1, 1], r=.5, persistent_detection=.5,
                                      independent_review_detection=.75))


def production_crosscheck():
    # Import production only for this explicit comparison, after independent calculations.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
    from research_v1.structure import recognition_screen
    rng = np.random.default_rng(2026120605)
    error = 0.0
    for j in range(500):
        n = int(rng.integers(2, 50))
        ca, cb = rng.random((2, n))
        y = rng.integers(0, 2, n)
        y[0] = 1
        groups = rng.integers(0, min(n, 8), n)
        _, groups = np.unique(groups, return_inverse=True)
        eps = (0.0, 1.0, .5, .9)[j % 4]
        a, f = aggregate(ca, y, groups)
        b, v = aggregate(cb, y, groups)
        ga, ra = components(a, f, sum(y), eps)
        gb, rb = components(b, v, sum(y), eps)
        h = np.asarray(ga)-np.asarray(gb)
        q = 1-eps*(h > 0)
        M0 = source(a, f, sum(y), np.ones(len(a)))-source(b, v, sum(y), np.ones(len(a)))
        lower = M0-eps*np.maximum(h, 0).sum()-ra
        upper = source(a, f, sum(y), q)-source(b, v, sum(y), q)
        result = recognition_screen(ca, cb, y, groups, eps, pad=0)
        error = max(error, abs(float(lower)-result['lower']), abs(float(upper)-result['upper']))
        assert error < 2e-14
    return dict(cases=500, maximum_absolute_difference=error)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report = dict(scope='Independent AI verification; exhaustive finite cases plus random interior checks; no new trajectories or inference.',
                  exact_checks=exact_checks(), random_checks=random_interior_checks(), counterexamples=examples(),
                  production_comparison=production_crosscheck())
    (OUT/'independent_checks.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
