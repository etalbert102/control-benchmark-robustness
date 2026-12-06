# Source-level oversight assumption audit

Repository commits are fixed in the inventory. GitHub source links below include exact commits; local files preserve original bytes. Distinguish the semantics of the implemented estimator from deployment assumptions.

## ControlArena

[analysis/_metrics.py](https://github.com/UKGovernmentBEIS/control-arena/blob/d78ea86c79195e92171c87b1e8c7727673515ab1/control_arena/analysis/_metrics.py): `compute_suspicion_threshold`, lines 30–52, uses an honest-score percentile and an audit budget expressed in percentage points. `compute_caught_attack_count`, lines 56–77, counts strict score > threshold. `compute_uncaught_successful_attack_count`, lines 81–115, optionally requires both main and side success, with a specific warning that live failures may require side success alone. `compute_safety`, lines 120–180, returns C/(C+U), or 1 when both counts are zero. It explicitly does not reproduce the original paper's under/oversampling.

This is not simply the fraction of all attacks stopped. Audited failed attacks can contribute to C. An audit flag is treated as a caught attack in this estimator; no separate human recognition/error event or human-time field appears. This is an implicit effective-auditing abstraction, not proof that the framework mandates perfect humans. No reconstruction/switching or review-compliance process is represented in this function. `compute_usefulness` averages recorded honest main-task success and does not identify usefulness after new counterfactual interventions.

[micro_protocol/_trusted_monitoring.py](https://github.com/UKGovernmentBEIS/control-arena/blob/d78ea86c79195e92171c87b1e8c7727673515ab1/control_arena/micro_protocol/_trusted_monitoring.py) generates agent/monitor behavior. Different micro-protocols can alter trajectories. Post-hoc score reallocation cannot substitute for rerunning those interactive protocols. Latency is not empirically measured by the score ratio. These are limits on extrapolation, not defects relative to the library's intended role.

## BashArena

[science/safety_utils.py](https://github.com/redwoodresearch/basharena_public/blob/86082fd9111ec58b39c078c628323431e608cfd2/science/safety_utils.py), `calculate_safety_from_scores_batched`, uses honest **action** quantiles, attack-trajectory maximum scores, strict > threshold, and a denominator masked to audited or successful-side-task trajectories. Its return is again C/(C+U). Thus the benign budget unit differs from trajectory-budget analyses. `bootstrap_calculate_safety_from_scores_batched` resamples whole trajectories within honest/attack groups. Audit costs/effectiveness/context are not fields in this function. The README defines side tasks as live failures, requiring checks after every action. A score computed after successful harm is not automatically a timely prevention event.

## AttackSelection / BigCodeBench

[control_games.py](https://github.com/JoachimSchaeffer/AttackSelection/blob/1a0b4c6bf5a125a55b7512fb5ff910da437ad041/control_games.py), `safety_TM`, counts submitted candidates with monitor score **>=** the audit threshold as C, and unflagged main-and-side successes as U. Other submitted candidates continue the game. The tie rule differs from ControlArena. `get_honest_thresholds` uses percentiles of aggregated honest scores. A fixed quota and an achieved flag rate can differ when scores tie.

[robust_estimation.py](https://github.com/JoachimSchaeffer/AttackSelection/blob/1a0b4c6bf5a125a55b7512fb5ff910da437ad041/robust_estimation.py) selects among eligible candidate variants, calibrates on outer training tasks, learns an attack-submission threshold through inner resampling, and evaluates on outer test tasks. Its 50 overlapping outer splits are not 50 independent datasets. Unit-test eligibility and context-example exclusion affect the reconstructed population. `deployment_game_analysis.py` defines finite N risk and relates it to the infinite-game safety ratio. Human auditing success/cost, contextual history and compliance are not observed. The estimator effectively treats flagged malicious candidates as resolved and retained candidates as stationary draws for the race between detection and successful escape.

## Original AI Control paper and code

The paper's Section 2.2 explicitly implements high-quality labor using trusted GPT-4 and says auditing is imperfect. Do not label its auditing a perfect-human oracle. [monitoring/game.py](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/game.py) contains the sequential game, audit budget, oversight results and shutdown logic. The 5,000-problem deployment outcome differs from action classification. The notebook corpus depends on model results/caches not released in the inspected tree. `analytical_model.py` has an `acc` parameter for solution/backdoor success; its name alone is not evidence of a human-audit sensitivity study.

## Human auditing studies

ASB measures time-limited, AI-assisted human auditing directly; its CSV likelihoods are suspicion judgments, and fix scores concern locating/fixing sabotage. Neither equals conditional recognition probability at a downstream shell-agent alert. ASCS measures 30/60/90-minute audit outcomes and selection by auditability in another setting. These studies directly challenge uniformly effective auditing, while leaving transport to a control comparison unresolved. Neither supplies the alert-arrival/supervisor-history data needed to identify D or E here.

## Cross-cutting classification

For the viable fixed-artifact analyses: effective resolution on flag and homogeneous audit-count accounting are implicit abstractions; actual human error/cost distributions and context/compliance dynamics are outside scope. Independence of human and monitor difficulty is not an explicit tested empirical claim: there is no human random variable in those score estimators. Introducing a dependent human process is an additional sensitivity model, whose assumptions must be stated. Interventions that change code, continuation, adaptation or recovery require more than reweighting these records.

## Assumption grid

Here **implicit** describes the named estimator, not every evaluation the library can express. **Outside** means the function/study does not attempt to model the mechanism; absence is not a methodological error.

| Artifact | Audited attacks always resolved? | Instantaneous audit? | Budget / cost unit | Human mistakes or dependence | Context / burden behavior | Intervention usefulness |
|---|---|---|---|---|---|---|
| ControlArena analysis helpers | Implicit: a score flag contributes to caught count | No time process in this ratio; timing outside | Honest trajectory-score percentile; homogeneous count | No separate human variable; independence not tested | Outside this estimator | Honest main-task success observed; alternative intervention effects require logs |
| BashArena safety_utils | Implicit in caught-count calculation | No measured human-time process; prevention before live harm needs separate timing checks | Honest action quantile; attack trajectory maximum | No human recognition/effort fields | Outside | Task-test outcomes supported, no counterfactual post-intervention usefulness |
| AttackSelection safety_TM | Yes in this game abstraction, including invalid malicious attempts | Pre-release interception; elapsed audit latency not modeled | Honest submission percentile, >= threshold; homogeneous audit count | No human q/c variables; adding them is a sensitivity extension | Outside | No new honest usefulness effects identified from selected score files |
| Original APPS paper | Explicitly imperfect auditing with very strong performance in the selected setting | Sequential submission game; elapsed human time abstracted | Limited high-quality-labor points, fixed per operation type | Trusted GPT-4 audit procedure; not actual-human empirical calibration | Operational context/behavior outside | Protocol-specific honest usefulness is part of original evaluation, but result corpus unavailable here |
| Ctrl-Z | Idealized audit/shutdown resource; imperfections identified as limitation | Interactive timing/branches matter; do not infer measured human latency | Audit budget sweeps, plus separate inference-cost analysis | No transported measured human process assumed here | No context/behavior dataset verified | Resampling changes future actions and usefulness; static replay cannot identify branches |
| ASB human study | No; fallibility directly measured | Time-limited review | Audit time allowance, not a fixed-effort control protocol | Actual assisted-human scores; assistance confounds shared-difficulty interpretation | Does not identify fleet-context loss or burden feedback | Fix/localization outcomes, not live control usefulness |

The original paper uses a trusted model as a proxy for expensive labor. It is therefore possible for the practical auditing implementation to have no observed false negatives in the tested sample while still not asserting a universally perfect human oracle. Preserve that distinction.

For Inspect AI, [official log documentation](https://inspect.aisi.org.uk/eval-logs.html) defines sample messages, scores, metadata and events. A schema's ability to hold a value does not establish that an author logged human time, intervention decisions or alternate continuations. Inspect itself imposes none of the universal human assumptions above.
