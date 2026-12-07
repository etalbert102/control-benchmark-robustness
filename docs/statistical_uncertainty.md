# Statistical uncertainty and dependence

The primary result is descriptive robustness of a fixed, released corpus, not inference to a population of real deployments. Original human oversight costs and recognition are unmeasured. Sensitivity-set width is not a sampling confidence interval. The code reports these sources of uncertainty separately.

## Dependence and resampling unit

The source has 600 honest tasks and 600 attack trajectories from 150 main tasks with four side variants. The attacked tasks are a subset of the honest tasks. Evaluation errors remove nine honest trajectories and thirteen attack trajectories; exclusion does not erase their original cluster identities. Resampling starts from the full task roster, then carries the observed/error-filtered records belonging to each draw. Three attacked tasks lack an included honest counterpart, leaving147 paired included honest records; this is missingness, not450+150 complete pairs after filtering.

`research_v1.core.resample_indices` samples150 attacked task clusters with replacement and 450 honest-only task clusters separately. All four original attack variants (or their retained subset after source errors), the honest counterpart when available, and all monitor scores receive the same task multiplicity. A second analysis samples105 attacked and 315 honest-only tasks without replacement (70%). Shared task-recognition parameters are aggregated using the resulting attack exposure weights; duplicated records are not assigned independently chosen q values. Honest policy thresholds, randomized boundary shares, recognition optimization and cost certificates/witnesses are recomputed, rather than resampling precomputed pairwise outcomes. Tests explicitly check cluster multiplicities and monitor pairing against direct reconstruction.

The two strata preserve the original benchmark sampling design; they are not estimates of deployment attack prevalence. Model/provider randomness has only its recorded draws and is not independently resampled. Attack variants share a task but their measured outcomes are not assumed interchangeable. The benchmark's curated tasks and selected attacks are not a demonstrated random sample of a deployment environment.

## Statistics and selected uncertainty diagnostics

The committed plan selects three smallest and three largest nominal margins at the primary budget, excluding ties, plus the previously inspected same-model Simple/Strong comparison. All seven selected pairs are named in `results/research_v1/tables/stability_selected_pairs.csv`. The small and large extremes intentionally diagnose margin dependence; they do not estimate the average uncertainty of all 136 comparisons. Report120 seeded paired bootstrap draws and 120 70% subsamples at cost ratio 2 and recognition loss.25. These are computationally cheap stability diagnostics, not a substitute for the complete fixed-corpus tables.

`cluster_stability.csv` gives every replicate and optimization width. `cluster_stability_summary.csv` reports empirical2.5%/97.5% ranges, sign fractions and a95th-percentile maximum absolute deviation of recognition margins over the selected family. This simultaneous *resampling envelope* describes joint empirical instability; it does not have established95% coverage. The without-replacement subsampling ranges are unscaled sensitivity-to-composition ranges, not m-out-of-n confidence intervals or an estimated limiting law.

No p-values, rejection claims, nominal-coverage intervals or statements that any comparison is statistically established in a task population are made. Multiplicity is handled by reporting the entire fixed-corpus comparison family, disclosing the selected stability family, and declining inferential significance claims. The joint maximum-deviation summary prevents presenting isolated per-pair ranges as simultaneous certainty. A future inferential paper needs a precisely defined task superpopulation, an analysis of the discrete threshold/optimization functional, and a validated simultaneous procedure if it makes multiple population claims.

## Nonregular breakdown statistics

Rankings near zero, discrete score mass, policy calibration changes, nested-set boundaries, ties and infeasible reversals make root estimators nonregular. A finite K or ε grid gives interval-censored breakdown brackets; no witness is right censoring for the witness family, not a proof of invariance to infinity. At ε=1, q=0 is always feasible and ties all monitors; eliminating an advantage is not the same as strict reversal. Uniform q=0 is likewise a universal tie.

Ordinary percentile bootstrap intervals for a previously selected breakdown root are not assumed valid. Masten & Poirier (2020) derive specialized directional/smoothing bootstrap results in their causal setting; their assumptions and theorem do not cover this empirical action-threshold source metric. We use prespecified grid margins as diagnostics and retain censored brackets descriptively. Even margin estimators may be nonregular at score ties, so their resampling ranges are not promoted to coverage guarantees.

## Four distinct limitations

1. **Finite benchmark variation:** paired task resampling and deletions describe composition/calibration stability of recorded tasks. No transport probability is inferred.
2. **Human-parameter uncertainty:** bounded c/q sets are hypothetical restrictions. Varying K, ε and mean/concentration restrictions is sensitivity analysis, not estimation of human behavior.
3. **Numerical uncertainty:** recognition optimizers return feasible upper and outer-LP lower brackets with an explicit tolerance/node cap. LP primal/dual residuals and objective gaps are checked; these are floating-point certificates, not exact arithmetic proofs. Cost guarantees are mathematically conservative even with zero numerical error. Witness search incompleteness is distinct from numerical error.
4. **External validity:** fixed traces, static attackers, common auditor presentation, persistent task recognition, repeated-attempt deployment model and missing error cases limit generalization. No resampling procedure resolves these identification limits.

The absence of deployment confidence intervals is intentional. A negative or narrow publication verdict follows if reviewers require task-population inference or calibrated human performance, rather than allowing descriptive conditional benchmark robustness. Highest-return statistical extension: prove and validate a simultaneous fixed-grid robust-margin procedure under an explicitly defensible task sampling model; avoid cosmetic intervals on unstable breakdown roots.
