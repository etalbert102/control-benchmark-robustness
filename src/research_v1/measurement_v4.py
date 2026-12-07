"""Conditional information sets and cost envelopes; no simulated human outcomes."""

import numpy as np


def box_effort_extrema(alerts, n, lower, upper):
    """Exact linear effort range on a cost box with n'c=sum n."""
    v, n = np.asarray(alerts, float), np.asarray(n, float)
    lo, hi = np.asarray(lower, float), np.asarray(upper, float)
    if np.any(lo > hi) or np.any(lo <= 0):
        raise ValueError("Valid positive cost interval required")
    N = n.sum()
    if n @ lo > N + 1e-8 or n @ hi < N - 1e-8:
        raise ValueError("Cost interval incompatible with normalized mean")
    valid = n > 0
    if np.any(np.abs(v[~valid]) > 1e-12):
        raise ValueError("Unexposed case cannot have alerts")
    v, weights = v[valid], n[valid]
    lo, hi = lo[valid], hi[valid]
    base, remaining = float(v @ lo), max(float(N - weights @ lo), 0.0)
    capacity, ratios = weights * (hi - lo), v / weights

    def fill(order):
        before = np.r_[0.0, np.cumsum(capacity[order])[:-1]]
        amounts = np.minimum(capacity[order], np.maximum(remaining - before, 0.0))
        return float((base + amounts @ ratios[order]) / N)

    order = np.argsort(ratios, kind="stable")
    return fill(order), fill(order[::-1])


def policy_envelope(monitor, budget, K, lower=None, upper=None, iterations=32):
    """Intersect C_K envelope with an outer box+mean policy-rate envelope."""
    _, _, prior_low, prior_high = monitor.cost_interval(budget, K)
    if lower is None:
        return monitor.catch(prior_low), monitor.catch(prior_high), prior_low, prior_high

    def invert(which):
        low, high = 0.0, min(K * budget, 1.0)
        for _ in range(iterations):
            mid = (low + high) / 2
            extremes = box_effort_extrema(monitor.alerts(mid), monitor.n, lower, upper)
            if extremes[which] >= budget:
                high = mid
            else:
                low = mid
        return low, high

    plo, phi = max(prior_low, invert(1)[0]), min(prior_high, invert(0)[1])
    if plo > phi + 1e-9:
        raise RuntimeError("Cost policy envelopes crossed")
    return monitor.catch(plo), monitor.catch(phi), plo, phi


def optimal_linear_queries(gradients, prior_width=0.5, reveal_width=0.1):
    """Exact minimax additive independent-box width surrogate, equal query prices."""
    score = np.abs(np.asarray(gradients)).sum(axis=0) * max(prior_width - reveal_width, 0.0)
    return np.argsort(-score, kind="stable"), score


def apply_query_intervals(truth, selected, lower, upper, halfwidth):
    lo, hi = np.asarray(lower, float).copy(), np.asarray(upper, float).copy()
    ids = np.asarray(selected, int)
    lo[ids] = np.maximum(lo[ids], np.asarray(truth)[ids] - halfwidth)
    hi[ids] = np.minimum(hi[ids], np.asarray(truth)[ids] + halfwidth)
    return lo, hi
