"""Shared provenance, dataset and numerical options for the v4 modules."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from research_v1.core import Monitor, board_data, cluster_ids, filtered, normalize_cost

ROOT = Path("results/research_v1/targeting_measurement_v4")
T = ROOT / "tables"


def integrity():
    manifest = json.loads(Path("data/manifests/targeting_measurement_v4_baseline.json").read_text())
    for name, r in manifest["protected_files"].items():
        p = Path(name)
        raw = os.readlink(p).encode() if r["kind"] == "symlink" else p.read_bytes()
        if hashlib.sha256(raw).hexdigest() != r["sha256"]:
            raise RuntimeError(f"Protected prior file changed: {name}")
    return len(manifest["protected_files"])


def load():
    cfg = json.loads(Path("configs/targeting_measurement_v4.json").read_text())
    _, data = board_data()
    h, a = filtered(data)
    hg, ag, variants = cluster_ids(h, a)
    tasks, inv = np.unique(ag, return_inverse=True)
    pairs = pd.read_csv("results/research_v1/tables/pairs.csv")
    names = sorted(set(pairs.A) | set(pairs.B))
    ms = {name: Monitor(name, h, a) for name in names}
    T.mkdir(parents=True, exist_ok=True)
    return cfg, h, a, np.array(hg), np.array(ag), tasks, inv, pairs, ms


def options(cfg):
    return dict(tol=cfg["global_tolerance"], max_nodes=cfg["global_max_nodes"], pad=cfg["numerical_padding"])


def field_cost(A, B, budget, K, kind, mask):
    if kind == "uniform":
        return np.ones(len(A.n))
    strata = (A.alerts(budget) > 0).astype(int) + 2 * (B.alerts(budget) > 0)
    return normalize_cost(np.where(((int(mask) >> strata) & 1) > 0, K, 1.0), A.n)
