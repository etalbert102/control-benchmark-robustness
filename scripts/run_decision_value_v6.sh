#!/bin/sh
# Offline, source-compatible final selection-value gate. No new inference.
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=src
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
.venv/bin/python -m pytest -q tests/test_decision_value_v6.py
.venv/bin/python scripts/decision_value_v6_run.py
.venv/bin/python scripts/decision_value_v6_report.py
.venv/bin/python scripts/decision_value_v6_validate.py
