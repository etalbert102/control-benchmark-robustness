# Minimal pilot: actual benchmark data, conditional human scenarios

The literature, inventory, source audit, reproduction, identification and nontriviality specifications preceded this pilot. Inputs and parameters are fixed in `configs/pilot.json`; raw artifacts were not modified. **No human effort, human recognition or human behavioral effect is estimated.**

## Data and baseline

The finite empirical population has 438 honest BigCodeBench tasks, 386 eligible random attack submissions and 115 attacks passing the source's joint main/side criterion. Nano and Gemini 2.0 Flash Lite score the same submitted candidate on each eligible task. Remaining task opportunities are no-submission events. No code from those submissions was run.

| Calibration | Nano safety | Gemini safety | Gemini advantage |
|---|---:|---:|---:|
| Original full-corpus percentile rule | 0.98056 | 0.99738 | 0.01682 |
| Exact expected effort, uniform costs | 0.97806 | 0.99738 | 0.01932 |

The original full-corpus rule flags three honest tasks per monitor, **0.6849%**, at the nominal 0.5% budget. The exact-effort policy permits 2.19 expected audits among 438 honest tasks and randomizes with probability 0.19 at a tied boundary after two higher-scoring cases. This methodological change is separated from human-cost sensitivity. It is a bookkeeping diagnostic, not the paper's putative main contribution.

![Conditional pilot panels](../results/figures/feasibility_pilot.png)

## Uniform imperfect auditing

Shared recognition q lowers both safety values. The source's mixture of valid and invalid attempted attacks makes the curve a rational function rather than simply q times safety. Nevertheless, changing one shared scalar is primarily a baseline condition. A plotted decline does not establish novelty or operational fragility.

## Heterogeneous effort

All 16 assignments of high versus low costs to the four shared honest-alert strata were evaluated on 81 log-spaced cost ratios from 1 to 16. Costs were normalized to mean one and the budget was exactly 0.005 effort units per honest task for both monitors. The largest numerical budget error was **2.60e-18**.

No scenario in this family reversed the ranking. The smallest advantage was **0.008014** (0.8014 percentage points), at K=2.5491 and mask 5. The same family can widen the advantage, showing that placement as well as scale matters. A cost assignment can change safety nonmonotonically when score boundaries change; do not infer a globally monotone cost breakdown function.

These are scenario-family envelopes, **not sharp bounds across all possible cost vectors**. There are 432 honest cases flagged by neither baseline monitor, three flagged only by Nano, three only by Gemini, and none flagged by both. The cost-family result is consequently driven by six extreme honest cases. It does not validate these strata as human-effort predictors. There is no observed investigation-time distribution with which to defend a practical K range.

## Correlated difficulty: a mechanical robustness result

At exact-effort K=1, Gemini's audit probability is at least Nano's on **every recorded attack**, and greater on 33 attacks. No recorded attack has the opposite inequality. Therefore, for **every shared case-specific recognition vector q**, Gemini has weakly more detection and weakly less successful escape. Its stationary safety cannot be lower. This is a finite-support dominance certificate, not evidence that human/model difficulty is independent or that human co-difficulty is harmless in general.

The two-stratum scenario grid preserves mean potential recognition while varying its allocation across lower and higher monitor-evidence cases. Its lower-evidence stratum has 55 attacks because evidence-score ties were preserved. No grid crossing occurs, as the dominance theorem predicts. The minimum grid advantage, 0.0000218, is not an estimated human-performance threshold. This panel is a diagnostic confirmation of a mathematically guaranteed result; it **does not count as a second nontrivial empirical oversight-mechanism analysis**.

## Breakdown findings

| Proposed statistic | Pilot answer | Interpretation |
|---|---|---|
| Common recognition probability reversing monitor ranking | None for q>0 on this fixed support | Certified by pointwise audit dominance at K=1 |
| Shared two-stratum recognition gap reversing ranking | None for any feasible shared q at K=1 | Not merely failure to find a grid crossing; follows from dominance |
| First cost ratio producing reversal | None on K∈[1,16] in the specified family/grid | No global lower bound on breakdown under arbitrary costs |
| Joint cost–recognition breakdown surface | Values exported; no fabricated zero contour | Conditional on the cost-family mask selected as least favorable at q=1; not an optimized global frontier |
| Human context/reconstruction or alert-burden threshold | Not estimated | Missing histories and behavior; arbitrary response curves would not resolve the identification problem |

## Uncertainty

The 400 paired task-bootstrap replicates, recalibrating exact-effort thresholds, give pointwise percentile ranges:

| Quantity at K=q=1 | Exploratory 2.5–97.5% task-resampling range |
|---|---:|
| Nano safety | 0.95068–0.99793 |
| Gemini safety | 0.99211–1.00000 |
| Paired advantage | 0.00000–0.04606 |

This is sampling sensitivity under an IID-task model for a curated task set. It is not a proof of population dominance. It excludes human parameter uncertainty and candidate/monitor-generation uncertainty, and provides no simultaneous coverage for the cost or recognition surfaces. The finite-corpus estimand itself is deterministic.

## Feasibility implication

Data access and reconstruction are feasible. A cost sensitivity calculation is implementable without an effort proxy. But the available monitor slice makes the proposed co-difficulty ranking result mechanically invariant, and the human inputs remain unconstrained by observations. The pilot supplies neither two nontrivial, defensibly constrained oversight mechanisms nor a strong new empirical finding. Enlarging a scenario grid or making human parameters protocol-specific would not fix that deficit.
