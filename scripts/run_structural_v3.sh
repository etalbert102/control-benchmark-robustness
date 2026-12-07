#!/bin/sh
# Structural explanations only; every earlier research output is protected.
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=src
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
mkdir -p results/research_v1/structural_v3
.venv/bin/python -m pytest -q --junitxml=results/research_v1/structural_v3/tests.xml
.venv/bin/python scripts/structural_features_models.py
.venv/bin/python scripts/structural_alignment.py
.venv/bin/python scripts/report_structure.py
.venv/bin/python scripts/validate_structure.py
