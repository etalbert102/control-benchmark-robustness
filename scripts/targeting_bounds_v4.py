#!/usr/bin/env python3
"""Numerical recognition roots, concentration/support and dependence bounds."""

import json
import time

import numpy as np
import pandas as pd

from research_v1.polytope_v4 import mean_rows, solve
from research_v1.structure import alignment_requirements
from research_v1.study_v4 import ROOT, T, field_cost, integrity, load, options
from research_v1.targeting_v4 import breakdown, concentration_bounds


def main():
    start = time.time()
    protected = integrity()
    cfg, h, attacks, hg, ag, tasks, inv, pairs, ms = load()
    w = np.bincount(inv).astype(float)
    opt = options(cfg)
    rows, concentrations, alignments, witnesses = [], [], [], {}
    qold = np.load("results/research_v1/recognition_witnesses.npz")
    old_paths = pd.read_csv("results/research_v1/structural_v3/tables/alignment_recognition.csv")
    residuals, widths = [], []
    for i, p in enumerate(pairs.itertuples()):
        A, B = ms[p.A], ms[p.B]
        ca, cb = A.catch(p.budget), B.catch(p.budget)

        def run(lo, hi, mat=None, rhs=None):
            r = solve(ca, cb, A.y, ag, lo, hi, mat, rhs, **opt)
            residuals.append(r["residual"])
            if r["feasible"]:
                widths.append(r["upper"] - r["lower"])
            return r

        def perfect_distance(e):
            return run(1 - e, 1.0)

        def uniform_distance(delta):
            mat, rhs = mean_rows(w, 0.75, 0.75)
            return run(max(0.5, 0.75 - delta), min(1.0, 0.75 + delta), mat, rhs)

        def failure_mass(rho):
            mat, rhs = mean_rows(w, 1 - rho, 1.0)
            return run(0.5, 1.0, mat, rhs)

        for name, maximum, evaluate in [
            ("distance_from_perfect", 1.0, perfect_distance),
            ("heterogeneity_at_mean_075", 0.25, uniform_distance),
            ("attack_exposure_failure_mass", 0.5, failure_mass),
        ]:
            r = breakdown(evaluate, maximum, cfg["strict_reversal_margin"], cfg["root_tolerance"])
            q = r.pop("witness")
            if q is not None:
                witnesses[f"{p.pair}_{name}"] = q
            rows.append(dict(pair=p.pair, budget=p.budget, statistic=name, domain_maximum=maximum, **r))
        c = concentration_bounds(ca, cb, A.y, ag, tau=cfg["strict_reversal_margin"])
        for name in ["support_q", "hhi_q"]:
            q = c.pop(name)
            if q is not None:
                witnesses[f"{p.pair}_{name}"] = q
        # A sufficient linear condition can be too strong: retain a globally searched feasible source fallback.
        if np.isfinite(c["lower_hhi"]) and not np.isfinite(c["upper_hhi"]):
            mat, rhs = mean_rows(np.ones(len(tasks)), 0.75, 0.75)
            r = run(0.5, 1.0, mat, rhs)
            if r["feasible"] and r["upper"] < -cfg["strict_reversal_margin"]:
                failure = 1 - r["q"]
                c["upper_hhi"] = float(failure @ failure / failure.sum() ** 2)
                witnesses[f"{p.pair}_hhi_q"] = r["q"]
        concentrations.append(dict(pair=p.pair, budget=p.budget, **c))
        q = np.clip(qold[f"{p.pair}_e0.5"], 0.5, 1)
        limits, _ = alignment_requirements(ca, cb, A.y, ag, q, tolerance=cfg["strict_reversal_margin"])
        subset = old_paths[(old_paths.pair == p.pair) & (old_paths.margin < -cfg["strict_reversal_margin"])]
        alignments.append(
            dict(
                pair=p.pair,
                budget=p.budget,
                necessary_correlation=limits["q_necessary_correlation"],
                feasible_correlation=float(subset.q_alignment.min()) if len(subset) else np.inf,
                fixed_task_mean_failure=float(np.mean(1 - q)),
                fixed_task_failure_sd=float(np.std(1 - q)),
                tested_feasible_fields=len(subset),
            )
        )
        if (i + 1) % 68 == 0:
            print(f"targeting roots {i + 1}/{len(pairs)}; {time.time() - start:.1f}s", flush=True)
    pd.DataFrame(rows).to_csv(T / "recognition_targeting_roots.csv", index=False)
    pd.DataFrame(concentrations).to_csv(T / "failure_concentration.csv", index=False)
    pd.DataFrame(alignments).to_csv(T / "alignment_bounds.csv", index=False)
    np.savez_compressed(ROOT / "targeting_witnesses.npz", **witnesses, task_ids=tasks)

    oldcost = pd.read_csv("results/research_v1/tables/cost.csv")
    costrows = []
    for p in pairs.itertuples():
        d = oldcost[oldcost.pair == p.pair]
        impossible = d.loc[d.lower > -cfg["strict_reversal_margin"], "K"]
        feasible = d.loc[d.upper < -cfg["strict_reversal_margin"], "K"]
        costrows.append(
            dict(
                pair=p.pair,
                budget=p.budget,
                certified_ratio_lower=float(impossible.max()) if len(impossible) else 1.0,
                feasible_ratio_upper=float(feasible.min()) if len(feasible) else np.inf,
                searched_through=8.0,
                interpretation="conservative envelopes and finite shared witnesses",
            )
        )
    pd.DataFrame(costrows).to_csv(T / "cost_targeting_brackets.csv", index=False)

    # Dependence is a centered cross-moment, conditional on a fixed saved cost field.
    joint = pd.read_csv("results/research_v1/exploration_v2/tables/joint_grid.csv")
    matched = np.array([g in set(hg) for g in tasks])
    hlookup = {g: i for i, g in enumerate(hg)}
    dependencies, depq = [], {}
    for p in pairs[pairs.budget == cfg["primary_budget"]].itertuples():
        A, B = ms[p.A], ms[p.B]
        for K in cfg["shared_field_cost_ratios"]:
            row = joint[(joint.pair == p.pair) & (joint.K == K) & (joint.epsilon == 0.5)].iloc[0]
            c = field_cost(A, B, p.budget, K, row.witness_kind, row.witness_mask)
            ca, cb = A.catch(p.budget, c), B.catch(p.budget, c)
            linked_c = np.array([c[hlookup[g]] for g in tasks[matched]])
            coeff = np.zeros(len(tasks))
            coeff[matched] = (linked_c - linked_c.mean()) / matched.sum()
            maximum = 0.5 * np.abs(coeff).sum()

            def evaluate(rho, fix_missing=False):
                lo, hi = np.full(len(tasks), 0.5), np.ones(len(tasks))
                if fix_missing:
                    lo[~matched] = hi[~matched] = 0.75
                return solve(ca, cb, A.y, ag, lo, hi, [coeff, -coeff], [rho, rho], **opt)

            zero = evaluate(1e-9)
            missing_check = evaluate(1e-9, True)
            r = (
                breakdown(evaluate, maximum, cfg["strict_reversal_margin"], 1e-5)
                if maximum > 1e-12
                else dict(
                    lower=0.0,
                    upper=0.0 if zero["upper"] < -cfg["strict_reversal_margin"] else np.inf,
                    status="constant_cost_covariance_vacuous",
                    probes=1,
                    witness=zero["q"],
                )
            )
            q = r.pop("witness")
            if q is not None:
                depq[f"{p.pair}_K{K:g}"] = q
            dependencies.append(
                dict(
                    pair=p.pair,
                    K=K,
                    budget=p.budget,
                    zero_covariance_lower=zero["lower"],
                    zero_covariance_upper=zero["upper"],
                    unmatched_fixed_upper=missing_check["upper"],
                    matched_tasks=int(matched.sum()),
                    cost_constant=maximum <= 1e-12,
                    minimum_absolute_covariance_lower=r["lower"],
                    minimum_absolute_covariance_upper=r["upper"],
                    status=r["status"],
                )
            )
    pd.DataFrame(dependencies).to_csv(T / "dependence_bounds.csv", index=False)
    np.savez_compressed(ROOT / "dependence_witnesses.npz", **depq, task_ids=tasks)
    report = dict(
        elapsed_seconds=time.time() - start,
        recognition_root_rows=len(rows),
        concentration_rows=len(concentrations),
        dependence_rows=len(dependencies),
        max_lp_residual=max(residuals),
        max_optimization_width=max(widths),
        protected_files_unchanged=integrity(),
        protected_files_at_start=protected,
    )
    (ROOT / "targeting_execution.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()
