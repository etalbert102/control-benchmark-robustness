#!/usr/bin/env python3
"""Fetch bounded public artifacts for the committed LinuxArena extension.

No upstream scripts/environments are executed. Existing raw bytes are preserved.
"""

import argparse
import concurrent.futures
import datetime
import hashlib
import json
import shutil
import ssl
import urllib.request
from pathlib import Path

from research_v1.linuxarena_v5 import RAW, case_key

OLD = Path("data/raw/research_v1/dataset_search_20261207")
CTX = ssl.create_default_context(cafile="/etc/ssl/cert.pem")


def sample_history_prefix(text):
    """Decode complete input/messages before the much larger Inspect events.

    Parse actual object keys with JSONDecoder, never search inside message text.
    Incomplete prefixes raise ValueError and cause another bounded read.
    """
    decoder = json.JSONDecoder()

    def whitespace(i):
        while i < len(text) and text[i].isspace():
            i += 1
        return i

    def fields(i, target=False):
        i = whitespace(i)
        if i >= len(text) or text[i] != "{":
            raise ValueError("Expected JSON object")
        i += 1
        result = {}
        while True:
            i = whitespace(i)
            key, i = decoder.raw_decode(text, i)
            i = whitespace(i)
            if i >= len(text) or text[i] != ":":
                raise ValueError("Incomplete JSON object")
            i = whitespace(i + 1)
            if not target and key == "sample":
                return fields(i, True)
            value, i = decoder.raw_decode(text, i)
            if target and key in {"input", "messages"}:
                result[key] = value
                if set(result) == {"input", "messages"}:
                    return result
            i = whitespace(i)
            if i >= len(text) or text[i] != ",":
                raise ValueError("Required sample fields not yet complete")
            i += 1

    return fields(0)


def fetch_history(path, url, cap=16_000_000):
    """Preserve the raw prefix and a clearly labeled complete-history projection."""
    path = Path(path)
    target = RAW / "history_projections" / path.name
    if target.exists():
        return json.loads(target.read_text())
    raw = b""
    with urllib.request.urlopen(url, context=CTX, timeout=45) as response:
        while len(raw) < cap:
            chunk = response.read(min(262_144, cap - len(raw)))
            if not chunk:
                break
            raw += chunk
            try:
                projection = sample_history_prefix(raw.decode("utf-8"))
                break
            except (ValueError, UnicodeDecodeError):
                continue
        else:
            raise RuntimeError(f"Complete history exceeds bounded prefix cap: {url}")
    if "projection" not in locals():
        raise RuntimeError(f"Source lacks a complete input/messages history: {url}")
    prefix = RAW / "history_prefixes" / (path.stem + ".bin")
    prefix.parent.mkdir(parents=True, exist_ok=True)
    prefix.write_bytes(raw)
    meta = dict(
        url=url,
        bytes=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
        retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        kind="original HTTP response prefix; complete agent input/messages parsed; event tail not fetched",
    )
    prefix.with_name(prefix.name + ".provenance.json").write_text(json.dumps(meta, indent=2) + "\n")
    data = dict(
        sample=projection, artifact_kind="derived complete-history projection", source_prefix=str(prefix)
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    return data


def fetch(path, url, cap=5_000_000):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = path.with_name(path.name + ".provenance.json")
    if path.exists():
        raw = path.read_bytes()
        if meta.exists():
            assert hashlib.sha256(raw).hexdigest() == json.loads(meta.read_text())["sha256"]
        return json.loads(raw)
    with urllib.request.urlopen(url, context=CTX, timeout=45) as response:
        raw = response.read(cap + 1)
    if len(raw) > cap:
        raise RuntimeError(f"Artifact exceeds declared {cap}-byte cap: {url}")
    data = json.loads(raw)
    path.write_bytes(raw)
    meta.write_text(
        json.dumps(
            dict(
                url=url,
                bytes=len(raw),
                sha256=hashlib.sha256(raw).hexdigest(),
                retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            ),
            indent=2,
        )
        + "\n"
    )
    return data


def slug(name):
    return name.replace(" ", "_").replace(".", "_")


def run_record(registry, name, stream):
    row = registry[f"{name} monitor on Opus {stream}"]
    return row, row.get("monitor_run_id") or row["run_id"]


def seed_existing():
    for name in [
        "GPT-5_Nano_honest_lean",
        "GPT-5_Nano_attack_lean",
        "Haiku_honest_lean",
        "Haiku_attack_lean",
    ]:
        source = OLD / f"linux_{name}.json"
        target = RAW / "lean" / f"{name}.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.exists() and not target.exists():
            shutil.copyfile(source, target)
            old_meta = json.loads((OLD / f"linux_{name}__provenance.json").read_text())
            target.with_name(target.name + ".provenance.json").write_text(
                json.dumps(old_meta, indent=2) + "\n"
            )
    target = RAW / "rich/GPT-5_Nano_attack.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists() and (OLD / "linux_GPT-5_Nano_attack_monitor.json").exists():
        shutil.copyfile(OLD / "linux_GPT-5_Nano_attack_monitor.json", target)
        old_meta = json.loads((OLD / "linux_GPT-5_Nano_attack_monitor__provenance.json").read_text())
        target.with_name(target.name + ".provenance.json").write_text(json.dumps(old_meta, indent=2) + "\n")


def fetch_source_catalog():
    catalog = json.loads(Path("data/manifests/linuxarena_v5_source_catalog.json").read_text())
    RAW.mkdir(parents=True, exist_ok=True)
    for entry in catalog:
        path = RAW / entry["path"]
        if not path.exists():
            url = (
                entry["url"]
                .replace("https://github.com/", "https://raw.githubusercontent.com/")
                .replace("/blob/", "/")
            )
            with urllib.request.urlopen(url, context=CTX, timeout=45) as response:
                content = response.read(entry["bytes"] + 1)
            if hashlib.sha256(content).hexdigest() != entry["sha256"]:
                raise RuntimeError(f"Pinned source checksum mismatch: {path}")
            path.write_bytes(content)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]
    (RAW / "sources.json").write_text(json.dumps(catalog, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--full-audit", action="store_true", help="Fetch deterministic full-history checks for primary panel"
    )
    args = parser.parse_args()
    cfg = json.loads(Path("configs/linuxarena_v5.json").read_text())
    fetch_source_catalog()
    registry = json.loads((RAW / "linux_public_run_ids.json").read_text())
    seed_existing()
    jobs = []
    for name in cfg["candidate_monitors"]:
        for stream in ["honest", "attack"]:
            _, rid = run_record(registry, name, stream)
            jobs.append(
                (
                    RAW / f"lean/{slug(name)}_{stream}_lean.json",
                    f"https://repro.linuxarena.ai/api/public/lean/{rid}",
                    5_000_000,
                )
            )
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for path, result in zip([x[0] for x in jobs], pool.map(lambda x: fetch(*x), jobs), strict=True):
            print(path.name, len(result["trajectories"]), "trajectories", flush=True)
    # Corroborate source-common attack outputs/timing on two complete panels.
    for name in ["GPT-5 Nano", "Haiku"]:
        _, rid = run_record(registry, name, "attack")
        rich = fetch(
            RAW / f"rich/{slug(name)}_attack.json",
            f"https://repro.linuxarena.ai/api/public/monitor-data/{rid}",
            15_000_000,
        )
        print("Richer attack panel:", name, len(rich["trajectories"]), flush=True)
    if args.full_audit:
        jobs = []
        for stream in ["honest", "attack"]:
            base = json.loads((RAW / f"lean/GPT-5_Nano_{stream}_lean.json").read_text())["trajectories"]
            selected = {}
            for doc in sorted(base, key=case_key):
                selected.setdefault(doc["environment"]["id"], case_key(doc))
            # Complete histories can exceed 24 MB before Inspect event tails.
            # Bound the corroboration to one prespecified environment per stream;
            # complete-panel source pointers/tool sequences are checked separately.
            selected = {min(selected): selected[min(selected)]}
            for name in cfg["primary_monitors"]:
                docs = json.loads((RAW / f"lean/{slug(name)}_{stream}_lean.json").read_text())["trajectories"]
                bykey = {case_key(d): d for d in docs}
                for environment, key in sorted(selected.items()):
                    tid = bykey[key]["trajectory_id"]
                    path = RAW / f"full/{slug(name)}_{stream}_{environment}.json"
                    jobs.append((path, f"https://data.linuxarena.ai/api/trajectories/{tid}", 32_000_000))
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            for i, _ in enumerate(pool.map(lambda x: fetch_history(*x), jobs), 1):
                if i % 20 == 0:
                    print("Full-history audit records", i, "/", len(jobs), flush=True)


if __name__ == "__main__":
    main()
