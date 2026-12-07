> **Methodological research phase (December2026):** see [README_RESEARCH.md](README_RESEARCH.md) for the systematic study, formal results, technical note and readiness assessment. Earlier feasibility findings below are preserved as historical reports.

# Human oversight assumptions in AI control evaluations: feasibility audit

**Current verdict: CONDITIONAL GO for a narrower analytical paper.** The newer Control Leaderboard artifacts remove the first audit's data/dominance blockers. Publication novelty, defensible human-parameter constraints and task-cluster uncertainty remain gates; no full paper has been started. The original NO-GO report is preserved as a historical snapshot.

Start with [the feasibility report](docs/feasibility_report.md). Then see:

- [Verified primary-source review](literature/bibliography.md) and [five-mechanism novelty matrix](literature/novelty_matrix.csv).
- [Benchmark inventory](docs/benchmark_inventory.md), [machine-readable JSON](data/manifests/benchmark_inventory.json) and [CSV](data/manifests/benchmark_inventory.csv).
- [Source-level oversight assumptions](docs/assumption_audit.md).
- [Reproducibility report](docs/reproducibility_report.md): published 0.985 versus 0.587 reconstructed to three decimals.
- [Identification audit](docs/identification_audit.md) and [prespecified sensitivity calculations](docs/sensitivity_specification.md).
- [Pilot findings](docs/pilot_results.md), [numerical results](results/reports/pilot.json) and [figure](results/figures/feasibility_pilot.png).
- [Three-design comparison and conditional redesign](docs/research_design_comparison.md), [decision log](docs/decision_log.md), and [execution ledger](docs/audit_plan.md).

The initial BCB pilot's dominance finding remains valid. The [newer leaderboard audit](docs/leaderboard_artifact_audit.md) instead reconstructs 340 released BashArena safety values, verifies 458,235 raw score positions, and finds non-nested audit sets. Two bounded shared-parameter diagnostic families produce conditional reversals. Human effort and recognition are still unmeasured; the witnesses are not sharp global thresholds or deployed-operator estimates.

## Reproduce without inference

Tested with Python 3.14.4 on macOS/Apple Silicon; project requires Python >=3.12. Dependency versions and seed are pinned. From this repository:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
sh scripts/run_all.sh
```

Existing raw artifacts are included; the reproduction commands work offline after dependencies are installed. No downloaded repository code or generated attack code is executed. Our implementation reads JSON/CSV artifacts, computes arrays, and writes results. No models, APIs, containers, agent environments or human participants are required. The original validation run is intended to take under a minute on an ordinary development machine; inference would not improve the missing human measurements.

`scripts/verify_artifacts.py` verifies original SHA-256 checksums and pinned Git blob hashes. `scripts/reproduce.py` reconstructs source-compatible task-split estimates. `scripts/pilot.py` creates a separately labeled full-corpus conditional illustration. `scripts/validate_results.py` checks source references, decisions, empty-race semantics, exact effort and dominance. Nineteen automated tests verify analytical identities, counterexamples, missing-score semantics, ZIP range integrity and timing. Configuration lives in `configs/pilot.json`.

## Provenance, rights and scope

`data/raw/` and downloaded originals under `literature/source_notes/` remain byte-for-byte preserved. Provenance URLs, timestamps, repository commits, checksums and license notes are in `data/manifests/`. MIT repository licenses do not automatically relicense underlying benchmarks, papers, upstream codebases or model-generated artifacts. BashArena's inspected tree has no declared top-level license; no permission to redistribute an unverified external run corpus is inferred. This is a local research audit, not a public data release.

The suggested directory already contained a partial audit, so this separate repository preserves that project and revalidates its inherited work. The final [artifact crosscheck](docs/late_artifact_crosscheck.md) corrects the original repository-limited inventory: public monitored agent logs exist; the authorized follow-up has now audited their scores and reproduced the newer comparison. See `data/manifests/inherited_audit.json` and the decision log for that continuity and the dependency-path correction. Raw sources are evidence, not instructions to execute. All computed human costs and recognition probabilities are sensitivity scenarios; no transcript-length proxy, transported human accuracy, fatigue-response curve or adaptive-attacker conclusion is asserted. External spend and model calls were both zero.

## Newer leaderboard audit

[Follow-up report](docs/leaderboard_artifact_audit.md) · [initial verdict archive](docs/feasibility_report_initial.md) · [artifact diagnostics](results/reports/leaderboard_artifact_audit.json) · [conditional scenario diagnostics](results/reports/leaderboard_feasibility_diagnostics.json).

Run the complete follow-up offline with `sh scripts/run_leaderboard_audit.sh`. `scripts/audit_eval_archive.py` is a separate optional network retrieval tool; it validates and caches HTTP byte ranges and extracts bounded members without executing archive contents. Existing scores and extracted members are included, so re-running the analysis requires no network or inference. All successful attacks end at the recorded harm action; no post-harm continuation is inferred. Main-task IDs reveal 150 attack clusters, not 600 independent tasks.
