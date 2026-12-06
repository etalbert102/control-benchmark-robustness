"""Read selected ZIP members over validated, cached HTTP ranges. Never execute archive code."""

import hashlib
import io
import json
import re
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path


class RemoteEval(io.RawIOBase):
    def __init__(self, url, directory, block_size=262144, byte_cap=64_000_000):
        if not url.startswith("https://"):
            raise ValueError("HTTPS required")
        self.url = url
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.block_size = block_size
        self.byte_cap = byte_cap
        self.position = 0
        self.manifest_path = self.directory / "ranges.json"
        self.manifest = (json.loads(self.manifest_path.read_text()) if self.manifest_path.exists()
                         else dict(url=url, full_archive_downloaded=False, ranges=[]))
        if self.manifest["url"] != url:
            raise ValueError("Cache belongs to another URL")
        self.length = self.manifest.get("archive_bytes")
        if self.length is None:
            self._block(0)

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        if whence not in (0,1,2):
            raise ValueError("Unknown seek origin")
        target = offset if whence == 0 else self.position+offset if whence == 1 else self.length+offset
        if target < 0:
            raise ValueError("Negative seek")
        self.position = target
        return target

    def _block(self, index):
        start = index*self.block_size
        end = start+self.block_size-1
        if self.length is not None:
            end = min(end, self.length-1)
        path = self.directory / f"{start}-{end}.bin"
        existing = next((r for r in self.manifest["ranges"] if r["start"] == start), None)
        if existing:
            path = Path(existing["path"])
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != existing["sha256"]:
                raise ValueError("Cached range checksum mismatch")
            return raw
        if sum(r["bytes"] for r in self.manifest["ranges"])+(end-start+1) > self.byte_cap:
            raise ValueError("Per-archive retrieval cap exceeded")
        with tempfile.TemporaryDirectory() as directory:
            headers, body = Path(directory)/"headers", Path(directory)/"body"
            # Signed redirect URLs stay in a temporary header file and are never logged.
            cmd = ["curl", "--fail", "--silent", "--show-error", "--location", "--proto", "=https",
                   "--range", f"{start}-{end}", "--max-filesize", str(self.block_size),
                   "--max-time", "25", "--dump-header", str(headers), "--output", str(body), self.url]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode:
                raise RuntimeError(f"Range request failed ({result.returncode}): {result.stderr[:250]}")
            fields = headers.read_text().replace("\r", "").split("\n\n")
            last = next(s for s in reversed(fields) if s.startswith("HTTP/"))
            if " 206 " not in last.splitlines()[0]:
                raise ValueError("Server did not honor a byte-range request")
            match = re.search(r"(?im)^content-range:\s*bytes (\d+)-(\d+)/(\d+)", last)
            if not match:
                raise ValueError("Missing Content-Range")
            got_start, got_end, total = map(int, match.groups())
            if got_start != start or got_end != min(end,total-1):
                raise ValueError("Wrong byte range returned")
            etag_match = re.search(r"(?im)^etag:\s*(.+)", last)
            etag = etag_match.group(1).strip() if etag_match else None
            if self.length is not None and total != self.length:
                raise ValueError("Remote archive length changed")
            if self.manifest.get("etag") and etag != self.manifest["etag"]:
                raise ValueError("Remote archive identity changed")
            raw = body.read_bytes()
            if len(raw) != got_end-got_start+1:
                raise ValueError("Truncated range")
        self.length = total
        self.manifest.update(archive_bytes=total, etag=etag)
        path.write_bytes(raw)
        self.manifest["ranges"].append(dict(start=start, end=got_end, bytes=len(raw), path=str(path),
                                             sha256=hashlib.sha256(raw).hexdigest(),
                                             retrieved_at=datetime.now(timezone.utc).isoformat()))
        self.manifest_path.write_text(json.dumps(self.manifest, indent=2)+"\n")
        return raw

    def read(self, size=-1):
        if size < 0:
            size = self.length-self.position
        size = min(size, self.length-self.position)
        if size > self.byte_cap:
            raise ValueError("Oversized read")
        chunks = []
        while size > 0:
            index, offset = divmod(self.position, self.block_size)
            raw = self._block(index)
            piece = raw[offset:offset+size]
            if not piece:
                raise ValueError("Unexpected end of range")
            chunks.append(piece)
            self.position += len(piece)
            size -= len(piece)
        return b"".join(chunks)
