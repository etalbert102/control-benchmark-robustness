# Prespecified sensitivity calculations (stages 6–7)

Written before sensitivity implementation. Stage 4 reproduced the released 0.985 versus 0.587 comparison to three decimals. The following calculations test whether a narrower framework paper is plausible, not whether operational human effects have been measured.

## Estimands and data

Reproduction: mean across the published 50 outer task splits of C/(C+U), where C counts every submitted and flagged malicious candidate, including candidates failing main/side tests; U counts unflagged candidates passing both tests. The split mean is not a pooled-count ratio. Attacker submission thresholds are trained by 100 inner task splits. No claim that the 50 overlapping outer splits are independent.

Pilot: the stationary-game safety functional from identification_audit.md on the **full finite 438-task corpus**, comparing Nano and Gemini monitors against identical random candidate submissions (386 eligible task outputs; remaining tasks never submit an attack). Calibration uses the full empirical honest distribution. This is descriptive in-sample calibration, separately labeled from the published split-based result. Full-corpus illustration is chosen to keep a feasibility pilot small and to expose tail-sample limitations rather than use split variation as precision.

Human audit decisions, effort and costs are unobserved. Main/side labels define benchmark validity; they are not independent verification of all semantic harms. Source artifacts, candidate eligibility, score aggregation and task IDs are reused unchanged.

## A: uniform recognition baseline

Let V count flagged valid attacks. Under shared recognition q and fail-open misses,

    S_p(q) = q C_p / [q C_p + U_p + (1-q) V_p].

Sensitivity q in [0.05,1] is a mathematical range, not a credible human-accuracy interval. Both monitors share q on the same case. The meaning of q includes recognition of malicious intent on an invalid attempted attack; an alternative successful-attack-only adjudicator requires separate q_valid and q_invalid. This alternative is a material threat, not a validated effect.

## B: shared heterogeneous costs under equal expected effort

At the source 0.5% full-corpus thresholds, partition honest tasks by the pair of alert indicators (neither, Nano-only, Gemini-only, both). For each binary assignment z to these four strata and ratio K>=1, set raw c_i=K in the selected strata and 1 elsewhere, then normalize so mean_honest(c)=1. Costs are shared across monitors on identical honest tasks. The maximum/minimum cost ratio is at most K. Complementary assignments are included; the analysis does not only choose costs unfavorable to a preferred monitor.

For a budget b=0.005 baseline-case effort units per honest task, audit in descending monitor-score order and randomize within a tied boundary score to satisfy E_honest[c a]=b exactly. This is an **expected** workload constraint, not a hard queue budget. Tie randomization is independent of latent harm/recognition/cost within the score group. It changes the source's >= percentile rule; therefore first compare the source rule to the exact-effort K=1 baseline, then attribute further changes only to K. No oracle ranking by human effort is used; calibration presumes the scenario's cost distribution is available.

Report S_G-S_N over all 16 assignments for K in a deterministic log grid from 1 to 16. The family is deliberately small; its envelope is not a sharp bound over every admissible task-cost vector. First grid crossing is a resolution-limited witness, not an exact minimum across arbitrary costs. Rescale tests must leave probabilities unchanged when costs and budgets use the same units. Uniform cost growth without budget growth is merely a scalar budget change and is not a contribution.

## C: recognition allocation at fixed marginal performance

On the shared attack candidates, compute each monitor's empirical honest-score CDF at its attack score, then average the two percentile ranks. Define h_i=1 strictly below the pooled median, preserving ties, and let p=mean(h). The lower-evidence group can be much smaller than half when many attack scores exceed all honest scores. This is an observed monitor-evidence stratum, not a measured human difficulty category.

    q_i = qbar - delta (h_i-p).

Thus E(q)=qbar; q_high - q_low = delta. Positive delta represents a hypothesized human disadvantage on low-monitor-evidence cases; negative delta represents complementarity. Feasibility requires every q_i in [0,1]. Examine both signs across the feasible (qbar,delta) grid. Retain exact-effort K=1 audit policies so costs do not confound this slice. Report the boundary S_G=S_N only if a crossing exists; otherwise report a no-crossing region. A third-panel (K,q) calculation illustrates interaction and is explicitly conditional on the selected cost scenario.

## Uncertainty

Finite-corpus values have no sampling interval for the finite-corpus estimand. For exploratory task-population generalization, paired bootstrap whole task IDs, including their honest scores, selected candidate, labels and both monitor scores. Recalibrate the exact-effort thresholds for each bootstrap replicate. Hold candidate generation, score replicates and stratum definitions fixed. Use seed 20261206 and 400 resamples for a pointwise percentile interval at K=1 and q=1. This omits uncertainty in candidate generation, monitor calls, attack adaptation and stratum selection; it is not a confidence band for a breakdown frontier. Never bootstrap overlapping source splits as independent observations. Human sensitivity ranges receive no probabilistic weights and no confidence interpretation.

## Mathematical triviality gate

1. If every submitted attack is valid, V_p=C_p. Then S_p(q)=q C_p/(C_p+U_p)=q S_p(1); common q>0 preserves rankings. Plotting that scaling alone is trivial.
2. In the actual source metric invalid attempted attacks can trigger detection. For two protocols, the sign of S_1(q)-S_2(q), q>0, is the sign of

       C_1 U_2 - C_2 U_1 + (1-q)(C_1 V_2 - C_2 V_1).

   It is affine in q. A common-q crossing is possible only when its endpoint signs differ (or an endpoint is a tie). Derive this condition before claiming a nontrivial result. The mechanism is the mixture of valid and invalid attempts, not measured human behavior.
3. For fixed nonnegative q_i shared across cases, if a_1i>=a_2i for every attack, then d_1>=d_2 and e_1<=e_2, so S_1>=S_2 whenever denominators are positive. Human co-difficulty cannot reverse pointwise audit dominance. Test whether the monitors actually satisfy this sufficient condition.
4. Identical cost multiplication with matched budget multiplication leaves selection invariant. Normalizing mean cost removes the trivial global scale effect.
5. Unrestricted protocol-specific costs/failures can manufacture a reversal. Shared case parameters, bounded K, fixed mean(q) and both favorable/unfavorable assignments constrain that maneuver, but those constraints are scenarios rather than human measurements.
6. As K grows a finite family may cross or remain invariant. A crossing at an enormous/unjustified K does not establish practical fragility. A crossing due only to changing the tie rule is a calibration artifact.

**Pilot gate:** a reusable scored dataset, a matched published statistic and nontrivial conditional calculations exist. A small pilot is authorized. A claim that two operational mechanisms are empirically estimated is rejected. The ultimate verdict must reflect that gap.
