#!/bin/sh
# Offline from the committed score panel by default. Optional original-artifact
# retrieval is read-only HTTP; downloaded Python is never executed.
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=src
case "${1-}" in
  --refresh-raw)
    .venv/bin/python scripts/linuxarena_fetch.py --full-audit
    .venv/bin/python scripts/linuxarena_prepare.py
    ;;
  "") ;;
  *) echo "Usage: sh scripts/run_linuxarena_v5.sh [--refresh-raw]" >&2; exit 2 ;;
esac
.venv/bin/python scripts/linuxarena_analyze.py
.venv/bin/python scripts/linuxarena_analyze.py --stability
.venv/bin/python scripts/linuxarena_report.py
.venv/bin/python scripts/linuxarena_validate.py
.venv/bin/pytest -q tests/test_linuxarena_v5.py
