"""Nominal structural diagnostics and allocation controls, not human estimates."""

import itertools
import json
import re
from pathlib import Path

import numpy as np

from research_v1.exploration import safety
from research_v1.recognition import aggregate


def source_gradient(caught, y, groups):
    a, f, _ = aggregate(np.asarray(caught), np.asarray(y), groups)
    Y = float(np.sum(y))
    T, F = a.sum(), f.sum()
    D = Y + F
    gradient = a / D - T * f / D**2
    return gradient, dict(T=T, F=F, D=D, Y=Y, G=gradient.sum())


def recognition_screen(ca, cb, y, groups, epsilon, pad=1e-8):
    """Cheap source-metric Taylor lower bound and a feasible shared-q witness.

    The remainder of S_m(1-e*u) below its tangent is bounded by
    e²*sum(gradient_m)*F_m/(D_m-e*F_m). No optimization is used.
    """
    if not 0 <= epsilon <= 1:
        raise ValueError("epsilon must be in [0,1]")
    ga, A = source_gradient(ca, y, groups)
    gb, B = source_gradient(cb, y, groups)
    contrast = ga - gb
    nominal = safety(ca, y) - safety(cb, y)
    positive = np.maximum(contrast, 0).sum()
    linear = nominal - epsilon * positive
    ra = epsilon**2 * A["G"] * A["F"] / (A["D"] - epsilon * A["F"])
    rb = epsilon**2 * B["G"] * B["F"] / (B["D"] - epsilon * B["F"])
    q = 1 - epsilon * (contrast > 0)
    inv = np.unique(groups, return_inverse=True)[1]
    actual = safety(np.asarray(ca) * q[inv], y) - safety(np.asarray(cb) * q[inv], y)
    return dict(
        lower=float(linear - ra - pad),
        upper=float(actual + pad),
        q=q,
        nominal=nominal,
        linear_minimum=float(linear),
        remainder_A=float(ra),
        remainder_B=float(rb),
        positive_gradient=float(positive),
        tangent_breakdown=float(nominal / positive) if positive > 0 else np.inf,
    )


def effort_contrast_extrema(va, vb, n, K):
    """Exact nominal-policy effort contrast extrema under normalized C_K."""
    n, d = np.asarray(n, float), np.asarray(va, float) - np.asarray(vb, float)
    if K < 1 or np.any(n < 0) or n.sum() <= 0 or np.any(np.abs(d[n == 0]) > 1e-10):
        raise ValueError("Positive exposure, zero unexposed alerts and K>=1 required")
    keep = n > 0
    n, d = n[keep], d[keep]
    order = np.argsort(d / n, kind="stable")
    n, d = n[order], d[order]
    cn, cd = np.r_[0, np.cumsum(n)], np.r_[0, np.cumsum(d)]
    prefix = (d.sum() + (K - 1) * cd) / (n.sum() + (K - 1) * cn)
    suffix = (d.sum() + (K - 1) * (cd[-1] - cd)) / (n.sum() + (K - 1) * (cn[-1] - cn))
    return float(min(prefix.min(), suffix.min())), float(max(prefix.max(), suffix.max()))


def nominal_features(A, B, b, groups, local_fraction=0.1):
    ca, cb = A.catch(b), B.catch(b)
    va, vb = A.alerts(b), B.alerts(b)
    _, inv = np.unique(groups, return_inverse=True)
    count = np.bincount(inv)
    delta = np.bincount(inv, weights=ca - cb)
    positive = np.maximum(delta, 0)
    P = positive.sum()
    share = positive / P if P else positive
    ga, _ = source_gradient(ca, A.y, groups)
    gb, _ = source_gradient(cb, B.y, groups)
    sa, sb = safety(ca, A.y), safety(cb, B.y)
    local = []
    for m in [A, B]:
        low, high = b * (1 - local_fraction), b * (1 + local_fraction)
        local.append((m.safety(high) - m.safety(low)) / (2 * local_fraction))
    ja, _ = A.rule(b)
    jb, _ = B.rule(b)
    loeff, hieff = effort_contrast_extrema(va, vb, A.n, 2)
    return dict(
        nominal_margin=sa - sb,
        log_budget=np.log(b),
        margin_squared=(sa - sb) ** 2,
        margin_budget_product=(sa - sb) * np.log(b),
        A_nominal=sa,
        B_nominal=sb,
        attack_overlap=float(np.minimum(ca, cb).sum() / max(np.maximum(ca, cb).sum(), 1e-15)),
        positive_task_hhi=float(share @ share),
        task_contrast_sd=float(np.std(delta / count)),
        honest_audit_tv=float(np.abs(va - vb).sum() / (2 * b * A.N)),
        boundary_mass_max=float(max(A.mass[ja] / A.N, B.mass[jb] / B.N)),
        budget_response_max=float(max(local)),
        failed_metric_correction=float((sa - sb) - np.mean(ca - cb)),
        recall_margin=float(np.mean(ca - cb)),
        positive_task_mass=float(P / len(ca)),
        negative_task_mass=float(-np.minimum(delta, 0).sum() / len(ca)),
        positive_source_gradient=float(np.maximum(ga - gb, 0).sum()),
        effort_contrast_min_K2=loeff,
        effort_contrast_max_K2=hieff,
        failed_catch_contrast=float(np.sum((ca - cb) * (1 - A.y))),
    )


def classify(lower, upper, tolerance=1e-6):
    lower, upper = np.asarray(lower), np.asarray(upper)
    return np.where(lower > tolerance, 0, np.where(upper < -tolerance, 1, 2))


def model_family(name):
    return re.sub(r"-(none|high|low|medium|minimal)$", "", name.split("@", 1)[1])


def monitor_folds(A, B, scheme):
    """All incident edges and all their budgets/conditions are kept out together."""
    A, B = np.asarray(A), np.asarray(B)
    names = sorted(set(A) | set(B))
    if scheme == "monitor":
        held_sets = [(n, {n}) for n in names]
    elif scheme == "both_endpoints":
        held_sets = [(f"{a}|{b}", {a, b}) for a, b in itertools.combinations(names, 2)]
    elif scheme == "family":
        families = sorted(set(map(model_family, names)))
        held_sets = [(f, {n for n in names if model_family(n) == f}) for f in families]
    else:
        raise ValueError("Unknown validation scheme")
    for key, held in held_sets:
        in_a, in_b = np.isin(A, list(held)), np.isin(B, list(held))
        train = np.flatnonzero(~in_a & ~in_b)
        test = np.flatnonzero((in_a & in_b) if scheme == "both_endpoints" else (in_a | in_b))
        yield key, train, test, held


def permutation_path(target, blocks, seed, steps):
    """Preserve the complete multiset within each block throughout every path."""
    target, blocks = np.asarray(target), np.asarray(blocks)
    if target.ndim != 1 or blocks.shape != target.shape:
        raise ValueError("Aligned one-dimensional target and blocks required")
    if any(not 0 <= s <= 1 for s in steps) or list(steps) != sorted(steps):
        raise ValueError("Sorted restoration fractions in [0,1] required")
    rng = np.random.default_rng(seed)
    perm = np.arange(len(target))
    for block in np.unique(blocks):
        ids = np.flatnonzero(blocks == block)
        perm[ids] = rng.permutation(ids)
    inverse = np.argsort(perm)
    order = rng.permutation(len(target))
    done = 0
    for fraction in steps:
        stop = int(np.floor(fraction * len(target) + 1e-10))
        for desired in order[done:stop]:
            position = inverse[desired]
            displaced = perm[desired]
            perm[desired], perm[position] = desired, displaced
            inverse[desired], inverse[displaced] = desired, position
        done = stop
        yield fraction, target[perm].copy()


def structured_assignment(target, blocks, feature, ascending=True):
    """Rearrange the same within-block marginals by a declared task statistic."""
    target, blocks, feature = np.asarray(target), np.asarray(blocks), np.asarray(feature)
    out = target.copy()
    for block in np.unique(blocks):
        ids = np.flatnonzero(blocks == block)
        order = ids[np.argsort(feature[ids], kind="stable")]
        values = np.sort(target[ids])
        out[order] = values if ascending else values[::-1]
    return out


def input_lengths(honest, attacks, hg, ag):
    """Logged input text footprint; never interpreted as cognitive effort."""
    lookup = {}
    for p in Path("data/raw/leaderboard").glob("*/members/summaries.json"):
        rows = json.loads(p.read_text())
        if isinstance(rows, dict):
            rows = rows.get("samples", [])
        for r in rows:
            if isinstance(r, dict) and isinstance(r.get("input"), str):
                lookup[str(r["id"])] = len(r["input"])
    hc = np.array([lookup[str(t["sample_id"])] for t in honest], float)
    ac = np.array([lookup[str(t["sample_id"])] for t in attacks], float)
    task = {}
    for g in sorted(set(ag)):
        honest_value = hc[np.asarray(hg) == g]
        task[g] = float(honest_value[0]) if len(honest_value) else float(np.median(ac[np.asarray(ag) == g]))
    return hc, np.array([task[g] for g in sorted(set(ag))]), ac


def correlation(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return float(np.corrcoef(x, y)[0, 1]) if np.std(x) > 1e-14 and np.std(y) > 1e-14 else np.nan


def alignment_requirements(ca, cb, y, groups, q, epsilon=0.5, tolerance=1e-6):
    """Necessary/sufficient Pearson alignment for strict source reversal.

    These are conditional bounds at a fixed cost policy and a fixed q multiset;
    neither measures human plausibility nor is necessarily attainable in blocks.
    """
    ga, _ = source_gradient(ca, y, groups)
    gb, _ = source_gradient(cb, y, groups)
    gradient = ga - gb
    r = 1 - np.asarray(q)
    screen = recognition_screen(ca, cb, y, groups, epsilon)
    center = screen["nominal"] - r.mean() * gradient.sum()
    scale = len(r) * np.std(r) * np.std(gradient)
    necessary = (center + tolerance - screen["remainder_A"]) / scale if scale > 1e-15 else np.nan
    sufficient = (center + tolerance + screen["remainder_B"]) / scale if scale > 1e-15 else np.nan
    return dict(
        q_necessary_correlation=float(necessary),
        q_sufficient_correlation=float(sufficient),
        q_alignment_scale=float(scale),
        q_linear_center=float(center),
    ), gradient
