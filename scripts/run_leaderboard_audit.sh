#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=src
.venv/bin/python scripts/verify_artifacts.py
.venv/bin/python -m pytest -q
.venv/bin/python scripts/audit_leaderboard.py
.venv/bin/python scripts/leaderboard_feasibility_diagnostics.py
.venv/bin/ruff check src scripts tests
