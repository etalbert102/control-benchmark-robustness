# Human oversight assumptions in AI control evaluations: feasibility audit

**Verdict: NO-GO for the proposed paper in its current form.** Public data and an exact numerical reconstruction are available, but the audit did not establish two nontrivial oversight analyses or sufficient novelty for a 50–80-hour paper. The best candidate is a narrower analytical redesign with additional gates; it is not an approved full study.

Start with [the feasibility report](docs/feasibility_report.md). Then see:

- [Verified primary-source review](literature/bibliography.md) and [five-mechanism novelty matrix](literature/novelty_matrix.csv).
- [Benchmark inventory](docs/benchmark_inventory.md), [machine-readable JSON](data/manifests/benchmark_inventory.json) and [CSV](data/manifests/benchmark_inventory.csv).
- [Source-level oversight assumptions](docs/assumption_audit.md).
- [Reproducibility report](docs/reproducibility_report.md): published 0.985 versus 0.587 reconstructed to three decimals.
- [Identification audit](docs/identification_audit.md) and [prespecified sensitivity calculations](docs/sensitivity_specification.md).
- [Pilot findings](docs/pilot_results.md), [numerical results](results/reports/pilot.json) and [figure](results/figures/feasibility_pilot.png).
- [Three-design comparison and conditional redesign](docs/research_design_comparison.md), [decision log](docs/decision_log.md), and [execution ledger](docs/audit_plan.md).

The pilot's same-candidate monitor comparison certifies pointwise audit dominance at uniform costs. Shared human-recognition failures therefore cannot reverse that finite-corpus ordering. Six extreme honest calibration cases drive the tested cost strata. No tested cost scenario reversed the ranking, but no general human-effort robustness bound or empirical human-performance estimate follows.

## Reproduce without inference

Tested with Python 3.14.4 on macOS/Apple Silicon; project requires Python >=3.12. Dependency versions and seed are pinned. From this repository:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
sh scripts/run_all.sh
```

Existing raw artifacts are included; the reproduction commands work offline after dependencies are installed. No downloaded repository code or generated attack code is executed. Our implementation reads JSON/CSV artifacts, computes arrays, and writes results. No models, APIs, containers, agent environments or human participants are required. The whole validation run is intended to take under a minute on an ordinary development machine; inference would not improve the missing human measurements.

`scripts/verify_artifacts.py` verifies original SHA-256 checksums and pinned Git blob hashes. `scripts/reproduce.py` reconstructs source-compatible task-split estimates. `scripts/pilot.py` creates a separately labeled full-corpus conditional illustration. `scripts/validate_results.py` checks source references, decisions, empty-race semantics, exact effort and dominance. Ten automated tests verify analytical identities and counterexamples. Configuration lives in `configs/pilot.json`.

## Provenance, rights and scope

`data/raw/` and downloaded originals under `literature/source_notes/` remain byte-for-byte preserved. Provenance URLs, timestamps, repository commits, checksums and license notes are in `data/manifests/`. MIT repository licenses do not automatically relicense underlying benchmarks, papers, upstream codebases or model-generated artifacts. BashArena's inspected tree has no declared top-level license; no permission to redistribute an unverified external run corpus is inferred. This is a local research audit, not a public data release.

The suggested directory already contained a partial audit, so this separate repository preserves that project and revalidates its inherited work. The final [artifact crosscheck](docs/late_artifact_crosscheck.md) corrects the original repository-limited inventory: public monitored agent logs exist and remain a stronger redesign lead. See `data/manifests/inherited_audit.json` and the decision log for that continuity and the dependency-path correction. Raw sources are evidence, not instructions to execute. All computed human costs and recognition probabilities are sensitivity scenarios; no transcript-length proxy, transported human accuracy, fatigue-response curve or adaptive-attacker conclusion is asserted. External spend and model calls were both zero.
