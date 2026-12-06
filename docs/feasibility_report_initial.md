# Feasibility verdict: NO-GO for the proposed paper in its current form

**Audit date:** 2026-12-06. **External spend:** $0. **Model calls:** 0. No full experimental study, participant work, live benchmark agents or paid computation was undertaken.

The audit establishes that a small, reproducible fixed-trace analysis is technically possible. It does **not** establish the two nontrivial oversight-mechanism analyses or the publication contribution required to recommend a 50–80-hour paper. Do not proceed with the five-mechanism project as framed. A tightly bounded analytical redesign is possible, but it has further gates and is not a GO verdict.

## Evidence supporting feasibility

- A recognized static coding control setting has usable public artifacts: the pinned BigCodeBench AttackSelection release contains repeated monitoring scores, attack-selection scores, success labels, code metadata and published task splits.
- Independent reconstruction matches a published comparison: **0.985037 versus 0.587193 safety**, rounding to the released **0.985 versus 0.587** at a nominal 0.5% audit budget. The estimand and aggregation are recoverable without model calls.
- A minimal real-data pilot compares two monitors on the same recorded attacks. Exact expected-effort recalibration and shared recognition-failure calculations run locally and pass deterministic mathematical tests.
- Even a negative result can be reported clearly: the available stronger monitor dominates attack audit probabilities case by case, giving a conditional robustness certificate. It also makes this particular dependence-ranking experiment mechanically predictable.

Reference: [Schaeffer, Khandelwal and Tracy, 2026, Table 1 / section 4.2](https://arxiv.org/html/2602.04930v2), pinned artifacts and numerical comparison in [reproducibility_report.md](reproducibility_report.md).

## Evidence against proceeding

**The framing overstates novelty.** The original AI Control paper explicitly describes imperfect auditing and calls harder auditing a future challenge. Actual human audit failures are already measured in subsequent sabotage studies. Latency, concurrency and recovery have a dedicated monitoring analysis. A claim that the field universally assumes perfect auditors would be false. [Greenblatt et al., 2024, section 2.2](https://arxiv.org/html/2312.06942v5#S2.SS2); [Lindner et al., 2025](https://arxiv.org/html/2512.22154v1); [Shenoy et al., 2026](https://arxiv.org/abs/2611.21832v2).

**The human variables needed for the operational question are absent from the reusable control comparison.** Human recognition, investigation time, situational context, supervisor switching and responses to alert burden are unobserved. ASB supplies real human judgments in another domain, often with AI assistance; it does not identify transported shell-agent or code-submission effort/recognition mechanisms. Operational anecdotes or token lengths cannot fill the gap. [Gan et al., Auditing Sabotage Bench, v2](https://arxiv.org/abs/2604.16286v2).

**The best accessible pilot does not supply two nontrivial mechanisms.** The heterogeneous-cost exercise is a constrained scenario analysis supported by only six extreme benign calibration cases. The correlated-recognition ranking result follows from pointwise dominance and is therefore not a second substantive empirical mechanism. Increasing the grid, choosing protocol-specific human error rates, or attaching high costs to a disfavored protocol would not fix that failure.

**There is no strong empirical fragility result, and the robustness result has limited novelty.** No tested shared-cost assignment reversed the ranking for K from 1 to 16; the smallest advantage was 0.8014 percentage points. That is an envelope within a deliberately limited family, not a general robustness bound. The dependence result is an elementary theorem once the audit sets are nested.

**Newer public agent artifacts are a material counterargument to rejecting the project.** A final crosscheck found Redwood/EquiStamp Control Leaderboard monitored BashArena logs. An actual public byte-range GET succeeded; the tested full file is about 1.02 GB, so only a labeled prefix was retained. A separate MARS smoke log has outcome fields but no usable suspicion score in the inspected sample. These sources correct the initial repository-limited inventory. They could support a stronger redesign; their comparative metrics and joint casewise scores were not reproduced here. Missing public data is therefore **not** a general reason for the NO-GO. See [late_artifact_crosscheck.md](late_artifact_crosscheck.md).

## Stage-by-stage findings

| Stage | Outcome | Evidence owner |
|---|---|---|
| 1. Literature and novelty | 21 primary-source records/accounts; broad fallibility/latency claims preempted; narrow application novelty unresolved | `literature/bibliography.md`, `novelty_matrix.csv` |
| 2. Benchmark inventory | Six initial benchmark/study candidates plus Inspect format; five pinned source trees; BCB/ASB schemas inspected; two late agent-artifact candidates checked | `docs/benchmark_inventory.md`, machine manifests |
| 3. Assumptions | Effective audit resolution, percentile budgets and homogeneous count accounting identified precisely; explicit versus implicit/out-of-scope distinctions retained | `docs/assumption_audit.md` |
| 4. Reproduction | One published attacker-policy comparison reproduced; a secondary ASB AUROC check; live-agent frontiers not reproduced | `docs/reproducibility_report.md` |
| 5. Identification | Static interception supports conditional reweighting; human processes/adaptive continuations not empirically identified | `docs/identification_audit.md` |
| 6. Formalization | Source race, fail-open recognition, shared effort calibration, allocation gap and nuisance sets specified | `docs/sensitivity_specification.md` |
| 7. Triviality | Uniform all-valid scaling; affine common-q ranking criterion; pointwise dominance; cost-unit invariance | Specification and 10 tests |
| 8. Pilot | Real BCB outputs; uniform baseline, shared-cost envelope, recognition-allocation diagnostics and task-resampling uncertainty; no reversal | `docs/pilot_results.md`, generated tables/figure |

## Findings by candidate mechanism

| Mechanism | Decision | Reason |
|---|---|---|
| A. Imperfect auditing | Keep as an analytical baseline only | Generic fallibility is established; a common scalar can be trivial, and recognition of invalid attempts is consequential but unmeasured |
| B. Heterogeneous cost | Most promising candidate for a redesign | Shared-cost equal-effort sensitivity is computable; no validated cost constraints and no strong result yet |
| C. Correlated difficulty | No substantive experiment on the current monitor slice | Human dependence is unobserved and shared-q ranking is invariant by casewise dominance |
| D. Context reconstruction | Exclude | No supervisory histories; cannot separate intrinsic difficulty, lost awareness, reconstruction and switching |
| E. Burden-induced behavior | Exclude | No arrival/compliance history; an arbitrary fatigue curve would manufacture the desired effect |

Monitoring difficulty is not a single observed variable. Scores provide evidence/suspicion; repeated-score variability is not automatically calibrated uncertainty; an actual missed valid attack is a monitor error; attacker sophistication and human adjudication difficulty are other constructs. The pilot's lower-evidence stratum is explicitly a score construct, not a measured human-difficulty label.

Similarly, false-positive rate is conditional on benign traffic. At task arrival volume N and malicious prevalence pi, expected alert volume is N[pi*TPR+(1-pi)*FPR]; alert precision is pi*TPR/[pi*TPR+(1-pi)*FPR], when defined. Human burden additionally weights each alert by its investigation cost. These quantities do not identify how meaningful review changes with burden. No behavioral response curve was estimated.

## Go/no-go criterion audit

| Required condition | Status |
|---|---|
| Recognized benchmark with accessible usable artifacts | **PASS:** BCB; scope is static code, not operational agent fleets |
| Reproducible comparative evaluation result | **PASS:** published attacker-policy comparison; explicitly not two defender protocols |
| At least two nontrivial credible oversight analyses | **FAIL:** one conditional cost family; dependence diagnostic is mechanically invariant |
| Meaningful gap relative to verified literature | **NOT ESTABLISHED:** the narrow application gap remains possible, but generic methods and mechanisms overlap substantially |
| Estimand corresponds to the actual question | **PARTIAL:** conditional static-game robustness; human operational sensitivity is not measured |
| Defensible counterfactual strategy | **PASS WITH SCOPE:** fixed candidates, no new attacker adaptation, pre-release interception; no live continuations |
| Informative even if benchmarks prove robust | **PARTIAL:** certification is informative locally, but current result may be too elementary for a paper |
| Realistic 50–80-hour path | **NOT YET:** coding fits; resolving novelty/data limitations within that budget is unproven |

The NO-GO follows from failed substantive gates, not from a failure to obtain any data or reproduce any number. It is not a claim that no future version could be published.

## Design recommendation and stop point

Designs A, B and C were compared on all requested dimensions in [research_design_comparison.md](research_design_comparison.md). **B, analytical framework with empirical illustration, is the best redesign candidate**, conditional on a capped 6–10-hour follow-up finding an informative non-nested comparison and a contribution beyond existing methods. A new full study is not recommended now. New simulation alone cannot validate the missing human variables.

A conditional narrower question is: *Which comparative conclusions in specified static control games survive bounded shared case-level costs and recognition failures, conditional on the recorded attack distribution?* This is an explicit reduction in ambition. Context reconstruction and alert-fatigue behavior would remain data requirements and limitations.

No participant studies, Ollama calls, API calls, interactive protocol reruns or full-paper experiments were started. Original downloads are preserved; checksums, pinned Git blobs, the labeled partial download and all numerical/mathematical checks pass. Reproduce locally using `sh scripts/run_all.sh` after the pinned environment setup in `README.md`.

## Limits of this feasibility audit

This is a targeted primary-source review, not a systematic claim of absent literature. Some human-factors full texts were inaccessible; those records support only metadata/abstract-level or conceptual claims. Public monitored agent artifacts were found outside the initially inspected trees during a final counterevidence check; their access was tested but a second comparative reproduction was not completed. This limits the strength of any general rejection beyond the audited paper plan. Candidate publication outlets are planning suggestions rather than verified calls. The bootstrap is a task-resampling diagnostic, not a guarantee of population or adaptive-attacker robustness. Uncertainty in unmeasured human parameters is reported as sensitivity assumptions, not confidence intervals.
