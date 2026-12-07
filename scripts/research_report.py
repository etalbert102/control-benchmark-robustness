#!/usr/bin/env python3
"""Write evidence-matched report tables and execution summary from frozen outputs."""

import json
import re
from pathlib import Path

import pandas as pd

T = Path("results/research_v1/tables")
R = Path("results/research_v1/reports")


def prose(text):
    words = "the|The|all|All|of|at|At|to|from|by|through|has|for|with|and|mean|floor|ratio|loss|budget|primary|December|January|NeurIPS|ICLR|Python|Version|version|seed|covers|than|leave|leaves|every|only|some|these|These|Among|among|after|before|is|are|its|same|below|exceeds|guarantee|margin|crossing|as|a"
    text = re.sub(r"\b(" + words + r")(?=[−-]?\.?\d)", r"\1 ", text)
    text = re.sub(r",(?=\S)", ", ", text).replace("in(0,", "in (0,").replace("is[", "is [")
    units = "hours|tasks|models|monitors|configurations|pairs|attacks|trajectories|traces|cases|datasets|methods|comparisons|replicates|resamples|observations|rows|files|values|errors|variants|tests|budgets"
    return re.sub(r"(\d)(" + units + r")\b", r"\1 \2", text)


def md(frame):
    rows = [[str(c).replace("_", " ") for c in frame.columns]] + [
        [f"{v:.6g}" if isinstance(v, float) else str(v) for v in row] for row in frame.values.tolist()
    ]
    return "\n".join(
        ["| " + " | ".join(rows[0]) + " |", "| " + " | ".join(["---"] * len(rows[0])) + " |"]
        + ["| " + " | ".join(row) + " |" for row in rows[1:]]
    )


def main():
    cov = pd.read_csv(T / "coverage_summary.csv")
    p = pd.read_csv(T / "pairs.csv")
    rec = pd.read_csv(T / "recognition.csv")
    alt = pd.read_csv(T / "alternatives.csv")
    ext = pd.read_csv(T / "external_comparisons.csv")
    execution = json.loads((R / "systematic_execution.json").read_text())
    primary = cov.query(
        'budget==.005 and ((mechanism=="cost" and parameter.isin([2.,4.,8.])) or (mechanism=="recognition" and parameter.isin([.1,.25,.5,.75])))'
    )[["mechanism", "parameter", "robust", "reversal", "unresolved", "larger_gap_reversals"]]
    selected = cov.query(
        '(mechanism=="cost" and parameter==2) or (mechanism=="recognition" and parameter==.5)'
    )[["budget", "mechanism", "robust", "reversal", "unresolved"]]
    composition = pd.read_csv(T / "composition_deletions.csv")
    pr = p.query("budget==.005").merge(rec.query("budget==.005 and epsilon==.5"), on=["pair", "budget"])
    frag = set(pr.loc[pr.upper < -1e-6, "pair"])
    stable = []
    for unit, frame in composition.groupby("unit"):
        count = sum((g.recognition_upper < -1e-6).all() for pair, g in frame.groupby("pair") if pair in frag)
        stable.append(dict(deletion=unit, original_reversals=len(frag), reversals_after_every_deletion=count))
    restricted = pd.read_csv(T / "restricted_cost_witnesses.csv").query("K==2")
    concentration = (
        restricted.groupby("max_expensive_action_fraction")
        .witness_margin.apply(lambda x: int((x < -1e-6).sum()))
        .reset_index(name="feasible_reversal_pairs")
    )
    alternative = (
        alt.groupby(["analysis", "epsilon"])
        .apply(
            lambda x: pd.Series(
                dict(guaranteed=int((x.lower > 1e-6).sum()), feasible_reversal=int((x.upper < -1e-6).sum()))
            ),
            include_groups=False,
        )
        .reset_index()
    )
    extcounts = (
        ext.groupby("budget")
        .apply(
            lambda x: pd.Series(
                dict(
                    pairs=len(x),
                    recognition_preserved=int((x.recognition_lower > 1e-6).sum()),
                    recognition_reversed=int((x.recognition_upper < -1e-6).sum()),
                    cost_preserved=int((x.cost_lower > 1e-6).sum()),
                    cost_reversed=int((x.cost_upper < -1e-6).sum()),
                )
            ),
            include_groups=False,
        )
        .reset_index()
    )
    extcounts.to_csv(T / "external_summary.csv", index=False)
    report = f"""# Systematic empirical research report

**Decision: GO WITH NARROWED SCOPE for a conditional evaluation study; substantial revision before archival submission.** The application gap is defensible, but generic robustness/optimization methods are established. The scientific result is a mixture of invariance, bounded fragility and unresolved comparisons. Human costs and recognition remain unmeasured.

The primary corpus has17 monitor configurations,591 included honest trajectories and587 attack trajectories from150 underlying tasks. All340 released BashArena safety values reproduce to1.11e-16, and458235 raw monitor-score positions were reconciled in the original logs. Thirteen erroneous attacks and nine erroneous honest trajectories follow source exclusions. The systematic study covers408 oriented pair-budget comparisons (136 at each of0.1%,0.5%,2%). The analysis specification was committed as6cca40b after feasibility and before the full comparison grid. This is exploratory post-feasibility research, not a preregistered confirmatory study.

## Main findings at the0.5% budget

{md(primary)}

“Robust” means the lower contrast bound exceeds1e-6; “reversal” means a shared feasible assignment has upper contrast below−1e-6. “Larger gap” means an original margin≥.01, a declared descriptive threshold without a deployment-utility interpretation. Costs and recognition are different parameterizations and their parameter values do not express equally severe human constraints. Cost classes use conservative marginal certificates and finite common-field witnesses; recognition classes use global numerical brackets.

With task recognition≥.9,126 of136 comparisons are preserved; ten permit reversals. With recognition≥.5,102 are preserved and34 reverse. At cost ratio2,46 are certified preserved,36 have reversal witnesses and54 are unresolved. Absence of a cost witness is not proof of robustness. All16 Apollo Watcher advantages survive cost ratio2 and a task-recognition floor.25 in their separate sensitivity sets; this is a conditional leaderboard result, not an equal-total-operating-cost comparison. At cost ratio8,15 of its16 advantages remain certified by these bounds.

Uniform recognition yields no reversal on the prespecified grid across the408 comparisons. The analytical endpoint criterion also certifies ranking preservation for every positive uniform recognition level in(0,1] in all408 comparisons, not just the grid. This empirical reference is not a universal invariance theorem: failed attack attempts enter the source denominator, so uniform recognition can reverse other possible comparisons. Coordinate detection dominance gives a proved invariant ordering under shared q, but only1/136 pairs at the primary budget has that structural dominance. Bounded robustness is therefore richer than a simple nested-set check.

## Nontrivial fragility and explanatory diagnostics

The near-tie explanation is quantitatively important: all21 comparisons with nominal gaps below.01 admit reversals under both cost ratio2 and recognition loss.5. Among115 larger-gap pairs,102 retain recognition guarantees,13 permit recognition reversal and15 have cost reversal witnesses. This unfavorable concentration should temper the larger-gap exceptions. Descriptive Spearman associations with a recognition-reversal indicator are−.721 for nominal margin,.400 for maximum task disagreement share,.195 for honest score-boundary mass, and.053 for fractional attack overlap. The corresponding cost-witness associations are−.677,.384,.163 and.032. These are dependent-pair descriptive summaries, not causal explanations or independent-sample tests; cost non-witnesses include unresolved comparisons.

An analytical reference replaces the primary source metric with explicitly labeled recognition-weighted attack recall, whose box-q worst contrast is affine: sum of task contrasts minus ε times their positive-part sum. Its loss.5 reversal classification matches the source metric for all136 primary-budget pairs. Keeping failed attempts perfectly recognizable also gives the same split. The source-specific denominator is necessary for exact faithful values but does not explain the qualitative34/102 split. This limits claims of a new phenomenon or a novel optimization method; much of recognition fragility follows familiar disagreement-weighting mechanics. Primary results still use the original safety metric throughout. The full reference, features and associations are in analytical_reference.csv, structural_features.csv and descriptive_spearman.csv.


The largest primary-budget nominal margin reversed at recognition loss.5 is.056031: Simple Claude Haiku4.5 (.204762) versus Simple GPT-5.4 Nano high (.148730). A global task-shared recognition breakdown refinement is[{float(pd.read_csv(T / "recognition_refinement.csv").query("pair=='b0.005_p053'").epsilon_lower.iloc[0]):.6f},{float(pd.read_csv(T / "recognition_refinement.csv").query("pair=='b0.005_p053'").epsilon_upper.iloc[0]):.6f}]. This refinement is exploratory; the full-family primary statistics remain grid brackets. No empirical claim says humans would produce that adverse recognition assignment.

The already-inspected Simple/Strong Nano-none pair has nominal margin.040701. Its global task-recognition loss breakdown refines to[.671661,.671677], more restrictive than the earlier trajectory-targeted witness crossing.626736. The difference reflects task sharing rather than an error in the earlier witness. A shared investigation-cost ratio2.38 still yields a feasible reversal; its global cost breakdown is only bracketed by a guarantee through1.5 and a witness by3 on the primary grid. The2.38 example is not a certified minimum.

At ratio2 the largest nominal gap with a cost reversal witness is.076780. Restricting the action exposure of expensive tasks reduces the number of witnesses:

{md(concentration)}

These are feasible-witness counts within the same sixteen assignments over four alert strata; losing a witness under a restriction does not prove a pair robust. Costs are normalized by action exposure, but action counts are not treated as cognitive effort. This unfavorable parameterization dependence is central to interpretation.

Recognition alternatives at the primary budget:

{md(alternative)}

Trajectory-specific q weakens task sharing and increases loss.5 reversals from34 to40. Mean q≥.9 with the.5 floor leaves27 reversals and109 guarantees. Keeping failed attempts perfectly recognizable gives the same102/34 classification as the primary model at loss.5. Prefix-floor certificates guarantee91 comparisons at a.5 floor, weaker than102 under persistent task auditability; their unresolved cases are not reversal witnesses. These alternatives answer different conditional questions, not competing estimates of actual human performance.

{md(pd.DataFrame(stable))}

Some findings depend on particular tasks or variants, but28 of34 recognition reversals survive every single-main-task deletion, and24 survive each variant deletion. The complete20944 deletion rows recalibrate the honest threshold when deleting a task. Associations between margins, disagreement, task concentration and sensitivity are descriptive, not causal explanations. No attack strategy or human difficulty is inferred from score overlap.

## Dependence and uncertainty

A paired task bootstrap and70% task subsampling each use120 replicates on seven declared diagnostic pairs. The150 attacked main-task clusters carry their variants and honest counterpart jointly;450 honest-only clusters form a second stratum. Thresholds and robustness problems are recomputed. The three smallest-gap pairs have negative nominal margins in roughly46%–54% of bootstrap draws; the three largest-gap pairs have none. The preobserved Simple/Strong pair is negative in2/120. See statistical_uncertainty.md for all ranges, selection limits and nonregularity. These are resampling stability summaries, not confidence intervals for breakdown roots, a task population or deployment safety. No pairwise significance claims are made; a joint empirical maximum-deviation envelope is provided only as a stability diagnostic.

## Budget dependence and complete-family reporting

{md(selected)}

Every nominal pair, sensitivity-grid margin, bracket, solver width and witness index is available in the machine tables. The complete parameter distribution is in coverage_summary.csv, not just the selected display above. Each pair may have a different adverse shared field; this does not imply one common assignment can simultaneously realize all pairwise reversals. All17 configurations are eligible on the same fixed corpus; model capability, reasoning effort, input information and inference cost differ. same_model means the same model/reasoning variant; equal_monitor_information denotes intended input class, not a provider-event audit or equal compute.

## Second-corpus application

MonitoringBench is the first alphabetically eligible second setting with actual action scores (not all-null action placeholders),≥100 honest and attack records and≥3 monitors. Its six monitor configurations yield45 additional pair-budget comparisons. All120 released values reproduce to2.22e-16. The545 included honest traces cover116 tasks;2644 successful attacks cover136 tasks. Task IDs were verified against exact source inputs plus one full source sample and independently checked against the pinned master.parquet task frequencies. Honest costs are shared across repeated traces of a task. With all y=1 the published safety formula algebraically equals catch rate; this is a source special case, not an unannounced metric substitution.

{md(extcounts)}

This uses the board's rescored monitor panel and published board estimand, not the original paper's complete panel or original catch-rate estimates. It is a second corpus within the BashArena family:26 attacked tasks overlap the primary attacked set and125 overlap its included honest set. It is not independent domain validation. Both public monitor archive endpoints returned404; therefore there is no raw monitor-position reconciliation here. Original source summaries/labels/task identities and export-level parity are checked; this is weaker provenance than the primary result. Separate source cards and commits are preserved. No additional trajectories or inference were generated.

## Numerical validity and limitations

All2448 primary recognition problems resolve within2e-5 global bracket width (maximum{execution["recognition_max_width"]:.3g}); maximum LP primal/dual residual or objective gap is{execution["max_lp_residual"]:.3g}. Maximum cost budget error is{execution["max_effort_error"]:.3g}. Certificates use floating-point HiGHS and explicit padding, not exact rational arithmetic. Thirty-one of136 primary cost comparisons have a monitor with missing honest scores and use the safe looser marginal envelope; this is disclosed, not concealed by dropping a configuration. Global cost pairwise optima and sharp joint frontiers are not established.

Human data do not calibrate K,ε, mean/concentration restrictions or prefix stability. The budget concerns honest action effort; deployment attack prevalence is not600:600. prevalence_accounting.csv gives only labeled hypothetical fixed-action workload calculations. No new usefulness or adaptation result is identified. The prior feasibility outputs remain hash protected. The full manuscript has not been drafted.

## Reproduction and artifacts

See README_RESEARCH.md and the local reproducibility bundle. Formal derivations: docs/formal_methodology.md. Frozen plan: docs/analysis_specification.md. Literature: literature/research_v1/novelty_review.md and closest_work.csv. Figures and their exact source tables/questions: results/research_v1/tables/figure_register.csv. Final numerical/provenance checks: results/research_v1/reports/final_verification.json. No paid API/cloud use, model inference or outreach occurred.
"""
    report = prose(report)
    Path("docs/empirical_research_report.md").write_text(report)
    (R / "empirical_research_report.md").write_text(report)
    # Reproducibility status is separate from substantive conclusions.
    Path("docs/research_reproducibility.md").write_text("""# Reproducibility status

Primary: all340 released BashArena values reproduced to1.11e-16;458235 score positions from original monitor summaries reconciled including85 missing/nonfinite values. Both error-filter settings reproduce. The original pipeline was rerun in an isolated workspace and its three principal JSON reports match historical results exactly. Thirty original result files are hash protected. Research code extends the repository; no original raw artifact is modified.

Second corpus: all120 MonitoringBench board values reproduced to2.22e-16, six monitors. Public monitor logs returned404; export-to-original monitoring-score equivalence is unverified. Original trajectory summaries and one full sample identify136 attack tasks; all frequencies equal the pinned master.parquet. This does not reproduce the original MonitoringBench paper's distinct full/stepwise monitor panel. It reconstructs the current released board comparison.

Inputs, repository commits, licenses and SHA-256 provenance are recorded in the existing manifests plus research_v1_analysis_inputs.json, research_v1_framework_sources.json and external member/range manifests. The public board contains multiple data licenses. A clearly derived shareable two-corpus subset excludes unrelated populations; original monitors.json remains unchanged. Source cards retain BashArena CC BY-SA4.0 and MonitoringBench CC BY4.0 attribution. No copyrighted literature PDFs are included in the code bundle.

Reference runtime: Python3.14.4 with requirements-lock.txt. New dependencies are pinned pyarrow26.0.1 for the2.92-MB external metadata table, reportlab5.1.3/charset-normalizer3.5.3 for the two-page note. All scientific source computations run locally with deterministic seed20261206. No API keys or model servers are needed. Optional bounded range downloads are separate from offline reproduction.

Primary estimands, exclusions, action-level budget calibration, randomized boundary ties and task pairing are specified in empirical_foundation.md and formal_methodology.md. Numerical recognition claims use global optimization brackets; cost claims distinguish lower guarantees from feasible witnesses. All machine-readable tables and publication figures are retained. A final verification script rechecks raw input hashes, score positions, every recognition witness, nested-set monotonicity and budget arithmetic. Tests cover analytical/exhaustive cases and integration baselines.

The bundle is a review artifact stored locally, not a public archival release. No source code or findings were sent to others. Public hosting, anonymization and final licensing decisions remain publication tasks. Timing logs are operational diagnostics and need not be byte-identical between runs; scientific tables should reproduce with the pinned runtime and recorded tolerances.
""")
    target = Path("docs/research_reproducibility.md")
    target.write_text(prose(target.read_text()))
    print("Research reports generated")


if __name__ == "__main__":
    main()
