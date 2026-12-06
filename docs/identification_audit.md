# Identification gate (stage 5)

Completed after inspecting the literature, pinned repository schemas, oversight implementations and an independent reconstruction. The population available here is a finite collection of coding tasks and prerecorded candidate outputs. It contains no measured human audit times, recognition events, supervision histories or alert-response histories.

## Classification

Classes: **1** directly computable; **2** identified within explicit additional structural assumptions; **3** bounds under a formally specified feasible set; **4** new simulation/inference required; **5** not credibly identifiable within the present constraints. More than one class can apply to different claims about the same mechanism.

| Mechanism | Class and supported calculation | Assumptions and unsupported inference |
|---|---|---|
| A: imperfect adjudication | 1: existing flag and attack-validity frequencies. 2: stationary-game safety conditional on specified recognition probabilities. 3: the image of an explicitly bounded recognition vector, below. | Audit misses release the recorded output; a valid missed attack causes the same benchmark harm; invalid missed attempts continue. Recognition of malicious intent can stop the game even when that particular attack fails its tests. Human false accusations, changes in later behavior and recovery are excluded. Human accuracy is not estimated. |
| B: heterogeneous effort | 1: count-based selection and flags. 2: exact expected effort calibration over fixed outputs for a specified shared case-cost vector. | A pre-release audit can stop a static code submission; changing its probability does not change that submitted code. Honest-distribution effort is an approximation appropriate to rare attacks, not an exact hard deployment budget. Unknown costs are sensitivity inputs, not token/length proxies. Interactive resampling would be class 4. |
| C: dependence | 1: paired monitor scores and test labels. 2: sensitivity to a shared latent human-recognition vector linked to explicitly defined monitor-evidence strata. 3: formal set-valued results if that vector is constrained as below. | A low score is low evidence from this monitor, not monitor uncertainty, proof of error, attack sophistication, or measured human difficulty. Marginal human effectiveness and its allocation across strata are distinct parameters. Actual monitor–human dependence is not estimable in BCB. ASB pairing provides different-domain outcomes with AI assistance and does not identify a transported dependence coefficient. |
| D: context | 2: algebraic scenario with additional context costs if specified. 5: calibrating context loss, reconstruction, switching or awareness from these artifacts. | No supervisor timelines or concurrent assignments. A transcript-length association cannot separate intrinsic difficulty, context reconstruction and task switching. Exclude from empirical pilot. |
| E: behavior under alert burden | 2: a threshold-specific review-probability parameter; 5: estimating its dependence on workload or extrapolating a feedback policy. | No alert base rates, arrivals, human compliance or threshold-adaptation histories. No response curve is supplied by the data. Exclude from empirical pilot. |

## Counterfactual boundaries

Reweighting outcomes and selecting audits over prerecorded static submissions is supported *conditional on* interception before code execution, no behavioral adaptation, fixed candidate generation, fixed attack selection and the source success-label semantics. It does not identify continuations after deferral, editing, resampling, asynchronous intervention, a newly informed attacker, missed audits of never-observed branches, or consequences of wrongful shutdown for usefulness.

The exact reproduction compares two **attacker policies against one defender**, not two defender protocols. The pilot separately compares two trusted-monitor variants on the **same** recorded random-attacker submissions. That is a narrower fixed-trace illustration, not a reproduction of a new two-protocol experiment. This distinction is a publication gate.

## Formal sensitivity sets and partial identification

For a fixed empirical attack distribution with weights w_i, observed validity v_i, audit probabilities a_pi(c), and potential human recognition probabilities q_i, define:

    d_p(q,c) = sum_i w_i a_pi(c) q_i
    e_p(q,c) = sum_i w_i v_i [1 - a_pi(c) q_i]
    S_p(q,c) = d_p / (d_p + e_p).

If d=e=0, infinite-race safety is undefined without a convention; finite-horizon safety is one because no catastrophe occurs. The source's elementary game function returns NaN for that empty race, and its estimator layer substitutes one. One of the 50 GEPA outer test splits has C=U=0 and receives this source-convention value; the reconstruction preserves it. The pilot rejects a zero denominator rather than silently assigning one.

These formulas follow from mutually exclusive stop / catastrophe / continue events on stationary independent draws, with no harmful honest outputs or human false accusations. They are not estimated deployment-level human safety. At a finite horizon N, no-catastrophe probability is:

    S_N = 1 - e * [1 - (1-d-e)^N] / (d+e).

For a specified nonempty compact feasible set F(theta) of shared vectors (q,c), the **finite-empirical sensitivity region** is exactly

    Gamma(theta) = {(S_1(q,c), S_2(q,c)) : (q,c) in F(theta)}.

For example, q_i in [l,u], mean(q)=qbar and 1/K <= c_i <= K, mean_honest(c)=1 specify a set. The sharp contrast interval is [min_F(S_1-S_2), max_F(S_1-S_2)] when continuous audit policies make the extrema attainable; otherwise use infimum/supremum. The formula defines the region; it does not assert that this audit computes its extrema or that the constraints are empirically calibrated. With q unrestricted, no positive lower bound on safety follows here. Marginal bounds for each monitor cannot be subtracted and called a sharp joint ranking bound.

The pilot instead computes an explicitly finite **scenario family**, with shared costs and a two-stratum q model. Its envelopes are exact for that family/grid only. They are **not** general partial-identification bounds, and a reversal within the family is not an estimated real human effect. Absence of a reversal is not uniform robustness over the larger set F.

## Proxy register

| Intended construct | Actual observable/scenario | Why useful | Failure mode | Conclusion without it |
|---|---|---|---|---|
| Human investigation effort | Shared unknown costs varied over monitor-alert strata | Tests what amount and placement of cost heterogeneity could matter without labeling length as effort | Strata need not predict actual cost; cost not observable at runtime | General resource-identification limitation survives; numerical cost frontier does not transfer |
| Monitor–human co-difficulty | Lower/higher pooled monitor-evidence strata and a latent q gap | Holds mean effectiveness fixed while changing where misses occur | Score is not uncertainty; the pooled ordering may have no human interpretation | Uniform baseline and formal no-human-data result survive; directional co-difficulty conclusion does not |
| Deployment safety | Source stationary detection-versus-catastrophe game | Reproduces the actual published metric | Finite horizon, adaptive attacks, latency, false accusations and recovery change the game | Published-score reconstruction survives; operational risk claim does not |

**Gate:** proceed to formalization and a minimal fixed-trace pilot. Do not infer the target human mechanisms empirically. Full-paper feasibility remains conditional on useful constrained results and adequate novelty.

## Follow-up: verified newer BashArena artifacts

The [completed leaderboard audit](leaderboard_artifact_audit.md) supersedes the original BCB-only availability assessment. Action scores and harm indices are verified for 600 honest/600 attack trajectories and 17 monitors. A/B conditional sensitivities are class 2: fixed traces, invisible reviews unless stopping, no false accusations/adaptation, specified fail-open continuation. The case-auditability model multiplies timely catch probability C_i by a shared persistent recognition q_i; independent per-alert mistakes would instead enter the product over actions and are a different model.

The new cost and recognition reversals are scenario-family witnesses, not sharp identification regions or empirical estimates of human effects. Class 3 would require establishing the feasible set, its link to the observed law and extremal attainable ranking contrasts. D/E remain class 5 for empirical human mechanisms. There are 150 attack task clusters, four side tasks each, and 150 overlapping honest main-task IDs; a cluster/stratified calibration design is needed for any sampling inference. All 569 successful attacks end at the recorded harm action, so these artifacts do not identify later continuations or empirically validate latency robustness.
