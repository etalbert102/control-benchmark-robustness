# Verification, targeting and conditional measurement priorities: v4

User authorized all three modules after structural commit `94798ce`, including a separate mathematical verification pass. This is post-exploration specification, not preregistration. Commit before new systematic targeting/measurement results. Earlier findings and all prior artifacts remain frozen. No new LLM trajectories, paid inference, participants, outreach or full manuscript. The separate fresh-context AI reviewer is not an external human peer reviewer.

## Module 1: independent mathematical verification

The reviewer receives only the original source fraction, physical C/y constraints, task grouping and persistent q box. It saves a new derivation before opening the old certificate. It then verifies correctness, necessary/sufficient lower-bound equality conditions, witness versus bound exactness, ties/degeneracies/interior minima, alternative recognition models, primary-source optimization overlap and conditional cost/joint extensions. Files: `docs/verification_v4_*`, `scripts/verification_v4_independent.py`, `results/research_v1/verification_v4/`. Stop when correctness, scope and established-method relationship are documented; no pressure for a novel/exact general result. This pass has already found no invalidity in the conservative certificate and has identified non-sharpness and tie/interior counterexamples. It precedes the new numerical targeting designs below and does not select their outcome parameters.

## Foundation and meanings

The source estimand, exclusions, task clusters and honest-effort budget remain unchanged. The 17 configurations yield 408 pair-budget comparisons, including 136 at b=.005. The original classifications concern conservative bounds and feasible witnesses; true cost/joint minima are not all identified. The target strict reversal is M<−.0001, with order reporting tolerance 1e-6; this separates meaningful numerical sign from optimizer padding. Equality/elimination and strict reversal remain distinct.

Existing artifacts support new constrained recognition analyses, shared-field replay and conditional uncertainty-set contraction. They do not reveal human probabilities, investigation times, actual measurement outcomes or a prior over them. Exact cost/joint optimization and actual optimal human-study allocation must not be assumed feasible.

## Common implementation and verification gate

Create new general-polytope recognition code, leaving the earlier solver unchanged. Allow heterogeneous q intervals and linear Aq≤b, using Charnes–Cooper and coordinate-specific McCormick relaxations with branch intervals in B safety. Retain primal/dual residuals, widths, node-limit/infeasibility flags and witnesses. Test against exact all-success linear programs, existing solver outputs, small enumerations and independent numerical checks before corpus use. Use tolerance 1e-6, at most 512 nodes, 1e-8 padding. A bracket not meeting tolerance remains a bracket.

For measured cost intervals, use the intersection of original ratio-set rate envelopes and an outer box-plus-action-weighted-mean relaxation. Exact fixed-policy box effort extrema follow fractional-knapsack filling by alerts/exposure; outward inversion gives valid cost-policy envelopes. This deliberately sacrifices sharpness rather than silently treating costs independently. Check all retained hypothetical truth fields against every envelope and all claimed order intervals.

## Module 2: minimum targeting

Keep distance, failure mass, concentration, alignment and dependence separate.

1. **Uniform-reference distance.** For all 408 pairs compute numerical breakdown brackets by bisection of a nested q set. Analyze (a) distance epsilon from perfect recognition q=1; (b) L-infinity distance delta from uniform q=.75, with original q∈[.5,1] and attack-exposure-weighted mean exactly .75. Delta ranges [0,.25]. This second condition changes heterogeneity/allocation while holding average recognition fixed. No strict reversal at the endpoint is censored or bounded, not assigned an invented finite root.
2. **Minimum failure mass.** Under q∈[.5,1], constrain attack-exposure-weighted mean failure ≤rho and bracket the first strict reversal for rho∈[0,.5]. This is amount of failure, not concentration. Distinct source attempt weights are retained.
3. **Failure support and concentration.** At epsilon=.5, bound the number of tasks needing any recognition failure using the top-k positive source gradients plus the conservative remainder, and explicitly feasible top-k assignments. These are k lower/upper bounds, not general mixed-integer optima. Separately fix unweighted task mean failure .25 and bound the minimum failure HHI required for reversal. A necessary linear source-gradient condition gives a convex-QP lower bound; a sufficient condition or a verified source witness gives an upper bound. Solve the QP by waterfilling with an explicit feasible Lagrange-dual lower objective. Fixed-mean HHI is equivalent to a particular L2 dispersion; it is not interchangeable with support, L-infinity distance or correlation.
4. **Alignment.** Reuse the fixed-marginal v3 recognition paths to bound the smallest Pearson alignment with the source contrast gradient: analytical necessary correlation is a lower bound, the least observed strict-reversal correlation a feasible upper bound. The domain is that saved q multiset and retained-variant blocks. Do not call a path point globally minimum targeting. Cost-only minimum-ratio brackets remain conservative; use the same theory/witness search rather than inventing a sharp joint solver.
5. **Cost–recognition dependence.** Pearson dependence is undefined for constant costs or q, and zero covariance is not independence. On the 147 tasks with included honest/attack counterparts, fix each primary-budget saved joint cost field and constrain the centered cost–q cross-moment. First test zero covariance, then bracket minimum absolute covariance within that fixed field if necessary. For the full variable-cost problem this supplies feasible upper bounds; zero gives a zero lower/upper result to numerical tolerance, while a nonzero fixed-field minimum does not prove a global positive minimum. Repeat the zero-moment test with the three unmatched attack tasks fixed at q=.75 as a missing-link diagnostic. Do not claim empirical human dependence or silently transport investigation costs to unseen attack evidence.
6. **One shared field across the leaderboard.** At the primary budget take all existing recognition-only, cost-only and K=1.5/2 joint witnesses as a declared candidate pool. Apply each complete common c/q assignment to every monitor, retaining actual rankings and all 136 comparisons. Select the global illustrative field lexicographically by largest number of original gaps ≥.01 strictly reversed, then all reversals, then stable field ID; retain every candidate. This is a feasible search, not the maximum possible ranking disruption.
7. **Bounds on simultaneous disruption.** Use D(c,q)=max(||c−1||_infinity,4||q−.75||_infinity) within C_2×Q_.5. Its zero reference is uniform .75 recognition, not perfect auditing. Replay common-field straight paths on the frozen six-point grid. Bound the radius needed for at least k∈{1,5,10,25,50} simultaneous reversals from below by counting individually certified preserved comparisons over the D ball, and from above by an actual common field on a tested path. The D-ball lower certificates use outer cost envelopes and constrained q boxes. They are not claimed sharp. A baseline ordering change at D=0 is reported rather than suppressed.

Refinement recorded before finer-radius results: the initial six-point joint-radius grid can give zero lower bounds solely because its first nonzero radius is .1. Bisect the count-of-protected-comparisons boundary to .001, and refine an already-feasible common-field path endpoint without claiming a global path minimum. Save these as supplementary bounds; keep the original grid. This improves numerical resolution without changing an assumption set or selecting more reversals.

Root bisection records last certified-impossible and first feasible points; numerical ambiguity retains a wider interval. No negative lower bound is treated as existence. No root is reported minimal without its certified/feasible bracket. Module 2 stops at informative bounds or an explicit account of why costs, joint dependence or combinatorial targeting remain weakly bounded.

## Module 3: conditional measurement prioritization

### What is and is not a measurement

Costs are normalized to honest-action-weighted mean one. Learning that normalized mean adds no information; learning absolute seconds would require specifying an external time budget. One audit gives a binary recognition outcome, not a case's q. Therefore 10/25/50 primary budgets mean **hypothetical scalar case-parameter interval revelations**, not that many actual human investigations. Provide a separate simultaneous-binomial precision/resource calculation showing this gap. Do not simulate arbitrary human outcomes or assert actual study value from oracle data.

Use three clearly hypothetical shared truths: uniform c=1,q=.75; seeded bounded c with ratio≤1.5 and separately seeded q∈[.5,1]; and the selected common adverse K≤1.5 field from Module 2. These are controls, not fitted human distributions. Analyze starting prior C_K×Q_.5 at K=1.5 and 2, both containing each truth.

### Global parameter restrictions

Compare baseline; normalized mean-cost revelation (identical); a ratio upper bound equal to true ratio plus .05 capped by prior; mean recognition within .025 of the hypothetical truth; and a global q range padded by .05. These are nested hypothetical oracle restrictions. Also evaluate a **separate best-case conditional dependence probe** after the full cost field is known: constrain matched-task mean q and centered cost–q cross-moment around the truth. Cost–q dependence while both fields are unknown is bilinear and is not claimed identified or tightly solved by this probe. No actual field can be learned from a single global statistic without those stated assumptions.

### Case selection and allocation

Each query reveals either one honest-case normalized cost within ±.1, or one attack-task q within ±.05, intersected with the prior. Human time/recognition units and honest/attack evidence differ; the query pools are not asserted to have equal investigation cost. Evaluate recognition-only, cost-only and a 50:50 split of 10/25/50 scalar queries. Distinct queries use nested prefixes of a fixed ranking. Strategies: summed nominal source-gradient disagreement for q and nominal audit-allocation disagreement for costs; plus three seeded random orders. Strategies use no unseen hypothetical truth values.

For every state calculate two-sided source-margin outer intervals for all 136 pairs: solve A-low/B-high for lower and reverse B-low/A-high for upper. An order is resolved only when every admissible field agrees on its sign. A feasible reversal alone is not resolution. Report certified original/reversed orders, unresolved orders and width summaries; all intervals must contain the actual hypothetical truth margin. Intersect valid bounds from nested information states to retain prior certificates despite finite optimizer tolerances, preserving raw bounds too.

### “Optimal” means a stated objective

For recognition at a frozen linear contrast, total interval-width upper bound is sum_g width_g * sum_pairs |h_pg|. With a guaranteed query residual width 2*.05 and equal query prices, selecting the largest additive width reductions is globally optimal for this **linear, independent-box minimax width surrogate**. Prove this exchange argument and compare with random selection and an outcome-known surrogate upper benchmark. The nonlinear source metric, coupled mean/ratio sets, order-certification count and actual investigation effort are different objectives. Do not call the surrogate ranking optimal human-study allocation or claim a globally optimal 10/25/50 nonlinear design. Record the best of the three tested cost/q splits as hindsight performance among candidates, not an optimal policy.

Module 3 stops when it is established whether these conditional strategies consistently narrow intervals/resolve orders across truths and prior sets, including ties/no gain. If actual empirical measurement priority is not identified, say so. A negative/conditional result is successful completion.

## Reproducibility, preservation and completion

Separate modules: verification artifacts; `src/research_v1/targeting_v4.py` and targeting results; `src/research_v1/measurement_v4.py` and measurement results, supported by a general-q polytope solver. New systematic outputs under `results/research_v1/targeting_measurement_v4/`. Preserve all original results and the technical note; hash tracked pre-existing files except the research index and append-only decision log. The fresh review's new files are independently owned and excluded from that baseline until handed off.

Tests: general-q null/reference LPs, side constraints and infeasibility, source signs versus original solver; QP primal/dual objectives and exhaustive small examples; support bounds, strictness/ties; box-cost effort versus LP/enumeration and truth containment; shared-field rank consistency; query-set inclusion and interval containment; query surrogate optimum versus exhaustive selection; binomial precision arithmetic. Complete all primary rows and save witnesses/bounds/config IDs. No inference from task-population p-values or invented priors. Inspect scientific figures and write separate module reports plus a combined skeptical conclusion and completion ledger.

| Module | Status | Stop evidence |
|---|---|---|
| Fresh mathematical verification | Complete | Blind first derivation, equality theorem, counterexamples, primary-source comparison; 30618 rational cases / 142884 vertices |
| Constrained solver and utilities | Complete | 9 new semantic tests; full suite 71 passed; scaled primal/dual checks |
| Minimum targeting | Complete | 1224 root brackets, support/HHI/covariance bounds, 544 common fields and simultaneous-radius enclosures |
| Measurement priorities | Complete | 264 states / 35904 pair intervals, query comparisons, precision gap and explicit non-optimality limits |
| Completion | Complete | 560 protected files unchanged; numerical validation passed; four figures inspected; reports and witnesses retained |

Pause for a material baseline/correctness failure or a claim that needs unsupported identification. Routine failed code/tests are fixed before interpretation. Tight optima that cannot be established are reported as bounded/unresolved, not silently approximated. No full manuscript is included.
