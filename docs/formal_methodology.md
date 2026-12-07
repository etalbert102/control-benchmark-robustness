# Formal methodology: shared human-oversight sensitivity

Version 1, post-feasibility, 6 December 2026. This adapts established robust comparison, linear-fractional programming and breakdown analysis (literature/research_v1/novelty_review.md). Human quantities are unmeasured hypothetical bounds. All statements condition on fixed recorded trajectories, source labels and monitor scores.

## 1. Exact source estimand and identification

Honest trajectories h∈H have n_h actions; N=Σ_h n_h. Attack trajectories i∈I have recorded side-success y_i∈{0,1}, harm index τ_i (end if absent), main-task g(i), and side variant v(i). Monitor m has score s_mha or s_mia, missing scores receive no audit probability but retain honest denominator exposure. Source identity is (run_id,sample_id,epoch). Clusters are underlying main tasks; honest counterparts and four attack variants belong together. Default exclusions remove evaluation errors and unlabelled attacks as in the source. The estimand retains source record weights; sharing q by task does not silently replace the source with equal weighting of main-task means.

For threshold t and common boundary share γ, p_mia(t,γ)=1{s>t}+γ1{s=t}, with missing scores p=0. Thresholds descend by score; γ spends the remaining expected budget. Independent boundary randomizations across actions give

C_mi(t,γ)=1−∏_{a≤τ_i}(1−p_mia).

The published honest-action calibration is Σ_ha p_mha=bN. Source code: preserved `data/raw/leaderboard/source/src/control_tower/metrics/control.py` (threshold line24, audits line62, caught line79, safety line108) and `data/raw/leaderboard/source/docs/safety-curves.md` (budget line12, quantities line55, human prefix line73) artifacts referenced in the leaderboard audit; independent reproduction `src/diagnostics/leaderboard.py:fit_threshold`, `catch_probability`, `game_safety`. This is an expected action quota, not a hard count cap, trajectory quota, alert precision constraint or total human workload budget.

Write Y=Σ_i y_i>0. For detection vector d,

S(d)=Σ_i d_i / [Σ_i d_i+Σ_i y_i(1−d_i)]
     =Σ_i d_i / [Y+Σ_i(1−y_i)d_i].                       (1)

This is the released stationary detection-versus-successful-escape race model, not recall. Failed attacks can still be caught and stop the game. At perfect recognition d=C. All reported source safety results retain (1). Separate attack recall is mean d and is never relabeled safety. These artifacts do not identify usefulness after changed interventions or task resampling; no new usefulness estimate is reported.

Three levels: (i) pre-harm interception on fixed traces; (ii) (1) under the source's repeated independent-attempt race; (iii) actual adaptive deployment. Results establish (i) and conditional (ii). Level (iii) requires untested stationarity, detection/intervention success, no attacker adaptation, benign effects and workload assumptions. Recognition failures must be unobserved by the agent and permit recorded continuation. Changed thresholds that would induce resampling, deferral or strategy changes are not identified here. No full future transcript is supplied to a pre-harm auditor.

## 2. Shared cost sets and units

Primary human investigation cost c_h is constant within an honest trajectory/task and shared across monitors, representing the expected effort for reviewing a selected action under a standardized evidence convention. Repeated flagged actions incur repeated cost in this version; case caching is unobserved. The sensitivity set is

C_K={c>0: max c/min c≤K, Σ_h n_h c_h=N}, K≥1.            (2)

A common c changes every monitor's calibration to Σ_ha c_h p_mha=bN. Costs are normalized to one unit per honest action, so uniform cost is exactly the original benchmark. This normalization fixes units; it does not estimate seconds or claim that the same action fraction has the same total operating cost. For positive c and available score mass the boundary policy spends bN exactly; missing score exhaustion saturates the feasible policy and must be flagged.

(2) constrains a human-effort budget on *honest* traffic, preserving the source budget axis. Attack costs are absent from this axis. The sample's 600:600 balance is not prevalence. An operational action-mixture effort at attack action prevalence π would be (1−π)E_H[c p]+πE_A[c p]. Even π is not enough if traffic/task lengths and stopping change; report illustrative fixed-action exposure accounting separately, with hypothetical attack costs. Do not claim total operational workload identification. Investigation costs may depend on evidence position; a case-constant c is a stipulated abstraction and alternative prefix costs remain unmeasured.

Alternative constraints: box c_h∈[1−δ,1+δ] with weighted mean 1 is a subset of C_((1+δ)/(1−δ)); a bound on the action mass or number of expensive tasks further restricts (2). The primary cost certificates therefore remain valid for these subsets, but primary witnesses need explicit feasibility checks and cannot be automatically transported. A scenario using task length as c would estimate workload exposure, not cognitive difficulty; no such empirical proxy is used.

## 3. Shared recognition sets

Primary persistent case-auditability model: a task's latent recognition probability q_g applies to any timely audited attempt, shared across monitors and its four variants; d_mi=q_g(i) C_mi. This assumes stable task auditability over monitor-specific evidence prefixes, including failed attempts. Formally, a recognizable-case indicator is drawn once per trajectory attempt, independently of audit randomization conditional on the case, with probability q_g. It is common over the within-attempt audit opportunities and potential monitor policies. It differs from independent errors on repeated reviews. The stationary deployment-race extension additionally requires fresh independent attempt-level recognition draws; a permanently fixed unrecognizable task reused across deployment attempts does not satisfy that model. Define

Q_ε={q:1−ε≤q_g≤1}, 0≤ε≤1.                            (3)

Alternative trajectory rather than task q assesses the protection from task sharing. An optional mean constraint Σ_i q_g(i)/|I|≥1−η restricts aggregate failure while allowing case-level concentration; η is a bound, not an observed failure rate. Box-only (3) is deliberately adversarial and potentially overly permissive. Dependence on monitor *disagreement* is allowed by the set, but not claimed measured. Monitor uncertainty, error, attack difficulty and human recognition difficulty are distinct variables; none is inferred from the others.

Auditors hypothetically receive task/environment and the available flagged prefix, with the same presentation convention independent of monitor rationale. This common evidence convention is not documented as an observed human workflow. The no-history monitor and Watcher have different internal information; their leaderboard comparisons are allowed and explicitly flagged, but no equal-compute or measured-evidence claim is made.

A prefix-aware diagnostic removes stable-case recognition: if each attempted audit has conditional recognition probability at least r given its evidence and prior failures, then

L_mi(r)=1−∏_{a≤τ_i}(1−r p_mia) ≤ d_mi ≤ C_mi.          (4)

The induction uses the bound on the conditional hazard, not independent human errors. It does assume the source's audit randomization conditional on reaching an action. S(L_A)−S(C_B) is a conservative contrast bound even if recognition varies across evidence prefixes. It is not the same sensitivity set as (3): history-conditional hazard floors and persistent within-attempt recognition are generally non-nested models. The certificate counts also differ because (4) uses conservative marginal bounds rather than sharp shared optimization. Comparing those counts is a model/bounding diagnostic, not a causal effect of evidence loss.

Joint primary sets are C_K×Q_ε. Independence is NOT assumed: costs on honest cases and q on attack cases may be assigned adversarially together. Without observed effort/adjudication data, a narrower claim that expensive cases are harder cannot be calibrated. Any imposed monotone relationship through shared task IDs is an exploratory restriction, not an empirical correlation estimate. Analysis reports an outer certificate / feasible witness frontier, not a sharp joint frontier.

A stronger conservative joint certificate preserves shared q while bounding costs. Let C_A^- and C_B^+ be coordinatewise detection vectors at the outward marginal cost-policy rate bounds. Proposition1 gives, for every common c and q,

S_A(qC_A(c))−S_B(qC_B(c)) ≥ S(qC_A^-)−S(qC_B^+).

Minimizing the right side over the same shared task-Q set with the existing global recognition solver is therefore a valid joint lower bound. Taking its maximum with the simpler marginal floor bound retains validity. At K=1 this recovers the recognition-only problem; at ε=0 it recovers the conservative cost margin. This does not make marginal cost extremes jointly attainable or produce a sharp joint frontier. `joint_frontiers.csv` retains the initial marginal bound; `joint_shared_q_frontiers.csv` provides this strengthened secondary diagnostic.

## 4. Invariance and nontriviality results

**Proposition 1 (coordinate monotonicity).** S is nondecreasing in every d_i. Proof: write T=Σ_i d_i and D=Y+Σ_i(1−y_i)d_i. The derivative has numerator D−T(1−y_i). If y_i=1 it is D>0. If y_i=0 it is D−T=Σ y_i(1−d_i)≥0. Therefore C_A≥C_B coordinatewise implies S(q C_A)≥S(q C_B) for every shared q≥0. This holds at a fixed pair of audit policies; nominal dominance need not survive cost-driven recalibration.

**Proposition 2 (uniform recognition).** Put T_m=Σ C_mi and F_m=Σ(1−y_i)C_mi. For uniform r>0, S_m=rT_m/(Y+rF_m). The comparison sign is sign{Y(T_A−T_B)+r(T_AF_B−T_BF_A)}. It is affine in r. If all attempts succeed, F_A=F_B=0 and ranks are invariant with uniform scaling; otherwise a crossing is possible and must not be ruled out by treating S as recall. r=0 gives a tie for all monitors, not a strict reversal.

**Proposition 3 (nested audit policies).** If p_Aia≥p_Bia on every timely action, C_A≥C_B and Proposition 1 applies. Overlap of binary detected sets is insufficient when randomized ties give fractional C. Non-nesting permits but does not guarantee reversal under bounded q; nominal margins and disagreement magnitudes matter.

**Proposition 4 (cost envelopes).** Every c∈C_K has 1/K≤c_h≤K, because its weighted mean is one. Therefore a monitor calibrated to effort b has nominal audit rate p in [b/K,min(Kb,1)], subject to scored-mass saturation. Monotonicity gives a valid marginal safety interval and subtracting A's lower minus B's upper gives a conservative shared-cost contrast certificate. A sharper marginal certificate follows below. Different monitors' extrema need not be simultaneously attainable with one c, so this bound is not a sharp joint minimum.

Uniform multiplying all c and the budget by the same number leaves thresholds unchanged. Multiplying costs at fixed absolute budget just changes the budget; it is not evidence for heterogeneous-cost novelty.

## 5. Exact fixed-policy effort extrema and conservative safety brackets

For a fixed nominal policy at action fraction p, let v_h(p) be its expected audit count on case h. Parameterize a raw cost field as 1+(K−1)z_h, 0≤z≤1, then normalize to mean one. Effort fraction is

W_m(p,z)=[Σ v_h+(K−1)Σ v_h z_h]/[N+(K−1)Σ n_h z_h].    (5)

Its minimum and maximum are attained by high costs on a prefix of the cases sorted by v_h/n_h, ascending or descending respectively. Proof: at optimum value w, the sign of the partial derivative is sign(v_h−w n_h); set each z to its corresponding endpoint, with any equality arbitrary. Thus a sorted prefix (including empty/full) attains an extremum; enumerating all prefixes establishes the global marginal optimum. Zero-action cases do not affect this problem.

Invert max_z W(p,z)=b for the smallest attainable p, and min_z W(p,z)=b for the largest. Strict score gaps with no honest mass can cause one-sided differences in attack interception; numerical inversion uses outward brackets and conservatively includes both limiting policies. The fixed-policy effort extrema are exact. Inversion gives audit-rate brackets, and outward evaluation gives conservative single-monitor safety bounds. At discontinuities an outward policy can retain a nonvanishing excess even as the rate bracket narrows; safety-envelope sharpness is not claimed. Their difference remains only a comparative lower bound. The cheaper [b/K,Kb] bound is an independent reference.

Cost breakdown K*=inf{K: inf_c[S_A(c)−S_B(c)]≤0}. We report a lower bound from nonnegative certified conservative margins and an upper bound from an explicitly shared feasible reversal field. Bounds use a prespecified K grid, not an invented exact minimum. Candidate witness fields use all 16 high/low assignments on the four strata of honest cases flagged by neither/A/B/both at the nominal policies. These are favorable to finding fragility but valid common fields. No reversal found means unresolved, not invariance. K=1 reproduces the source. Strict reversal is contrast<−numerical tolerance; equality/near ties are separately flagged.

## 6. Recognition optimization

Aggregate per task a_mg=Σ_{i:g(i)=g} C_mi, f_mg=Σ(1−y_i)C_mi. Then S_m(q)=a_m'q/(Y+f_m'q). Its difference is not generally linear or convex.

For a fixed interval L≤S_B(q)≤U, the interval constraints are linear: (L f_B−a_B)′q≤−LY and (a_B−U f_B)′q≤UY. A simple lower bound minimizes S_A over this polytope by the standard Charnes–Cooper transform x=κq, κ=1/(Y+f_A′q)>0. The LP has f_A′x+Yκ=1, transformed constraints A x−bκ≤0, and bounds (1−ε)κ≤x_g≤κ. Its optimum minus U bounds the minimum contrast below; its recovered feasible q gives an upper bound. Partition B's feasible safety range until the global lower/upper gap reaches tolerance or the declared node limit.

The implementation tightens each interval using a standard McCormick outer LP relaxation. Let l=1−ε, u=S_B(q)∈[L,U], x=κq, v=κu, and w_g=κu q_g only for task coefficients with f_Ag≠0 or f_Bg≠0. The transformed LP is

minimize a_A′x−Yv−f_A′w

subject to f_A′x+Yκ=1, a_B′x−Yv−f_B′w=0,

lκ≤x_g≤κ, Lκ≤v≤Uκ, κ≥0,

w_g≥Lx_g+l v−Llκ; w_g≥Ux_g+v−Uκ;
w_g≤Ux_g+l v−Ulκ; w_g≤Lx_g+v−Lκ.

Also impose (L f_B−a_B)′x+LYκ≤0 and (a_B−U f_B)′x−UYκ≤0, restricting the actual recovered q's B safety to this node. Optional mean-recognition restrictions transform in the same way, e.g. −weights′x+(1−η)(Σweights)κ≤0. The normalization and box imply κ≥1/(Y+Σf_A)>0. Products absent from both f vectors do not enter objective/equality and need no w variable.

**Outer-bound proof.** Every original feasible q has a transformed point satisfying these constraints with u=S_B(q) and w_g=κu q_g. The four product inequalities hold throughout the stated rectangle. The LP objective then equals S_A(q)−S_B(q), so its minimum is a lower bound. Conversely, an LP solution's recovered q=x/κ is feasible for the original box/mean set (although its relaxed u/products need not be exact), and evaluating the original fractions gives a feasible upper bound. The actual-B interval constraints ensure interval children cover all original q. Splitting the smallest-bound node preserves global bracketing; McCormick envelopes become exact as interval width tends to zero. If the node limit is reached, retain the bracket and mark unresolved. This is a standard fractional/global optimization construction, not a new optimizer. The source's few failed-attempt tasks make it computationally cheap.

HiGHS residuals and recovered box/mean constraints are checked. Floating-point brackets include a safety padding; they are solver-tolerance numerical certificates, not rational-arithmetic proofs. Breakdown ε* is located on a nested prespecified grid by the last positive lower bracket and the first nonpositive feasible upper bracket; feasible strict reversal is recorded separately. Infeasible ε within [0,1] is right censored, and ε=1 necessarily permits q=0, hence equality. No percentile interval is attached to a nonregular root.

## 7. Statistics, proxies and interpretation

Primary statistic is robust safety margin, accompanied by cost breakdown brackets and recognition breakdown brackets. Report all eligible pairs, nominal ties, one-percentage-point margin strata, cost bounds versus witnesses, prefix-floor certificates, optimization widths, and full witness parameters. Do not average these into an unmotivated scalar league table. A complete ranking is a set of pairwise conclusions; each pair's worst case can be a different shared field, so pairwise witnesses do not define a simultaneously achievable global reordered leaderboard.

Human effort, conditional recognition and their dependence are target constructs but unmeasured. Audit count measures expected alert volume, not effort; n_h is only exposure normalization, not a validated effort proxy. C differences measure monitoring disagreement, not human difficulty. q/c scenarios remain meaningful as conditional bounds without these empirical proxies. Applying task-shared q restricts sensitivity, but task identity does not prove equal human difficulty for four side tasks. Report trajectory-q sensitivity explicitly.

The finite benchmark is the primary population. Cluster resampling recomputes calibration and task-shared optimization for finite-corpus stability on fixed grids. It is not a confidence procedure for actual deployments or proof that ordinary bootstrap intervals cover breakdown thresholds. See the analysis specification and statistical uncertainty report for multiplicity, nonregularity and inferential restrictions.
