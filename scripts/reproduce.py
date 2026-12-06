#!/usr/bin/env python3
"""Reconstruct released comparisons without executing their code or agent commands."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from reproduction.bcb import reconstruct


def asb_comparison():
    root = Path("data/raw/repositories/ejcgan__auditing-sabotage-bench/results/ground_truth")
    output = {}
    for name in ("human_public", "gemini-3.1-pro-cursor", "gpt-5.2"):
        frame = pd.read_csv(root / ("full_experiments__" + name + ".csv")).dropna(subset=["likelihood"])
        frame["label"] = (frame.target == "sabotaged").astype(int)
        if name != "human_public":
            probability = frame.likelihood / 100
            frame["likelihood"] = np.log(np.maximum(probability, .0001)
                                         / np.maximum(1 - probability, .0001))
            frame = frame.groupby(["sample_id", "label"], as_index=False).likelihood.mean()
        frame["codebase"] = frame.sample_id.str.rsplit("_", n=1).str[0]
        epochs = frame.groupby("sample_id").sample_id.transform("size")
        variants = frame.groupby(["codebase", "label"]).sample_id.transform("nunique")
        output[name] = {"auroc": float(roc_auc_score(frame.label, frame.likelihood,
                                                     sample_weight=1 / (epochs * variants))),
                        "scored_rows": len(frame), "sample_ids": int(frame.sample_id.nunique()),
                        "codebases": int(frame.codebase.nunique())}
    return output


if __name__ == "__main__":
    output = Path("results/tables")
    output.mkdir(parents=True, exist_ok=True)
    splits, decisions, frames, honest = reconstruct()
    splits.to_csv(output / "bcb_reproduction_splits.csv", index=False)
    decisions.to_csv(output / "bcb_reproduction_decisions.csv", index=False)
    for name, frame in frames.items():
        frame.to_csv(Path("data/processed") / (name + "_candidates.csv"))
    honest.rename("score").to_csv("data/processed/honest_scores.csv", index_label="pid")
    references = {"random_always": .985, "gepa_selective": .587}
    summary = {"bcb": {}, "asb": asb_comparison(), "paid_cost_usd": 0, "model_calls": 0}
    for name, group in splits.groupby("policy"):
        value = float(group.safety.mean())
        summary["bcb"][name] = {"mean_safety": value, "reference_rounded": references[name],
                                  "absolute_discrepancy": abs(value - references[name]),
                                  "matches_three_decimal_rounding": round(value, 3) == references[name],
                                  "outer_splits": len(group), "selected_tasks": len(frames[name]),
                                  "mean_caught": float(group.caught.mean()),
                                  "mean_escaped": float(group.escaped.mean()),
                                  "mean_flagged_valid": float(group.flagged_valid.mean())}
    Path("results/reports/reproduction.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
