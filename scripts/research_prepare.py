#!/usr/bin/env python3
"""Prepare explicitly derived shareable subset; never overwrite original artifacts."""

import hashlib
import json
from pathlib import Path


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    root = Path("data/processed/research_v1")
    root.mkdir(parents=True, exist_ok=True)
    original = Path("data/raw/leaderboard/monitors.json")
    selected = {"basharena", "monitoringbench"}
    if original.exists():
        b = json.loads(original.read_text())
        out = {k: b[k] for k in ["audit_budgets", "generated_at", "model_metadata", "monitor_descriptions"]}
        out["trajectories"] = {k: v for k, v in b["trajectories"].items() if k in selected}
        out["datasets"] = {k: v for k, v in b["datasets"].items() if k in selected}
        out["pairs"] = [p for p in b["pairs"] if p["dataset"] in selected]
        out["parity"] = [
            p
            for p in b["parity"]
            if len(p["selection"]["datasets"]) == 1 and p["selection"]["datasets"][0] in selected
        ]
        out["_derived_provenance"] = dict(
            original_sha256=digest(original),
            operation="select two named datasets, corresponding pairs and singleton parity entries; values unchanged",
            original_generation=b["generated_at"],
            original_url="https://control-leaderboard.redwoodresearch.org/monitors.json",
            license_note="BashArena data CC BY-SA4.0; MonitoringBench and benign release CC BY4.0; underlying notices retained",
        )
        dest = root / "board_subset.json"
        raw = (json.dumps(out, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
        if dest.exists() and dest.read_bytes() != raw:
            raise ValueError("Derived subset changed; version it explicitly")
        if not dest.exists():
            dest.write_bytes(raw)
    paths = [
        root / "board_subset.json",
        root / "external_inventory.csv",
        Path("data/raw/research_v1/monitoringbench_master.parquet"),
    ]
    paths += sorted(Path("data/raw/leaderboard").glob("*/members/summaries.json"))
    paths += sorted(Path("data/raw/research_v1/external").glob("*/members/*.json"))
    paths += sorted(Path("data/raw/research_v1/external").glob("*/members/samples/*.json"))
    rows = [dict(path=str(p), bytes=p.stat().st_size, sha256=digest(p)) for p in paths if p.is_file()]
    Path("data/manifests/research_v1_analysis_inputs.json").write_text(json.dumps(rows, indent=2) + "\n")
    print("Prepared/verified", len(rows), "analysis input files")


if __name__ == "__main__":
    main()
