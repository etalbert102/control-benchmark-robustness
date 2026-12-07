# Independent derivation before consulting the existing certificate

This is a fresh-context AI mathematical verification, not human peer review. The initial information boundary was the parent agent's supplied original model, task instructions, and `AGENTS.md`. Before saving this file I did not open `docs/formal_methodology.md`, `docs/structural_analysis_derivations.md`, `src/research_v1/structure.py`, other prior certificate derivations, or prior numerical results. The derivation below therefore records independent reasoning; similarity to an existing certificate is not evidence of independent human replication. Saved on 2026-12-06 before opening those materials. Later comparisons belong in `verification_v4_review.md`.

## Model and reduction

Assume `0 <= epsilon <= 1`, `l=1-epsilon`, finite tasks, `Y=sum_i y_i>0`, `C_mi in [0,1]`, and one common recognition variable `q_g in [l,1]` per task for both monitors. Put

`p_mg=sum_{i:g(i)=g} y_i C_mi`, `n_mg=sum_{i:g(i)=g}(1-y_i)C_mi`, `a_mg=p_mg+n_mg`.

Write `P_m=p_m.q`, `N_m=n_m.q`, `T_m=a_m.q`, and `D_m=Y+N_m`. Then

`S_m=T_m/D_m=1-(Y-P_m)/(Y+N_m)`.

The constraints imply `0<=P_m<=Y`, `D_m>=Y>0`, and `0<=S_m<=1`. Grouping loses no information for this estimand, but grouping must preserve the common task variable.

## A direct cheap bound and its exactness

For each task,

`dS_m/dq_g = [p_mg D_m+n_mg(Y-P_m)]/D_m^2 >=0`.

Consequently, with `s_A^-=S_A(l*1)` and `s_B^+=S_B(1)`,

`inf_q [S_A(q)-S_B(q)] >= L=s_A^- - s_B^+`.

This is an objective lower bound, not an assertion that the two individual extrema are jointly achievable. The following identity determines exactly when it is attained:

`S_A(q)-s_A^- = sum_g (q_g-l)[p_Ag+(1-s_A^-)n_Ag]/D_A(q)`,

`s_B^+-S_B(q) = sum_g (1-q_g)[p_Bg+(1-s_B^+)n_Bg]/D_B(q)`.

Every summand is nonnegative. Define weights `w_Ag=p_Ag+(1-s_A^-)n_Ag` and `w_Bg=p_Bg+(1-s_B^+)n_Bg`. For `epsilon>0`, the bound is attained if and only if there is no task with both `w_Ag>0` and `w_Bg>0`: the first equality forces `q_g=l` for positive A weights, while the second forces `q_g=1` for positive B weights. Sufficiency follows by making precisely those choices and assigning unused variables arbitrarily. Compactness makes attainment equivalent to equality of the minimum and bound. If `epsilon=0`, the unique feasible point attains the bound automatically.

For `epsilon>0`, `s_A^-<1`, since `P_A(l*1)<=lY<Y`; therefore `w_Ag>0` iff `a_Ag>0`. If `S_B(1)<1`, `w_Bg>0` iff `a_Bg>0`. If `S_B(1)=1`, then `w_Bg=p_Bg`, so B tasks containing only negative-attempt catches have no effect on B's score. This perfect-positive-capture degeneracy matters; simply demanding disjoint catch supports would be sufficient but not necessary. For `epsilon=1`, the same identities apply, with `S_A(0)=0`.

The assignments here make the *bound* exact under a support condition. A zero/nonnegative lower bound is only a sufficient sign certificate when that support condition fails.

## Exact sign polynomial and limitations of vertex searches

Let `a=a_A`, `b=a_B`, `u=n_A`, `v=n_B`. Because denominators are positive, the sign of the difference is exactly the sign of

`F(q)=Y(a-b).q+(a.q)(v.q)-(b.q)(u.q)`.

Thus robust nonnegativity is equivalent to `min_{q in box} F(q)>=0`. This is an exact sign reformulation, but it is not by itself a cheap analytic solution. Minimizing F does not generally minimize the score difference because its positive denominator varies with q.

Write `K=(a v^T+v a^T-b u^T-u b^T)/2`; then `F=Y(a-b).q+q^T Kq`. K has rank at most four, but low rank alone does not establish the complexity or exactness of a proposed optimizer.

Along one variable, holding the rest fixed, each source is a linear fractional function and its derivative is `alpha/(c+dq)^2`, with `alpha>=0`. The difference can have an interior minimum. In particular, take one task, one positive attempt and two negative attempts. A catches the positive attempt with probability 1 and neither negative; B catches both negatives with probability 1 and never the positive. Then `S_A(q)=q`, `S_B(q)=2q/(1+2q)`. For the box `[0.1,1]`, the unique minimum occurs at `q*=(sqrt(2)-1)/2`, with difference `sqrt(2)-3/2`, about `-0.0857864`, below both endpoint values. Therefore vertex enumeration cannot solve the general difference problem. The polynomial F in this example has a different minimizer, illustrating the distinction between exact sign reduction and exact optimization.

## Other valid certificates and special cases

If `C_Ai>=C_Bi` for every attempt i, then the per-attempt score derivatives are nonnegative, so `S_A(q)>=S_B(q)` for every common q. This yields a robust sign conclusion even when the independent-extrema lower bound L is negative. It does not provide the exact minimum gap.

For a proposed gap t, the exact condition is `F(q)-t D_A(q)D_B(q)>=0` throughout the box. This is again a quadratic nonnegativity question. A candidate q is a feasible upper bound on the minimum gap; a lower bound matching that candidate is an optimization certificate. Reporting the minimization condition itself as an 'exact characterization' is mathematically correct but operationally tautological unless a verifiable tractable condition is supplied.

## Alternative recognition mechanisms

Independent variables for each attempt shared across monitors preserve the formulas by taking each attempt as its own group, but alter the feasible set and the meaning of a persistent task mechanism. Variables independent across monitors instead make the separate-extrema bound exact, since A can take its lower endpoint and B its upper endpoint independently. A shared variable on every review/action inside an attempt generally does not reduce to `q_g C_mi`: multiple opportunities and dependence can produce products or other nonlinear detection probabilities. Such extensions require their own recognition-to-detection mapping and cannot inherit the certificate by relabeling.

## Heterogeneous cost and joint settings: boundaries

If cost recalibration changes only fixed catch probabilities `C_mi` and all the above constraints remain true at the selected policy, every derivation applies conditional on those fixed values. If recognition changes the calibrated threshold or the budget allocation, then C becomes a function of q; the derivative, polynomial and support arguments require new proofs. Similarly, fixed parameter slices of a joint uncertainty set inherit a recognition bound only if their conditional feasible q set is inside the assumed box. Minimizing a valid slice bound over all other parameters is valid, but calling that lower bound globally sharp requires an attaining common parameter assignment and a proof. Monotonicity of each score alone does not establish monotonicity of their difference.

## Initial novelty assessment, before literature search

These steps use elementary monotonicity, fractional-linear identities, support compatibility and positive-denominator polynomial sign reduction. No novelty claim follows from their derivation. Established linear-fractional programming and robust optimization sources must be checked before describing any contribution beyond a model-specific certificate or application.
