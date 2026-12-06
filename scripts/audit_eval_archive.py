#!/usr/bin/env python3
"""Extract only bounded JSON metadata/summary members of a public Inspect archive."""

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

from diagnostics.remote_eval import RemoteEval


def main():
    p = argparse.ArgumentParser()
    p.add_argument("run_id")
    p.add_argument("--members", nargs="*", default=["header.json", "summaries.json", "reductions.json"])
    args = p.parse_args()
    root = Path("data/raw/leaderboard") / args.run_id
    reader = RemoteEval(f"https://data.linuxarena.ai/api/runs/{args.run_id}/eval", root/"ranges")
    with zipfile.ZipFile(reader) as archive:
        entries = [dict(name=i.filename, compressed_bytes=i.compress_size, bytes=i.file_size,
                        crc32=i.CRC, header_offset=i.header_offset) for i in archive.infolist()]
        (root/"zip_directory.json").write_text(json.dumps(entries, indent=2)+"\n")
        manifest_path = root/"extracted_members.json"
        previous = json.loads(manifest_path.read_text()) if manifest_path.exists() else []
        extracted = {r['member']:r for r in previous}
        for name in args.members:
            info = archive.getinfo(name)
            if info.file_size > 25_000_000 or info.compress_size > 12_000_000:
                raise ValueError(f"Member too large for initial audit: {name}")
            raw = archive.read(info)  # zipfile verifies the member CRC
            target = root/"members"/name
            if Path(name).is_absolute() or ".." in Path(name).parts:
                raise ValueError("Unsafe archive member path")
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists() and target.read_bytes() != raw:
                raise ValueError("Previously extracted original changed")
            target.write_bytes(raw)
            extracted[name] = dict(member=name, path=str(target), bytes=len(raw),
                                   sha256=hashlib.sha256(raw).hexdigest(), crc32_verified=True)
            obj = json.loads(raw)
            print(json.dumps(dict(member=name, bytes=len(raw), json_type=type(obj).__name__,
                                  keys=list(obj)[:20] if isinstance(obj,dict) else None)))
        manifest_path.write_text(json.dumps(list(extracted.values()), indent=2)+"\n")
    print(json.dumps(dict(run_id=args.run_id, archive_bytes=reader.length,
                          downloaded_bytes=sum(r["bytes"] for r in reader.manifest["ranges"]),
                          zip_members=len(entries))))


if __name__ == "__main__":
    main()
