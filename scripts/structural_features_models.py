#!/usr/bin/env python3
"""Reproduce features, cheap mathematical diagnostics and monitor-aware fits."""

import gzip
import hashlib
import itertools
import json
import os
import subprocess
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research_v1.core import Monitor, board_data, cluster_ids, filtered
from research_v1.structure import classify, monitor_folds, nominal_features, recognition_screen
from research_v1.structure_models import fit_predict, prediction_metrics

ROOT = Path("results/research_v1/structural_v3")
T = ROOT / "tables"


def integrity():
    records = json.loads(Path("data/manifests/structural_v3_baseline.json").read_text())["protected_files"]
    for name, r in records.items():
        p = Path(name)
        data = os.readlink(p).encode() if r["kind"] == "symlink" else p.read_bytes()
        if hashlib.sha256(data).hexdigest() != r["sha256"]:
            raise RuntimeError(f"Protected prior file changed: {name}")
    return len(records)


def data_tables():
    pairs = pd.read_csv("results/research_v1/tables/pairs.csv")
    frames = []
    for family, path in [
        ("cost", "results/research_v1/tables/cost.csv"),
        ("recognition", "results/research_v1/tables/recognition.csv"),
        ("joint", "results/research_v1/exploration_v2/tables/joint_grid.csv"),
    ]:
        frame = pd.read_csv(path)
        if "K" not in frame:
            frame["K"] = 1.0
        if "epsilon" not in frame:
            frame["epsilon"] = 0.0
        frame = frame[["pair", "budget", "K", "epsilon", "lower", "upper"]].copy()
        frame["family"] = family
        frame["log_K"] = np.log(frame.K)
        frame["condition_interaction"] = frame.log_K * frame.epsilon
        conditions = len(frame) / len(pairs)
        frame["fit_weight"] = 1 / conditions
        frame["label"] = classify(frame.lower, frame.upper)
        frame["row_id"] = [f"{family}_{j}" for j in range(len(frame))]
        frame["primary_condition"] = (
            ((frame.K == 2) & (frame.epsilon == 0))
            if family == "cost"
            else ((frame.K == 1) & (frame.epsilon == 0.5))
            if family == "recognition"
            else ((frame.K == 2) & (frame.epsilon == 0.5))
        )
        frames.append(frame)
    return pairs, pd.concat(frames, ignore_index=True)


def feature_extraction(pairs, ms, groups, cfg):
    rows, screen = [], []
    old = pd.read_csv("results/research_v1/tables/recognition.csv")
    for p in pairs.itertuples():
        A, B = ms[p.A], ms[p.B]
        features = nominal_features(A, B, p.budget, groups, cfg["local_budget_fraction"])
        assert abs(features["nominal_margin"] - p.nominal_margin) < 1e-12
        rows.append(
            dict(
                pair=p.pair,
                budget=p.budget,
                A=p.A,
                B=p.B,
                same_model=p.same_model,
                equal_information=p.equal_monitor_information,
                **features,
            )
        )
        ca, cb = A.catch(p.budget), B.catch(p.budget)
        for r in old[old.pair == p.pair].itertuples():
            s = recognition_screen(ca, cb, A.y, groups, r.epsilon)
            s.pop("q")
            recall = features["recall_margin"] - r.epsilon * features["positive_task_mass"]
            screen.append(
                dict(
                    pair=p.pair,
                    budget=p.budget,
                    epsilon=r.epsilon,
                    global_lower=r.lower,
                    global_upper=r.upper,
                    global_label=int(classify(r.lower, r.upper)),
                    screen_label=int(classify(s["lower"], s["upper"])),
                    recall_reference=recall,
                    **s,
                )
            )
    features = pd.DataFrame(rows)
    features.to_csv(T / "nominal_features.csv", index=False)
    pd.DataFrame(screen).to_csv(T / "analytic_recognition_screen.csv", index=False)
    return features


def modeling(data, features, cfg):
    data = data.merge(features, on=["pair", "budget"], validate="many_to_one")
    all_predictions, coefficients, audits = [], [], []
    controls = ["log_K", "epsilon", "condition_interaction"]
    for family, frame in data.groupby("family", sort=True):
        frame = frame.reset_index(drop=True)
        settings = [
            ("monitor", key, cfg["logistic_C"], cfg["ridge_alpha"], "main") for key in cfg["feature_sets"]
        ]
        settings += [
            (scheme, key, cfg["logistic_C"], cfg["ridge_alpha"], "main")
            for scheme, key in itertools.product(["both_endpoints", "family"], ["A", "C"])
        ]
        settings += [
            ("monitor", key, C, alpha, f"C{C:g}_alpha{alpha:g}")
            for key in ["A", "C"]
            for C, alpha in zip(cfg["regularization_C_checks"], cfg["regularization_ridge_checks"])
        ]
        for scheme, model, C, alpha, setting in settings:
            columns = cfg["feature_sets"][model] + controls
            for fold, tr, te, held in monitor_folds(frame.A, frame.B, scheme):
                assert not ((set(frame.iloc[tr].A) | set(frame.iloc[tr].B)) & held)
                train, test = frame.iloc[tr], frame.iloc[te]
                probabilities, predictions, coef, means, scales = fit_predict(train, test, columns, C, alpha)
                out = test[
                    [
                        "row_id",
                        "pair",
                        "budget",
                        "K",
                        "epsilon",
                        "label",
                        "lower",
                        "upper",
                        "primary_condition",
                    ]
                ].copy()
                out["p_preserved"], out["p_reversed"], out["p_unresolved"] = probabilities.T
                out["pred_lower"], out["pred_upper"] = predictions.T
                out["family"], out["scheme"], out["model"], out["setting"], out["fold"] = (
                    family,
                    scheme,
                    model,
                    setting,
                    fold,
                )
                all_predictions.append(out)
                coefficients.extend(
                    dict(family=family, scheme=scheme, model=model, setting=setting, fold=fold, **v)
                    for v in coef
                )
                audits.append(
                    dict(
                        family=family,
                        scheme=scheme,
                        model=model,
                        setting=setting,
                        fold=fold,
                        held=json.dumps(sorted(held)),
                        train_monitors=json.dumps(sorted(set(train.A) | set(train.B))),
                        train_pairs=train.pair.nunique(),
                        test_pairs=test.pair.nunique(),
                        train_rows=len(train),
                        test_rows=len(test),
                        train_classes=json.dumps(sorted(map(int, train.label.unique()))),
                        columns=json.dumps(columns),
                        scaler_mean=json.dumps(means.tolist()),
                        scaler_scale=json.dumps(scales.tolist()),
                    )
                )
            print(f"prediction {family}: {scheme}/{model}/{setting}", flush=True)
    predictions = pd.concat(all_predictions, ignore_index=True)
    predictions.to_csv(T / "fold_predictions.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    pd.DataFrame(coefficients).to_csv(
        T / "coefficients.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}
    )
    pd.DataFrame(audits).to_csv(T / "fold_audit.csv", index=False)
    metrics = []
    for key, frame in predictions.groupby(["family", "scheme", "model", "setting", "fold"]):
        for scope, part in [("all_grid", frame), ("primary_condition", frame[frame.primary_condition])]:
            metrics.append(
                dict(zip(["family", "scheme", "model", "setting", "fold"], key))
                | dict(scope=scope, **prediction_metrics(part))
            )
    pd.DataFrame(metrics).to_csv(T / "fold_metrics.csv", index=False)
    # Every star-test observation occurs twice: average its predictions explicitly.
    keys = [
        "family",
        "scheme",
        "model",
        "setting",
        "row_id",
        "pair",
        "budget",
        "K",
        "epsilon",
        "label",
        "lower",
        "upper",
        "primary_condition",
    ]
    averaged = (
        predictions.groupby(keys, dropna=False)[
            ["p_preserved", "p_reversed", "p_unresolved", "pred_lower", "pred_upper"]
        ]
        .mean()
        .reset_index()
    )
    averaged.to_csv(
        T / "averaged_predictions.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}
    )
    aggregated = []
    for key, frame in averaged.groupby(["family", "scheme", "model", "setting"]):
        for scope, part in [("all_grid", frame), ("primary_condition", frame[frame.primary_condition])]:
            aggregated.append(
                dict(zip(["family", "scheme", "model", "setting"], key))
                | dict(scope=scope, **prediction_metrics(part))
            )
    pd.DataFrame(aggregated).to_csv(T / "prediction_metrics.csv", index=False)
    # Prediction over the whole nested grid, rather than imputed point breakdown roots.
    grid = []
    selected = averaged[averaged.family.isin(["cost", "recognition"])]
    for key, frame in selected.groupby(["family", "scheme", "model", "setting", "pair"]):
        grid.append(
            dict(zip(["family", "scheme", "model", "setting", "pair"], key))
            | dict(**prediction_metrics(frame))
        )
    pd.DataFrame(grid).to_csv(T / "breakdown_grid_prediction.csv", index=False)


def matched_and_censored(data, features, cfg):
    full = data.merge(features, on=["pair", "budget"], validate="many_to_one")
    selected = full[full.primary_condition]
    examples, counts = [], []
    for (family, b), frame in selected.groupby(["family", "budget"]):
        count = dict(
            family=family,
            budget=b,
            matched_preserved_reversed=0,
            matched_disjoint=0,
            larger_gap_reversed=0,
            larger_gap_reversed_disjoint=0,
        )
        for a, z in itertools.combinations(frame.to_dict("records"), 2):
            if a["label"] == z["label"] or {a["label"], z["label"]} != {0, 1}:
                continue
            rev, rob = (a, z) if a["label"] == 1 else (z, a)
            gap = rev["nominal_margin"] - rob["nominal_margin"]
            matched = abs(gap) <= cfg["margin_matching_caliper"]
            inverted = gap >= cfg["margin_inversion_min_gap"]
            disjoint = not ({rev["A"], rev["B"]} & {rob["A"], rob["B"]})
            count["matched_preserved_reversed"] += matched
            count["matched_disjoint"] += matched and disjoint
            count["larger_gap_reversed"] += inverted
            count["larger_gap_reversed_disjoint"] += inverted and disjoint
            if matched or inverted:
                row = dict(
                    family=family,
                    budget=b,
                    reversed_pair=rev["pair"],
                    preserved_pair=rob["pair"],
                    margin_gap=gap,
                    matched=matched,
                    inverted=inverted,
                    disjoint=disjoint,
                )
                for prefix, values in [("reversed", rev), ("preserved", rob)]:
                    row.update(
                        {
                            f"{prefix}_{k}": values[k]
                            for k in [
                                "A",
                                "B",
                                "nominal_margin",
                                "lower",
                                "upper",
                                "attack_overlap",
                                "honest_audit_tv",
                                "positive_task_hhi",
                            ]
                        }
                    )
                examples.append(row)
        counts.append(count)
    pd.DataFrame(counts).to_csv(T / "margin_comparison_counts.csv", index=False)
    pd.DataFrame(examples).to_csv(T / "all_margin_counterexamples.csv", index=False)
    old = pd.read_csv("results/research_v1/tables/breakdown_brackets.csv").merge(
        features[["pair", "budget", "nominal_margin"]], on="pair"
    )
    rows = []
    for family in ["cost", "recognition"]:
        for b, frame in old.groupby("budget"):
            low = "cost_certified_through" if family == "cost" else "recognition_certified_through"
            high = "cost_reversal_by" if family == "cost" else "recognition_elimination_by"
            informative = same_direction = inverse_direction = overlap = 0
            for a, z in itertools.combinations(frame.to_dict("records"), 2):
                ah, zh = a[high], z[high]
                if np.isfinite(ah) and ah < z[low]:
                    fragile, robust = a, z
                elif np.isfinite(zh) and zh < a[low]:
                    fragile, robust = z, a
                else:
                    overlap += 1
                    continue
                informative += 1
                if fragile["nominal_margin"] < robust["nominal_margin"]:
                    same_direction += 1
                else:
                    inverse_direction += 1
            rows.append(
                dict(
                    family=family,
                    budget=b,
                    intervals=len(frame),
                    right_censored=int(frame[high].isna().sum()),
                    median_grid_bracket_width=float((frame[high] - frame[low]).median()),
                    ordered_nonoverlapping_interval_pairs=informative,
                    nominal_margin_concordant=same_direction,
                    nominal_margin_discordant=inverse_direction,
                    overlapping_or_censored_pairs=overlap,
                )
            )
    pd.DataFrame(rows).to_csv(T / "censored_breakdown_summary.csv", index=False)


def main():
    start = time.time()
    protected = integrity()
    T.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(Path("configs/structural_v3.json").read_text())
    pairs, data = data_tables()
    _, source = board_data()
    h, a = filtered(source)
    _, groups, _ = cluster_ids(h, a)
    names = sorted(set(pairs.A) | set(pairs.B))
    ms = {name: Monitor(name, h, a) for name in names}
    features = feature_extraction(pairs, ms, groups, cfg)
    matched_and_censored(data, features, cfg)
    modeling(data, features, cfg)
    result = dict(
        execution_commit=subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip(),
        specification_commit="9f8e06e",
        protected_files_unchanged=integrity(),
        source_pair_budgets=len(pairs),
        grid_rows=len(data),
        feature_rows=len(features),
        elapsed_seconds=time.time() - start,
        original_protected_count=protected,
        external_spend=0,
        new_llm_inference=False,
        local_statistical_model_fitting=True,
    )
    encoding = {
        name: dict(
            uncompressed_sha256=hashlib.sha256(gzip.decompress((T / (name + ".gz")).read_bytes())).hexdigest()
        )
        for name in ["fold_predictions.csv", "averaged_predictions.csv", "coefficients.csv"]
    }
    (ROOT / "prediction_encoding.json").write_text(json.dumps(encoding, indent=2) + "\n")
    (ROOT / "features_models_execution.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
