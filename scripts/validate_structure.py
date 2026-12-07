#!/usr/bin/env python3
"""Coverage, no-leakage, differential fits, controlled-field and source replay QA."""

import gzip
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from research_v1.core import Monitor, board_data, cluster_ids, filtered
from research_v1.exploration import safety
from research_v1.structure import input_lengths, permutation_path, structured_assignment
from research_v1.structure_models import fit_predict

ROOT = Path("results/research_v1/structural_v3")
T = ROOT / "tables"


def module(name):
    spec = importlib.util.spec_from_file_location(name, f"scripts/{name}.py")
    out = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(out)
    return out


def main():
    feature_script, alignment_script = module("structural_features_models"), module("structural_alignment")
    cfg = json.loads(Path("configs/structural_v3.json").read_text())
    protected = feature_script.integrity()
    first = json.loads(Path("data/manifests/structural_v3_first_run.json").read_text())
    for name, record in first["files"].items():
        data = Path(name).read_bytes()
        if record["encoding"] == "gzip":
            data = gzip.decompress(data)
        assert hashlib.sha256(data).hexdigest() == record["uncompressed_sha256"], name
    features = pd.read_csv(T / "nominal_features.csv")
    assert len(features) == 408 and not features.pair.duplicated().any()
    pairs, data = feature_script.data_tables()
    old = pd.read_csv("results/research_v1/tables/pairs.csv")
    assert (
        np.max(np.abs(features.set_index("pair").nominal_margin - old.set_index("pair").nominal_margin))
        < 1e-12
    )
    previous_structure = pd.read_csv("results/research_v1/tables/structural_features.csv")
    oldfeatures = features.merge(
        previous_structure[["pair", "fractional_overlap", "honest_alert_count_l1"]], on="pair"
    )
    assert np.max(np.abs(oldfeatures.attack_overlap - oldfeatures.fractional_overlap)) < 1e-12
    assert (
        np.max(
            np.abs(oldfeatures.honest_audit_tv - oldfeatures.honest_alert_count_l1 / (2 * oldfeatures.budget))
        )
        < 1e-12
    )
    frame = data.merge(features, on=["pair", "budget"], validate="many_to_one")
    audit = pd.read_csv(T / "fold_audit.csv")
    all_columns = list(
        dict.fromkeys(sum(cfg["feature_sets"].values(), []) + ["log_K", "epsilon", "condition_interaction"])
    )
    matrices = {f: part.reset_index(drop=True) for f, part in frame.groupby("family")}
    scale_cache, checked = {}, 0
    for r in audit.itertuples():
        key = (r.family, r.scheme, r.fold)
        held, columns = set(json.loads(r.held)), json.loads(r.columns)
        if key not in scale_cache:
            part = matrices[r.family]
            a, b = part.A.isin(held), part.B.isin(held)
            train, test = part[~a & ~b], part[(a & b) if r.scheme == "both_endpoints" else (a | b)]
            assert not (set(train.A) | set(train.B)) & held
            mean = train[all_columns].mean().to_dict()
            scale = train[all_columns].std(ddof=0).replace(0, 1).to_dict()
            scale_cache[key] = (
                train.pair.nunique(),
                test.pair.nunique(),
                len(train),
                len(test),
                set(train.A) | set(train.B),
                mean,
                scale,
            )
        train_pairs, test_pairs, train_rows, test_rows, train_names, mean, scale = scale_cache[key]
        assert train_pairs == r.train_pairs and test_pairs == r.test_pairs
        assert train_rows == r.train_rows and test_rows == r.test_rows
        assert set(json.loads(r.train_monitors)) == train_names
        assert np.allclose(json.loads(r.scaler_mean), [mean[c] for c in columns], atol=1e-12)
        assert np.allclose(json.loads(r.scaler_scale), [scale[c] for c in columns], atol=1e-12)
        checked += 1
    # Release large training-frame cache before checking predictions.
    del scale_cache
    predictions = pd.read_csv(T / "fold_predictions.csv.gz")
    p = predictions[["p_preserved", "p_reversed", "p_unresolved"]].to_numpy()
    assert np.all(np.isfinite(p)) and np.all(p >= 0) and np.allclose(p.sum(axis=1), 1)
    reference = data.set_index("row_id")
    expected = reference.loc[predictions.row_id]
    assert np.array_equal(expected.label.to_numpy(), predictions.label.to_numpy())
    assert np.max(np.abs(expected.lower.to_numpy() - predictions.lower.to_numpy())) < 1e-12
    assert np.max(np.abs(expected.upper.to_numpy() - predictions.upper.to_numpy())) < 1e-12
    counts = (
        predictions.groupby(["family", "scheme", "model", "setting", "row_id"])
        .size()
        .reset_index(name="count")
    )
    for scheme, part in counts.groupby("scheme"):
        if scheme == "monitor":
            assert np.all(part["count"] == 2)
        elif scheme == "both_endpoints":
            assert np.all(part["count"] == 1)
        else:
            assert part["count"].between(1, 2).all()
    # Independently refit the first fold for A/C in each family and scheme.
    max_fit_error, refits = 0.0, 0
    for family in sorted(matrices):
        part = matrices[family]
        for scheme in ["monitor", "both_endpoints", "family"]:
            for model in ["A", "C"]:
                r = audit.query(
                    "family==@family and scheme==@scheme and model==@model and setting=='main'"
                ).iloc[0]
                held = set(json.loads(r.held))
                a, b = part.A.isin(held), part.B.isin(held)
                train, test = part[~a & ~b], part[(a & b) if scheme == "both_endpoints" else (a | b)]
                columns = cfg["feature_sets"][model] + ["log_K", "epsilon", "condition_interaction"]
                prob, pred, _, _, _ = fit_predict(train, test, columns, cfg["logistic_C"], cfg["ridge_alpha"])
                stored = (
                    predictions.query(
                        "family==@family and scheme==@scheme and model==@model and setting=='main' and fold==@r.fold"
                    )
                    .set_index("row_id")
                    .loc[test.row_id]
                )
                error = max(
                    np.max(np.abs(prob - stored[["p_preserved", "p_reversed", "p_unresolved"]].to_numpy())),
                    np.max(np.abs(pred - stored[["pred_lower", "pred_upper"]].to_numpy())),
                )
                max_fit_error = max(max_fit_error, float(error))
                refits += 1
    assert max_fit_error < 1e-10
    screen = pd.read_csv(T / "analytic_recognition_screen.csv")
    assert len(screen) == 2448
    assert np.all(screen.lower <= screen.global_upper + 1e-10)
    assert np.all(screen.upper >= screen.global_lower - 1e-10)
    assert np.all(screen.screen_label == screen.global_label)

    _, source = board_data()
    h, attacks = filtered(source)
    hg, ag, _ = cluster_ids(h, attacks)
    names = sorted(set(pairs.A) | set(pairs.B))
    ms = {n: Monitor(n, h, attacks) for n in names}
    tasks, inv = np.unique(ag, return_inverse=True)
    n = ms[names[0]].n
    blocks = np.bincount(inv)
    hchars, qchars, _ = input_lengths(h, attacks, hg, ag)
    rec_q = np.load("results/research_v1/recognition_witnesses.npz")
    jq = np.load("results/research_v1/exploration_v2/joint_witness_q.npz")
    endpoint = pd.read_csv(T / "alignment_endpoints.csv").set_index(["pair", "regime"])
    max_replay_error, replayed, source_bound_violations = 0.0, 0, 0
    regime_rows = {}
    for ri, regime in enumerate(["recognition", "cost", "joint_K1.5", "joint_K2"]):
        path = pd.read_csv(T / f"alignment_{regime}.csv")
        assert len(path) == 408 * (cfg["alignment_replicates"] * len(cfg["alignment_steps"]) + 2)
        assert not path.duplicated(["pair", "kind", "replicate", "fraction"]).any()
        assert np.allclose(path.margin, path.A_safety - path.B_safety, atol=1e-12)
        valid = path.q_alignment.notna()
        assert not (
            (path.margin < -1e-6) & valid & (path.q_alignment < path.q_necessary_correlation - 1e-9)
        ).any()
        assert not (
            valid & (path.q_alignment > path.q_sufficient_correlation + 1e-9) & (path.margin > -1e-6 + 1e-9)
        ).any()
        bypair = {
            key: value.set_index(["kind", "replicate", "fraction"], drop=False)
            for key, value in path.groupby("pair")
        }
        for pi, p0 in enumerate(pairs.itertuples()):
            A, B, b = ms[p0.A], ms[p0.B], p0.budget
            end = endpoint.loc[(p0.pair, regime)]
            ctarget = alignment_script.cost_field(A, B, b, end.K, end.cost_kind, int(end.cost_mask))
            qtarget = (
                np.ones(len(tasks))
                if regime == "cost"
                else np.clip((rec_q if regime == "recognition" else jq)[end.q_key], 0.5, 1)
            )
            values = bypair[p0.pair]
            final = values[(values.kind == "restoration_path") & (values.fraction == 1)]
            assert len(final) == cfg["alignment_replicates"]
            assert np.allclose(final.margin, end.endpoint_margin, atol=1e-12)
            # Every pair/regime: all five steps of one declared replicate, plus both structured controls.
            seed = cfg["seed"] + 100000 * ri + 100 * pi
            cpath = permutation_path(ctarget, n, seed, cfg["alignment_steps"])
            qpath = permutation_path(qtarget, blocks, seed + 10000000, cfg["alignment_steps"])
            checks = [("restoration_path", 0, fraction, c, q) for (fraction, c), (_, q) in zip(cpath, qpath)]
            checks += [
                (
                    name,
                    -1,
                    np.nan,
                    structured_assignment(ctarget, n, hchars, sign),
                    structured_assignment(qtarget, blocks, qchars, not sign),
                )
                for sign, name in [(True, "input_longer_harder"), (False, "input_longer_easier")]
            ]
            for kind, rep, fraction, c, q in checks:
                for v in np.unique(n):
                    assert np.array_equal(np.sort(c[n == v]), np.sort(ctarget[n == v]))
                for v in np.unique(blocks):
                    assert np.array_equal(np.sort(q[blocks == v]), np.sort(qtarget[blocks == v]))
                assert abs(np.average(c, weights=n) - 1) < 1e-10
                actual = safety(A.catch(b, c) * q[inv], A.y) - safety(B.catch(b, c) * q[inv], B.y)
                row = values[(values.kind == kind) & (values.replicate == rep)]
                if kind == "restoration_path":
                    row = row[row.fraction == fraction]
                assert len(row) == 1
                max_replay_error = max(max_replay_error, abs(actual - row.margin.iloc[0]))
                replayed += 1
        # Check all path cells against original outer guarantees, including non-reversed endpoints.
        if regime == "recognition":
            lower = pd.read_csv("results/research_v1/tables/recognition.csv").query("epsilon==.5")[
                ["pair", "lower"]
            ]
        elif regime == "cost":
            lower = pd.read_csv("results/research_v1/tables/cost.csv").query("K==2")[["pair", "lower"]]
        else:
            K = float(regime.removeprefix("joint_K"))
            saved = pd.read_csv("results/research_v1/exploration_v2/tables/joint_grid.csv")
            lower = saved[(saved.K == K) & (saved.epsilon == 0.5)][["pair", "lower"]]
        checked_path = path.merge(lower, on="pair", validate="many_to_one")
        violations = int((checked_path.margin < checked_path.lower - 1e-7).sum())
        source_bound_violations += violations
        regime_rows[regime] = len(path)
    assert max_replay_error < 1e-10 and source_bound_violations == 0
    evidence = dict(
        status="passed",
        execution_commit=subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip(),
        protected_prior_files=protected,
        first_run_tables_unchanged=len(first["files"]),
        audited_model_folds=checked,
        differential_model_refits=refits,
        max_model_refit_error=max_fit_error,
        recognition_screen_cells=len(screen),
        recognition_label_agreement=int((screen.screen_label == screen.global_label).sum()),
        controlled_alignment_rows=regime_rows,
        replayed_allocation_cells=replayed,
        max_allocation_replay_error=max_replay_error,
        prior_outer_bound_violations=source_bound_violations,
        interpretation="Author-side verification; no independent proof review, population inference or measured humans",
        source_hashes={
            str(p): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [
                Path("configs/structural_v3.json"),
                Path("src/research_v1/structure.py"),
                Path("src/research_v1/structure_models.py"),
                Path("scripts/structural_features_models.py"),
                Path("scripts/structural_alignment.py"),
                Path("scripts/report_structure.py"),
                Path("scripts/validate_structure.py"),
            ]
        },
        files={
            str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(ROOT.rglob("*"))
            if p.is_file() and p.name != "validation.json"
        },
    )
    (ROOT / "validation.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps({k: v for k, v in evidence.items() if k not in {"files", "source_hashes"}}, indent=2))


if __name__ == "__main__":
    main()
