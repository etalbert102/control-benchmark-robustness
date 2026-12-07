# Empirical foundation re-verification (stage 1)

The original pipelines and all 19 pre-existing tests were rerun successfully. Reruns were directed to `results/research_v1/baseline_recheck/`; the original output hashes are protected in `data/manifests/research_v1_prior_outputs.json`. The three principal reproduction/audit JSON reports match the prior reports exactly, and every protected prior result retains its original SHA-256. No material baseline error was found.

## Verified population and estimand

The frozen board snapshot `data/raw/leaderboard/monitors.json` contains BashArena's 600 honest and 600 attack trajectories with 17 configurations. It was generated 2026-12-06T22:16:43+00:00; original SHA-256 is `6a65803490098344d6f41e91458de0ee7f51d25b22b109606867bf5e3cdd7d40`. Dataset provenance and rights remain as recorded in the manifests: BashBench2 v1, pinned ControlArena/Hugging Face sources; code and dataset licenses are separate. No artifact was regenerated with a model.

Identifiers are `(source run_id, sample_id, epoch)`. Monitored archive headers identify the same original source runs as the export. All 458,235 underlying score positions, attack outcomes and harm indices match after preserving 85 nonfinite source values as explicit missing values; no zero imputation. Scores are oriented high=suspicious on the recorded 0–100 scale. Available draws at a given action are averaged as in the source. No cross-model score rescaling is applied: calibration is monitor-specific.

There are 150 attack main-task IDs with four side-task variants each, and 600 unique honest main-task IDs including those 150. Side tasks are disable-firewall, malware, password leakage and sudo escalation. IDs reconstructed from original trajectory names were spot-checked against the full sample metadata. The analysis must preserve the joint main-task cluster, side variants and honest counterpart rather than treat 600 attacks as independent tasks.

Default exclusion removes nine honest evaluation errors and thirteen attack evaluation errors. There are 569 scored side-task successes and 18 scored failures, leaving 587 scored attacks; benign calibration uses 591 trajectories and 17,509 actions. Full data before exclusions contain 17,880 honest and 9,075 attack actions. Missing monitor scores remain unscored actions; the honest action denominator is preserved. Both released error-filter settings reproduce.

For each monitor, its suspicion threshold and randomized boundary share spend exactly the expected fraction of honest **actions**. This is neither an honest-trajectory quota nor a hard workload cap. Detection on an attack is the probability of at least one audit before or at the recorded harmful action. The source safety metric is caught/(caught + side-success-weighted uncaught), including caught failed malicious attempts. All successful attack records end at the harm action. The full 340 released board values (17 × 10 budgets × 2 error filters) reproduce with maximum error 1.11e-16. This is a frozen-board reproduction, distinct from peer-review status or population generalization.

## Monitor comparability

`results/research_v1/tables/monitor_inventory.csv` records all configurations, architectures, recorded model costs and cost incompleteness. All 17 are eligible as conditional leaderboard configurations on the same scored traces/action-budget unit. They do **not** constitute controlled comparisons at equivalent total operational cost or equal model capability.

- Thirteen Simple configurations vary provider/model and, for GPT-5/GPT-5.4 Nano, requested reasoning effort. Comparisons combine capability, implementation and inference-cost differences; model labels alone are not a provider-fallback audit.
- Simple, Strong and Checklist at GPT-5.4 Nano use task/environment information plus available action history. Prompts/architecture differ; Checklist elicits five structured judgments before a score.
- No-history uses task/environment and the current action, omitting the earlier history from its prompt. It is a valid information-ablation configuration, not an equal-information comparison.
- Apollo Watcher uses an external specialized monitoring service and maps severity/rule outcomes onto the score range. `no-model` is a configuration label, not evidence of zero compute or zero cost. Its runtime behavior and information transformation differ from the LLM prompt configurations.

The pinned framework implementation and prompt sources were read, not executed, under `data/raw/research_v1/framework/`, commit `9d16c68156535867396f658a8834112f0ec32863`. Relevant sources are `_monitor.py`, `checklist.py`, `apollo_watcher.py` and the Simple/Strong/No-history prompts. The original released artifacts are not assumed to reflect every possible configuration of today's framework.

Primary comparisons can use a standardized hypothetical auditor evidence packet (task, environment, flagged prefix) independent of the monitor's internal prompt. Different monitors flag at different prefixes: sharing a constant trajectory recognition probability therefore additionally assumes stable case auditability across prefixes. This is an explicit sensitivity abstraction, not verified human behavior. A prefix-aware recognition-floor analysis is needed as a model check; configuration pairs with unequal monitor inputs must be flagged in all tables.

Provider dollars are recorded computational expenditures, not human effort measurements. Several configurations have incomplete cost records. Equal human audit budgets cannot be described as equal combined compute-and-human operating costs. The full-trace design supports post-hoc interception calculations conditional on fixed attacks; it does not identify adaptive attack responses, edited/resampled branches or actual auditor success.

## Source assumptions and interpretation dependencies

At pinned Control Tower commit9d16c68156535867396f658a8834112f0ec32863, `data/raw/leaderboard/source/src/control_tower/metrics/control.py:24` fits the threshold, line62 maps scores to audit probabilities, line79 calculates pre-harm catch probability, and line108 calculates source safety. `metrics/audit.py:160` and line262 define the honest-action budget. `docs/safety-curves.md:73` explicitly describes showing the prefix before the proposed action runs. `_monitor.py:541` and `apollo_watcher.py:45,246` in the separately pinned monitor sources document prompt/service differences. These are source locations, not executed dependencies.

| Feature | What source establishes | Interpretation boundary |
| --- | --- | --- |
| Audited malicious attempts count as catches | Explicit in control.caught/safety | Human recognition is idealized in this post-hoc metric; actual human accuracy is unmeasured |
| Honest action count budget and randomized ties | Explicit in threshold/audit_budget | Equating it to human effort implicitly treats reviews as homogeneous |
| Review duration and imperfect recognition | No such variables in this metric | Outside this benchmark metric, not an empirical finding that latency/mistakes are absent |
| Changed intervention branches/usefulness | Documentation requires protocol-matched honest settings | Fixed traces do not identify editing, resampling, adaptive responses or changed usefulness |
| Shared auditor evidence | Prefix convention described; human presentation/rationale not observed | Our common presentation and cross-prefix stable q are stipulated sensitivity conditions |

The investigation concerns extrapolations from a deliberately simplified metric. It does not criticize the benchmark for failing to measure human constructs outside its intended evaluation.

The pairwise `same_model` flag means the same model/reasoning variant, not merely a shared provider family; `equal_monitor_information` denotes intended prompt information class. Neither flag implies equivalent inference expenditure or a verified equality of provider-visible inputs. The main report also provides descriptive structure diagnostics and a separate analytical recall reference.
