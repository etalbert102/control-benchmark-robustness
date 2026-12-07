#!/usr/bin/env python3
"""Create a local review bundle with licensed selected data; no publication/upload."""

import hashlib
import json
import zipfile
from pathlib import Path


def main():
    root = Path(".")
    out = Path("results/research_v1/reproducibility_bundle.zip")
    paths = set()

    def add(pattern):
        for p in root.glob(pattern):
            if p.is_file() and not p.is_symlink() and "__pycache__" not in p.parts:
                paths.add(p)

    for pattern in [
        "README_RESEARCH.md",
        "AGENTS.md",
        "pyproject.toml",
        "requirements-lock.txt",
        "configs/research_v1.json",
        "src/research_v1/*.py",
        "src/diagnostics/__init__.py",
        "src/diagnostics/leaderboard.py",
        "src/diagnostics/remote_eval.py",
        "tests/test_research_v1.py",
        "scripts/research_*.py",
        "scripts/run_research_v1.sh",
        "docs/*.md",
        "literature/research_v1/*.md",
        "literature/research_v1/*.csv",
        "data/processed/research_v1/*",
        "data/raw/leaderboard/*/members/summaries.json",
        "data/raw/leaderboard/source/**/*",
        "data/raw/research_v1/**/*",
        "data/manifests/research_v1_analysis_inputs.json",
        "data/manifests/research_v1_external_members.json",
        "data/manifests/research_v1_external_full_sample.json",
        "data/manifests/research_v1_framework_sources.json",
        "data/manifests/leaderboard_framework_sources.json",
        "data/manifests/research_v1_specification_commit.json",
        "literature/research_v1/raw/monitoringbench_*_card.md",
        "results/research_v1/tables/*.csv",
        "results/research_v1/reports/*.json",
        "results/research_v1/reports/*.md",
        "results/research_v1/figures/*.pdf",
        "results/research_v1/figures/*.png",
        "results/research_v1/technical_note.pdf",
        "results/research_v1/recognition_witnesses.npz",
        "results/research_v1/technical_note_joint_witness.npz",
    ]:
        add(pattern)
    # Include only research-phase documents; historical reports refer to unrelated data.
    doc_names = {
        "empirical_foundation.md",
        "formal_methodology.md",
        "analysis_specification.md",
        "statistical_uncertainty.md",
        "research_red_team.md",
        "technical_note_review.md",
        "publication_readiness.md",
        "empirical_research_report.md",
        "research_reproducibility.md",
        "substantive_informativeness.md",
        "research_benchmark_inventory.md",
        "research_execution_ledger.md",
        "decision_log.md",
        "audit_plan.md",
    }
    paths = {
        p
        for p in paths
        if (p.parts[0] != "docs" or p.name in doc_names)
        and p.name not in {"package_manifest.json", "bundle_validation.json"}
    }
    # Optional retrieved ranges demonstrate provenance; summaries suffice for offline science.
    # No global board (unrelated data licenses), external credentials, literature PDFs, git or venv.
    rows = [
        dict(path=str(p), bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        for p in sorted(paths)
    ]
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in sorted(paths):
            z.write(p, str(p))
        z.writestr("BUNDLE_MANIFEST.json", json.dumps(rows, indent=2) + "\n")
        z.writestr(
            "REPRODUCE.md",
            """# Local review bundle\n\nRead README_RESEARCH.md. Use Python3.14 and the pinned requirements-lock.txt. Run sh scripts/run_research_v1.sh from this directory after creating .venv. No network/model inference is required after installing packages. The bundle contains a clearly derived subset of the immutable board, not a modified raw original. BashArena data are CC BY-SA4.0; MonitoringBench/Palaestra data CC BY4.0; source notices and provenance remain. Do not infer that unrelated upstream material shares one license. No copyrighted literature full text is included.\n\nThe reference full repository additionally retains earlier feasibility artifacts and39 tests. This focused bundle includes20 research tests. Source monitor scores are independently reconciled only for the primary corpus. This is a local review artifact, not a public archival release or benchmark-author endorsement.\n""",
        )
    report = dict(
        path=str(out),
        files=len(rows) + 2,
        bytes=out.stat().st_size,
        sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
        no_literature_fulltexts=True,
        original_global_board_excluded=True,
    )
    Path("results/research_v1/reports/package_manifest.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
