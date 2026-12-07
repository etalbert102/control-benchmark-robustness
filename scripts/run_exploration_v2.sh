#!/bin/sh
# Offline broader exploration; original v1 results remain protected.
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=src
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
.venv/bin/python -m pytest -q
.venv/bin/python scripts/explore_oversight.py
.venv/bin/python scripts/report_exploration.py
.venv/bin/python scripts/validate_exploration.py
