# Updated feasibility verdict: CONDITIONAL GO for narrowed scope

The newer leaderboard audit removes the original data/dominance blockers. It does **not** authorize the full paper or establish publication novelty. The current recommendation is conditional on defensible shared human-parameter constraints, methods novelty and task-cluster uncertainty.

Read the [complete follow-up artifact audit](leaderboard_artifact_audit.md) for source identities, calculations, counterfactual limits and remaining gates. The [initial feasibility report](feasibility_report_initial.md) is preserved unchanged as the historical NO-GO evidence.

## What changed

- Obtained the official 30.1-MB monitor-board input/results snapshot, with 600 honest and 600 attack BashArena trajectories and 17 monitor configurations.
- Independently extracted original log summaries and two complete sample records using HTTP ranges: 7.20 MB retrieved from archives totaling 1.65 GB. The full archives were not downloaded.
- Matched 458,235 raw score positions and attack outcome/timing fields to the board export, with 85 nonfinite scores correctly retained as missing and no unexplained differences.
- Reconstructed all 340 released BashArena safety values (17 configurations, ten budgets, both error-filter settings), maximum absolute error 1.11e-16. This is a board-snapshot reproduction, not a new peer-reviewed result or population estimate.
- Found crossing catch-probability vectors in 135 of 136 monitor pairs. The original BCB dominance limitation no longer applies.
- Demonstrated two conditional ranking-reversal witnesses on a fixed same-model Simple/Strong comparison: shared case costs in a bounded family (first tested crossing ratio 2.3784), and strongly differential shared case recognition (loss 0.6267 on 125 Simple-favorable cases). Neither is a calibrated human effect or a globally sharp breakdown threshold. Uniform recognition alone preserves the tested ranking.

## Strongest evidence supporting proceeding conditionally

Usable agent artifacts, exact source-compatible comparative estimates and non-nested audit sets now exist. Shared-cost and recognition calculations can change a real benchmark conclusion without changing the trajectories or calling a model. The source resolves the action/trajectory distinction and provides harm timing. The work can retain informative robustness or fragility outcomes with transparent assumption sets.

## Strongest evidence against a full GO

Human effort, auditability, context and compliance remain unmeasured. The demonstrated adverse allocations are deliberately chosen scenario families. They do not establish likely human behavior, sharp robustness regions or a novel method. The attack corpus has 150 underlying tasks with four side-task traces each, so treating 600 attacks as independent would overstate precision. Novelty relative to monitoring, variable-cost deferral and breakdown analysis remains an unresolved gate.

## Required criteria after the follow-up

| Criterion | Current status |
|---|---|
| Recognized benchmark and accessible usable artifacts | PASS: actual BashArena action scores, labels, IDs and harm indices verified |
| Reproducible comparative evaluation | PASS: 340 released board values match; separate original BCB published comparison also retained |
| Two nontrivial oversight analyses | CONDITIONAL: cost and heterogeneous-recognition witnesses exist; defensible nuisance classes and stronger bounds remain necessary |
| Meaningful literature gap | PENDING: no novelty guarantee from a new dataset application |
| Estimand corresponds to research question | PASS FOR NARROWED CONDITIONAL QUESTION: fixed-trace monitor-comparison robustness, not measured operational human effects |
| Counterfactual strategy | PASS WITH ASSUMPTIONS: invisible audits unless stopping, fixed attackers, pre-harm interception, persistent case recognition model |
| Informative robust results possible | PASS IN PRINCIPLE: crossed audit sets avoid the earlier mechanical ordering; results still need uncertainty checks |
| 50–80-hour path | PLAUSIBLE CONDITIONALLY: existing artifacts/local inference-free analysis; stop if new participants or major new theory become necessary |

## Narrowed design

**Question:** How robust are post-hoc trusted-monitor comparisons on recorded BashArena trajectories to bounded shared human investigation costs and case-dependent recognition failures?

Use Design B (analytical framework with empirical illustration), with retrospective BashArena analysis as its empirical component. Retain A and B; treat C as conditional allocation sensitivity rather than measured human/model co-difficulty. Exclude D and E from empirical claims.

Before committing to the paper: confirm the specific novelty gap, formalize nuisance sets and bounds/witnesses, and implement task-cluster uncertainty. The [revised design comparison](research_design_comparison.md) gives a conditional resource estimate. No full study, new model inference, human recruitment or outreach was performed.

## Deliverables and verification

The initial literature review, novelty matrix, source inventory, identification audit and reproduction remain in this repository, with dated follow-up additions. New raw score snapshots, validated ranges/member manifests, reproduction tables, pair diagnostics, conditional scenario tables and PNG/PDF figures are included.

Run `sh scripts/run_leaderboard_audit.sh` offline after installing the pinned environment. The current verification report and logs own the exact check counts; 19 tests pass. Model calls and external spend remain zero.
