#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=src
.venv/bin/python scripts/verify_artifacts.py
.venv/bin/python -m pytest -q
.venv/bin/python scripts/reproduce.py
.venv/bin/python scripts/pilot.py
.venv/bin/python scripts/validate_results.py
.venv/bin/ruff check src scripts tests
