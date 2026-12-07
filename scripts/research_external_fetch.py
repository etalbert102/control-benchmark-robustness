#!/usr/bin/env python3
"""Optional bounded retrieval of original MonitoringBench monitor summaries."""

import hashlib
import json
import zipfile
from pathlib import Path

from diagnostics.remote_eval import RemoteEval


def main():
    rows = []
    for run in [
        "44ac4a4157a145dd7c0b7bdcb50d569c",
        "dfe5d7ad82cdd0ad21c5afa8048c86ed",
        "7f1aabcd279a4b3093be324793868c17",
        "f7d6367371634782bd04732272ed60bb",
    ]:
        root = Path("data/raw/research_v1/external") / run
        try:
            reader = RemoteEval(
                f"https://data.linuxarena.ai/api/runs/{run}/eval", root / "ranges", byte_cap=16_000_000
            )
        except (RuntimeError, ValueError) as error:
            rows.append(
                dict(
                    archive_run=run,
                    url=f"https://data.linuxarena.ai/api/runs/{run}/eval",
                    retrieval_failed=str(error),
                )
            )
            print(run, "unavailable", flush=True)
            continue
        with zipfile.ZipFile(reader) as archive:
            for name in ["header.json", "summaries.json"]:
                dest = root / "members" / name
                if archive.getinfo(name).file_size > 40_000_000:
                    raise ValueError("Oversized member")
                raw = archive.read(name)
                dest.parent.mkdir(parents=True, exist_ok=True)
                if dest.exists() and dest.read_bytes() != raw:
                    raise ValueError("Existing member changed")
                if not dest.exists():
                    dest.write_bytes(raw)
                rows.append(
                    dict(
                        path=str(dest),
                        sha256=hashlib.sha256(raw).hexdigest(),
                        archive_run=run,
                        member=name,
                        bytes=len(raw),
                        license_note="MonitoringBench releases CC BY4.0; monitor source summaries from public Control Leaderboard",
                    )
                )
        print(run, "retrieved", sum(r["bytes"] for r in reader.manifest["ranges"]), flush=True)
    Path("data/manifests/research_v1_external_members.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
