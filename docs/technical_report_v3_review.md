# Technical report and note v3: revision record

Date: 6 December 2026. Requested change: update the technical report with the completed analyses and make it understandable to a nonexpert. This is an author-side exposition and claim check, not independent human peer review or a new mathematical audit.

## Current reading versions

- [Plain-language report](technical_report.md): eight-page [PDF](../results/research_v1/technical_report_v3/technical_report.pdf), with two figures, a worked comparison, definitions, limitations and a final technical appendix.
- [Short technical note](technical_note_v3.md): two-page [PDF](../results/research_v1/technical_report_v3/technical_note.pdf), with one figure and the latest findings.

Both PDFs are built directly from their Markdown sources by `scripts/technical_report.py`. The earlier version 2 note and builder remain at their original paths; this revision does not alter frozen scientific artifacts or the older companion ZIP. README_RESEARCH.md identifies the current reading versions and the older bundle's scope.

## Changes in argument and presentation

The report first explains agents, monitors, human review, the budget and the benchmark safety score. Only then does it introduce sensitivity assumptions. Equations and exact table locations appear in the appendix, with links to complete proofs and methods. Tables define “preserved,” “reversal possible” and “unresolved”; neither a missing counterexample nor a loose bound is described as a guarantee.

The update incorporates the broader exploration, structural analysis and all three completed v4 modules. It retains unfavorable findings: structural features do not consistently outperform score-margin baselines; the general analytical certificate is conservative; measurement probes do not certify reversed orders even in the adverse hypothetical pattern; general sharp cost/joint minima and actual optimal human-study allocation remain unresolved.

Important claim boundaries are stated next to the relevant results:

- The 17-total/seven-larger-gap and 15-total/nine-larger-gap simultaneous examples are different shared assignments, not combined maxima.
- The median seven-task minimum concerns 34 feasible comparisons at the primary budget, recognition at least .5, perfect recognition outside affected tasks and the latest strict target. It is not a generic human-failure concentration estimate.
- The 54/54 width improvements and 50/54 additional-certification results compare targeted parameter revelations with the mean of three seeded random orders. Query units are not human investigations and no human precision is inferred.
- Classification counts from the original study use its 1e-6 tolerance; v4 targeting requires a reversal exceeding 1e-4. The appendix distinguishes them.
- The mathematical verification was a fresh-context AI pass; no external human review or benchmark-author endorsement is implied.
- All empirical claims concern fixed traces and the published game, with unmeasured human parameters and explicit evidence-equivalence assumptions.

## Verification

The builder checks the headline counts, joint example, structural margin example, support minima and shared-field results against the saved machine-readable tables. New figures have complete extracted CSV inputs. `report_validation.json` records the checks, source-analysis commit and checksums. It confirms all 560 v4-protected prior files remain byte-identical before and after rendering.

Both PDFs are checked for their intended page counts, rendered to PNG and visually inspected page by page. Numerical claims, readable labels, tables, equations, links and page boundaries are checked. The local full test suite is rerun for regression verification; it is not evidence that the prose has received independent reader testing. No new sensitivity search, model inference, human observation or external expenditure is part of this revision.

Rebuild from the repository root:

```sh
PYTHONPATH=src .venv/bin/python scripts/technical_report.py
```

The previous reproduction bundle remains a snapshot of the primary study. The private repository contains later analyses and this report update; sharing the report does not automatically grant repository access.
