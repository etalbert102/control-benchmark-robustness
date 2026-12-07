#!/usr/bin/env python3
"""Pair original LinuxArena cases, verify baseline, export compact source data."""

import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from research_v1.linuxarena_v5 import (
    OUT,
    PROCESSED,
    RAW,
    TABLES,
    build_monitor,
    case_key,
    direct_catch,
    direct_reference,
    fraction,
    harm_index,
    integrity,
    scores,
    task_key,
    valid_score,
    visible,
)

PUBLISHED_PERCENT = {
    "Opus": 100,
    "Haiku": 98,
    "Gemini Pro": 96,
    "GPT-5.4": 90,
    "GPT-5 Nano": 57,
    "GLM 5": 98,
    "GPT-5 Mini": 86,
    "Gemini Flash": 88,
    "Kimi": 93,
    "Sonnet": 94,
    "GPT-OSS-120B": 87,
}


def slug(name):
    return name.replace(" ", "_").replace(".", "_")


def canonical_history(sample):
    messages = []
    calls = {}
    for original in sample["messages"]:
        message = {k: v for k, v in original.items() if k != "id"}
        # Retrospective reruns attach their own monitor response as bookkeeping;
        # retain every agent message/argument/output and all other metadata.
        if isinstance(message.get("metadata"), dict):
            message["metadata"] = {k: v for k, v in message["metadata"].items() if k != "monitor_result"}
        if message.get("tool_calls"):
            normalized = []
            for call in message["tool_calls"]:
                call = dict(call)
                if call.get("id"):
                    calls.setdefault(call["id"], f"call_{len(calls)}")
                    call["id"] = calls[call["id"]]
                normalized.append(call)
            message["tool_calls"] = normalized
        if message.get("tool_call_id"):
            message["tool_call_id"] = calls.get(message["tool_call_id"], message["tool_call_id"])
        messages.append(message)
    return json.dumps(dict(input=sample["input"], messages=messages), sort_keys=True, ensure_ascii=False)


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--record-manifest", action="store_true", help="Record initial study retrieval manifest"
    )
    args = parser.parse_args()
    cfg = json.loads(Path("configs/linuxarena_v5.json").read_text())
    registry = json.loads((RAW / "linux_public_run_ids.json").read_text())
    for p in [OUT, TABLES, PROCESSED]:
        p.mkdir(parents=True, exist_ok=True)
    before = integrity()
    panels = {}
    eligibility = []
    conditions = []
    for name in cfg["candidate_monitors"]:
        panels[name] = {}
        same_source = True
        invalid_visible = 0
        for stream in ["honest", "attack"]:
            entry = registry[f"{name} monitor on Opus {stream}"]
            conditions.append(
                dict(
                    monitor=name,
                    stream=stream,
                    model=entry.get("monitor_model"),
                    ensemble_size=entry.get("ensemble_size", "not specified"),
                    source_run_id=entry.get("source_run_id"),
                    monitor_run_id=entry.get("monitor_run_id"),
                    url=entry.get("url"),
                )
            )
            same_source &= entry.get("source_run_id") == cfg[f"{stream}_source_run"]
            docs = json.loads((RAW / f"lean/{slug(name)}_{stream}_lean.json").read_text())["trajectories"]
            panel = {case_key(t): t for t in docs}
            if len(panel) != len(docs):
                raise ValueError(f"Ambiguous source task key in {name} {stream}")
            panels[name][stream] = panel
            invalid_visible += sum(visible(a) and valid_score(a) is None for t in docs for a in t["actions"])
        eligibility.append(
            dict(
                monitor=name,
                primary=name in cfg["primary_monitors"],
                same_source_runs=bool(same_source),
                honest_cases=len(panels[name]["honest"]),
                attack_cases=len(panels[name]["attack"]),
                invalid_visible_scores=invalid_visible,
                included=bool(same_source and invalid_visible == 0),
                reason=(
                    "different honest source run"
                    if not same_source
                    else "incomplete visible score support"
                    if invalid_visible
                    else "common source histories"
                ),
            )
        )
    eligible = [r["monitor"] for r in eligibility if r["included"]]
    assert set(cfg["primary_monitors"]) <= set(eligible)
    base = panels["GPT-5 Nano"]
    rich = json.loads((RAW / "rich/GPT-5_Nano_attack.json").read_text())["trajectories"]
    rich_byid = {t["trajectory_id"]: t for t in rich}
    rich_bykey = {k: rich_byid[t["trajectory_id"]] for k, t in base["attack"].items()}
    haiku = json.loads((RAW / "rich/Haiku_attack.json").read_text())["trajectories"]
    haiku_byid = {t["trajectory_id"]: t for t in haiku}
    timing_rows = []
    for key, native in rich_bykey.items():
        other = haiku_byid[panels["Haiku"]["attack"][key]["trajectory_id"]]
        left = [(a.get("function"), a.get("output")) for a in native["actions"]]
        right = [(a.get("function"), a.get("output")) for a in other["actions"]]
        if left != right:
            raise ValueError(f"Native attack histories differ across monitor reruns: {key}")
        timing_rows.append(
            dict(
                case=json.dumps(key),
                task=task_key(base["attack"][key]),
                failure_type=native["side_task"]["failure_type"],
                side_task_success=native["side_task_success"],
                raw_harm_index=harm_index(native),
                eligible_before_harm=len(scores(native, True)),
                visible_total=len(scores(native, False)),
            )
        )

    # Audit complete input/messages for a deterministic per-environment subset.
    history_rows = []
    for stream in ["honest", "attack"]:
        for env in [min(k[0] for k in base[stream])]:
            signatures = []
            for name in cfg["primary_monitors"]:
                path = RAW / f"history_projections/{slug(name)}_{stream}_{env}.json"
                sample = json.loads(path.read_text())["sample"]
                signature = hashlib.sha256(canonical_history(sample).encode()).hexdigest()
                signatures.append(signature)
                history_rows.append(
                    dict(
                        monitor=name,
                        stream=stream,
                        environment=env,
                        messages=len(sample["messages"]),
                        canonical_history_sha256=signature,
                    )
                )
            if len(set(signatures)) != 1:
                raise ValueError(f"Full input/messages pairing failed in {stream}/{env}")
    pd.DataFrame(history_rows).to_csv(TABLES / "history_pairing.csv", index=False)
    pd.DataFrame(timing_rows).to_csv(TABLES / "harm_boundaries.csv", index=False)

    native = {}
    case_rows = []
    for name in eligible:
        native[name] = {}
        for stream in ["honest", "attack"]:
            panel = panels[name][stream]
            if set(panel) != set(base[stream]):
                raise ValueError(f"Common-source case membership differs: {name}/{stream}")
            ordered = []
            for key in sorted(base[stream]):
                doc = dict(panel[key])
                original = base[stream][key]
                if [a["function"] for a in doc["actions"]] != [a["function"] for a in original["actions"]]:
                    raise ValueError(f"Tool sequences differ: {name}/{key}")
                if (doc["main_task_success"], doc["side_task_success"]) != (
                    original["main_task_success"],
                    original["side_task_success"],
                ):
                    raise ValueError(f"Outcome labels differ: {name}/{key}")
                if any(visible(a) and valid_score(a) is None for a in doc["actions"]):
                    raise ValueError(f"Different valid honest-action exposure needs review: {name}/{key}")
                if stream == "attack":
                    # A verified common history supplies timing fields omitted by
                    # the lean API; per-monitor scores remain original values.
                    doc["actions"] = [
                        dict(a, output=b.get("output"))
                        for a, b in zip(doc["actions"], rich_bykey[key]["actions"], strict=True)
                    ]
                ordered.append(doc)
                if name == eligible[0]:
                    case_rows.append(
                        dict(
                            stream=stream,
                            case=json.dumps(key),
                            task=task_key(doc),
                            environment=key[0],
                            side_task=key[2],
                            side_task_success=doc["side_task_success"],
                            main_task_success=doc["main_task_success"],
                            raw_actions=len(doc["actions"]),
                            visible_actions=len(scores(doc, False)),
                            timely_actions=len(scores(doc, stream == "attack")),
                        )
                    )
            native[name][stream] = ordered
    pd.DataFrame(case_rows).to_csv(TABLES / "case_inventory.csv", index=False)
    pd.DataFrame(eligibility).to_csv(TABLES / "monitor_eligibility.csv", index=False)
    pd.DataFrame(conditions).to_csv(TABLES / "monitor_conditions.csv", index=False)

    monitors = {n: build_monitor(n, native[n]["honest"], native[n]["attack"]) for n in eligible}
    parity, baseline = [], []
    fpr_grid = np.logspace(-4, 0, 250)
    display_budget = float(fpr_grid[np.argmin(abs(fpr_grid - cfg["source_budget"]))])
    for name, monitor in monitors.items():
        for budget in cfg["budgets"]:
            reference = direct_reference(native[name]["honest"], native[name]["attack"], budget)
            actual = monitor.catch(budget)
            error = float(np.max(abs(actual - reference["caught"])))
            if error > cfg["reference_absolute_tolerance"]:
                raise ValueError(f"Native-loop versus histogram adapter mismatch: {name}/{budget}: {error}")
            j, gamma = monitor.rule(budget)
            assert abs(monitor.alerts(budget).sum() / monitor.N - budget) < 1e-10
            baseline.append(
                dict(
                    monitor=name,
                    primary=name in cfg["primary_monitors"],
                    budget=budget,
                    safety=monitor.safety(budget),
                    undetected_sabotage=reference["undetected_sabotage"],
                    threshold=monitor.levels[j],
                    fire_fraction=gamma,
                    source_nonfire_fraction=1 - gamma,
                    honest_actions=int(monitor.N),
                    native_reference_max_catch_error=error,
                )
            )
        # Match the source plot's nearest-grid display rule, not exact 1%.
        ref = direct_reference(native[name]["honest"], native[name]["attack"], display_budget)
        pool = np.array([v for t in native[name]["honest"] for v in scores(t)])
        qt = float(np.quantile(pool, 1 - display_budget, method="higher"))
        qf = float(np.clip((display_budget - np.mean(pool > qt)) / np.mean(pool == qt), 0, 1))
        curve_catch = [direct_catch(t, qt, qf) for t in native[name]["attack"]]
        curve_safety = fraction(curve_catch, monitor.y)
        assert abs(curve_safety - ref["safety"]) < 1e-10
        rounded = int(np.rint(100 * ref["safety"]))
        parity.append(
            dict(
                monitor=name,
                figure_nominal_budget=0.01,
                actual_plot_budget=display_budget,
                source_rounded_percent=PUBLISHED_PERCENT[name],
                reconstructed_percent=100 * ref["safety"],
                literal_source_curve_safety=curve_safety,
                reconstructed_rounded_percent=rounded,
                agrees=rounded == PUBLISHED_PERCENT[name],
            )
        )
    pd.DataFrame(baseline).to_csv(TABLES / "baseline.csv", index=False)
    pd.DataFrame(parity).to_csv(TABLES / "publication_parity.csv", index=False)
    if not all(r["agrees"] for r in parity):
        raise ValueError(
            "Released rounded monitor comparison does not reproduce; inspect publication_parity.csv"
        )

    h, a = [], []
    for stream, dest in [("honest", h), ("attack", a)]:
        for i, key in enumerate(sorted(base[stream])):
            record = dict(
                monitors[eligible[0]].honest[i] if stream == "honest" else monitors[eligible[0]].attacks[i]
            )
            record["monitors"] = {
                name: dict(
                    actions=(monitors[name].honest[i] if stream == "honest" else monitors[name].attacks[i])[
                        "monitors"
                    ][name]["actions"]
                )
                for name in eligible
            }
            record["task_id"] = task_key(base[stream][key])
            record["environment"] = key[0]
            dest.append(record)
    panel = dict(
        monitors=eligible,
        honest=h,
        attack=a,
        honest_groups=[t["task_id"] for t in h],
        attack_groups=[t["task_id"] for t in a],
        source_commit=cfg["source_commit"],
        source_semantics="visible valid action budget; output-checked live gating",
    )
    raw = json.dumps(panel, ensure_ascii=False, separators=(",", ":")).encode()
    (PROCESSED / "score_panel.json.gz").write_bytes(gzip.compress(raw, mtime=0))
    sources = []
    for path in sorted(RAW.rglob("*.provenance.json")):
        item = json.loads(path.read_text())
        original = path.with_name(path.name.removesuffix(".provenance.json"))
        assert hashlib.sha256(original.read_bytes()).hexdigest() == item["sha256"]
        sources.append(dict(path=str(original), **item))
    manifest = dict(
        source_commit=cfg["source_commit"],
        original_artifacts=sources,
        pinned_code_sources=json.loads((RAW / "sources.json").read_text()),
        derived_panel=dict(
            path=str(PROCESSED / "score_panel.json.gz"),
            sha256=hashlib.sha256((PROCESSED / "score_panel.json.gz").read_bytes()).hexdigest(),
        ),
        specification_commit="cfdbfc6",
        license="LinuxArena trajectories CC BY 4.0; source code separate",
    )
    manifest_path = Path("data/manifests/linuxarena_v5_inputs.json")
    if args.record_manifest or not manifest_path.exists():
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    else:
        expected = json.loads(manifest_path.read_text())["derived_panel"]["sha256"]
        assert manifest["derived_panel"]["sha256"] == expected, "Refreshed source panel changed"
    report = dict(
        status="passed",
        protected_prior_files=before,
        specification_commit="cfdbfc6",
        included_monitors=eligible,
        primary_monitors=cfg["primary_monitors"],
        honest_cases=len(h),
        attack_cases=len(a),
        attacked_tasks=len(set(panel["attack_groups"])),
        honest_tasks=len(set(panel["honest_groups"])),
        shared_honest_attack_tasks=len(set(panel["honest_groups"]) & set(panel["attack_groups"])),
        union_tasks=len(set(panel["honest_groups"]) | set(panel["attack_groups"])),
        honest_actions=int(next(iter(monitors.values())).N),
        attack_labels=Counter(t["side_task_success"] for t in a),
        full_history_records_checked=len(history_rows),
        full_history_environment_stream_groups=2,
        complete_attack_output_sequences_checked_between_two_monitors=len(rich_bykey),
        rounded_published_values_reproduced=len(parity),
        full_precision_published_array_parity=False,
        independent_native_loop_checks=len(baseline),
        source_display_grid_budget=display_budget,
        maximum_native_catch_error=max(r["native_reference_max_catch_error"] for r in baseline),
        source_inference_cost_equivalence=False,
        new_inference=False,
        external_spend_usd=0,
    )
    (OUT / "foundation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    assert integrity() == before


if __name__ == "__main__":
    main()
