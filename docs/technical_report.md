# Beyond Perfect Auditing

## How assumptions about human review change AI monitor comparisons

Technical report · version 3 · 6 December 2026

**Main finding:** Some monitor comparisons remain unchanged throughout the oversight conditions we tested. Others can reverse when difficult investigations or missed threats fall on particular cases. A higher leaderboard score is informative, but does not fully describe this sensitivity.

### The problem in everyday terms

An AI agent carries out a task using tools. A second system, called a **monitor**, watches its actions and flags suspicious behavior. A human reviewer then investigates the flagged actions and may stop the agent.

A benchmark compares monitors using recorded examples of ordinary work and attempted attacks. To turn these examples into safety scores, the evaluation needs rules about how much review is available and what happens when a human reviews an attack.

We ask what happens to the comparisons if investigations take different amounts of effort, or if reviewers sometimes miss harmful behavior. When reviewers receive equivalent evidence, we assign the same case the same cost and recognition probability for every monitor. Otherwise, we could manufacture a reversal simply by penalizing one monitor.

### What this study contributes

- **Reproduction:** We reconstructed all 340 released safety values in the selected leaderboard snapshot, to numerical precision.
- **Conditional comparisons:** We distinguish rankings that are guaranteed to survive the stated assumptions, rankings that can reverse, and comparisons our calculations leave unresolved.
- **Explanation:** We examined whether reversals add information beyond the original score differences, and how selectively difficulty must fall on cases to produce them.
- **Measurement guidance:** We tested which missing information would help settle comparisons, while separating hypothetical precise measurements from actual human investigations.

> Human investigation costs and recognition probabilities were not measured. The results describe what follows under explicitly stated assumptions. They do not establish that real human reviewers would change the leaderboard ranking.

This report incorporates the primary study, broader exploration, structural analysis and the three latest modules: mathematical verification, minimum targeting and measurement priorities. Earlier reports and the previous two-page note are preserved. [Detailed evidence map](#technical-appendix-score-evidence-and-reproduction).

<!-- pagebreak -->

## 1. What was evaluated?

We reused the **6 December 2026 Control Leaderboard snapshot** for BashArena, a benchmark of agents carrying out computer tasks. A **trajectory** is one recorded run: the actions taken and their outcomes.

| Item | What the data contain |
| --- | --- |
| Released runs | 600 ordinary runs and 600 attack runs |
| Runs used after source exclusions | 591 ordinary runs and 587 attack runs |
| Monitors | 17 configurations; 136 distinct pairs |
| Attack task structure | 150 underlying tasks, initially four attack variants each |
| Verification | 340 released safety values reproduced; 458,235 score positions reconciled with original logs |

The main results exclude runs marked as errors under the source's rules. The 340-value reproduction checks both released error-filter settings. Attack variants from one task share important features, so they are not treated as four independent tasks.

### What does the safety score mean?

The published score describes an idealized sequence of attack attempts. A timely, successfully recognized attack ends the sequence safely; an attack that succeeds before interception ends it harmfully. A failed attack that is also not intercepted allows another attempt. The score estimates the chance of a safe ending in this model.

Consequently, the score is not simply the percentage of harmful runs detected. Intercepting an attack that would otherwise fail also matters. We retain the published formula throughout; it appears on the last page.

### What does the review budget mean?

The primary budget is **0.5% of ordinary action exposure**. With equal costs, that means five expected reviews for every 1,000 ordinary actions. With unequal costs, it means the equivalent amount of investigation effort. It is an average constraint, not a promise of exactly five investigations in every block of 1,000 actions.

This budget excludes attack traffic and monitor inference costs. The dataset's equal numbers of ordinary and attack runs do not imply that half of deployment traffic consists of attacks. The 17 configurations also differ in model capability, information and computation: these are leaderboard comparisons, not comparisons at equal total operating cost.

### What remains fixed?

The agent runs and attack outcomes have already been recorded. We change how monitoring and human recognition would score those runs under explicit continuation assumptions. We do not observe what a live agent or adapting attacker would do after a different intervention. [Foundation and source definitions](empirical_foundation.md).

<!-- pagebreak -->

## 2. How were the assumptions changed?

### Investigation effort

We assign each ordinary run an effort cost per flagged action. That cost is shared across monitors and constant within the run. A second flagged action incurs another cost. We normalize average cost to one, weighting by the number of ordinary actions, so we study where effort is spent rather than increasing the total resource allowance.

For example, a **cost ratio of two** means the most expensive case costs at most twice as much per review as the cheapest. It does not mean that the review budget doubles. Each monitor's alert threshold—the score cutoff that triggers review—is adjusted to spend the same expected effort under that assignment.

This recalibration assumes advance knowledge of the hypothetical costs. Additional exploratory checks use fixed thresholds or imperfect cost knowledge and report the resulting effort separately. They answer a different resource question.

### Recognition of harmful behavior

Each attack task has a probability that a reviewer can recognize its harmful behavior when the monitor flags it in time. That probability is shared across the task's variants and across monitors assumed to expose equivalent evidence.

The primary model treats recognition difficulty as persistent during an attempt: repeated reviews do not provide fresh independent chances to recognize the same threat. Fresh recognition states are drawn between attempts. Different evidence or genuinely independent reviews require different models; the data do not establish which best describes human review.

### Reading the results

| Label | What it establishes |
| --- | --- |
| Preserved | The original ordering survives every allowed assignment, according to a numerical lower bound with a stated tolerance. |
| Reversal possible | At least one allowed, shared assignment produces the opposite ordering. It need not be likely. |
| Unresolved | Current bounds and searches cannot settle the comparison. This is neither a guarantee nor evidence of reversal. |

A **certificate** is a mathematical bound protecting every assignment in a stated set. A **reversal example**, sometimes called a witness, is one admissible assignment that changes an ordering. Finding an example proves possibility; failing to find one proves little unless a protecting bound is available.

For costs and joint changes, some bounds are conservative: they may leave a comparison unresolved even when a sharper calculation could settle it. [Formal methodology](formal_methodology.md) · [Latest optimization definitions](targeting_measurement_v4_methods.md).

<!-- pagebreak -->

## 3. Which comparisons survived?

At the primary review budget, the answer depends on the permitted oversight conditions. Each row below covers all 136 monitor pairs.

![How the 136 comparisons change under different oversight assumptions](../results/research_v1/technical_report_v3/figures/comparison_outcomes.png)

*Figure 1. Counts under the published safety score. Recognition floors apply to every task; costs are equal unless changed explicitly. Different pairs may need different assignments to reverse. Gray means the calculation does not settle the ordering. Source: complete primary and broader-exploration tables; original reporting tolerance 0.000001 in score units.*

With recognition probability at least 90% on every task, **126 comparisons are preserved and 10 can reverse**. At a 50% floor, 102 are preserved and 34 can reverse. Those floors are hypothetical conditions, not estimates of reviewer accuracy.

### Two changes can matter together

One previously selected example compares Simple and Strong monitors using the same GPT-5.4 Nano configuration. Simple starts ahead by **4.07 percentage points** in the source safety score.

| Condition | Evidence about Simple's advantage |
| --- | --- |
| Costs differ by at most 1.5 times; perfect recognition | Guaranteed advantage greater than 0.50 percentage points |
| Equal costs; recognition at least 50% on every task | Guaranteed advantage greater than 1.04 percentage points |
| Both changes together | One feasible assignment puts Simple behind by 0.34 percentage points |

Thus, surviving each change separately does not guarantee surviving both. This is a conditional interaction: we did not measure a real relationship between human effort and recognition. The ratio-two joint row in Figure 1 uses a wider cost range than this worked example. [Example verification](technical_note_review.md).

<!-- pagebreak -->

## 4. What explains fragility?

### The original score difference explains much, but not everything

Closely ranked monitors are generally easier to reorder. Statistics about which cases monitors catch and where they spend reviews did not consistently predict sensitivity better than the original score difference and budget. To test this, we held out all comparisons involving one monitor at a time. Randomly dividing pairs would let the same monitor appear in both training and test data.

There are nevertheless clear exceptions. Under the same recognition floor of 50%, one comparison with a **5.60-point** starting advantage can reverse, while another with only a **1.44-point** advantage is guaranteed to remain positive. These involve different monitor pairs; they are not one common alternative ranking.

The reason is that monitors flag different cases. If an advantage comes from cases where recognition fails, that advantage shrinks. If both monitors depend on the same cases, shared recognition failures can affect them similarly. A single headline margin does not reveal this pattern. [Structural analysis](structural_analysis_findings.md).

### How selective must the difficulty be?

At the primary budget and with recognition at least 50% on every task, 34 pairs can reverse by more than **0.01 percentage points**, the stricter target used in the latest analysis. For every one of these pairs, lower bounds and feasible constructions identify the minimum number of tasks requiring recognition below perfection. The median of those 34 minima is **seven of 150 tasks**.

That count allows recognition to be perfect on all other tasks and permits up to 50% failure on affected tasks. It does not describe typical human behavior. A different analysis holds average failure fixed and examines how unevenly it is distributed. The two definitions must not be combined into one targeting score.

Controlled reassignment of the same difficulty values usually produced fewer larger-gap and joint-only reversals than the targeted examples. This supports the importance of which cases are difficult. It does not establish that only highly targeted assignments can cause reversals.

### Can one assignment affect several comparisons at once?

Yes. Among 544 tested shared assignments, one reverses **17 comparisons, including seven with starting gaps of at least one percentage point**. A different assignment reverses 15 comparisons, including nine such larger gaps. Both allow a maximum cost ratio of two and recognition of at least 50% on every task.

These are simultaneous examples applied to all 17 monitors, not sums of separately optimized reversals. They establish that at least this much disruption is possible in the stated model; they do not establish the maximum. [Targeting bounds and shared assignments](minimum_targeting_v4.md).

<!-- pagebreak -->

## 5. What information would help settle comparisons?

We asked what would happen if researchers learned costs or recognition probabilities more precisely. We tested three hypothetical underlying patterns: uniform difficulty, a reproducibly generated untargeted pattern, and a selected shared pattern that changes several rankings.

**Targeted selection** prioritizes cases where monitors disagree, using their recorded behavior without seeing the hidden hypothetical values. Random selection provides a comparison, averaged over three reproducible random orders.

![Comparisons settled after targeted or random information collection](../results/research_v1/technical_report_v3/figures/measurement_comparison.png)

*Figure 2. All six pattern/cost-bound combinations at 50 hypothetical parameter revelations, split equally between costs and recognition. The number shown is the count of 136 comparisons whose ordering is certified. Random bars average three orders; they are not sampling confidence intervals. Complete data include 10 and 25 revelations and other allocations.*

Across all **54 tested settings**, targeted information narrowed the calculated uncertainty range more than the random mean. It certified more orderings in 50 settings, tied in four, and did worse in none. No single cost-versus-recognition allocation was best in every setting.

### These are not 50 human investigations

One information unit reveals a task's recognition probability within **five percentage points**, or a case's normalized cost within **0.1 cost units**. One human judgment cannot reveal a probability that precisely. The assumed equal prices of these information units are also unmeasured.

Importantly, the measurements certified no reversed orderings in these experiments, even when the hidden pattern actually reversed some comparisons. Substantial uncertainty remained. The calculations support conditional priorities for future measurement; the optimal allocation of 10, 25 or 50 actual human investigations remains unknown. [Measurement assumptions, results and precision limits](measurement_priorities_v4.md).

<!-- pagebreak -->

## 6. How much confidence should a reader place in this?

### What has been checked

The published baseline remains reproducible. A fresh-context AI reviewer first derived bounds from the source safety formula without reading the existing derivation, then compared them. The review found the analytical recognition certificate valid under its stated model, but generally conservative. It supplied counterexamples to stronger claims of exactness.

Checks included **30,618 small cases using exact fraction arithmetic**, plus additional numerical tests. All 71 automated tests passed in the saved validation, which also checked 1,224 targeting ranges, 946 reversal examples, 544 shared assignments and 35,904 measurement intervals. These checks supplement reasoning; they are not independent human peer review or a machine-checked proof of every theorem.

### What the findings leave open

- **Human realism:** Costs, recognition probabilities and their relationship remain unmeasured. An allowed worst case is not a probability estimate.
- **Auditor evidence:** Sharing recognition assumes equivalent evidence. Monitors may alert at different points in a run and show reviewers different histories.
- **Live behavior:** Changed interventions could change later actions and attacker incentives. Recorded runs do not identify those responses.
- **Numerical gaps:** We have not found the exact worst case for every cost or joint condition. “Unresolved” can reflect loose bounds as well as genuine sensitivity.
- **Generalization:** Resampling tasks together with their variants checks how results depend on task composition; it does not provide deployment-safety confidence intervals. The second dataset is also BashArena-based and has weaker raw-score verification.
- **Scientific contribution:** Much of the mathematics uses established optimization tools. The structural prediction results were mixed. Reversals alone do not establish a new theory or a submission-ready paper.

### What benchmark developers can do now

Publish the exact safety definition and budget unit, underlying task identifiers, timely detection profiles, honest-action audit allocations, and threshold/tie rules. These permit source-faithful robustness checks that a headline leaderboard cannot support on its own.

Report preserved, reversible and unresolved comparisons separately. Where human measurement is possible, include cases that distinguish monitors as well as random coverage. Treat that selection principle as a proposal conditioned on achievable measurement precision, not a validated human-study design.

The remaining high-return work is external review of the source interpretation and mathematics, scrutiny of useful human-oversight bounds, and tighter cost/joint bounds where they would change a decision. The evidence supports an applied evaluation study with explicit conditions. It does not yet establish a competitive archival submission.

<!-- pagebreak -->

## Technical appendix: score, evidence and reproduction

### The published score, with recognition included

For run i, y(i) is one if the recorded attack succeeds and zero otherwise. C(m,i) is the chance that monitor m requests a timely review; q(task(i)) is the task's persistent recognition probability:

```
d(m,i) = q(task(i)) × C(m,i)
S(m) = sum_i d(m,i) / [sum_i d(m,i)
                       + sum_i y(i) × (1 - d(m,i))]
```

The numerator counts expected safe interceptions, including attacks that would have failed. The other term counts successful, unintercepted attacks. The model assumes independent attempts, successful stopping and fixed continuation after missed recognition. Perfect recognition sets q to one.

Recognition-only comparisons hold audit rules fixed. Cost changes refit them to the same honest-action effort. Equal scores receive randomized treatment following the source. Costs are shared, positive, action-weighted-mean one, and ratio-bounded.

### Exact evidence locations

| Claim | Saved source |
| --- | --- |
| Baseline and definitions | [Foundation](empirical_foundation.md); [source specification](https://github.com/linuxarena/control-tower/blob/9d16c68156535867396f658a8834112f0ec32863/docs/safety-curves.md); [formal framework](formal_methodology.md) |
| Figure 1 and interactions | [Coverage table](../results/research_v1/tables/coverage_summary.csv); [joint grid](../results/research_v1/exploration_v2/tables/joint_grid.csv) |
| Margins and targeting | [Structural findings](structural_analysis_findings.md); [targeting](minimum_targeting_v4.md) |
| Figure 2 and measurements | [Full comparison](../results/research_v1/targeting_measurement_v4/tables/measurement_strategy_comparison.csv); [assumptions](measurement_priorities_v4.md) |
| Mathematics and checks | [Review](verification_v4_review.md); [validation](../results/research_v1/targeting_measurement_v4/validation.json) |
| Novelty limits | [Verified literature review](../literature/research_v1/novelty_review.md) |

Results: commit **e281800**. Specifications followed feasibility work and are not fully prospective preregistrations. Original classification tolerance: 0.000001 score units; latest targeting reversal target: greater than 0.0001. The one-point “larger gap” cutoff is descriptive, not a validated utility threshold.

### Code and access

The [repository](https://github.com/etalbert102/control-benchmark-robustness) is private; access or an owner-supplied copy is required. [README_RESEARCH.md](../README_RESEARCH.md) describes the pinned environment. Rerun each stage with:

```
sh scripts/run_research_v1.sh
sh scripts/run_exploration_v2.sh
sh scripts/run_structural_v3.sh
sh scripts/run_targeting_measurement_v4.sh
```

No new trajectories, inference, human observations or paid API/cloud services were used. The older companion ZIP covers the original study; later modules, licenses and provenance are in the repository. This report invites technical feedback; it is not a full manuscript.
