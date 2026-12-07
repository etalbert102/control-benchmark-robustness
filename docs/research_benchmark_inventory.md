# Research-phase benchmark inventory and second-corpus selection

The primary corpus was selected before the formal study from actual accessible score artifacts. Stage12 separately screened all nine other settings in the frozen public board using the committed alphabetical schema rule. `results/research_v1/tables/external_inventory.csv` records every setting, actual complete-case sizes, eligible **non-null action-score** monitor counts, source URL, version and license metadata. A nonempty action array filled with nulls is not evidence of action-monitor data.

| Corpus | Reusable artifacts actually inspected | Primary compatibility and limitation |
| --- | --- | --- |
| BashArena |600+600 exported traces,17 action monitors; original monitor headers/summaries, selected complete samples; pinned task/code sources | Primary:340 parity values and 458235 raw scores verified;150 attack tasks. Dataset CC BY-SA4.0; ControlArena code MIT |
| MonitoringBench |550 honest,2644 attack exported traces; six action rescores; original source summaries and one complete sample; pinned2.92-MB master.parquet and both cards | Selected second corpus:545 honest after errors,2644 attacks,116 honest/136 attack tasks.120 parity values reproduce. Monitor logs404; no raw rescore reconciliation. Data/honest release CC BY4.0 |
| LaStraj |36 honest/17 attack complete cases | Too small for the committed external criterion; not judged unusable for every other question |
| LinuxArena attacks |265 honest/515 attack complete cases and trajectory scores | No compatible action-score monitor panel; some source code has no license. Do not extrapolate release access into general redistribution permission |
| LinuxArena paper / strategies |200 honest/92 or50 attack complete cases | Insufficient attack size and incompatible action panel under the committed rule |
| SHADE-Arena |374 honest/308 attack complete cases and trajectory rescores | Action-score array placeholders do not provide the required action panel |
| ResearchArena |84 honest/273 attack complete cases | Fewer than 100 honest cases / fewer than 3 eligible action monitors |
| SWE-Chat |967 honest/94 attack complete cases | Below the attack-count threshold; no substitute for the declared external choice |
| SLEIGHT |37 honest / no scored attack outcomes satisfying this source interface | Cannot apply this source safety formula without changing label requirements |

Other artifacts from the feasibility inventory remain relevant but are not a new independent comparison: AttackSelection/BigCodeBench primarily compares attacker policies, original APPS control logs are incomplete for this interface, and human sabotage audit studies lack matching control-monitor score panels. These exclusions concern this fixed action-budget/source-game analysis, not the scientific value of those benchmarks.

MonitoringBench attack metadata revision6c72cf19883376b921a94a0dd17dc8ab6b25e52f and Palaestra honest revision71ad7d24f98cddca977c379223c4021a24a5aac4 are preserved in source cards/catalog; original members and byte ranges have their own checksums. The board's current scores differ from the original MonitoringBench paper panel. Do not describe120 reconstructed board values as reproduction of that paper's original monitor findings.

Source task identity:2643 attack records exactly match unchanged input strings with source main-task IDs from the primary or external honest summaries; the one unmatched record's complete source sample supplies main_tasks.id. All 136 task frequencies equal the independent master.parquet. Honest release IDs establish116 calibration tasks; aggregation shares costs across repeated honest traces. There are 26 attacked-task and 125 included honest-task overlaps with the primary corpus. No independent-domain or blinded-confirmatory claim follows.

The interface requires per-action scores/missingness, honest action counts, attack success, pre-harm index, paired monitor identities and task groups. `research_v1.core.Monitor`, `group_honest`, `recognition.solve` and the external script provide a reproducible path without a changed primary estimand. If all source attacks succeed, source safety algebraically reduces to catch rate; the code verifies that special case rather than silently using a different metric.
