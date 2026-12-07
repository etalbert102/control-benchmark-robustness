# Structural diagnostics: derivations and interpretation

These are adaptations of elementary bounded-weight, linear-fractional and Taylor arguments, not claims of generic methodological priority. They condition on the existing source metric, recorded trajectories and task-shared persistent recognition convention. The software checks are author-side verification; independent mathematical review remains outstanding.

## 1. Recognition structure beyond a nominal mean

For all-success attempts, let n be attack count and delta_g=sum_{i in g}(C_Ai−C_Bi). Source safety is then mean detection. With q_g in [1−epsilon,1],

inf_q M(q) = [sum_g delta_g − epsilon*sum_g max(delta_g,0)]/n.

Proof: the contrast is sum_g q_g delta_g/n. Minimize each term separately: q=1−epsilon for positive delta and q=1 for negative delta. Task-sharing requires aggregating *before* taking the positive part. Define Delta=sum delta/n and P=sum positive(delta)/n. For P>0 the elimination threshold is Delta/P, capped by the available epsilon domain; equality and strict reversal are separate. Delta alone is insufficient because P=Delta+N, where N is opposing task-detection mass.

Concentration across positive tasks is not a separate determinant under this unconstrained box. For example, positive components (.6,.4) versus (.9,.1), with the same negative components (−.3,−.2), have identical Delta and P but different positive-advantage HHI. Their exact worst-case contrasts coincide. Concentration could matter under additional aggregate failure or cardinality constraints, but those are different sets. It should not be promoted as an automatic explanation of the present recognition results.

Fractional detection overlap is informative but does not alone recover P: task sharing permits positive and negative trajectory differences to cancel within a task. Nor does coordinate overlap establish cognitive difficulty. A larger nominal advantage can be more fragile if its opposing mass is sufficiently larger. Synthetic examples verify the identity; substantive evidence comes only from the released benchmark.

## 2. The actual source fraction and a cheap certificate

Aggregate a_mg=sum_{i in g} C_mi and f_mg=sum_{i in g}(1−y_i)C_mi. Write T_m=sum a_mg, F_m=sum f_mg, Y=sum y_i>0, D_m=Y+F_m. The source fraction is S_m(q)=(a_m'q)/(Y+f_m'q), not recall.

Its task gradient at perfect recognition is

g_mg = a_mg/D_m − T_m*f_mg/D_m².

Every coordinate is nonnegative by source monotonicity, and G_m=sum_g g_mg=T_m*Y/D_m². For q=1−epsilon*u with 0≤u≤1, let L_m=g_m'u and f_u=f_m'u. Exact algebra gives

S_m(q) = S_m(1) − epsilon*L_m/[1−epsilon*f_u/D_m]
       = S_m(1) − epsilon*L_m − eta_m(u),

0≤eta_m(u)≤R_m(epsilon)
              =epsilon²*G_m*F_m/(D_m−epsilon*F_m).

The denominator is at least Y>0, L_m≤G_m, and f_u≤F_m, proving the remainder bound. Put h=g_A−g_B and M0=S_A(1)−S_B(1). Then

M0−epsilon*sum positive(h)−R_A
    ≤ inf_q [S_A(q)−S_B(q)].

A feasible upper witness evaluates the original source fractions at q_g=1−epsilon*1{h_g>0}. No optimization is needed. The linear minimum plus R_B is another valid (possibly looser) upper bound because that same q is feasible. `recognition_screen` reports the feasible source evaluation. A positive lower certificate guarantees preservation within the stated recognition box; a negative feasible upper witness demonstrates reversal. A remaining interval is unresolved, not a forced prediction.

If both monitors have F_m=0, the source fractions are linear in q, even if some failed attempts exist but neither monitor catches them. The screen is then exact. Otherwise the remainder exposes precisely how failed-attempt interception creates departures from a linear detection comparison. Class agreement with the original numerical optimizer does not prove equality of all numerical extrema. The pad is 1e-8 and reporting cutoff 1e-6; these are floating-point computations, not rational-arithmetic proofs.

The diagnostic uses nominal task detection profiles and failed-attempt labels. It is richer than a scalar leaderboard margin but cheaper than global sensitivity optimization. It applies only to the persistent, common-evidence q model; it does not transport automatically to independent per-review recognition or human evidence differing across monitors.

## 3. Honest audit allocation and cost exposure

At nominal policies spending bN expected flags, v_mh is expected flags on honest case h. Define alpha_mh=v_mh/(bN) and TV=.5*sum|alpha_A−alpha_B|. For a common cost field c,

E_A(c)−E_B(c)=b*sum_h (alpha_Ah−alpha_Bh)*c_h.

Since the alpha difference sums to zero, its absolute value is at most b*(max c−min c)*TV. Under the normalized ratio set C_K, min c≤1 and max c≤K*min c, so max c−min c≤K−1. Therefore

|E_A(c)−E_B(c)|≤b*(K−1)*TV.

This is a workload statement at **fixed nominal policies**. Equal nominal allocation (TV=0) does not prove equal safety after recalibration: different monitors can have different allocation paths and attack-detection responses away from those policies. Raw score density is also not a cross-model comparable quantity. The empirical features use boundary action mass and a stated finite budget response, preserving units.

For exact fixed-policy effort-difference extrema, let d=v_A−v_B. Represent c_h=z_h/(sum n_h z_h/N), 1≤z_h≤K. Then E_A−E_B=(d'z)/(n'z). At an extremum xi, the derivative's sign is determined by d_h−xi*n_h. Choose z at the corresponding box endpoint; thus one only needs threshold cuts of sorted d_h/n_h. Evaluating all prefix-high and suffix-high cuts gives exact extrema. Cases with n_h=0 must have d_h=0 and can be removed. Exhaustive vertex enumeration validates small signed examples. This does not give a sharp cost-recalibrated safety bound.

## 4. Alignment requirements with preserved difficulty marginals

Let r=1−q have fixed multiset over G tasks, mean rbar and standard deviation sigma_r. At fixed cost policies, h is the source contrast gradient above. The linear source contrast is

M_linear=M0−r'h
        =M0−rbar*sum h−G*sigma_r*sigma_h*Corr(r,h).

The actual source contrast lies between M_linear−R_A and M_linear+R_B. If sigma_r*sigma_h>0, a strict reversal M<−tau necessarily requires

Corr(r,h) > [M0+tau−R_A−rbar*sum h]/[G*sigma_r*sigma_h],

and is guaranteed if the correlation exceeds the same expression with −R_A replaced by +R_B. The sufficient threshold may exceed one; necessity may be negative. They need not be attainable under blocking restrictions. Flat difficulty or gradient vectors have no defined correlation and are reported as missing, not zero.

These are algebraic requirements conditional on the q multiset and policy, not estimates of human correlation. For joint paths the cost policy changes, so h and the conditional requirement are recomputed at each cost allocation. Sorting marginals by task input length is a different, unvalidated exposure control; its correlation with h is measured after assignment, not assumed to represent difficulty.

## 5. What the alignment paths preserve

The source witness provides a target cost multiset and q multiset. Costs are permuted within exact honest action-count blocks: each case multiset, exposure-weighted cost distribution, ratio and mean stay fixed. Recognition is permuted within retained-variant-count task blocks: both task mean and trajectory mean stay fixed. No change in global oversight accuracy or heterogeneity is silently substituted for allocation alignment.

A deterministic random permutation is followed by swaps restoring randomly ordered target positions. At lambda=1 it exactly reproduces the saved target. Lambda is a fraction of deliberately restored slots; duplicate cost/q values mean it is not the fraction of difficulty values changed, a Pearson correlation or a minimal targeting threshold. All these distinctions matter. Curves can be nonmonotone and another path may reverse sooner. Task structure and between-block dependence persist at lambda=0, so “block-random” does not mean global unconditional independence. Source task lengths are blocking exposure, not a validated effort model.

Recognition-only saved endpoints have global numerical box brackets. Cost-only targets are a finite sixteen-stratum witness search; joint targets are feasible witnesses with conditional q optimization, not sharp joint optima. Some intermediate allocations can therefore improve on a cost/joint endpoint. The analysis must retain those cases rather than calling the endpoint a mathematical worst case.

## 6. Explanatory validation and limits

The fixed A/B/C model comparison assesses incremental predictive information, not causal effects of overlap or concentration. Each row shares monitor configurations, tasks and often budgets with other rows. The folds remove all incident edges of held configurations before any scaling or fitting. The two-endpoint scheme excludes both configurations; the model-family scheme additionally groups effort/prompt variants sharing a base model. Configurations remain a small, related set, and the same benchmark tasks appear throughout. No rowwise significance or deployment confidence claims follow.

Continuous prediction targets are reported cost/joint lower and upper bounds, not unidentified sharp extrema. Primary classification targets include “unresolved,” which partly reflects bound/search resolution. Root analyses retain interval censoring; a witness ratio is not a known minimum. Pooled out-of-fold R² is reported, while tiny-fold R² (especially three budget points per two-endpoint primary-condition fold) is retained in machine tables but not averaged into a claim. Cross-entropy comparisons and fold differences likewise have no independent-sample standard errors.

Simple interpretable models can underfit the robustness surface. The prespecified flexible-margin baseline and shrinkage checks reduce that risk without making the chosen feature set exhaustive. A negative incremental result narrows claims about these proposed diagnostics; it is not a proof that no nominal statistic or structural representation could improve prediction.

## 7. Machine-table interpretation

`label` uses 0=positive lower certificate, 1=negative feasible upper witness, 2=unresolved under the reporting tolerance. It is a label of the reported analysis, not observed human fragility. At epsilon=1, q=0 always eliminates a strictly positive advantage; the unresolved strict-sign category can include known zero-margin ties, not just numerical ambiguity. `pred_lower`/`pred_upper` are unconstrained ridge predictions and can cross; crossed predictions are counted rather than repaired into certificates.

In alignment tables, `cost_alignment` is Pearson correlation of the current cost vector with the **nominal** honest expected-flag difference. `q_alignment` correlates current recognition failure with the source contrast gradient at the **current cost policy**. Undefined correlations are missing. The conditional necessary/sufficient q bounds use that same policy.

`cost_distance` and `q_distance` are mean absolute discrepancy from the saved endpoint divided by the endpoint's range (zero for a constant field). The columns `cost_changed_fraction` and `q_changed_fraction` count entries **different from the saved target**, not changes since the random start. Restoration fractions describe deliberately fixed permutation slots; field-value duplicates can make these quantities differ substantially. No one of these columns is a human targeting probability.

Task/sample identifiers should be read as strings. Large prediction/coefficient tables are losslessly gzip-compressed CSV; the first-run manifest hashes their decompressed bytes. Execution metadata distinguishes zero new LLM/agent calls from the local classical model fitting and prediction explicitly performed here.
