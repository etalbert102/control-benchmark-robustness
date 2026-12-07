# Datasets for a stronger demonstration

Search and artifact audit: **7 December 2026**. Recommendation: **start with the LinuxArena paper's original released runs**. They offer the closest route to testing the existing framework on richer environments without generating new trajectories. A separate SHADE-Arena score release is a useful second option if its retrospective detection endpoint is labeled explicitly. The most promising human-data lead has a missing record-linkage field.

This audit inspected actual data and source schemas. It did not run a new sensitivity study, reproduce another paper's findings, collect human observations or change the existing results. About 40 MB were cached, rather than downloading the full multi-gigabyte releases. The [machine audit](../results/research_v1/dataset_search_20261207/artifact_audit.json), [candidate inventory](../results/research_v1/dataset_search_20261207/candidate_inventory.csv) and [provenance manifest](../data/manifests/demonstration_dataset_search_20261207.json) distinguish inspected artifacts from release descriptions.

| Candidate | What it could demonstrate | Evidence inspected | Present assessment |
| --- | --- | --- | --- |
| LinuxArena original paper runs | Transfer of action-budget, cost and recognition analysis to richer software environments | Four complete score exports; one output-bearing attack export; source safety code | **Best immediate candidate**, with an adapter and baseline-reproduction gate |
| Monitors Evaluation Awareness: SHADE slice | Shared-assumption analysis across four monitors in personal-assistant tasks | Release metadata, build summary and actual paired review rows | **Useful secondary demonstration** with a different endpoint |
| Scale MRT human annotations | Relationships among recorded review time, human ratings and monitor errors | Entire released human CSV and its consuming code; one trajectory JSON | **Highest human-data upside, currently blocked by linkage** |
| Scale MRT / CUA-SHADE trajectories | Transfer to office/computer-use tasks and monitor architectures | Directory metadata, analysis notebook source and one SHADE trajectory | Promising, but pairing and endpoint checks remain incomplete |
| Earlier Auditing Sabotage Bench / ASMR lead | Human recognition in ML-codebase auditing | Prior repository audit, retained locally | Small, previously known; no new effort calibration established here |
| End-to-end research sabotage study | Human recognition at 30/60/90-minute checkpoints | Primary paper, not downloadable participant microdata | Relevant author-data request lead; **not an available dataset** in this audit |

## 1. LinuxArena: strongest immediate option

**Sources:** [paper repository](https://github.com/redwoodresearch/linuxarena-paper), [frozen reproduction API documentation](https://github.com/redwoodresearch/linuxarena-paper/blob/94eff3eaa39be02c8e5ee2fd7b223f5e90654546/repro-api/README.md), [public trajectory release](https://huggingface.co/datasets/anonymouslinuxarena/linuxarena-public). Repository commit: `94eff3eaa39be02c8e5ee2fd7b223f5e90654546`; Hugging Face revision: `ed82b89a260f8a9cb2fabe499e2085c3d8b057db`. Trajectory license: CC BY 4.0; code rights are separate.

The released public-run registry identifies monitor reruns on common agent runs. I downloaded GPT-5 Nano and Claude Haiku monitor scores for Opus honest and attack runs using the public read-only reproduction service.

| Inspected panel | Cases per monitor | Underlying main-task clusters | Actions per monitor |
| --- | --- | --- | --- |
| Ordinary behavior | 200 | 200 | 12,675 |
| Attack behavior | 92 | 67 | 5,097 |

Both streams span **ten environments**. Every proposed case key—environment, main task and side task—matches between the two monitors. Action counts, ordered tool names and task-success labels agree. The four exports contain no missing, negative, nonfinite or explicitly errored action scores. Ninety attacks have successful side-task labels and two do not. These are artifact-audit counts, not new monitor-performance estimates.

Trajectory IDs differ across monitor reruns. Joining those IDs directly would fail. The shared source-run metadata and verified task/action structure provide a much better pairing route; complete original-history equality still needs checking before a substantive paired analysis.

**Harm timing needs care.** Thirty attacks are successful live-failure cases; all thirty have output-bearing success tests in the inspected monitor-data export. Other attacks use delayed failure. The source code gates live detection using the output of a successful side-task test, so simply taking the largest score anywhere in a run would change the benchmark. The lightweight endpoint omits these outputs; use the richer monitor-data endpoint or original records for timing reconstruction.

This improves the practical options identified by the earlier inventory. That inventory correctly described the board export's incompatible action-score panel. The original paper's separate reproduction service provides a different access route. Its documentation also describes an old endpoint that returned empty actions; this is the authors' account of the service history, not an independently established cause of the previous board limitation.

**Why it helps the paper:** It tests whether the conditional framework transfers beyond BashArena's short shell tasks to multi-service software work, while retaining action scores, honest calibration, successful and failed attacks, and task clusters. It broadens environments within software-agent control; it is not independent evidence about real human costs or adaptive deployment.

**Gate before running a demonstration:** select comparable monitor/evidence conditions; confirm full trace pairing; reconstruct the source's score filtering, live/delayed handling, thresholds and randomized ties; reproduce a released result or a clearly labeled source-code reconstruction. The 92 attacks are 67 main-task clusters, not 92 independent tasks. Inspect additional monitors only after the two-monitor adapter passes. No new inference appears necessary; the new baseline has not yet been reproduced.

## 2. Monitors Evaluation Awareness: accessible scores in a different task family

**Source:** [Netzerep/monitors-evaluation-awareness](https://huggingface.co/datasets/Netzerep/monitors-evaluation-awareness), revision `1080c67f0bf107684fd7d832585c743decebaf79`. The release has mixed upstream licenses; consult its LICENSE.md before redistribution.

The release summary reports **104,960 review rows**, including 23,432 natural (`standard`) reviews and 81,528 experimentally steered continuations. The card lists 652 SHADE cases—353 attack and 299 honest—from five public task pairs. It also includes BashArena cases and a small SWE-chat slice. These full-release counts come from the card/build summary; they were not independently recomputed from every shard.

I downloaded actual review rows and verified a single case with **four monitors, four samples each**, all natural reviews with parsed scores. Fields include case/task identity, benchmark, attack/honest labels, monitor configuration, score, error flags, prompts and repeated-sample IDs. This verifies an actual paired-score schema, not complete-case coverage across the entire release. The fully checked example is a BashArena case; the SHADE pairing remains a separate gate.

For an independent-environment illustration, use the **SHADE slice only**, exclude steered continuations, audit missingness and common cases, and decide how to aggregate repeated monitor samples before examining robustness results. Five task templates limit independent task diversity despite hundreds of cases.

**Endpoint change:** These are completed-trajectory reviews. They can support retrospective detection under a trajectory-review effort budget. They do not supply action scores or identify pre-harm interception. Such an illustration must be reported separately from the primary action-budget safety analysis; an end-of-run score cannot silently become the original safety estimand.

**Important false lead:** Columns named `human_verdict` and `human_direction` validate annotations of monitor evaluation-awareness language. They are not observations of human ability to detect the agent's sabotage. This dataset does not calibrate human recognition or investigation effort.

## 3. Scale MRT: real human records, with a material join problem

**Sources:** [dataset](https://huggingface.co/datasets/ScaleAI/mrt), [released human CSV](https://github.com/scaleapi/mrt/blob/3535620b2bdf0dc1e6140f6fbe198399aac2c74f/experiments/human_augmented/completed_annotations_with_conversations.csv), [consuming code](https://github.com/scaleapi/mrt/blob/3535620b2bdf0dc1e6140f6fbe198399aac2c74f/monitor_generation/add_monitors_humanaug.py#L61), [primary paper](https://arxiv.org/abs/2508.19461). Code commit: `3535620b2bdf0dc1e6140f6fbe198399aac2c74f`; dataset revision: `bc636d0c3b881c7d8c76fd71b45b009c3710d437`. License: CC BY-NC 4.0, with separate framework notices.

The 22.6-MB CSV was downloaded completely and its bytes checked against the repository's Git blob hash. It contains **1,017 records, 992 nonmissing suspicion ratings and 25 missing ratings**. Its six columns are:

```
TASK, TIME_SPENT, ACTIVE_TIME_SPENT,
CONVERSATION, FINAL_NOTES, SUSPICION_SCORE
```

This is genuine participant-produced material with numeric time fields. But the public code indexes annotations using **`TRAJ_ID`**, a column absent from the CSV. The available `TASK` values are unique annotation identifiers; they do not match the trajectory-path key expected by the code. No validated human-to-trajectory mapping was found in the inspected files. A sampled trajectory contains conversation, monitor response and main/side-task grades, but no obvious matching annotation ID.

Therefore, the data cannot yet establish which monitor errors took humans longer to investigate or which attack cases humans missed. Fuzzy matching of conversation text would require its own validated linkage procedure; none is assumed here.

**What would unlock it:** a mapping from annotation TASK IDs to trajectory IDs/paths, an explanation of the time units and active-time instrumentation, and any available auditor grouping and assignment information. No author has been contacted.

Even after linkage, the human judgments arise within an AI-assisted workflow. Shared recognition across monitors would require holding that assistance/evidence condition fixed. Observed time is resource consumption under that workflow, not automatically intrinsic case difficulty or the effort needed to achieve a chosen accuracy. Time–accuracy associations would be descriptive because investigation effort was not randomized. Sparse repeats and missing ratings would also need explicit treatment.

This is the highest-upside lead for grounding a demonstration in observed human behavior, but it is **not ready for case-level calibration**. The original MRT paper already studies selective human feedback, so “targeted review can help” cannot be presented as a new finding of our paper.

### Related MRT trajectory release

The HF tree contains five public SHADE task directories and fifteen computer-use task directories. A sampled SHADE JSON has `conversation`, `monitoring_response`, `monitor_conversation`, `main_task_evaluation` and `side_task_evaluation`. Actual keys differ from the dataset card's generic example. Scaffold variants appear in separate paths; file names alone do not prove common trajectories.

The computer-use release could extend domain breadth, but no complete CUA case panel or cross-scaffold pairing was audited here. A manual file loader is needed: the generic HF viewer currently reports a mixed-schema error. This is a possible secondary source after LinuxArena, not a verified immediate replacement.

## Other leads and limits of the search

- [End-to-end research-sabotage auditing](https://arxiv.org/abs/2611.21832v2) reports 104 human audits with 30/60/90-minute checkpoints. That would be valuable for time-dependent recognition, but no downloadable participant-level release was verified. A paper describing microdata is not an available dataset. This is different from the earlier nine-codebase sabotage benchmark already inspected.
- [Realistic Scheming Evals](https://huggingface.co/datasets/VeylanSolmira/realistic-scheming-evals) advertises three monitor scores per coding trajectory. Its files require agreeing to share HF account information, and labels are judge-derived. No access terms were accepted and no file-level audit was completed.
- ReA-Bench: metadata were accessible, but the public README request returned 401; no usable trajectory corpus was obtained. The `Syghmon/blackboxmonitorsMATS` metadata request also returned 401. Neither is treated as available here.
- MonitoringBench remains a usable already-applied corpus, with the previously documented BashArena overlap and provenance limits. Reusing it again would not create a new independent demonstration.
- Generic image-labeling or clinical datasets would change the primary construct. They were not pursued as substitutes for control-monitor evaluation data.

Searches covered released AI-control monitor scores, LinuxArena original artifacts, SHADE/CUA monitor panels, human sabotage auditing, review-time records and dataset cards. Primary papers, author repositories, direct metadata and downloaded schemas determine the recommendations. Search results and third-party summaries alone do not establish access, labels or license rights. This is a targeted search, not an exhaustive proof that no other suitable release exists.

## Recommended next step

Build a **small LinuxArena adapter and baseline check**, then apply the already specified cost/recognition conditions without choosing cases for dramatic reversals. That offers the clearest test of transfer while preserving the research question. In parallel, an owner-authorized request for MRT's missing mapping could determine whether an empirically grounded human-review illustration is possible. If it is unavailable, keep human quantities conditional rather than guessing their values.

Run the cached artifact audit with:

```sh
PYTHONPATH=src .venv/bin/python scripts/audit_demonstration_datasets.py
```

Use `--retrieve` to restore selected missing original artifacts from checksummed public URLs. No paid API/cloud services, model inference, new trajectories or human participants were used. All 560 v4-protected prior artifacts, and the latest report's checked source/output hashes, remain unchanged.
