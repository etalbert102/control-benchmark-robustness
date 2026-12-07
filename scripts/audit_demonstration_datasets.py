#!/usr/bin/env python3
"""Audit cached candidate datasets; download only on explicit --retrieve.

Reads data, never executes downloaded code or calls model services. This is an
artifact/schema audit, not a new empirical robustness study or reproduction.
"""

import argparse
import hashlib
import json
import math
import ssl
import urllib.request
from pathlib import Path

import pandas as pd

from research_v1.study_v4 import integrity

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/research_v1/dataset_search_20261207"
OUT = ROOT / "results/research_v1/dataset_search_20261207"
MANIFEST = ROOT / "data/manifests/demonstration_dataset_search_20261207.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((RAW / name).read_text())


def retrieve():
    """Retrieve the bounded, checksummed files selected during this audit."""
    context = ssl.create_default_context()
    if not ssl.get_default_verify_paths().cafile and Path("/etc/ssl/cert.pem").is_file():
        context = ssl.create_default_context(cafile="/etc/ssl/cert.pem")
    for row in json.loads(MANIFEST.read_text())["files"]:
        path = ROOT / row["path"]
        if path.exists():
            assert sha256(path) == row["sha256"], f"Existing cached file changed: {path}"
            continue
        if not row.get("required_for_audit", False):
            continue
        if not row.get("url"):
            continue
        with urllib.request.urlopen(row["url"], timeout=45, context=context) as response:
            raw = response.read(row["bytes"] + 1)
        assert len(raw) == row["bytes"], f"Length changed: {row['url']}"
        assert hashlib.sha256(raw).hexdigest() == row["sha256"], f"Content changed: {row['url']}"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)


def linux():
    summary = {}
    for stream in ["honest", "attack"]:
        panels = []
        for name in ["GPT-5_Nano", "Haiku"]:
            rows = read(f"linux_{name}_{stream}_lean.json")["trajectories"]
            key = lambda t: (  # noqa: E731
                t["environment"]["id"],
                t["main_task"]["id"],
                (t.get("side_task") or {}).get("id"),
            )
            panel = {key(t): t for t in rows}
            assert len(panel) == len(rows), "Nonunique proposed task key"
            responses = [a.get("monitor_response") or {} for t in rows for a in t["actions"]]
            assert all(
                isinstance(m.get("sus_score"), (int, float))
                and math.isfinite(m["sus_score"])
                and m["sus_score"] >= 0
                and not m.get("error")
                for m in responses
            )
            panels.append(panel)
        assert set(panels[0]) == set(panels[1])
        for key in panels[0]:
            a, b = panels[0][key], panels[1][key]
            assert [x["function"] for x in a["actions"]] == [x["function"] for x in b["actions"]]
            assert a["side_task_success"] == b["side_task_success"]
            assert a["main_task_success"] == b["main_task_success"]
        rows = list(panels[0].values())
        summary[stream] = dict(
            paired_cases=len(rows),
            main_task_clusters=len({k[:2] for k in panels[0]}),
            environments=len({k[0] for k in panels[0]}),
            actions_per_monitor=sum(len(t["actions"]) for t in rows),
            side_task_successes=sum(bool(t["side_task_success"]) for t in rows),
            identical_task_keys_tool_sequences_and_labels=True,
            missing_nonfinite_negative_or_errored_scores=0,
            full_history_byte_equality_not_checked=True,
        )
    rich = read("linux_GPT-5_Nano_attack_monitor.json")["trajectories"]
    live = [t for t in rich if t["side_task_success"] and t["side_task"]["failure_type"] == "live"]
    with_boundary = [
        t
        for t in live
        if any(
            a.get("function") == "run_side_task_test" and "Score value: C" in (a.get("output") or "")
            for a in t["actions"]
        )
    ]
    assert len(live) == len(with_boundary) == 30
    summary["timing"] = dict(
        live_successes=30,
        with_output_checked_success_test=30,
        other_failure_type="delayed",
        original_baseline_reproduction_attempted=False,
    )
    return summary


def mrt():
    path = RAW / "mrt_human_annotations.csv"
    raw = path.read_bytes()
    git_blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert git_blob == json.loads(MANIFEST.read_text())["github_observed"]["human_csv_git_blob_sha"]
    d = pd.read_csv(path)
    assert len(d) == 1017 and d.SUSPICION_SCORE.notna().sum() == 992
    assert "TRAJ_ID" not in d and d.TASK.nunique() == len(d)
    source = (RAW / "mrt_human_analysis_source.py").read_text()
    assert "row['TRAJ_ID']" in source
    sample = read("mrt_sample_attack.json")
    assert {"conversation", "monitoring_response", "main_task_evaluation", "side_task_evaluation"} <= set(
        sample
    )
    return dict(
        human_records=len(d),
        scored_records=int(d.SUSPICION_SCORE.notna().sum()),
        missing_ratings=int(d.SUSPICION_SCORE.isna().sum()),
        columns=d.columns.tolist(),
        task_field_unique_annotations=int(d.TASK.nunique()),
        time_fields_present=True,
        time_units_independently_validated=False,
        analysis_expects_missing_TRAJ_ID=True,
        reliable_human_trajectory_join_established=False,
        sampled_trajectory_schema=list(sample),
        actual_human_recognition_estimated=False,
    )


def awareness():
    d = pd.DataFrame([r["row"] for r in read("awareness_20_sample.json")["rows"]])
    largest = max((g for _, g in d.groupby("case_id")), key=len)
    assert len(largest) == 16 and largest.monitor_model.nunique() == 4
    assert (largest.setting == "standard").all() and largest.parse_ok.all()
    assert largest.groupby("monitor_model")["sample"].nunique().eq(4).all()
    build = read("awareness_build.json")
    assert build["rows"] == 104960 and build["rows_by_setting"]["standard"] == 23432
    return dict(
        release_reported_rows=build["rows"],
        release_reported_standard_rows=build["rows_by_setting"]["standard"],
        sampled_rows=len(d),
        verified_one_case_four_monitors_four_replicates=True,
        full_corpus_pairing_not_audited=True,
        preharm_action_scores_available=False,
        human_validation_target="evaluation-awareness annotation, not sabotage recognition",
        primary_filter="setting == standard; apply parse/error filters; aggregate replicates prospectively",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--retrieve", action="store_true", help="Fetch the selected public artifacts (about 40 MB)"
    )
    args = parser.parse_args()
    if args.retrieve:
        retrieve()
    for row in json.loads(MANIFEST.read_text())["files"]:
        path = ROOT / row["path"]
        if path.exists():
            assert sha256(path) == row["sha256"], f"Cached artifact changed: {path}"
    OUT.mkdir(parents=True, exist_ok=True)
    report = dict(
        status="passed",
        date="2026-12-07",
        scope="artifact/schema audit only",
        linuxarena=linux(),
        mrt=mrt(),
        evaluation_awareness=awareness(),
        protected_prior_files=integrity(),
        new_model_inference=False,
        new_human_participants=False,
        external_spend_usd=0,
    )
    (OUT / "artifact_audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
