# Readable technical report and short note, version 3

Start with `technical_report.pdf` (eight pages) or `technical_note.pdf` (two pages). Canonical text is in `docs/technical_report.md` and `docs/technical_note_v3.md`. Both incorporate saved analyses through scientific commit `e281800`; this is an exposition update, not new empirical analysis.

From the repository root, rebuild using:

```sh
PYTHONPATH=src .venv/bin/python scripts/technical_report.py
```

The builder checks headline claims against saved tables and verifies that all 560 protected earlier artifacts remain unchanged. `report_validation.json` records source hashes, claim checks and PDF page counts. The original note, analysis tables and companion archive are preserved at their old paths.

| Figure | Question | Supported claim | Complete plotted data |
| --- | --- | --- | --- |
| `figures/comparison_outcomes` | Which of the 136 primary-budget comparisons survive each oversight set? | Preserved, feasible-reversal and unresolved counts differ across stated sets; pair-specific reversals need not be simultaneous. | `tables/comparison_outcomes.csv` |
| `figures/measurement_comparison` | Can disagreement-based selection settle more comparisons than random information collection? | At the six displayed hypothetical patterns/bounds and 50 equally split parameter revelations, targeted selection certifies more comparisons than the three-order random mean. | `tables/measurement_comparison.csv` |

PNG/PDF versions of each figure are supplied. Full 54-setting measurement results remain in `../targeting_measurement_v4/tables/measurement_strategy_comparison.csv`; Figure 2 is the complete specified 50-query split slice, not all settings. Query precision and prices are hypothetical, and no human-performance or human-study-allocation estimate is supplied. `qa/` contains rendered pages and text extracts for layout review.
