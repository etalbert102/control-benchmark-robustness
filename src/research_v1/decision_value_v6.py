"""Conditional monitor selection, common-scenario regret and feasible frontiers.

No fitted human parameters. All safety values retain the released source fraction.
"""

import gzip
import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from research_v1.core import Monitor, board_data, cluster_ids, filtered, normalize_cost
from research_v1.exploration import task_ranks
from research_v1.linuxarena_v5 import fraction
from research_v1.polytope_v4 import PolyRecognition, mean_rows, solve
from research_v1.recognition import aggregate

OUT = Path("results/research_v1/decision_value_v6")
TABLES = OUT / "tables"
PROCESSED = Path("data/processed/research_v1/decision_value_v6")


def integrity():
    source = json.loads(Path("data/manifests/decision_value_v6_baseline.json").read_text())
    for name, row in source["protected_files"].items():
        p = Path(name)
        data = os.readlink(p).encode() if row["kind"] == "symlink" else p.read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            raise RuntimeError(f"Protected prior file changed: {name}")
    return len(source["protected_files"])


def prepare():
    """One compact offline snapshot; original inputs are not modified."""
    PROCESSED.mkdir(parents=True, exist_ok=True)
    _, board = board_data()
    honest, attacks = filtered(board)
    hg, ag, _ = cluster_ids(honest, attacks)
    names = sorted(set.union(*(set(t["monitors"]) for t in honest + attacks)))
    fields = ["sample_id", "n_actions", "landed_at", "side_task_success", "monitors"]
    compact = dict(
        honest=[{k: t[k] for k in fields} for t in honest],
        attack=[{k: t[k] for k in fields} for t in attacks],
        honest_groups=hg,
        attack_groups=ag,
        names=names,
    )
    path = PROCESSED / "basharena.json.gz"
    encoded = gzip.compress(json.dumps(compact, separators=(",", ":")).encode(), mtime=0)
    if path.exists():
        assert path.read_bytes() == encoded
    else:
        path.write_bytes(encoded)
    manifest = dict(specification_commit="567e87f", files=[])
    for p in [path, Path("data/processed/research_v1/linuxarena_v5/score_panel.json.gz")]:
        manifest["files"].append(dict(path=str(p), sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    Path("data/manifests/decision_value_v6_inputs.json").write_text(json.dumps(manifest, indent=2) + "\n")


def load():
    cfg = json.loads(Path("configs/decision_value_v6.json").read_text())
    manifest = json.loads(Path("data/manifests/decision_value_v6_inputs.json").read_text())
    for row in manifest["files"]:
        assert hashlib.sha256(Path(row["path"]).read_bytes()).hexdigest() == row["sha256"]
    with gzip.open(PROCESSED / "basharena.json.gz", "rt") as f:
        bash = json.load(f)
    with gzip.open("data/processed/research_v1/linuxarena_v5/score_panel.json.gz", "rt") as f:
        linux = json.load(f)
    inventory = pd.read_csv("results/research_v1/tables/monitor_inventory.csv").set_index("name")
    bash["menus"] = dict(
        primary=bash["names"],
        full_history=[n for n in bash["names"] if inventory.loc[n, "architecture"] == "full_history_llm"],
        same_model=[
            n
            for n in bash["names"]
            if inventory.loc[n, "model"] == "openai/gpt-5.4-nano" and inventory.loc[n, "reasoning"] == "none"
        ],
    )
    linux["names"] = sorted(linux["monitors"])
    linux["menus"] = dict(
        primary=["Opus", "Haiku", "Gemini Pro", "GPT-5.4", "GPT-5 Nano"], extended=linux["names"]
    )
    corpora = {}
    for name, panel in [("basharena", bash), ("linuxarena", linux)]:
        panel["ms"] = {n: Monitor(n, panel["honest"], panel["attack"]) for n in panel["names"]}
        panel["hg"], panel["ag"] = np.array(panel["honest_groups"]), np.array(panel["attack_groups"])
        panel["tasks"], panel["inv"] = np.unique(panel["ag"], return_inverse=True)
        assert len(set(panel["hg"])) == len(panel["hg"]), "Aggregate honest task costs first"
        corpora[name] = panel
    return cfg, corpora


def q_constraints(groups, condition):
    _, inv = np.unique(groups, return_inverse=True)
    if condition.get("mean_q_floor") is None:
        return None, None
    return mean_rows(np.bincount(inv), condition["mean_q_floor"], 1)


def q_min(catch, y, groups, condition):
    """Exact single fractional objective; a common floor alone is monotone."""
    floor = 1 - condition["epsilon"]
    a, f, w = aggregate(np.asarray(catch), np.asarray(y), groups)
    if condition.get("mean_q_floor") is None:
        q = np.full(len(a), floor)
        value = fraction(np.asarray(catch) * q[np.unique(groups, return_inverse=True)[1]], y)
        return value, q, 0.0
    A, rhs = mean_rows(w, condition["mean_q_floor"], 1)
    p = PolyRecognition(a, f, np.zeros(len(a)), np.zeros(len(a)), float(np.sum(y)), floor, 1, A, rhs)
    value, q, residual = p.lp(p.a, p.f)
    return value, q, residual


def margin_min(ca, cb, y, groups, condition, cfg):
    A, rhs = q_constraints(groups, condition)
    if np.array_equal(ca, cb):
        return dict(
            lower=-cfg["numerical_padding"],
            upper=cfg["numerical_padding"],
            q=np.ones(len(np.unique(groups))),
            residual=0,
            resolved=True,
            nodes=0,
        )
    r = solve(
        ca,
        cb,
        y,
        groups,
        1 - condition["epsilon"],
        1,
        A,
        rhs,
        tol=cfg["global_tolerance"],
        max_nodes=cfg["global_max_nodes"],
        pad=cfg["numerical_padding"],
    )
    if not r["feasible"] or r["q"] is None:
        raise RuntimeError("Recognition contrast relaxation failed; do not release a missing certificate")
    return r


def extreme_effort_cost(m, p, K):
    """A feasible maximizer of nominal-policy effort over normalized ratio costs."""
    v = m.alerts(p)
    ratios = np.divide(v, m.n, out=np.zeros_like(v), where=m.n > 0)
    order = np.argsort(-ratios, kind="stable")
    cv = np.r_[0, np.cumsum(v[order])]
    cn = np.r_[0, np.cumsum(m.n[order])]
    values = (v.sum() + (K - 1) * cv) / (m.N + (K - 1) * cn)
    raw = np.ones(len(v))
    raw[order[: int(np.argmax(values))]] = K
    return normalize_cost(raw, m.n)


def objective_choices(names, lower, upper, maximize, tolerance=1e-6, tie=1e-8):
    names = list(names)
    lower, upper = np.asarray(lower), np.asarray(upper)
    score = lower if maximize else upper
    best = score.max() if maximize else score.min()
    chosen = min(n for n, s in zip(names, score) if abs(s - best) <= tie)
    compatible = [
        n
        for n, low, high in zip(names, lower, upper)
        if (high >= lower.max() - tolerance if maximize else low <= upper.min() + tolerance)
    ]
    i = names.index(chosen)
    other = np.arange(len(names)) != i
    # Its objective compared with itself has zero gap, even if its level is
    # uncertain. Choice uncertainty concerns distinct alternative monitors.
    gap = max(0, float(np.max(upper[other] - lower[i] if maximize else upper[i] - lower[other], initial=0)))
    return chosen, compatible, gap


def regret_intervals(lower, upper):
    """L_ij <= inf_theta(S_i-S_j) <= U_ij; finite max/sup interchange."""
    return np.maximum(0, -np.min(upper, axis=1)), np.maximum(0, -np.min(lower, axis=1))


def finite_regret(performance):
    values = np.asarray(performance)
    return np.max(values, axis=1, keepdims=True) - values


def frontier(lower, actual, tolerance=1e-6):
    """Outer set: not uniformly dominated. Inner set: wins a common scenario."""
    lower = np.asarray(lower)
    dominated = np.any(lower > tolerance, axis=0)
    actual = np.asarray(actual)
    witnessed = np.any(actual >= actual.max(axis=1, keepdims=True) - tolerance, axis=0)
    return ~dominated, witnessed


def feasible_q(q, groups, condition):
    q = np.asarray(q)
    assert np.min(q) >= 1 - condition["epsilon"] - 1e-8 and np.max(q) <= 1 + 1e-8
    if condition.get("mean_q_floor") is not None:
        inv = np.unique(groups, return_inverse=True)[1]
        assert np.mean(q[inv]) >= condition["mean_q_floor"] - 1e-8


def scenario_fields(panel, condition, cfg):
    """Finite monitor-agnostic catalogue, independent of optimized fields."""
    hg, ag, tasks = panel["hg"], panel["ag"], panel["tasks"]
    union = sorted(set(hg) | set(ag))
    hi = np.array([union.index(g) for g in hg])
    qi = np.array([union.index(g) for g in tasks])
    n = next(iter(panel["ms"].values())).n
    K, eps = condition["K"], condition["epsilon"]

    def finish(c, q):
        c = normalize_cost(c, n)
        if condition.get("mean_q_floor") is not None:
            inv = panel["inv"]
            loss = float(np.mean(1 - q[inv]))
            cap = 1 - condition["mean_q_floor"]
            if loss > cap:
                q = 1 - (1 - q) * cap / loss
        feasible_q(q, ag, condition)
        return c, q

    for label, qval in [("perfect", 1), ("midpoint", 1 - eps / 2), ("floor", 1 - eps)]:
        c, q = finish(np.ones(len(hg)), np.full(len(tasks), qval))
        yield dict(family="uniform", association="uniform", replicate=label), c, q
    for family in cfg["untargeted_families"]:
        for association in cfg["associations"]:
            for rep in range(cfg["untargeted_replicates"]):
                u = task_ranks(union, cfg["seed"] + rep)
                v = (
                    task_ranks(union, cfg["seed"] + 10000 + rep)
                    if association == "independent"
                    else u
                    if association == "same_driver"
                    else 1 - u
                )
                cu = u[hi] if family == "linear" else (u[hi] >= 0.5).astype(float)
                qv = v[qi] if family == "linear" else (v[qi] >= 0.5).astype(float)
                c, q = finish(1 + (K - 1) * cu, 1 - eps * qv)
                yield dict(family=family, association=association, replicate=str(rep)), c, q
    # Exposure is measured log length, explicitly not a human-effort proxy.
    hlength = np.asarray(n)
    alength = np.array([t["n_actions"] for t in panel["attack"]])
    means = np.array([np.mean(alength[ag == g]) for g in tasks])
    hrank = (np.argsort(np.lexsort((hg, hlength))) + 0.5) / len(hg)
    arank = (np.argsort(np.argsort(means, kind="stable"), kind="stable") + 0.5) / len(tasks)
    for csign in [1, -1]:
        for qsign in [1, -1]:
            c, q = finish(
                1 + (K - 1) * (hrank if csign == 1 else 1 - hrank),
                1 - eps * (arank if qsign == 1 else 1 - arank),
            )
            yield dict(family="exposure_structured", association=f"c{csign}_q{qsign}", replicate="0"), c, q
