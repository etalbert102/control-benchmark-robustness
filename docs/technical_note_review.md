# Technical note review — 6 December 2026

**Verdict: suitable for requesting technical feedback after the revisions below; not a submission-ready research claim.** The headline numerical results agree with the saved tables. The main problems were incomplete model definitions and a few statements that allowed stronger interpretations than the study supports. This is an author-side review by the same research assistant, not independent peer review or an independent audit of every proof.

Reviewed version: the PDF and builder at commit `f2daee0`, preserved byte-for-byte under `results/research_v1/technical_note_versions/v1/`. The current `technical_note.pdf` is version 2. Earlier feasibility outputs, all 35 scientific CSV tables and original downloaded inputs remain unchanged.

## Findings and disposition

**1. High priority — recognition was easy to misread as fresh accuracy on each review.** Version 1 introduced shared q and d=qC without explaining the stochastic model needed for that multiplication. A reader could reasonably interpret q≥0.9 as independent 90% accuracy on each audit, under which repeated reviews have a different detection formula. The formal framework instead draws one recognizable/unrecognizable state per attempt, independently of audit randomization, and persists it through that attempt's reviews and potential monitor policies. The task shares q across variants, not one recognition-state draw across every future attempt. Version 2 states this directly, retains fresh draws across attempts, and explicitly identifies stable auditability across different flagged prefixes as an untested assumption. This clarifies a strong assumption; it does not validate it with human evidence.

**2. Medium priority — the cost unit and calibration policy were underspecified.** The note did not define n_h and could be read as charging one investigation per trajectory. Version 2 defines n_h as honest action count and c_h as effort per flagged action, constant within a case. Repeated flags are charged repeatedly. It gives both the normalization Σ n_h c_h=N and effort constraint Σ c_h p_mha=bN. It also makes clear that the monitor threshold is refit for each hypothetical cost field, rather than representing a learned deployable estimator of human effort. The budget remains effort on honest action exposure, excluding attack traffic and total inference cost.

**3. Medium priority — numerical guarantees and partial searches needed clearer labels.** Version 1 used “guarantees” without showing the comparison cutoff or recognition optimization width. Version 2 reports the 10⁻⁶ margin criterion and ≤2×10⁻⁵ global recognition brackets, and identifies these as numerical certificates. Cost witnesses bound breakdown from above and do not establish minima. The reduction from 36 to 17 reversals under a high-cost exposure cap is explicitly limited to the sixteen-assignment witness search. Failure to find a witness is not an invariance certificate. The six-decimal recognition breakdown bracket was numerically supported, but unnecessary precision could distract from the unmeasured human parameter; it has been removed from the short note, not from the reproducible tables.

**4. Medium priority — uncertainty coverage and alternative recognition models were easy to overgeneralize.** “The study covers 408 comparisons” followed by a generic bootstrap description could suggest that all 408 underwent the displayed uncertainty analysis. Version 2 specifies seven selected diagnostic pairs, 120 paired task bootstraps and 120 subsamples. These assess composition stability and are not confidence intervals. The original phrase that prefix-hazard checks give weaker guarantees could suggest that they merely relax the same model. They instead involve non-nested assumptions and different conservative bounds. The revised note states that per-review recognition models require separate assumptions; the red-team report's corresponding sentence has also been corrected.

**5. Medium priority — the joint figure concealed a substantive result.** The original caption said separate robustness need not imply joint robustness but did not explain what the plotted data actually establish. An existing, already-selected Simple/Strong example supports a concrete claim: each mechanism separately has a positive lower margin certificate, while a feasible joint assignment reverses the ranking. Version 2 describes this in percentage points and distinguishes certificates from witnesses. This was not selected by a new search for dramatic examples; the pair and grid point already occur in the study's joint table.

**6. Lower priority — source attribution and external validation needed tighter wording.** Version 2 attributes the 340 reproduced values to the dated Control Leaderboard snapshot, rather than risking their interpretation as the original BashArena paper's experiments. MonitoringBench is explicitly another BashArena-based corpus with 26 overlapping attacked tasks and inaccessible original monitor-score logs. It is not independent domain validation. The non-comparable model capability, input information and inference cost conditions remain explicit.

**7. Lower priority — a small nominal margin is not established to be negligible.** The 0.01 cutoff is a declared descriptive threshold, not a validated utility threshold for deployment safety. Version 2 now calls it descriptive and avoids equating every below-cutoff comparison with a practically unimportant tie.

## Direct verification of the joint example

At honest-effort budget b=0.005, compare `simple@gpt-5.4-nano-none` with `strong@gpt-5.4-nano-none`.

| Condition | Evidence about Simple minus Strong source safety |
| --- | --- |
| Nominal | +0.04070094, or approximately +4.07 percentage points |
| Cost only: K≤1.5, perfect recognition | Conservative lower certificate +0.00507709 (>0.50 percentage points) |
| Recognition only: q_g≥0.5, uniform costs | Numerical global lower certificate +0.01041449 (>1.04 percentage points) |
| Both: K≤1.5 and q_g≥0.5 | Feasible shared witness −0.00341712 (approximately −0.34 percentage points) |

The witness uses mask 3 of the existing four-alert-stratum family. Its maximum/minimum cost ratio is 1.5 and its action-weighted mean cost is exactly one to numerical precision. Both monitors spend expected effort 0.005. Task q values lie in [0.5,1]. Replaying with the historical reconstruction gives safety 0.04864458 for Simple and 0.05206170 for Strong. The source safety formula is evaluated directly; recall is not substituted. The solo lower certificates are checked against the existing reported bounds, not independently re-proved in this review.

Reproduction: `PYTHONPATH=src .venv/bin/python scripts/research_note_review.py`. Machine evidence: `results/research_v1/reports/technical_note_claim_audit.json`; witness arrays: `results/research_v1/technical_note_joint_witness.npz`. The script verifies headline counts, the near-tie recognition counts, budget equality, parameter feasibility, agreement with the historical reconstruction and agreement with the saved joint table. No new trajectories, model inference or human observations are generated.

## What remains unresolved

The costs, recognition rates, persistence and cross-prefix evidence assumptions are unmeasured. Nothing establishes that the chosen bounds describe actual operators. Most recognition reversals occur among small nominal differences, and the analytical recall reference produces the same primary classification. This remains an applied evaluation contribution using established mathematics. Cost bounds are conservative and leave 54 of 136 primary-budget pairs unresolved at K=2. Statistical stability diagnostics do not supply task-population coverage. The second corpus shares the task family and has weaker raw-score provenance.

The joint example improves the note's substantive explanation, but does not establish methodological priority, actual human behavior or archival publication quality. Highest-return next step remains independent review of the framework and a decision about which uncertainty sets are operationally useful. Writing a full manuscript or claiming deployment rankings would be premature.

## Verification and preservation

Both pages of the revised PDF are rendered and visually checked; equations have added leading and the document remains exactly two pages. Version 1 PDF, source builder, code bundle and package manifest are retained. No primary estimand, sensitivity parameter set, scientific result table or analysis specification is changed. The current companion bundle is refreshed with the revised note, this review and the claim-audit script; its older full numerical reproduction record is not misrepresented as a fresh independent proof audit.
