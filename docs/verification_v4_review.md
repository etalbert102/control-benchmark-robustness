# Fresh-context mathematical verification of the recognition certificate

Date: 2026-12-06. This is an independent fresh-context **AI verification pass**, not human peer review or a proof-assistant check. The original-model-only derivation was saved first in `docs/verification_v4_blind_derivation.md`. Only after that save did this reviewer open the existing methodology, structural derivation and implementation. The blind derivation initially obtained a different, valid independent-extrema certificate; the comparison below derives the repository's more informative tangent/remainder certificate from scratch and checks its exactness.

## Verdict and information boundary

The recognition lower certificate and its feasible upper witness in `docs/structural_analysis_derivations.md`, section 2, and `src/research_v1/structure.py:recognition_screen` are mathematically valid under the stated fixed-policy, task-shared persistent-recognition model. No material correctness error was found in those claims. In particular, the repository calls the general result a conservative screen and identifies `F_A=F_B=0` as an exact special case; it does not state that this condition is necessary.

The lower bound, its sign decision, the tangent-sign assignment, and the true optimization problem have different exactness properties. This review supplies necessary and sufficient conditions for equality of the **unpadded lower bound**. The tangent-sign assignment need not minimize the actual source contrast, even with only one task. Matching classifications in benchmark rows do not make the bound sharp. The general machinery is established optimization mathematics; any defensible novelty must concern the application, the explicit sensitivity model, its diagnostics, or substantive benchmark evidence.

Read after the blind file was saved: `docs/structural_analysis_derivations.md`, `docs/formal_methodology.md`, `src/research_v1/structure.py`, relevant portions of `src/research_v1/recognition.py` and `src/research_v1/exploration.py`, and a search of existing test names. Existing test outcomes and prior experiment tables were not used to derive the new conditions. The independent script imports production code only for its explicitly labeled final implementation comparison.

## Independent reconstruction of every certificate step

Use task aggregates `a_mg=sum C_mi`, `f_mg=sum (1-y_i)C_mi`; define `T_m=sum a_mg`, `F_m=sum f_mg`, `D_m=Y+F_m`, and `s_m=T_m/D_m`. Feasibility implies `a_mg>=f_mg>=0`, `sum(a_m-f_m)<=Y`, and `Y>0`.

1. The gradient at `q=1` is `g_mg=a_mg/D_m-T_m f_mg/D_m^2`. Writing `p_m=a_m-f_m`, its numerator is `p_mg D_m+f_mg[Y-sum p_m]`, so every coordinate is nonnegative. Summing gives `G_m=T_m Y/D_m^2`. Both claims are exact identities, not approximations.

2. Put `q=1-epsilon*u`, `u in [0,1]^G`, `L_m=g_m.u`, and `z_m=f_m.u`. Direct subtraction of the two fractions yields

   `S_m(q)=s_m-epsilon*L_m/(1-epsilon*z_m/D_m)`.

   Since `D_m-epsilon*z_m>=Y>0`, this equals

   `s_m-epsilon*L_m-eta_m(u)`,

   `eta_m(u)=epsilon^2*L_m*z_m/(D_m-epsilon*z_m)>=0`.

3. Since `L_m<=G_m` and `z_m<=F_m`, and `L*z/(D-epsilon*z)` is nondecreasing in both nonnegative arguments on this domain,

   `eta_m(u)<=R_m=epsilon^2 G_m F_m/(D_m-epsilon F_m)`.

   This individual-source remainder maximum is actually attained at `u=1`. Its separate sharpness does not imply that combining it with the contrast's tangent minimum is sharp.

4. Let `h=g_A-g_B`, `P_h=sum max(h_g,0)`, `M0=s_A-s_B`, and `t=M0-epsilon P_h-R_A`. Then

   `M(q)=M0-epsilon h.u-eta_A(u)+eta_B(u)>=t`.

   The tangent expression is minimized by `u_g=1{h_g>0}`. Evaluating the original source fractions at this shared feasible assignment gives an upper bound on `min M`; the implementation correctly uses that feasible value instead of treating the tangent value as an optimizer. The interval `[t, M(q_sign)]` brackets the optimum before numerical padding.

5. If `F_A=F_B=0`, both remainders vanish and the tangent-sign assignment exactly minimizes M. Failed attempts may still be present: the relevant condition is that neither monitor catches any of them. Aggregation by task must precede taking positive parts. The all-success formula is the corresponding linear case with `Y=n`.

The implementation formulas, grouping and original-fraction witness evaluations matched independent calculations in 500 generated physical cases, including epsilon 0 and 1. Numerical padding changes mathematical equality statements: the code's lower bound is `t-pad`, not t. The reported certificate is a floating-point certificate conditional on valid physical inputs, not an exact-arithmetic guarantee about arbitrary malformed arrays.

## Necessary and sufficient equality conditions for the lower certificate

The following is an all-input theorem for the unpadded mathematical certificate, under the stated physical constraints. It is not inferred from numerical experiments.

If `epsilon=0`, equality holds trivially. For `epsilon>0`, define

`Hplus={g:h_g>0}`, `Hminus={g:h_g<0}`,

`U=Hplus` if `F_A=0`, and `U=Hplus union {g:a_Ag>0}` if `F_A>0`.

Then

`min_q M(q)=t`

**if and only if** both of these conditions hold:

* `U intersect Hminus` is empty;
* either `sum_{g in U} g_Bg=0` or `sum_{g in U} f_Bg=0`.

The notation `g_Bg` means coordinate g of the B source gradient, not a task identifier. These are exact support/zero conditions; replacing zero by an arbitrary numerical tolerance changes the theorem.

Proof: the exact certificate slack decomposes as

`M(q)-t = epsilon(P_h-h.u) + [R_A-eta_A(u)] + eta_B(u)`.

Each term is nonnegative, so equality holds precisely when all three vanish.

* Tangent equality forces `u=1` on Hplus and `u=0` on Hminus.
* If `F_A=0`, `eta_A=R_A=0` everywhere. If `F_A>0`, then `G_A>0`, and strict increase of `L*z/(D_A-epsilon*z)` in each argument at positive `G_A,F_A` makes equality require `L_A=G_A` and `z_A=F_A`. These in turn require `u=1` wherever `g_Ag>0` or `f_Ag>0`. The union of those supports is exactly `{a_Ag>0}`: if `f_Ag=0<a_Ag`, the gradient is positive; if `f_Ag>0`, it is already included.
* `eta_B=0` is equivalent to `L_B=0` or `z_B=0`. Nonnegative coefficients make this equivalent to setting `u=0` on all positive B-gradient coordinates, or on all positive B-failed-catch coordinates.

These constraints can hold simultaneously exactly under the stated two conditions. When they do, `u=1` on U and zero elsewhere supplies an attaining assignment. Conversely every attaining u must contain U in its positive support and meet the B-zero requirement, proving necessity. The box is compact and M is continuous, so equality of the infimum and lower bound cannot occur without an attaining assignment.

Consequences: `F_A=F_B=0` is sufficient, not necessary. Nonlinear source pairs with nonzero failed-catch mass can attain the bound. Conversely, identical monitors with positive failed-catch mass have true minimum zero and a negative lower certificate `-R_A`. Remainders may cancel exactly even while the certificate discards that cancellation. The certificate can also reach the exact minimum while its zero-tie choice in `q_sign` fails to attain t: equality can require `u=1` at `h=0` tasks to saturate A's remainder. The theorem's attaining U assignment handles those ties.

## Exact sign conclusions versus exact optimization

Positive denominators give the exact sign polynomial

`F(q)=Y(a_A-a_B).q+(a_A.q)(f_B.q)-(a_B.q)(f_A.q)`.

Robust preservation means `F(q)>=0` throughout the box. For any proposed gap v, the stronger exact optimum test is

`F(q)-v[Y+f_A.q][Y+f_B.q]>=0` throughout the box,

plus a feasible q attaining gap v. These are exact equivalences, but merely writing universal quadratic nonnegativity is not an efficient certificate. Minimizing F is not generally the same optimization as minimizing the source difference.

At `f_A=f_B`, robust sign reduces to minimizing the linear numerator `(a_A-a_B).q`, which has an exact endpoint solution. The magnitude of the minimum gap still involves its varying denominator. At `C_Ai>=C_Bi` for every attempt, source monotonicity proves robust sign without the Taylor bound being tight. These are exact sign results, not general formulas for the worst gap.

For an independently verifiable sufficient optimization certificate, let `q0` be feasible, `v=M(q0)`, and let the quadratic above be `H_v(q)`. If its Hessian is positive semidefinite and its gradient at q0 satisfies the box first-order conditions (nonnegative at a lower-bound coordinate, nonpositive at an upper-bound coordinate, zero in the interior), then q0 globally minimizes H_v with value zero and therefore globally minimizes M. This is sufficient; positive semidefiniteness is not necessary. First-order conditions alone are necessary for a local optimum but do not establish global optimality.

There is also a concrete finite necessary-and-sufficient check for *any* proposed witness, including `q_sign`, although it is exponential and should not be advertised as the cheap certificate. Enumerate all faces of the q box (each coordinate fixed low, fixed high, or free). On each face, solve the linear equations setting the free-coordinate gradient of the quadratic H_v to zero; retain any solution within that face. Include vertices, which have no stationarity equations. Then q0 is globally optimal if and only if every retained value of H_v is nonnegative. A global minimum belongs to the relative interior of some face and is stationary there, so the test cannot miss it. If a face has singular Hessian, its stationary solutions form an affine set on which the quadratic has constant value; checking feasibility of that affine set against the box and evaluating any feasible member suffices. This handles degeneracy without assuming isolated stationary points. It gives an explicit procedure beyond restating universal nonnegativity, but not an efficient general replacement for the existing solver.

When t is positive the Taylor bound guarantees strict preservation; when a feasible value is negative it proves strict reversal. A negative t alone proves neither. A nonnegative exact sign result can coexist with a negative t. At epsilon 1, q=0 is feasible and all source scores are zero, so a formerly positive advantage can always be eliminated, but strict reversal still needs an actual negative witness.

## Counterexamples and degenerate cases

The independent results file records numeric values for the following analytically checkable examples.

* **Interior optimum and suboptimal sign witness.** One positive and two negative attempts share one task. A catches only the positive, B only the two negatives. Thus `S_A(q)=q`, `S_B(q)=2q/(1+2q)`. At epsilon .9, `q in [.1,1]`; the true minimum is at `(sqrt(2)-1)/2`, with value `sqrt(2)-1.5=-.0857864376`. The tangent-sign witness q=.1 gives `-.0666666667`; the tangent lower bound is `-.3666666667`. The sign polynomial is `2q^2-q`, minimized at .25 instead of .2071. This refutes general endpoint minimization, sharpness of the sign witness, and substitution of the polynomial objective for the ratio difference.
* **Common denominator still does not make the sign witness optimal.** Let `Y=2`, `a_A=(.6,1.1)`, `a_B=(0,1)`, `f_A=f_B=(0,1)`, epsilon .9. Physical realization: y=(1,1,0), task IDs=(0,1,1), A catches=(.6,.1,1), B catches=(0,0,1). The tangent-sign choice `q=(.1,1)` gives `.0533333333`; `q=(.1,.1)` gives `.0333333333`. The common denominator supplies an exact linear *sign* test, not an exact tangent assignment for the gap.
* **Cancellation.** Identical monitors with `Y=1,a=2,f=1` have M=0 for every q, while epsilon .5 gives t=`-1/12`. Nonzero source remainders do not imply a nonlinear or fragile contrast.
* **Nonlinear exactness.** A catches only one positive attempt on task 0; B catches only a negative attempt on task 1. At epsilon .5, the Taylor lower bound is exactly zero, attained at `q=(.5,1)`, although `F_B=1`. The full equality theorem handles this.
* **Zero support and perfect safety.** Catch-free tasks have zero gradients. A nominally perfect monitor can have zero gradient on tasks containing only caught negative attempts; those tasks can cease to be irrelevant after other tasks lose recognition. Hence zero-gradient ties must not automatically be discarded in an exactness argument.
  For example, y=(1,0), separate tasks, A catches=(1,1), B catches=(0,0), epsilon .5. Here `h=(.5,0)`, the lower bound is exactly `2/3` at q=(.5,.5), while the implementation's zero-tie convention chooses q=(.5,1) and returns upper witness `3/4`. Even exactness of the lower bound does not imply that this particular witness attains it.
* **Empty success mass.** Y=0 is outside the model. The positive-denominator arguments rely on Y>0. Epsilon=0 is its own trivial case; epsilon=1 is allowed by the derivation.

## Alternative recognition models

One shared q per attempt rather than per task preserves the algebra, using attempts as groups, but enlarges the feasible set and can change the extrema. Separate monitor-specific q vectors make the direct individual-extrema bound sharp; that is a different uncertainty model.

Independent or history-conditional recognition on each audit generally does not give `d=q*C`. For two certain audits, per-review success r=.5 gives detection .75 under independent review errors, while persistent recognition q=.5 gives .5. With two monitors whose timely policies have respectively two and one certain audits, both have C=1; per-review recognition gives detections (.75,.5), which no common persistent q can express. Persistent q=.5 instead gives (.5,.5), violating the two-audit hazard-floor lower bound .75. Thus the full model sets are non-nested, not simply ordered versions of the same sensitivity set. The prefix-aware lower bound in the methodology uses conditional hazards and is valid under its own stated assumptions; it is not the same sharp shared-q optimization.

## Heterogeneous-cost recalibration and joint uncertainty

The Taylor proof applies at **every fixed recalibrated cost field c** after computing its resulting fixed physical vectors `C_A(c),C_B(c)`. Its nominal quantities are then the perfect-recognition quantities at that c. The recognition exactness theorem is conditional on that c. Nominal-policy gradients cannot be reused as a uniform joint certificate without another bound: recalibration can change both catch probabilities and their task-gradient signs.

If a uniform outer construction establishes `C_A^-<=C_A(c)` and `C_B(c)<=C_B^+` coordinatewise for every admissible c, source monotonicity gives

`M(c,q)>=M_envelope(q)=S(q*C_A^-)-S(q*C_B^+)`.

Applying this Taylor certificate to the fixed envelope pair therefore gives a valid cheap lower bound on the joint infimum. This follows by composition of two proved inequalities. It need not equal the stronger globally optimized shared-q envelope bound in the existing methodology.

Sharp joint claims require more. For an attained joint optimum, equality of an envelope/Taylor lower bound t requires a common feasible `(c,q)` making all three nonnegative terms in

`M(c,q)-t = [S(q*C_A(c))-S(q*C_A^-)]`

`             +[S(q*C_B^+)-S(q*C_B(c))] + [M_envelope(q)-t]`

zero. The last term is characterized by the recognition theorem above; the first two demand simultaneous equality in the cost monotonicity bounds. Separate marginal extreme policies need not share an attaining c, and outward threshold envelopes need not be attained at all. If only infima rather than minima exist because of threshold discontinuities, a common approaching sequence is required. No unconditional joint sharpness follows. The current methodology's conservative cost/joint labels are appropriate.

### Short check of the parent's proposed additional diagnostics

The parent proposed a separate general-polytope recognition solver and a fixed-mean failure-concentration diagnostic after this review was drafted. A physical polytope `0<=l_g<=q_g<=u_g<=1`, `Aq<=b` transports under Charnes–Cooper as `l_g*kappa<=x_g<=u_g*kappa`, `Ax<=b*kappa`; the McCormick inequalities must use each coordinate's actual endpoints. This observation is a derivation check, not an implementation review of the proposed new solver.

For `r=1-q`, fixed `sum r=G*mu>0`, cap `0<=r<=.5`, and gradient h, the convex program `min sum r_g^2` subject to `h.r>=t` gives a concentration bound after dividing by `(G*mu)^2`. With multiplier alpha for the fixed sum and beta>=0 for `t-h.r<=0`, the parent's dual

`sum_g min_{0<=r_g<=.5}[r_g^2+(alpha-beta*h_g)r_g] - alpha*G*mu + beta*t`

is a valid lower bound; its coordinate minimizer is `clip((beta*h_g-alpha)/2,0,.5)`. The proposed necessity threshold `t=M0+tau-R_A` bounds required HHI from below because strict source reversal `M< -tau` necessarily has `h.r>t`; optimizing the weak `>=` closure remains valid for a lower bound. At the sufficiency threshold `t=M0+tau+R_B`, `h.r>=t` guarantees only `M<=-tau`. Strict reversal requires strict alignment slack or verification using original source fractions. A source-verified strict reversal provides a feasible upper bound on the minimum required HHI. Check feasibility at the given mean and cap; an unattainable alignment threshold is not a witness. The hypothetical revelation interpretation should remain separate from actual human-audit counts. These comments verify the proposed bounding interpretation only.

## Established primary sources and novelty assessment

The search was conducted on 2026-12-06 and checked publisher pages or an author-hosted original paper, without purchasing access. The statements below are limited to the retrieved primary-source content; this was not a comprehensive novelty search across all application literature.

| Primary source | What it establishes for the assessment |
|---|---|
| [Charnes and Cooper (1962), Programming with linear fractional functionals](https://onlinelibrary.wiley.com/doi/10.1002/nav.3800090303) | The original linear-fractional programming reference underlying the named transformation; publisher metadata was accessible. The present algebraic derivation was verified directly, rather than inferred from metadata. |
| [Dinkelbach (1967), On Nonlinear Fractional Programming](https://pubsonline.informs.org/doi/10.1287/mnsc.13.7.492) | The original paper explicitly relates fractional optimization to parametric programming. Its publisher abstract supports treating fractional/parametric reformulations as established methods. |
| [McCormick (1976), Computability of global solutions to factorable nonconvex programs, Part I](https://link.springer.com/article/10.1007/BF01580665) | The original paper's abstract describes convex underestimators for factorable nonlinear problems and excluding regions without global minimizers. The repository's named envelope relaxation belongs to this established framework. |
| [Ben-Tal and Nemirovski (1998), Robust Convex Optimization](https://www2.isye.gatech.edu/~nemirovs/MOR_RCO_1998.pdf) | The author-hosted original paper formalizes optimization with uncertainty sets and guarantees required for every realization. Its tractability results for specified convex/ellipsoidal problems do not imply this difference-of-fractions problem is convex or tractable without further structure. |

The positive-part solution is elementary optimization of a linear function over a box. The remainder identity is exact fractional algebra and a monotonic bound. The support-compatibility theorem above is a model-specific equality analysis of that bound. None supports claiming invention of robust optimization, fractional programming, generic Taylor certificates, or global optimization. A cautious contribution statement would describe an explicit, inexpensive sufficient certificate and equality analysis for the published estimand under a declared recognition model, accompanied by counterexamples and benchmark diagnostics. Publication novelty and substantive usefulness require a broader domain literature review and evidence beyond this mathematical check.

## Reproducible checks and limits

Run `.venv/bin/python scripts/verification_v4_independent.py` from the repository root. Output: `results/research_v1/verification_v4/independent_checks.json`.

* Exact rational arithmetic checked 30,618 physical configurations spanning all nonempty binary success labels for three attempts, all catch profiles in `{0,1/2,1}^3` for both monitors, three task partitions, and epsilon in `{1/2,1}`. It evaluated 142,884 vertices and checked the exact identities, lower bound, remainder inequalities, and equality classifications for both the existing Taylor certificate and the independently derived individual-extrema certificate. No assertion failed. Of those finite cases, 11,898 attained the Taylor lower bound; 5,904 of those had nonzero failed-catch mass.
* 5,000 generated physical cases checked arbitrary interior u, the fractional remainder identity, the lower inequality and the positive-denominator polynomial identity. The largest identity error was below `6e-16` in the completed run.
* 500 separate cases compared the production screen with independent formulas, including endpoint epsilon values.

The finite equality checks do not enumerate all interior optimization problems. They check equality at vertices because the proved zero-slack constraints, whenever feasible, always admit a vertex solution. The counterexample's true interior optimum is proved analytically. Random checks corroborate formulas but cannot prove them. No new trajectories, paid services, external model inference calls, external outreach, original-artifact edits, or changes to production files were performed by this reviewer.
