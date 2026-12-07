"""Certified/feasible targeting brackets and fixed-mean concentration QPs."""

import numpy as np

from research_v1.exploration import safety
from research_v1.structure import recognition_screen, source_gradient


def breakdown(evaluate, maximum, tau=1e-4, tolerance=0.001):
    """Nested-set numerical impossibility/feasibility bracket, including censoring."""
    zero = evaluate(0.0)
    if zero["feasible"] and zero["upper"] < -tau:
        return dict(lower=0.0, upper=0.0, status="already_reversed", probes=1, witness=zero["q"])
    end = evaluate(maximum)
    if not end["feasible"] or end["lower"] > -tau:
        return dict(
            lower=maximum, upper=np.inf, status="no_reversal_certified_in_domain", probes=2, witness=None
        )
    low, high, probes = 0.0, maximum, 2
    witness = end["q"] if end["upper"] < -tau else None
    certified_low = 0.0 if zero["lower"] > -tau else np.nan
    feasible_high = maximum if witness is not None else np.inf
    while high - low > tolerance:
        mid = (low + high) / 2
        result = evaluate(mid)
        probes += 1
        if not result["feasible"] or result["lower"] > -tau:
            low = mid
            certified_low = mid
        elif result["upper"] < -tau:
            high = mid
            feasible_high = mid
            witness = result["q"]
        else:
            # Never turn a negative lower bound into a reversal or a padded tie into impossibility.
            break
    status = "bounded" if np.isfinite(feasible_high) else "numerically_unresolved"
    return dict(lower=certified_low, upper=feasible_high, status=status, probes=probes, witness=witness)


def min_square_failure(h, mass, threshold, cap=0.5, tolerance=1e-10):
    """Box-constrained convex QP via waterfilling, with an explicit dual bound."""
    h = np.asarray(h, float)
    n = len(h)
    if not 0 < mass <= cap * n:
        raise ValueError("Positive feasible fixed failure mass required")
    order = np.argsort(-h, kind="stable")
    extreme = np.zeros(n)
    remainder = mass
    for j in order:
        extreme[j] = min(cap, remainder)
        remainder -= extreme[j]
    maximum = float(h @ extreme)
    if threshold > maximum + tolerance:
        return dict(
            feasible=False,
            lower_objective=np.inf,
            upper_objective=np.inf,
            r=None,
            maximum_alignment=maximum,
            gap=0.0,
            residual=0.0,
        )

    def waterfill(beta):
        left, right = float(np.min(beta * h) - 2 * cap), float(np.max(beta * h) + 2 * cap)
        for _ in range(90):
            alpha = (left + right) / 2
            r = np.clip((beta * h - alpha) / 2, 0, cap)
            if r.sum() > mass:
                left = alpha
            else:
                right = alpha
        alpha = (left + right) / 2
        return np.clip((beta * h - alpha) / 2, 0, cap), alpha

    r, alpha = waterfill(0.0)
    beta = 0.0
    if h @ r < threshold:
        low, high = 0.0, 1.0
        while h @ waterfill(high)[0] < threshold - tolerance and high < 2**55:
            high *= 2
        for _ in range(90):
            beta = (low + high) / 2
            candidate, _ = waterfill(beta)
            if h @ candidate < threshold:
                low = beta
            else:
                high = beta
        beta = high
        r, alpha = waterfill(beta)
    primal = float(r @ r)
    dual = float(np.sum(r * r + (alpha - beta * h) * r) - alpha * mass + beta * threshold)
    residual = max(abs(r.sum() - mass), threshold - float(h @ r), 0.0)
    return dict(
        feasible=residual < 1e-7,
        lower_objective=dual - 1e-8 * (1 + abs(alpha * mass) + abs(beta * threshold)),
        upper_objective=primal,
        r=r,
        maximum_alignment=maximum,
        gap=max(primal - dual, 0.0),
        residual=residual,
    )


def concentration_bounds(ca, cb, y, groups, epsilon=0.5, mean_failure=0.25, tau=1e-4):
    ga, _ = source_gradient(ca, y, groups)
    gb, _ = source_gradient(cb, y, groups)
    h = ga - gb
    screen = recognition_screen(ca, cb, y, groups, epsilon)
    nominal = screen["nominal"]
    positive = np.sort(np.maximum(h, 0))[::-1]
    lower_by_k = nominal - epsilon * np.r_[0, np.cumsum(positive)] - screen["remainder_A"]
    impossible = np.flatnonzero(lower_by_k > -tau)
    support_lower = int(impossible.max() + 1) if len(impossible) else 0
    inv = np.unique(groups, return_inverse=True)[1]
    q = np.ones(len(h))
    order = np.argsort(-h, kind="stable")
    support_upper, support_q = np.inf, None
    for k, j in enumerate(order, start=1):
        if h[j] <= 0:
            break
        q[j] = 1 - epsilon
        if safety(ca * q[inv], y) - safety(cb * q[inv], y) < -tau:
            support_upper, support_q = k, q.copy()
            break
    mass = len(h) * mean_failure
    necessary = min_square_failure(h, mass, nominal + tau - screen["remainder_A"], epsilon)
    sufficient = min_square_failure(h, mass, nominal + tau + screen["remainder_B"] + 1e-7, epsilon)
    lower_hhi = necessary["lower_objective"] / mass**2
    upper_hhi, hhi_q = np.inf, None
    if sufficient["feasible"]:
        candidate = 1 - sufficient["r"]
        if safety(ca * candidate[inv], y) - safety(cb * candidate[inv], y) < -tau:
            upper_hhi, hhi_q = float(sufficient["r"] @ sufficient["r"] / mass**2), candidate
    return dict(
        support_lower=support_lower,
        support_upper=support_upper,
        lower_hhi=lower_hhi,
        upper_hhi=upper_hhi,
        support_q=support_q,
        hhi_q=hhi_q,
        necessary_qp_feasible=necessary["feasible"],
        sufficient_qp_feasible=sufficient["feasible"],
        qp_max_gap=max(necessary["gap"], sufficient["gap"]),
        qp_max_residual=max(necessary["residual"], sufficient["residual"]),
    )
