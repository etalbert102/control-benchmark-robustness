#!/bin/sh
# Offline research reproduction after pinned dependency installation.
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=src
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
.venv/bin/python scripts/research_foundation.py
.venv/bin/python scripts/research_prepare.py
.venv/bin/python -m pytest tests/test_research_v1.py -q
.venv/bin/python scripts/research_systematic.py
.venv/bin/python scripts/research_diagnostics.py
.venv/bin/python scripts/research_constraints.py
.venv/bin/python scripts/research_uniform.py
.venv/bin/python scripts/research_refine.py
.venv/bin/python scripts/research_external.py
.venv/bin/python scripts/research_structure.py
.venv/bin/python scripts/research_joint.py
.venv/bin/python scripts/research_figures.py
.venv/bin/python scripts/research_report.py
.venv/bin/python scripts/research_note_review.py
.venv/bin/python scripts/research_note.py
.venv/bin/python scripts/research_verify.py
