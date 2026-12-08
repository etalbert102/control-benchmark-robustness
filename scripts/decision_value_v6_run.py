#!/usr/bin/env python3
"""All declared monitor-selection problems, bounds and independent scenarios."""

import itertools
import json
import time

import numpy as np
import pandas as pd

from research_v1.core import cost_witness
from research_v1.decision_value_v6 import (
    OUT,
    TABLES,
    extreme_effort_cost,
    feasible_q,
    finite_regret,
    frontier,
    integrity,
    load,
    margin_min,
    objective_choices,
    q_min,
    regret_intervals,
    scenario_fields,
)


def main():
    start = time.time()
    cfg, corpora = load()
    protected = integrity()
    TABLES.mkdir(parents=True, exist_ok=True)
    (OUT / "fields").mkdir(exist_ok=True)
    tables = {
        k: []
        for k in [
            "single_bounds",
            "pair_bounds",
            "decisions",
            "frontier",
            "scenario_regret",
            "scenarios",
            "refinements",
            "budget_compliance",
        ]
    }
    max_replay, max_residual = 0.0, 0.0
    optimizations = 0
    for corpus, panel in corpora.items():
        names = panel["names"]
        ms = panel["ms"]
        ag = panel["ag"]
        inv = panel["inv"]
        y = next(iter(ms.values())).y
        N = len(names)
        for b in cfg["budgets"]:
            nominal = np.array([ms[n].safety(b) for n in names])
            budget_score = np.array(
                [min(ms[n].safety(b * f) for f in cfg["neighbor_budget_factors"]) for n in names]
            )
            np.testing.assert_allclose(budget_score, [ms[n].safety(b * 0.5) for n in names], atol=1e-12)
            nominal_catch = {n: ms[n].catch(b) for n in names}
            rec_cache = {}
            envelope_cache = {}
            for condition in cfg["sets"]:
                K = condition["K"]
                context = dict(corpus=corpus, budget=b, uncertainty_set=condition["name"])
                banks = []
                seen = {}

                def bank(c, q, origin):
                    c, q = np.asarray(c), np.clip(np.asarray(q), 1 - condition["epsilon"], 1)
                    feasible_q(q, ag, condition)
                    assert min(c) > 0 and max(c) / min(c) <= K + 1e-8
                    assert abs(np.average(c, weights=next(iter(ms.values())).n) - 1) < 1e-10
                    key = c.tobytes() + q.tobytes()
                    if key not in seen:
                        seen[key] = len(banks)
                        banks.append((c.copy(), q.copy(), origin))
                    return seen[key]

                bank(np.ones(len(panel["hg"])), np.ones(len(panel["tasks"])), "nominal")
                rec_key = (condition["epsilon"], condition.get("mean_q_floor"))
                single_l = np.zeros(N)
                single_u = np.zeros(N)
                rec = np.zeros(N)
                for i, n in enumerate(names):
                    m = ms[n]
                    if (n, K) not in envelope_cache:
                        envelope_cache[n, K] = m.cost_interval(b, K)
                    interval = envelope_cache[n, K]
                    rec[i], qr, rr = q_min(nominal_catch[n], y, ag, condition)
                    lo, ql, rl = q_min(m.catch(interval[2]), y, ag, condition)
                    single_l[i] = lo - cfg["numerical_padding"]
                    candidates = [np.ones(len(m.n))] + [
                        extreme_effort_cost(m, p, K)
                        for p in [interval[2], min(interval[2] + 1e-9, 1), interval[3]]
                    ]
                    upper = float("inf")
                    wi = None
                    for c in candidates:
                        value, q, r = q_min(m.catch(b, c), y, ag, condition)
                        max_residual = max(max_residual, r)
                        key = bank(c, q, "single_monitor_minimum")
                        if value < upper:
                            upper, wi = value, key
                    single_u[i] = upper + cfg["numerical_padding"]
                    assert single_l[i] <= single_u[i] + 1e-9
                    max_residual = max(max_residual, rr, rl)
                    tables["single_bounds"].append(
                        dict(
                            **context,
                            monitor=n,
                            nominal=nominal[i],
                            neighboring_budget_minimum=budget_score[i],
                            recognition_minimum=rec[i],
                            joint_lower=single_l[i],
                            joint_upper=single_u[i],
                            witness=wi,
                            bracket_width=single_u[i] - single_l[i],
                        )
                    )
                lower = np.zeros((N, N))
                upper = np.zeros((N, N))
                chosen_fields = {}
                paircost = {}
                pairdiags = {}
                for i, j in itertools.permutations(range(N), 2):
                    A, B = ms[names[i]], ms[names[j]]
                    if (rec_key, i, j) not in rec_cache:
                        rec_cache[rec_key, i, j] = margin_min(
                            nominal_catch[A.name], nominal_catch[B.name], y, ag, condition, cfg
                        )
                        optimizations += 1
                    r = rec_cache[rec_key, i, j]
                    rn = bank(np.ones(len(A.n)), r["q"], "uniform_cost_pair_recognition")
                    envA, enB = envelope_cache[A.name, K], envelope_cache[B.name, K]
                    outer = margin_min(A.catch(envA[2]), B.catch(enB[3]), y, ag, condition, cfg)
                    optimizations += 1
                    lower[i, j] = outer["lower"]
                    val, mask, c = cost_witness(A, B, b, K)
                    cw = bank(c, np.ones(len(panel["tasks"])), "pair_cost_witness")
                    paircost[i, j] = c
                    if r["upper"] <= val + cfg["numerical_padding"]:
                        upper[i, j] = r["upper"]
                        chosen_fields[i, j] = rn
                    else:
                        upper[i, j] = val + cfg["numerical_padding"]
                        chosen_fields[i, j] = cw
                    pairdiags[i, j] = (outer["residual"], outer["upper"] - outer["lower"], outer["resolved"])
                    max_residual = max(max_residual, r["residual"], outer["residual"])
                # Limited decision-directed feasible-witness refinement.
                refined = set()
                for menu, members in panel["menus"].items():
                    ids = [names.index(n) for n in sorted(members)]
                    rlo, rup = regret_intervals(lower[np.ix_(ids, ids)], upper[np.ix_(ids, ids)])
                    _, rc, rgap = objective_choices([names[i] for i in ids], rlo, rup, False)
                    _, jc, jgap = objective_choices(
                        [names[i] for i in ids], single_l[ids], single_u[ids], True
                    )
                    if rgap <= cfg["order_tolerance"] and jgap <= cfg["order_tolerance"]:
                        continue
                    lead = set(rc) | set(jc)
                    candidates = [
                        (i, j)
                        for i, j in itertools.permutations(ids, 2)
                        if names[i] in lead or names[j] in lead
                    ]
                    candidates.sort(
                        key=lambda ij: (
                            0 if names[ij[0]] in lead else 1,
                            -(upper[ij] - lower[ij]),
                            abs(nominal[ij[0]] - nominal[ij[1]]),
                            names[ij[0]],
                            names[ij[1]],
                        )
                    )
                    for i, j in candidates[: cfg["leading_pair_refinement_cap_per_setting"]]:
                        if (i, j) in refined:
                            continue
                        refined.add((i, j))
                        c = paircost[i, j]
                        r = margin_min(
                            ms[names[i]].catch(b, c), ms[names[j]].catch(b, c), y, ag, condition, cfg
                        )
                        optimizations += 1
                        field = bank(c, r["q"], "decision_directed_joint_witness")
                        old = upper[i, j]
                        if r["upper"] < upper[i, j]:
                            upper[i, j] = r["upper"]
                            chosen_fields[i, j] = field
                        tables["refinements"].append(
                            dict(
                                **context,
                                menu=menu,
                                A=names[i],
                                B=names[j],
                                old_upper=old,
                                new_upper=upper[i, j],
                                lower=lower[i, j],
                                witness=field,
                            )
                        )
                        max_residual = max(max_residual, r["residual"])
                assert np.all(lower <= upper + 1e-8)
                actual = np.array([[ms[n].safety(b, c, q[inv]) for n in names] for c, q, _ in banks])
                compliance = []
                effort_errors = []
                for k, (c, q, origin) in enumerate(banks):
                    for n in names:
                        m = ms[n]
                        spent = float(c @ m.alerts(b, c) / m.N)
                        effort_errors.append(abs(spent - b))
                        assert abs(spent - b) < 1e-10
                        compliance.append(float(c @ m.alerts(b) / m.N / b))
                    assert all(np.isfinite(actual[k]))
                for i, j in itertools.permutations(range(N), 2):
                    replay = float(actual[chosen_fields[i, j], i] - actual[chosen_fields[i, j], j])
                    err = abs(replay + cfg["numerical_padding"] - upper[i, j])
                    assert err < 1e-8
                    max_replay = max(max_replay, err)
                    res, width, resolved = pairdiags[i, j]
                    tables["pair_bounds"].append(
                        dict(
                            **context,
                            A=names[i],
                            B=names[j],
                            lower=lower[i, j],
                            upper=upper[i, j],
                            witness=chosen_fields[i, j],
                            replay_error=err,
                            outer_q_width=width,
                            outer_q_residual=res,
                            outer_q_resolved=resolved,
                        )
                    )
                tables["budget_compliance"].append(
                    dict(
                        **context,
                        field_type="optimized_fields",
                        fixed_threshold_max_budget_ratio=max(compliance),
                        fixed_threshold_over_budget_fraction=float(np.mean(np.array(compliance) > 1 + 1e-8)),
                        recalibrated_max_error=max(effort_errors),
                        observations=len(compliance),
                    )
                )
                tag = f"{corpus}_{condition['name']}_b{b:g}"
                np.savez_compressed(
                    OUT / f"fields/{tag}.npz",
                    cost=np.array([x[0] for x in banks]),
                    q=np.array([x[1] for x in banks]),
                    performance=actual,
                    names=np.array(names),
                    origin=np.array([x[2] for x in banks]),
                    q_tasks=panel["tasks"],
                    cost_cases=panel["hg"],
                )
                rules = {}
                for menu, members in panel["menus"].items():
                    ids = [names.index(n) for n in sorted(members)]
                    ns = [names[i] for i in ids]
                    rlo, rup = regret_intervals(lower[np.ix_(ids, ids)], upper[np.ix_(ids, ids)])
                    realised = finite_regret(actual[:, ids]).max(axis=0)
                    assert np.all(realised <= rup + 1e-7)
                    # All common witnesses can sharpen the regret lower bound.
                    rlo = np.maximum(rlo, realised)
                    assert np.all(rlo <= rup + 1e-7)
                    outer, inner = frontier(lower[np.ix_(ids, ids)], actual[:, ids], cfg["order_tolerance"])
                    assert np.all(~inner | outer)
                    for k, n in enumerate(ns):
                        tables["frontier"].append(
                            dict(
                                **context,
                                menu=menu,
                                monitor=n,
                                outer_possible_winner=bool(outer[k]),
                                witnessed_possible_winner=bool(inner[k]),
                                regret_lower=rlo[k],
                                regret_upper=rup[k],
                            )
                        )
                    objectives = dict(
                        nominal=(nominal[ids], nominal[ids], True),
                        budget_robust=(budget_score[ids], budget_score[ids], True),
                        recognition_robust=(rec[ids], rec[ids], True),
                        joint_robust=(single_l[ids], single_u[ids], True),
                        minimax_regret=(rlo, rup, False),
                    )
                    rules[menu] = {}
                    for method, (lo, hi, maximize) in objectives.items():
                        chosen, compatible, gap = objective_choices(
                            ns, lo, hi, maximize, cfg["order_tolerance"], cfg["tie_tolerance"]
                        )
                        k = ns.index(chosen)
                        g = names.index(chosen)
                        row = dict(
                            **context,
                            menu=menu,
                            procedure=method,
                            selected=chosen,
                            candidate_monitors=json.dumps(compatible),
                            candidate_count=len(compatible),
                            objective_lower=lo[k],
                            objective_upper=hi[k],
                            selection_gap_upper=gap,
                            certified_optimal_within_order_tolerance=gap <= cfg["order_tolerance"],
                            nominal_safety=nominal[g],
                            nominal_sacrifice=float(max(nominal[ids]) - nominal[g]),
                            worst_regret_lower=rlo[k],
                            worst_regret_upper=rup[k],
                            feasible_catalogue_worst_regret=realised[k],
                        )
                        tables["decisions"].append(row)
                        rules[menu][method] = g
                # New monitor-agnostic fields are never used to tune selectors.
                performance = []
                meta = []
                costs = []
                qs = []
                fixed_ratios = []
                evaluation_effort_errors = []
                for field, (info, c, q) in enumerate(scenario_fields(panel, condition, cfg)):
                    values = []
                    for factor in cfg["neighbor_budget_factors"]:
                        bb = b * factor
                        values.append([ms[n].safety(bb, c, q[inv]) for n in names])
                        for n in names:
                            m = ms[n]
                            error = abs(float(c @ m.alerts(bb, c) / m.N) - bb)
                            evaluation_effort_errors.append(error)
                            assert error < 1e-10
                    performance.append(values)
                    meta.append(dict(**context, field=field, **info))
                    costs.append(c)
                    qs.append(q)
                    fixed_ratios.extend(float(c @ ms[n].alerts(b) / ms[n].N / b) for n in names)
                    values = np.array(values)
                    for menu, members in panel["menus"].items():
                        ids = [names.index(n) for n in sorted(members)]
                        best = values[:, ids].max(axis=1)
                        for method, g in rules[menu].items():
                            for bi, factor in enumerate(cfg["neighbor_budget_factors"]):
                                tables["scenario_regret"].append(
                                    dict(
                                        **context,
                                        menu=menu,
                                        procedure=method,
                                        field=field,
                                        **info,
                                        budget_factor=factor,
                                        selected=names[g],
                                        safety=values[bi, g],
                                        oracle_safety=best[bi],
                                        regret=best[bi] - values[bi, g],
                                    )
                                )
                tables["scenarios"].extend(meta)
                tables["budget_compliance"].append(
                    dict(
                        **context,
                        field_type="monitor_agnostic",
                        fixed_threshold_max_budget_ratio=max(fixed_ratios),
                        fixed_threshold_over_budget_fraction=float(
                            np.mean(np.array(fixed_ratios) > 1 + 1e-8)
                        ),
                        recalibrated_max_error=max(evaluation_effort_errors),
                        observations=len(fixed_ratios),
                    )
                )
                np.savez_compressed(
                    OUT / f"fields/{tag}_evaluation.npz",
                    performance=np.array(performance),
                    cost=np.array(costs),
                    q=np.array(qs),
                    names=np.array(names),
                    budget_factors=np.array(cfg["neighbor_budget_factors"]),
                )
                print(corpus, b, condition["name"], "fields", len(banks), "evaluation", len(meta), flush=True)
    for name, rows in tables.items():
        frame = pd.DataFrame(rows)
        if name == "scenario_regret":
            frame.to_csv(TABLES / f"{name}.csv.gz", index=False, compression=dict(method="gzip", mtime=0))
        else:
            frame.to_csv(TABLES / f"{name}.csv", index=False)
    report = dict(
        protected_files=protected,
        protected_files_at_end=integrity(),
        tables={k: len(v) for k, v in tables.items()},
        maximum_witness_replay_error=max_replay,
        maximum_lp_residual=max_residual,
        contrast_optimizations=optimizations,
        elapsed_seconds=time.time() - start,
        new_inference=False,
        external_spend_usd=0,
        specification_commit="567e87f",
    )
    (OUT / "execution.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
