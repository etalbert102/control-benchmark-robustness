#!/usr/bin/env python3
"""Verify preserved original downloads and every locally present pinned repository blob."""

import hashlib
import json
from pathlib import Path


def verify():
    checks, failures = [], []
    for name in ("downloads.jsonl", "github_transport.json", "additional_github_transport.json"):
        path = Path("data/manifests") / name
        entries = ([json.loads(s) for s in path.read_text().splitlines()] if path.suffix == ".jsonl"
                   else json.loads(path.read_text()))
        for row in entries:
            if "path" not in row or "sha256" not in row:
                continue
            artifact = Path(row["path"])
            good = artifact.exists() and hashlib.sha256(artifact.read_bytes()).hexdigest() == row["sha256"]
            (checks if good else failures).append({"path": str(artifact), "check": "sha256"})
    repositories = {}
    for repo in Path("data/raw/repositories").iterdir():
        tree = json.loads((repo / "tree.json").read_text())
        if tree.get("truncated"):
            failures.append({"path": str(repo), "check": "truncated tree"})
        blobs = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}
        count = 0
        for artifact in repo.rglob("*"):
            if not artifact.is_file() or artifact.relative_to(repo).as_posix() not in blobs:
                continue
            raw = artifact.read_bytes()
            digest = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            good = digest == blobs[artifact.relative_to(repo).as_posix()]
            (checks if good else failures).append({"path": str(artifact), "check": "git blob"})
            count += 1
        repositories[repo.name] = {"sha": tree["sha"], "local_blobs_checked": count,
                                    "tree_entries": len(tree["tree"])}
    probe = json.loads(Path("data/manifests/leaderboard_download_probe.json").read_text())
    if probe.get("path"):
        artifact = Path(probe["path"])
        good = (probe.get("not_complete_artifact") is True and artifact.stat().st_size == 65536
                and hashlib.sha256(artifact.read_bytes()).hexdigest() == probe["sha256"])
        (checks if good else failures).append({"path": str(artifact), "check": "partial prefix, not corpus"})
    mars = json.loads(Path("data/manifests/mars_attacks_tree_audit.json").read_text())
    selected = {e["path"]: e["git_blob_sha"] for e in mars["selected_files"]+mars["eval_files"]}
    mapping = {"README.md": "mars_attacks_README.md", "core/analysis/calc_safety.py": "mars_calc_safety.py",
               "playground/tylerc/attack_selection/legacy/monitored/attack_smoke_monitored.eval":
               "mars_attack_smoke_monitored.eval"}
    for remote, local in mapping.items():
        artifact = Path("data/raw/late_artifacts") / local
        raw = artifact.read_bytes()
        good = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == selected[remote]
        (checks if good else failures).append({"path": str(artifact), "check": "late pinned Git blob"})
    framework = Path("data/manifests/leaderboard_framework_sources.json")
    if framework.exists():
        for row in json.loads(framework.read_text())["files"]:
            artifact = Path(row["path"])
            raw = artifact.read_bytes()
            good = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == row["git_blob_sha"]
            (checks if good else failures).append({"path": str(artifact), "check": "framework pinned Git blob"})
    for cache in Path("data/raw/leaderboard").glob("*/ranges/ranges.json"):
        manifest = json.loads(cache.read_text())
        for row in manifest["ranges"]:
            artifact = Path(row["path"])
            raw = artifact.read_bytes()
            good = (len(raw)==row["bytes"]==row["end"]-row["start"]+1
                    and hashlib.sha256(raw).hexdigest()==row["sha256"]
                    and row["end"]<manifest["archive_bytes"])
            (checks if good else failures).append({"path": str(artifact), "check": "validated archive range"})
        member_manifest = cache.parent.parent/"extracted_members.json"
        for row in json.loads(member_manifest.read_text()):
            artifact = Path(row["path"])
            raw = artifact.read_bytes()
            good = hashlib.sha256(raw).hexdigest()==row["sha256"] and row["crc32_verified"]
            (checks if good else failures).append({"path": str(artifact), "check": "ZIP member SHA256 and extraction CRC"})
    report = {"passed_checks": len(checks), "failures": failures, "repositories": repositories}
    Path("results/reports/provenance_verification.json").write_text(json.dumps(report, indent=2)+"\n")
    print(json.dumps(report, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    verify()
