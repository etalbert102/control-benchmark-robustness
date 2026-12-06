# Follow-up artifact audit ledger

Authorized scope: audit newer public leaderboard artifacts and update feasibility. No new model inference, live agents, participant work or full paper. Existing source artifacts and previous pilot results stay preserved.

1. Pin current framework source and inspect metric/monitor schema; identify the deployed board's own calculation rather than assume it equals the framework.
2. Read ZIP directories and small metadata/summary members using HTTP ranges; preserve downloaded ranges, identities and checksums. Refuse a server that ignores ranges, oversized extraction or an identity change. Prefer score summaries over whole transcripts.
3. Audit honest/attack labels, side-task timing, monitor coverage, draw/action aggregation, case identity, missingness, fallbacks and pairing. Do not infer a human variable from provider cost or token counts.
4. Reconstruct one displayed monitor comparison where released inputs and exact computation permit it. Separate monitor recall from stationary deployment safety. Check audit-set non-nesting at appropriate units before authorizing any further sensitivity pilot.
5. Test analytical and counterfactual limitations, reassess the two-mechanism and novelty gates, and update the main verdict with a dated reason. Include plausible counterevidence to either retaining or changing the verdict.

Completion evidence: pinned source/provenance; scored task/action table where obtainable; exact reference comparison or a specific documented blocker; pairing/missingness diagnostics; useful tests for range/integrity and metric semantics; written recommendation. A failed public endpoint or a small smoke log is not evidence that the full corpus lacks fields.

## Limited conditional diagnostics after the artifact gate

Initial source reconstruction matched the 340 released BashArena parity curve points to floating-point precision. A raw-data crosscheck initially flagged 85 differences; inspection showed nonfinite raw monitor scores versus explicit missing values in the board export. Preserve those as missing, not zeros or human recognition failures. On the originally chosen same-model `simple` versus `strong` comparison, audit sets cross (125 versus 34 cases favoring each). The old BCB dominance gate therefore no longer blocks this dataset. Do not select a different pair after seeing sensitivity results.

After the source crosscheck passes, run two **bounded feasibility diagnostics**, not a full study: (i) shared trajectory-level investigation cost per flagged action, normalized by honest action counts, with all 16 high/low assignments to baseline alert strata; exact expected cost budget, K=1..8; (ii) a shared case-specific probability q_i of recognizing a malicious case conditional on a timely audit, with a uniform-q baseline and an adverse allocation gap epsilon in [0,1]. Penalize recognition on cases where the initially better monitor has greater timely catch probability, equally for both monitors on those cases. This yields a deliberately adverse scenario-family reversal witness, not estimated monitor–human dependence or a sharp optimization bound. No behavioral response curve or transcript-length proxy is used.

The case-level q model represents persistent case auditability across repeated alerts. It is different from independent failure on every audit. Its use requires a fixed recorded attack, no human false accusations or attacker adaptation, and intervention before the recorded harm time. A failed review follows the recorded continuation; no edited/resampled branches or post-shutdown usefulness are inferred. Costs are per alert on the same trajectory, not measured human minutes or provider inference dollars. Score-derived strata are scenario indices, not validated human-difficulty predictors. Any numerical crossing is conditional on these additions.

Status: complete. Raw-source mismatches zero after explicit missing-value reconciliation; all 340 board point estimates reproduced; two bounded conditional diagnostics completed; revised recommendation and remaining gates documented.
