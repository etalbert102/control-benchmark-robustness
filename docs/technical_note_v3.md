# Beyond Perfect Auditing

## How human-review assumptions change AI monitor comparisons

Technical note · version 3 · 6 December 2026 · updated through analysis commit e281800

**Finding:** Many monitor comparisons survive bounded oversight failures, while others can reverse when investigation effort and recognition difficulty fall on particular cases. The results are conditional stress tests. Human performance was not measured.

### What is being compared?

A monitor flags an agent's suspicious actions for human investigation. The selected Control Leaderboard data contain **591 ordinary and 587 attack runs** after source exclusions. Attacks cover 150 underlying tasks. Seventeen monitor configurations produce 136 pairs.

We reproduced **340 released safety values** and reconciled scores with original logs. The safety score describes repeated attempts ending in safe interception or successful harm; it is not ordinary attack recall.

### What assumptions change?

**Costs:** Effort per flagged action varies across cases but is shared across monitors. Average cost is normalized to one. A cost ratio of two caps the most expensive review at twice the cheapest. Thresholds are refit to the same expected honest-action effort.

**Recognition:** Reviewers may miss harmful behavior. Recognition probabilities are shared across task variants and monitors assumed to expose equivalent evidence. Difficulty persists within an attempt; repeated reviews do not give independent recognition chances.

![Conditional outcomes for all 136 monitor pairs](../results/research_v1/technical_report_v3/figures/comparison_outcomes.png)

*Figure 1. Primary budget: effort equivalent to reviewing 0.5% of ordinary actions. Teal: ordering survives every allowed assignment according to a numerical bound. Orange: an allowed reversal exists. Gray: unresolved. Each pair may use a different assignment. These are hypothetical conditions, not measured human accuracy or cost ranges.*

Simple starts **4.07 percentage points** ahead of Strong (same model). That lead survives a cost ratio of 1.5 or a 50% recognition floor separately. Together, these changes permit a **0.34-point reversal**.

<!-- pagebreak -->

## What the latest analyses add

### 1. The mathematics is valid within its stated scope

A fresh-context AI reviewer derived bounds before reading the existing proof. The recognition certificate passed review and **30,618 checks using exact fraction arithmetic**, plus additional tests. It is generally conservative: its bounds can leave settled comparisons unresolved. The mathematics adapts established optimization methods. This is not independent human peer review.

### 2. The starting score difference matters, but is incomplete

Statistics about which cases monitors catch did not consistently improve prediction beyond starting score gaps and budget when testing on held-out monitors. Nevertheless, at the same 50% recognition floor, a comparison starting **5.60 points ahead can reverse**, while another starting only **1.44 points ahead is protected**. Which cases distinguish the monitors also matters.

At cost ratio two and recognition of at least 50%, one shared assignment reverses **17 comparisons, including seven with starting gaps of at least one point**. A different assignment reverses 15, including nine larger gaps. These are feasible examples, not proven maximum counts. Controlled reassignment generally produces fewer larger-gap reversals; no result estimates how likely human difficulty is to align this way.

### 3. Missing information can be prioritized—conditionally

Selecting cases where monitors disagree narrowed uncertainty more than the random mean in **54/54 tested settings** and certified more orderings in **50/54**. But the units were hypothetical precise disclosures of a cost or recognition probability, not human investigations. No reversed orderings were certified in these measurement experiments, even where the hidden pattern contained reversals. Optimal allocation of 10, 25 or 50 actual human investigations remains unknown.

### Interpretation and next steps

The results concern fixed recorded behavior. They do not identify adapting attackers, changed agent behavior, total workload or usefulness. Human parameters remain unmeasured, and sharing recognition requires comparable evidence. Some cost/joint bounds remain loose.

The saved validation has **71 passing tests**, with original results preserved. The study supports source-faithful robustness reporting and conditional measurement guidance. It does not establish a new general optimization theory or submission readiness.

**Feedback sought:** Does the repeated-attempt safety model fit the intended decision? What evidence should a reviewer receive? Which shared cost and recognition bounds would be useful operationally? External human review and tighter consequential cost/joint bounds remain priorities.

**Read and reproduce:** The [full plain-language report](technical_report.md) includes equations, evidence links and commands. The [repository](https://github.com/etalbert102/control-benchmark-robustness) is private; access or an owner-supplied copy is required. No new inference, human experiments or paid API/cloud services were used.
