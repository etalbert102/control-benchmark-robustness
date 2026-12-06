#!/usr/bin/env python3
"""Bounded public HTTPS retrieval; preserve originals and an append-only manifest."""

import argparse
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def fetch(url, relative, license_note="unverified", max_bytes=25_000_000):
    path = Path(relative)
    if not url.startswith("https://") or path.is_absolute() or ".." in path.parts:
        raise ValueError("Public HTTPS and a repository-relative path required")
    manifest = Path("data/manifests/downloads.jsonl")
    old = [json.loads(line) for line in manifest.read_text().splitlines()] if manifest.exists() else []
    existing = [r for r in old if r["path"] == relative]
    if path.exists():
        if not existing or existing[-1]["url"] != url:
            raise ValueError("Refusing to overwrite an untracked or differently sourced artifact")
        if hashlib.sha256(path.read_bytes()).hexdigest() != existing[-1]["sha256"]:
            raise ValueError("Previously downloaded bytes changed")
        return existing[-1]
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".download")
    try:
        result = subprocess.run(["curl", "--fail", "--location", "--silent", "--show-error",
                                 "--max-time", "60", "--max-filesize", str(max_bytes),
                                 "--proto", "=https", "--output", str(tmp), "--write-out", "%{url_effective}", url],
                                capture_output=True, text=True, check=True)
        if tmp.stat().st_size > max_bytes:
            raise ValueError("Byte cap exceeded")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
    row = {"url": url, "effective_url": result.stdout, "path": relative,
           "retrieved_at": datetime.now(timezone.utc).isoformat(), "bytes": path.stat().st_size,
           "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "license_note": license_note}
    manifest.parent.mkdir(parents=True, exist_ok=True)
    with manifest.open("a") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("path")
    parser.add_argument("--license-note", default="unverified")
    args = parser.parse_args()
    print(json.dumps(fetch(args.url, args.path, args.license_note)))
