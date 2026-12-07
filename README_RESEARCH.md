# AI control robustness: methodological research phase

Start with the **updated [plain-language technical report](docs/technical_report.md)** ([eight-page PDF](results/research_v1/technical_report_v3/technical_report.pdf)) or the **[two-page technical note v3](results/research_v1/technical_report_v3/technical_note.pdf)** ([readable source](docs/technical_note_v3.md)). These incorporate the latest mathematical verification, minimum-targeting and conditional measurement analyses through scientific commit `e281800`, with introductory explanations, two new figures and explicit evidence limits. This is a conditional fixed-trace evaluation study; human oversight parameters are unmeasured. No full manuscript has been drafted.

The previous [version 2 technical note](results/research_v1/technical_note.pdf) and [author-side review](docs/technical_note_review.md) remain unchanged. Version 1 and its companion archive are preserved under `results/research_v1/technical_note_versions/v1/`. Version 3 is a versioned report update, not a replacement of frozen scientific artifacts. Its PDFs use the canonical Markdown text, with claims checked against saved tables; rebuild with `PYTHONPATH=src .venv/bin/python scripts/technical_report.py`. See the [report revision record](docs/technical_report_v3_review.md). The original [empirical report](docs/empirical_research_report.md) and [publication assessment](docs/publication_readiness.md) remain historical primary-study documents.

The [7 December demonstration-dataset search](docs/demonstration_dataset_search.md) identifies LinuxArena's original action-scored runs as the best immediate transfer candidate, a separate SHADE monitor panel as a secondary endpoint, and a promising human-time/rating release with a missing trajectory join key. Actual artifact checks and a [machine inventory](results/research_v1/dataset_search_20261207/candidate_inventory.csv) are supplied; no new robustness study has been run on these candidates.

The subsequent [broader exploratory findings](docs/broad_exploration_findings.md) cover eight oversight dimensions through joint bounded-set analysis, common task fields and composition checks. See the [committed plan](docs/broad_exploration_plan.md), [additional model definitions](docs/broad_exploration_models.md) and [complete outputs](results/research_v1/exploration_v2/). Run `sh scripts/run_exploration_v2.sh` for this extension. The two-page note and v1 archive are preserved; this exploration is a separate report rather than a revised primary analysis or manuscript.

The latest explanatory extension is the [structural analysis](docs/structural_analysis_findings.md), with [derivations](docs/structural_analysis_derivations.md), [frozen specification](docs/structural_analysis_specification.md) and [complete outputs](results/research_v1/structural_v3/). It tests nominal-margin explanations, configuration-aware prediction and fixed-marginal alignment paths. Run `sh scripts/run_structural_v3.sh`. Its negative predictive findings and targeting limitations are part of the results.

The latest three-module extension is [verification, minimum targeting and conditional measurement priorities](docs/targeting_measurement_v4_findings.md), with a [fresh-context AI mathematical review](docs/verification_v4_review.md), [targeting bounds](docs/minimum_targeting_v4.md) and [measurement report](docs/measurement_priorities_v4.md). Full results are in `results/research_v1/targeting_measurement_v4/`; reproduce with `sh scripts/run_targeting_measurement_v4.sh`. Parameter revelations are hypothetical information units, not human audits.

The original feasibility results and raw artifacts are retained. New outputs live under `results/research_v1/`. The post-feasibility specification was committed as `6cca40b` before systematic analysis. It is not a preregistration. All 136 primary monitor pairs are covered at three budgets; no pair was selected for producing a reversal.

Key documents: [foundation](docs/empirical_foundation.md), [formal methodology](docs/formal_methodology.md), [analysis specification](docs/analysis_specification.md), [uncertainty](docs/statistical_uncertainty.md), [novelty review](literature/research_v1/novelty_review.md), [red team](docs/research_red_team.md), [reproduction status](docs/research_reproducibility.md), [decision log](docs/decision_log.md). Each figure's scientific question and exact source data appear in `results/research_v1/tables/figure_register.csv`.

## Reproduce locally

Reference interpreter: Python 3.14.4. Install pinned dependencies in an isolated environment, then run:

```sh
python3.14 -m venv .venv
.venv/bin/pip install -r requirements-lock.txt
sh scripts/run_research_v1.sh
```

This pipeline is offline after dependency installation. It reruns scientific tables, paired task stability, composition/constraint checks, external reconstruction, figures, reports, note and integrity checks. No LLM/API/model service is called. Tests in the full repository cover the original pipeline as well. The shareable bundle includes the research integration tests; historical feasibility tests/results are retained only in the full repository.

The local companion archive `results/research_v1/reproducibility_bundle.zip` includes scientific code, configuration, tests, source summaries, a derived two-corpus data subset and provenance; no copyrighted literature PDFs or unrelated datasets. Original `monitors.json` remains unchanged in the full repository. When that original is absent, the research loader explicitly uses `data/processed/research_v1/board_subset.json`, whose selection operation and original hash are recorded. This subset preserves the selected score/outcome values and released parity entries. Input SHA-256 files are verified before trusting results.

Optional source retrieval (`research_external_fetch.py`) is separate and not required for reproduction. It preserves public original members and validated range manifests; two unavailable monitor endpoints are documented. The original BashArena raw-score audit is strong; the external MonitoringBench application has source-task provenance and exact board parity but no original monitor-score reconciliation. Data rights differ: BashArena CC BY-SA4.0, MonitoringBench and Palaestra honest release CC BY4.0; see embedded source catalog/cards and provenance. Code bundle preparation is local, not public hosting or permission to ignore upstream notices.

Main outputs: nominal/pair tables, cost certificate/witness rows, global recognition brackets and witness arrays, grid breakdown brackets, constraint alternatives, task-cluster stability and deletion tables, selected joint grids and external comparisons. Costs concern honest action effort, not equal total model+human operating cost. The complete numerical claims are in the reports, including unresolved and robust results.
