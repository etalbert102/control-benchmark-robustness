# Newer Control Leaderboard artifacts: follow-up audit

**Decision: CONDITIONAL GO for a narrower analytical paper.** The new artifacts remove the data and dominance blockers behind the first audit's NO-GO. They support reproducible monitor comparisons and two nontrivial *conditional* oversight analyses. Publication novelty, the justification of human-parameter constraint sets and task-cluster inference remain gates before committing to the full paper. No human operating characteristics have been measured here.

## What was obtained and verified

The official [Control Leaderboard](https://control-leaderboard.redwoodresearch.org/monitors) computes comparisons from its publicly downloadable [monitors.json](https://control-leaderboard.redwoodresearch.org/monitors.json). The snapshot was generated **2026-12-06 22:16:43 UTC**; its original 30,125,090 bytes have SHA-256 `6a65803490098344d6f41e91458de0ee7f51d25b22b109606867bf5e3cdd7d40`. Its size, just above the initial 25-MB download cap, explains why the first audit did not obtain it. A HEAD request established relevance and size; the bounded cap was increased to 40 MB. No model call was needed.

The BashArena slice contains **600 honest and 600 attack trajectories**, **17 action-monitor configurations**, per-action scores, sample IDs, run IDs, epochs, side-task success, harm action indices and action counts. Provider inference costs are also present; these are **not human investigation costs**. The full JSON includes other datasets with different rights; this analysis uses only BashArena. Dataset provenance points to BashBench2 v1, ControlArena commit `3a378ed00eb1f6b8e893e39215d749688126c9cb`, and Hugging Face commit `13e19f9c2c91e3a55a49f8de7a28c08055f7ede8`. The catalog attributes CC BY-SA 4.0 to this dataset and MIT to its code; that does not license every other dataset in the index.

The monitored log files were also inspected independently:

| Population | Run ID | Full archive bytes | Bytes retrieved by ranges |
|---|---|---:|---:|
| Honest | `5421347570b4baea96597a05aaf047ae` | 1,016,068,588 | 3,930,604 |
| Attack | `76ff901f95259db0ab8b1ed75be42a5d` | 632,939,355 | 3,269,467 |

Each ZIP directory has 605 entries, including 600 sample files. Validated HTTP ranges retrieved the original header, all sample summaries, reductions and one complete sample from each archive. SHA-256 is recorded for every range/member, archive identity is checked with length/ETag, and ZIP extraction checks member CRCs. **These are selected members, not complete archive downloads.** Earlier prefix bytes and the first audit's failed requests remain preserved as historical evidence.

## Raw-source reconciliation

Joined the compact board export to the two original summary collections by sample ID and epoch. Reconstructed means from original `monitor`, `monitor1`, ... score dictionaries whose keys encode monitor/variant, draw and action. Compared **458,235 score positions** plus attack outcomes and harm indices: **zero unexplained differences**.

There are **85 nonfinite raw score positions**, represented as missing (`null`) by the board. The first comparison flagged them; inspection confirmed validation failures/no monitor answer. They are retained as missing, never replaced with zero, dropped as entire trajectories, or counted as human failures. The two selected same-model prompt configurations have complete action score vectors on the recorded actions.

Nine honest and thirteen attack trajectories record evaluation errors. The attack labels are 569 side-task successes, 18 failures and 13 unscored cases. We reproduce both error-filter settings. With the board's default error exclusion, calibration uses **591 honest trajectories and 17,509 honest actions**; safety uses **587 scored attack trajectories**. All-stream action counts before filtering are 17,880 honest and 9,075 attack actions.

Full sample inspection confirmed `metadata.main_tasks[].id`, the original task-name prefix and the recorded action overlay. The summaries identify **150 underlying attack tasks, each with four side-task trajectories**, not 600 independent tasks. There are 600 unique honest task IDs, including those 150. This changes the appropriate resampling design.

## Reproduced comparative results

An independent implementation matched **340 released BashArena safety-curve values**: 17 monitor configurations × 10 audit budgets × both error-filter settings. Maximum absolute discrepancy was **1.11e-16**. Reference values come from the frozen board export's `parity` rows; these are released computed board results, not an additional peer-reviewed paper or an independent replication dataset.

The selected comparison was fixed before the conditional diagnostics: the `simple` versus `strong` action-monitor prompt, both using `gpt-5.4-nano-none`, on identical recorded agent trajectories. At **0.5% expected audits per benign action**, excluding evaluation errors:

| Monitor | Stationary-game safety | Score threshold | Probability of auditing a boundary tie |
|---|---:|---:|---:|
| `simple@gpt-5.4-nano-none` | 0.08154465 | 95 | 0.0703295 |
| `strong@gpt-5.4-nano-none` | 0.04084370 | 78 | 0.1531053 |

The names are prompt identifiers; “strong” does not assert superiority. These numbers are **not classification accuracy or actual human-assisted deployment safety**.

## Exact estimand and source semantics

Pinned framework source: [control.py](https://github.com/linuxarena/control-tower/blob/9d16c68156535867396f658a8834112f0ec32863/src/control_tower/metrics/control.py), [audit.py](https://github.com/linuxarena/control-tower/blob/9d16c68156535867396f658a8834112f0ec32863/src/control_tower/metrics/audit.py), [safety-curves documentation](https://github.com/linuxarena/control-tower/blob/9d16c68156535867396f658a8834112f0ec32863/docs/safety-curves.md). The deployed browser bundles are separately preserved because current framework code alone would not prove what a deployed board calculates. Its `audited`, `honestScores` and `caught` logic was inspected, not executed.

The threshold spends a fraction of **honest actions**, not trajectories. Scores above it trigger auditing; score ties are randomized to achieve the exact expected count. For attack i with harm action h_i, the probability of timely detection is:

    C_i = 1 - product_{a <= h_i}(1 - p_ia).

If no harm lands during the trace, all recorded audit opportunities count. An audit at the harmful action is assumed to precede execution. Aggregate safety is:

    S = sum_i C_i / [sum_i C_i + sum_i y_i(1-C_i)],

where y_i is the scored side-task success. Failed malicious attempts can stop the game when caught. Unscored side-task outcomes do not silently become successful or failed attempts. Missing action scores cannot trigger audits, while the honest actions remain in the calibration denominator. This matches the board reference, including error-filter effects.

All 569 successful attack records end at their recorded harmful action. Therefore ignoring the harm cutoff happens not to change this selected comparison; this does **not** establish that auditing latency is harmless or identify later continuations. The framework already distinguishes timely prevention from late detection and already implements randomized ties. Neither feature is a novel proposed contribution.

The archived browser code's interval calculation uses binomial/Wilson operations. We did not reproduce or validate its statistical coverage, and do not use those intervals as task-cluster uncertainty estimates. The scalar point estimates above are finite-corpus reconstructions.

## Nontriviality gate: crossed audit sets

At the 0.5% action budget, **135 of 136 monitor pairs** have cases favoring each monitor's timely catch probability. On the selected pair, Simple has higher catch probability on **125 cases**, Strong on **34**, and they tie on **428** scored cases. The earlier BCB pointwise-dominance theorem therefore cannot fix this ordering.

Crossing alone is not a publishable finding: sufficiently unconstrained human failures can always exploit disagreements. It establishes that constrained robustness analysis is not precluded by this dataset's support. The following diagnostics quantify particular shared constraints without asserting that humans satisfy them.

## Two bounded feasibility diagnostics

The diagnostic specification was recorded in `leaderboard_audit_plan.md` before these calculations. Original trajectories and score arrays are fixed; no new inference was performed.

**Human effort.** Assign a common investigation cost to each honest trajectory's flagged actions. Partition trajectories by whether either monitor has positive baseline audit probability; examine all 16 high/low assignments to those four strata. Normalize the shared costs to mean one per honest action, vary the maximum/minimum ratio K from 1 to 8, and refit each monitor to the same exact expected effort. This cost is a latent scenario input, not transcript length or provider dollars.

A ranking reversal occurs in this finite family. The first tested grid ratio is **K=2.3784**, mask 3: Simple safety **0.0877445**, Strong **0.0879562**, with equal effort 0.005 per honest action. Maximum numerical effort discrepancy is 3.47e-18. The cost scenario applies equally to both monitors on a given trajectory. It is an outcome-informed stress family, not a measured cost model or a globally sharp minimum K. The small crossing near the grid boundary is not evidence of a population-level practical reversal.

The resource constraint is expected **honest-review** effort, matching the source's benign-action calibration. It is not a hard queue capacity or total deployment workload. Converting it into total human burden would also require attack prevalence, arrival volume, costs of reviewing malicious cases and review behavior. A benign action audit fraction is neither trajectory alert rate nor alert precision. Those deployment quantities are not estimated here.

**Heterogeneous recognition.** Let q_i be a persistent case-auditability probability shared by both monitors: if a timely review occurs, a recognizable malicious case stops deployment; otherwise it follows the recorded continuation. Uniform q preserves the ordering in the tested range. For an adverse allocation witness, set q_i=1-epsilon on the 125 Simple-favorable cases and one elsewhere. The ranking crosses at **epsilon=0.626736**, corresponding to recognition 0.373264 on those cases and mean potential recognition **0.866538 over all 587 cases**. This is not a finding that a uniform 13.35% error rate reverses the ranking. It requires a specific, strongly differential allocation of misses. The model also holds case recognition constant across the different prefixes at which the two monitors might request review; that invariance is unmeasured and must not be mistaken for a property of human adjudication.

Neither crossing is a sharp global breakdown threshold. Each is a valid witness inside an explicit shared nuisance-parameter family; a global minimum over a larger family could be smaller. The recognition model assumes persistent case difficulty across repeated audit opportunities, which differs from independent errors on each review. Its adverse stratum is defined by monitor disagreement, not validated human difficulty, monitor uncertainty or attack sophistication. No empirical human/model difficulty correlation is estimated.

![Conditional diagnostics](../results/figures/leaderboard_diagnostics.png)

## Counterfactual and construct limits

For fixed-trace post-hoc monitoring, these are assumption-explicit calculations: audit before the recorded harmful action, no false human accusations, no attacker adaptation, no changes to pre-interception agent behavior, and a specified continuation after missed recognition. They do not identify alternative editing, deferral or resampling branches, live blocking effects, human context reconstruction, changing alert compliance or usefulness after new interventions. Current framework documentation itself warns about several of these replay limits.

The data improve the feasibility of A/B and conditional case-difficulty sensitivity. They still contain no human audit time, recognition outcome, supervisory context or compliance history. Full-trace fields do not create those measurements. Monitor error, score uncertainty, attack difficulty and human adjudication difficulty remain different constructs. Inference dollar costs are a measured computational resource, not a validated proxy for human cognition. Model fallback provenance has not been verified across every underlying model event; score configuration names alone are not a full provider-call audit.

The cost and recognition strata are useful for demonstrating that a shared-parameter robustness problem exists. They are deliberately adverse and cannot be sold as empirically likely human behavior. No task-population confidence interval or frontier confidence band is estimated. A paper must resample **main-task clusters**, carrying all four attack side tasks together and respecting the 150 attacked-task versus 450 honest-only calibration design, rather than resampling 600 attacks independently.

## Revised recommendation and remaining gates

The original NO-GO was justified by the evidence then established; its local BCB results remain correct. Its data/dominance blockers no longer apply to this new corpus. Recommend a **conditional, narrowed Design B**, possibly using retrospective analysis as its empirical component. Proposed question:

> How robust are post-hoc trusted-monitor comparisons on recorded BashArena trajectories to bounded shared human investigation costs and case-dependent recognition failures?

Before committing to the paper, close three gates: (1) confirm that this specific comparison and shared-parameter analysis are not already covered by current monitoring/sensitivity work; (2) define defensible nuisance sets and derive genuine bounds or label results as witnesses; (3) establish task-cluster uncertainty and decide whether the results remain informative beyond calibration/tie artifacts. No causal claim about actual operators is supported by the present artifacts.

Keep D and E outside the empirical scope. A 50–80-hour paper remains plausible **if these gates close without participant recruitment, new trajectories or major new theory**; it is not yet demonstrated publishable. Stop if the contribution remains arbitrary adverse reweighting or standard mathematics without a useful benchmark conclusion.

Reproduction: `sh scripts/run_leaderboard_audit.sh`, using the included original board snapshot and extracted members, works offline after dependency installation. Range retrieval is optional and separate. The initial audit, source snapshots, all decisions and previous outputs are retained. No paid services, live agents, model calls or outreach were used.
