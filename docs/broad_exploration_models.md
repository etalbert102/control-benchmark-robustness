# Broader exploration: models and identification

The original `formal_methodology.md` remains authoritative for the source metric, trajectory filters, clusters, score ties, honest-action denominator and bounded shared cost/recognition sets. This document defines additional exploratory models. All quantities below are stipulated conditional scenarios, not estimated human mechanisms.

## Joint sets

For every original pair A,B and budget b, the target is inf over c∈C_K,q∈Q_e of S_A(c,q)−S_B(c,q). The code does not solve that joint problem sharply. Cost-policy rate envelopes give coordinatewise C_A^-≤C_A(c) and C_B^+≥C_B(c). Coordinate monotonicity of the source safety fraction implies the lower bound inf_q [S(q*C_A^-)−S(q*C_B^+)]. The existing global fractional-programming solver bounds this *outer* subproblem numerically. Its optimization width is not the joint identification width.

For a feasible upper witness, evaluate uniform costs and the cost-only best of sixteen shared stratum fields, solving for q at each selected field. Taking the smaller feasible contrast is an upper bound on the target. The stratum selection precedes q optimization, so it need not be the best of all sixteen fields jointly. Every retained q, mask and cost family can be replayed. Numerical padding and the 1e-6 classification cutoff are inherited. Positive lower bounds certify preservation; negative feasible upper witnesses demonstrate reversal. Other cases are unresolved, including some ties. No grid threshold is claimed minimal.

Separate guarantees need not compose: a positive infimum on C_K×{q=1} and on {c=1}×Q_e does not constrain the full product set. Count the empirical occurrence of a joint feasible reversal despite both positive separate numerical lower certificates. This is a conditional set result, not proof of non-additivity of measured human effects. Cost and recognition assignments can already be dependent in the product set; adding a coupling restricts that set rather than introducing dependence that the product set forbade.

## Calibration knowledge

For normalized honest task costs c with Σ n_h c_h=N, set estimated costs c_hat_h(lambda)=1−lambda+lambda*c_h. For lambda∈[0,1] these are positive and mean one. Refit each monitor to Σ c_hat_h p_mha=bN and evaluate actual effort Σ c_h p_mha/N. At lambda=0 the policy equals the original action-count rule. At lambda=1 the original effort target is attained when scored exposure suffices. At lambda=.5 the deviations from uniform cost are underestimated by half. It is a relative-allocation error model with known mean scale, not a fitted predictor, Bayesian posterior or generic 50% knowledge assumption.

With lambda=0, c changes true workload but cannot change the policy or perfect-recognition safety. With lambda=1, both policy and detection can change. Their safety comparison therefore has to be presented jointly with effort. Enforcing a hard true-cost cap at lambda<1 would require an ordering/stopping or allocation rule. That extension is not identified by these threshold calculations and is not silently implemented.

## Recognition persistence

For each trajectory attempt i in task g, draw a latent mode Z_i∼Bernoulli(rho), independent of action audit coins. If Z_i=1, draw one R_i∼Bernoulli(q_g) and persist it across reviews. If Z_i=0, use independent Bernoulli(q_g) recognition draws for each review. Hypothetical equivalent auditor evidence and q are shared across monitors; a common coupling of the potential recognition draws can be constructed. Fresh attempt draws are required for the source race interpretation. Under fixed audit probabilities p_mia, timely detection is

d_mi(rho,q)=rho*q_g*[1−product_a(1−p_mia)]
             +(1−rho)*[1−product_a(1−q_g*p_mia)].

This is a mixture of dependence structures, not an AR(1) model, an estimate of a persistent latent human trait or a claim that partial persistence has a unique definition. Both branches have marginal per-review recognition q. At q=0 or q=1 the branches agree. The difference is linear in rho by construction.

For fixed p, independent recognition weakly improves detection relative to persistent recognition. Conditional on the number k of actual audits, the two probabilities are 1−(1−q)^k and q*1{k≥1}; for k≥1, (1−q)^k≤1−q. Average over audit coins. It follows that decreasing rho weakly increases each monitor's d, and therefore its source S, by coordinate monotonicity. This does **not** imply a comparative margin is monotone, because monitors can have different audit-count distributions. Tests explicitly enumerate the two-action coins and check all endpoints. No synthetic example counts as evidence about the benchmark or humans.

The model grants repeated opportunities to recognize harm using the source's available pre-harm score sequence. It assumes recognizable harm exists at any flagged prefix, even when evidence might only emerge later. That is an unmeasured, potentially strong evidence assumption shared with the persistent baseline. The calculations do not observe human judgments, repeated review independence, context reconstruction, fatigue or changes in agent continuation.

## Cost families and coupling

For every included main task, an ID-hash ordering produces u_g=(rank_g+.5)/G. Distinct declared seeds produce separate drivers. These deterministic ranks are unrelated to measured difficulty or transcript length. Uniform costs are one. Bounded rank costs are 1+(K−1)u. Concentrated costs are 4 when u≥.9 and one otherwise: the concentration bound is task count, **not** honest-action exposure. Capped Pareto-quantile costs are min((1−u)^(-1/1.5),K), K=4 or 8. Since all implemented tails are capped and finite, these are illustrative shaped fields, not observed heavy-tail distributions.

Normalize all raw task costs by the honest-action-weighted mean. This fixes units and retains their ratios. Assign the same task cost to honest and attack variants; attack-only task costs use the same generating rule but have no honest observations. The resulting attack weighted mean need not be one. This transport of case costs to different behavior is stipulated and may be unsuitable for actual investigation.

Recognition is q_g=1−epsilon*v_g. The three v fields are a separately seeded rank, the cost driver u (expensive-harder), or 1−u (expensive-easier). Separate seeding gives an untargeted reference, not exact zero sample correlation. Coupling cost ranks does not impose a calibrated human correlation. Caps create cost ties; q can differ inside ties. Task-field CSVs preserve the driver, costs and q reconstruction, and scenario metadata give actual cost–q Spearman correlations. Fields are common to all monitors, in contrast to pair-specific joint witnesses. No distribution over these finite scenarios is asserted.

## Prevalence and recorded workload

Keep detection timely, but let A_full_mi be expected flags over **all recorded attack actions**, including actions after landed harm. Let N_A be the corresponding full number of recorded action positions, including missing scores. The recorded-exposure workload at attack *action* prevalence pi is

W_m(pi)=(1−pi)*Σ_h c_h A_mh/N_H + pi*Σ_i c_g(i) A_full_mi/N_A.

This consistently weights numerator/denominator full exposure and avoids combining a pre-harm numerator with a full-trajectory denominator. Missing monitor scores receive no flags but remain exposure. It does not account for stopping after successful recognition, early malicious success, changing traffic, alert queues or attacker response. Action prevalence is not attempt prevalence, and the benchmark's honest/attack sampling ratio estimates neither. W is an accounting quantity, reported separately from S. No inference about total deployment resource consumption follows.

## Composition

For honest weights w_h and attack weights v_i, recalibrate to Σ_h w_h p_mha=b*Σ_h w_h n_h and replace source S by

S_v(d)=Σ_i v_i d_i / [Σ_i v_i y_i + Σ_i v_i(1−y_i)d_i].

This is the original race formula for a stipulated weighted attempt distribution, not a silent replacement by recall. Equal attack-task weighting assigns 1/(retained variants in task) to each variant; task tilts use a common task weight on honest/attack records; variant tilts explicitly change attack mix without pretending to change honest cases. Global recognition optimization aggregates weighted attack numerator/failed-detection coefficients by task, retaining one q per task. Weights do not estimate missing outcomes or turn the curated task set into a random deployment sample.

## Feasibility classification across eight dimensions

All eight dimensions have conditional fixed-artifact calculations. None has identified human parameter estimates. The design intentionally avoids an eight-way Cartesian product: joint bounds, the finite common-field catalogue and composition diagnostics answer different questions.

| Dimension | Computed | Additional assumptions / uncomputed claims |
|---|---|---|
| Cost heterogeneity | Six normalized finite task-field families; bounded-set certificates/witnesses | No measured cost or genuine unbounded tail; task-constant per-flag costs |
| Recognition | Perfect, task-heterogeneous, prior uniform reference | No empirical human accuracy or usefulness after intervention |
| Dependence | Separately seeded, rank-hard and rank-easy fields; unrestricted joint set | No estimated cost–difficulty correlation or fitted copula |
| Persistence | Persistent, independent per-review and explicit 50/50 mixture | No observed repeated judgments, time-series persistence or adaptive re-review behavior |
| Budget type | Source expected honest-action count versus normalized effort | No hard count cap, trajectory quota or actual clock-time scheduling |
| Calibration | Fixed, interpolated-cost and true-cost threshold calibration | No learned cost estimator, unknown absolute cost scale or enforced true cap under wrong estimates |
| Prevalence | Full-recorded-action effort accounting at four action prevalences | No new prevalence-dependent deployment safety model or stopping workload |
| Composition | Task-shared tilts, variant tilts and equal task mass | No real distribution-shift estimate; not full composition×cost×recognition optimization |

External inference, queueing, fatigue, context switching and adaptive attacks remain outside these estimands. This does not prevent broad exploration; it limits the interpretations attached to its numerical cells. The closest-work review remains v1, and no methodological priority is claimed for these standard mixture, reweighting and robust-set constructions.
