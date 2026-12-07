#!/bin/sh
# All modules, offline after the existing pinned dependency installation.
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=src
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
mkdir -p results/research_v1/targeting_measurement_v4
.venv/bin/python -m pytest -q --junitxml=results/research_v1/targeting_measurement_v4/tests.xml
.venv/bin/python scripts/verification_v4_independent.py
.venv/bin/python scripts/targeting_bounds_v4.py
.venv/bin/python scripts/shared_fields_v4.py
.venv/bin/python scripts/refine_shared_radius_v4.py
.venv/bin/python scripts/measurement_priorities_v4.py
.venv/bin/python scripts/report_targeting_measurement_v4.py
.venv/bin/python scripts/validate_v4.py
