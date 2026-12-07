# V4 methods, guarantees and measurement limits

The separate fresh-context mathematical review is in `verification_v4_review.md`, with its initial derivation saved before consulting prior work. It verifies the original certificate and supplies exactness conditions and counterexamples. This document defines the additional targeting and information-set computations. None estimates human parameters or claims new generic robust/fractional optimization mathematics.

## General recognition polytopes

Aggregate the source fractions by task as before. The new solver permits lower_g≤q_g≤upper_g in [0,1] and Aq≤b. Normalize all numerator/denominator coefficients by Y so the source fraction is unchanged and transformed variables are well scaled. For A's normalized denominator set kappa=1/(1+f_A'q) and x=kappa*q. Then f_A'x+kappa=1 and A*x≤b*kappa.

For a B-safety interval [L,U], use v=kappa*S_B and product variables w_g=kappa*S_B*q_g only where failed-interception coefficients enter. The four McCormick inequalities use each coordinate's actual lower_g/upper_g, not a common nominal bound. The recovered q obeys the linear polytope, while the relaxed product objective is a lower bound. Evaluate the original source fractions at recovered q for a feasible upper. Partition B safety as in the preserved solver. The union of intervals covers every original feasible q. Finite box bounds and normalization exclude kappa=0.

Linear rows are rescaled before solving; source normalization keeps kappa near one rather than near 1/569. HiGHS primal/dual tolerances are 1e-10; recovered-polytope feasibility is checked explicitly. The branch tolerance is 1e-6, padding 1e-8 and node cap 512. These are solver-tolerance numerical certificates, not rational proofs. Infeasibility, non-resolution and residual failures remain explicit. The original production solver and all earlier outputs are untouched.

## Strict reversals and root brackets

The new target is a source-margin reversal below −tau, tau=.0001. A lower bound greater than −tau rules it out; a feasible upper below −tau demonstrates it. Nested-set bisection retains these two logically different endpoints. A negative lower bound alone is never existence. The root brackets are not sampling confidence intervals. A no-reversal certificate applies only to the stated domain; infinity in a feasible-upper field can instead mean that a witness was not found. Status fields distinguish these cases.

Distance from q=1 measures imperfect recognition, whereas distance from q=.75 at fixed attack-exposure mean .75 measures heterogeneity around a uniform reference. Neither is a distance between probability laws or a definition of exchangeability. Mean failure is separately weighted by retained attack exposure. These choices are explicit hypotheses, not plausible human ranges calibrated from data.

## Support and fixed-mean HHI

Let h be the source contrast gradient and R_A/R_B the independently verified remainders. If failure is limited to at most k tasks with magnitude at most epsilon=.5, then

M(q)≥M0−epsilon*sum(top k positive h)−R_A.

This is a necessary support bound. Evaluating the actual source contrast after reducing q on the corresponding top-k tasks gives a feasible support upper. If the integer bounds coincide, the minimum support is established under this particular model/target, even though the general source problem need not be linear. Otherwise retain the bracket.

For concentration set r=1−q, sum r=G*mu with mu=.25 **unweighted across tasks**, and 0≤r≤.5. HHI=sum r²/(G*mu)². A reversal necessarily satisfies h'r>M0+tau−R_A. Minimizing sum r² over the weak closure of this necessary set gives a valid lower bound on required HHI. The sufficient condition h'r>M0+tau+R_B gives a candidate source-reversal upper. Strict slack is added and the source fractions are checked directly. An independently optimized feasible source field is a fallback upper.

The auxiliary convex QP has Lagrangian sum r²+alpha(sum r−Gmu)+beta(t−h'r), beta≥0. Its box minimizer is r_g=clip((beta*h_g−alpha)/2,0,.5), with dual objective

sum_g[r_g²+(alpha−beta*h_g)r_g]−alpha*Gmu+beta*t.

Any finite alpha and beta≥0 gives a dual lower objective. Waterfilling/bisection yields a primal candidate; duality gaps, feasibility and scale-aware numerical padding are retained. The largest possible alignment is computed by filling the highest h coordinates, so infeasibility is detected. The fresh reviewer checked the signs and the necessary/sufficient bounding interpretation. Support and HHI use different constraints; fixed-mean HHI is a form of L2 dispersion, not a measure of how targeted the assignment's direction is.

## Dependence and one shared perturbation

Cost–recognition covariance uses the 147 matched included honest/attack tasks, at a fixed shared cost field. Centered costs are known coefficients in a linear q constraint. Zero covariance does not imply independence; constant-vector Pearson correlations are undefined. With costs also unknown, this moment becomes bilinear. A zero feasible covariance field supplies an upper bound of approximately zero on the unrestricted minimum absolute covariance; a nonzero fixed-cost minimum does not establish a global positive minimum.

The shared-field search applies each complete candidate c/q assignment to every monitor. Pairwise reversals are then mutually compatible consequences of one actual ranking. It is a finite feasible search: the largest count found is a lower bound on the maximum possible count, never an upper bound on it. The field maximizing all reversals can differ from that maximizing larger-gap reversals.

For joint radius D=max(||c−1||infinity,4||q−.75||infinity), the cost set additionally obeys C_2. The constraints form nested sets as D increases. If individual lower certificates protect all but r comparisons, then no common field in that ball can reverse more than r comparisons by the specified margin. This gives a lower radius bound for k simultaneous reversals. A replayed common field gives an upper. The supplementary radius bisection refines numerical resolution; it does not establish a global extremum along a nonmonotone path.

## Partial cost knowledge and two-sided source enclosures

For a cost box l_h≤c_h≤u_h with sum n_h*c_h=N, fixed-policy effort min/max are linear programs. Start from l and allocate remaining mean mass N−n'l into capacities n_h*(u_h−l_h), ordered by alerts_h/n_h. This fractional-knapsack calculation is exact for that box-plus-mean relaxation. Intersect its outward-inverted policy-rate bounds with the original C_K ratio-set envelopes. Because the relaxed set contains the actual ratio-and-measurement set, the resulting detection envelopes remain conservative. Exact cost-field knowledge uses the actual recalibrated policy instead of an outer envelope.

For q restrictions, solve A-low/B-high for the lower source-margin enclosure and reverse B-low/A-high for an upper enclosure. These are **outer enclosures**, not claimed sharp identification regions. Source monotonicity makes them valid for every common admissible cost field. A negative envelope upper-witness objective is not a feasible actual-cost witness. Measurement sign certification therefore uses only the outer interval endpoints. Every interval must contain the hypothetical truth margin.

Nested information states intersect their valid bounds with parent bounds; this preserves prior certificates despite numerical termination differences. It does not fabricate information because the child's admissible set is a subset of its parent. Raw and intersected endpoints are both saved. A lower interval width is separate from certifying a sign, and neither is expected value of information.

## What the measurement units mean

One query hypothetically reveals one scalar q within ±.05 or normalized c within ±.1. Outcomes are intervals centered on declared synthetic parameter fields, not simulated human judgments. Query strategies use only nominal profiles; hidden truth values are used only to construct the hypothetical observation sets and evaluate containment. Case IDs/rankings, truths and all intervals are released.

The cost mean is fixed to one by units, so measuring it alone cannot shrink C_K. Actual absolute investigation time still matters for a real time budget. The c-query oracle assumes those normalized units are already calibrated; it does not price mean estimation. The q-query oracle assumes a probability interval that one binary audit cannot supply. Query prices are equal only as an abstract information-unit comparison: targeted difficult cases could cost more per human hour, or require more repeats for the same precision. No net real-world cost-efficiency claim follows.

The cost–q cross-moment probe is conditional on the full cost field being known and matched-task mean q being constrained. It is not a solution to unknown bilinear dependence. Global range/ratio restrictions are hypothetical information probes; a small random sample cannot establish a global bound without additional assumptions. No priors over human parameters or hypothetical truths are supplied.

## Optimality and actual investigations

For frozen linear contrasts with independent q intervals, total uncertainty width across equally weighted pairs is sum_g width_g*sum_pairs |h_pg|. A revelation with guaranteed residual width ≤.1 removes at least (width_g−.1)_+ times this coefficient. With equal prices and a cardinality budget, sorting those additive gains is globally optimal for the worst-case **linear width surrogate** by an exchange argument. This is not optimality for nonlinear source safety, coupled cost constraints, sign-certification counts, top-monitor choice or human effort. The outcome-known surrogate benchmark is hindsight and unavailable to an actual design.

Precision illustrations assume independent Bernoulli recognition trials with stable case probabilities. After r successes, the one-sided exact lower endpoint at tail delta is delta^(1/r), since P_q(all successes)=q^r. A union bound over m cases uses delta=.05/m. Thus one success per case gives .05/m, not precise q knowledge. The independent bounded-outcome Hoeffding guarantee has radius sqrt(log(40)/(2n)); n=2952 is sufficient for radius .025. It is not a necessary sample size. Repeated reviews of the same persistently unrecognizable attempt are not independent trials, and human heterogeneity/sampling design require separate evidence.

Actual optimal allocation of 10/25/50 human investigations is not identified by these benchmark artifacts. The conditional parameter-revelation and surrogate results identify useful design questions, not participant counts or a validated field-study plan. Honest random coverage, evidence standardization, repeated recognition measurement, measurement error and investigation-time prices remain requirements for a real human study.
