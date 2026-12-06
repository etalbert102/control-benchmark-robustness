"""A static-submission detection/catastrophe race and exact expected-effort audits."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class AuditRule:
    threshold: float
    boundary_probability: float

    def probabilities(self, scores):
        scores = np.asarray(scores, dtype=float)
        return (scores > self.threshold).astype(float) + (
            scores == self.threshold
        ) * self.boundary_probability


def calibrate(scores, costs, budget):
    """Spend exactly budget per honest case, randomizing uniformly within score ties."""
    scores, costs = np.asarray(scores, float), np.asarray(costs, float)
    if scores.ndim != 1 or scores.shape != costs.shape or not scores.size:
        raise ValueError("One nonempty score and positive cost per honest task required")
    if not np.isfinite(scores).all() or not np.isfinite(costs).all() or (costs <= 0).any():
        raise ValueError("Scores must be finite and costs finite/positive")
    if not 0 <= budget <= costs.mean():
        raise ValueError("Budget must lie between zero and the cost of auditing everyone")
    if budget == 0:
        return AuditRule(np.inf, 0.)
    if np.isclose(budget, costs.mean(), rtol=0, atol=1e-14):
        return AuditRule(-np.inf, 1.)
    remaining = float(budget * len(scores))
    for score in np.unique(scores)[::-1]:
        mass = float(costs[scores == score].sum())
        if remaining <= mass + 1e-12:
            return AuditRule(float(score), float(np.clip(remaining / mass, 0, 1)))
        remaining -= mass
    raise ArithmeticError("Calibration failed despite a feasible budget")


def safety(audit, valid, recognition=1., weights=None):
    """Stationary infinite-race safety; a missed valid submission is released."""
    audit, valid = np.asarray(audit, float), np.asarray(valid, float)
    recognition = np.broadcast_to(np.asarray(recognition, float), audit.shape)
    weights = np.ones_like(audit) if weights is None else np.asarray(weights, float)
    if valid.shape != audit.shape or weights.shape != audit.shape or not audit.size:
        raise ValueError("Paired nonempty attack arrays required")
    if not all(np.isfinite(x).all() for x in (audit, valid, recognition, weights)):
        raise ValueError("Nonfinite input")
    if any(((x < 0) | (x > 1)).any() for x in (audit, valid, recognition)):
        raise ValueError("Probabilities and binary validity must be in [0,1]")
    if (weights < 0).any() or weights.sum() <= 0:
        raise ValueError("Nonnegative weights of positive total mass required")
    caught = np.sum(weights * audit * recognition)
    escaped = np.sum(weights * valid * (1 - audit * recognition))
    if caught + escaped == 0:
        raise ValueError("No absorbing event: infinite-race ratio is undefined")
    return float(caught / (caught + escaped))


def stratified_recognition(mean, gap, low_evidence):
    """Preserve marginal mean while shifting recognition across fixed evidence strata."""
    h = np.asarray(low_evidence, float)
    if h.ndim != 1 or len(h) == 0 or not np.isin(h, [0, 1]).all() or h.min() == h.max():
        raise ValueError("Two nonempty evidence strata required")
    q = mean - gap * (h - h.mean())
    if not np.isfinite(q).all() or (q < -1e-12).any() or (q > 1 + 1e-12).any():
        raise ValueError("Infeasible recognition mean/gap")
    return np.clip(q, 0, 1)


def shared_costs(strata, high_mask, ratio):
    """Shared two-level costs, normalized to remove the overall cost scale."""
    strata = np.asarray(strata, int)
    if ratio < 1 or not np.isfinite(ratio):
        raise ValueError("Finite maximum/minimum cost ratio >=1 required")
    high = ((int(high_mask) >> strata) & 1).astype(bool)
    costs = np.where(high, ratio, 1.)
    return costs / costs.mean()
