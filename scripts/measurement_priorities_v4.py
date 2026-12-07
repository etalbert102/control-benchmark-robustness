#!/usr/bin/env python3
"""Hypothetical parameter revelations, not fabricated human investigations."""

import json
import math
import time

import numpy as np
import pandas as pd

from research_v1.core import normalize_cost
from research_v1.exploration import safety, task_ranks
from research_v1.measurement_v4 import apply_query_intervals, optimal_linear_queries, policy_envelope
from research_v1.polytope_v4 import mean_rows, solve
from research_v1.structure import source_gradient
from research_v1.study_v4 import ROOT, T, integrity, load, options


def main():
    start = time.time()
    cfg, h, attacks, hg, ag, tasks, inv, pairs, ms = load()
    protected = integrity()
    b = cfg["primary_budget"]
    pairs = pairs[pairs.budget == b]
    names = sorted(ms)
    n = ms[names[0]].n
    y = ms[names[0]].y
    w = np.bincount(inv).astype(float)
    weights = w / w.sum()
    match = np.array([g in set(hg) for g in tasks])
    hindex = {g: j for j, g in enumerate(hg)}
    shared = np.load(ROOT / "shared_fields.npz")
    selected = json.loads((ROOT / "measurement_adverse_truth.json").read_text())["field"]
    fid = list(shared["field_ids"]).index(selected)
    truths = [
        ("uniform", np.ones(len(h)), np.full(len(tasks), 0.75)),
        (
            "untargeted",
            normalize_cost(1 + 0.5 * task_ranks(hg, cfg["seed"]), n),
            0.5 + 0.5 * task_ranks(tasks, cfg["seed"] + 10000),
        ),
        ("shared_adverse", shared["costs"][fid], shared["q"][fid]),
    ]
    nominal_catch = {name: m.catch(b) for name, m in ms.items()}
    gradients = {name: source_gradient(nominal_catch[name], y, ag)[0] for name in names}
    contrasts = np.array([gradients[p.A] - gradients[p.B] for p in pairs.itertuples()])
    qorder, qscore = optimal_linear_queries(contrasts)
    cscore = (
        np.sum(np.abs(np.array([ms[p.A].alerts(b) - ms[p.B].alerts(b) for p in pairs.itertuples()])), axis=0)
        / n.sum()
    )
    corder = np.argsort(-cscore, kind="stable")
    rankings = [("disagreement", qorder, corder)]
    for rep in range(cfg["measurement_random_replicates"]):
        rng = np.random.default_rng(cfg["seed"] + 100 + rep)
        rankings.append((f"random_{rep}", rng.permutation(len(tasks)), rng.permutation(len(h))))
    query_rows = []
    for strategy, qo, co in rankings:
        query_rows += [
            dict(
                strategy=strategy,
                parameter="recognition",
                rank=j + 1,
                case=tasks[i],
                position=int(i),
                score=qscore[i],
            )
            for j, i in enumerate(qo)
        ]
        query_rows += [
            dict(
                strategy=strategy, parameter="cost", rank=j + 1, case=hg[i], position=int(i), score=cscore[i]
            )
            for j, i in enumerate(co)
        ]
    pd.DataFrame(query_rows).to_csv(T / "measurement_query_rankings.csv", index=False)
    np.savez_compressed(
        ROOT / "measurement_truths.npz",
        truth_ids=np.array([t[0] for t in truths]),
        costs=np.array([t[1] for t in truths]),
        q=np.array([t[2] for t in truths]),
        task_ids=tasks,
        honest_task_ids=hg,
    )
    states, results, surrogate = [], [], []
    state_no = 0
    bound_cache, envelope_cache = {}, {}
    max_residual, max_width, unresolved_optimizations = 0.0, 0.0, 0

    for truth_name, true_c, true_q in truths:
        truth_values = {name: safety(ms[name].catch(b, true_c) * true_q[inv], y) for name in names}
        for priorK in cfg["measurement_prior_cost_ratios"]:
            assert true_c.max() / true_c.min() <= priorK + 1e-8
            prior_lo, prior_hi = np.full(len(h), 1 / priorK), np.full(len(h), priorK)
            baseline_id = None
            previous = {}

            def evaluate(
                label,
                K,
                clo,
                chi,
                qlo,
                qhi,
                mat=None,
                rhs=None,
                parent=None,
                exact_cost=False,
                allocation="global",
                strategy="oracle_global",
                queries=0,
            ):
                nonlocal state_no, max_residual, max_width, unresolved_optimizations, baseline_id
                sid = f"s{state_no:04d}"
                state_no += 1
                clo, chi = np.asarray(clo), np.asarray(chi)
                qlo, qhi = np.asarray(qlo), np.asarray(qhi)
                mat = np.empty((0, len(tasks))) if mat is None else np.asarray(mat)
                rhs = np.empty(0) if rhs is None else np.asarray(rhs)
                assert np.all(qlo <= true_q + 1e-10) and np.all(qhi >= true_q - 1e-10)
                assert np.max(mat @ true_q - rhs, initial=0) < 1e-9
                assert np.all(clo <= true_c + 1e-10) and np.all(chi >= true_c - 1e-10)
                ekey = (K, clo.tobytes(), chi.tobytes(), exact_cost)
                if ekey not in envelope_cache:
                    env = {}
                    for name, m in ms.items():
                        if exact_cost:
                            value = m.catch(b, true_c)
                            env[name] = (value, value)
                        else:
                            low, high, _, _ = policy_envelope(m, b, K, clo, chi)
                            actual = m.catch(b, true_c)
                            assert np.all(low <= actual + 1e-7) and np.all(high >= actual - 1e-7)
                            env[name] = (low, high)
                    envelope_cache[ekey] = env
                env = envelope_cache[ekey]
                key = (ekey, qlo.tobytes(), qhi.tobytes(), mat.tobytes(), rhs.tobytes())
                if key not in bound_cache:
                    computed = []
                    for p in pairs.itertuples():
                        la, ha = env[p.A]
                        lb, hb = env[p.B]
                        low = solve(la, hb, y, ag, qlo, qhi, mat, rhs, **options(cfg))
                        high = solve(lb, ha, y, ag, qlo, qhi, mat, rhs, **options(cfg))
                        assert low["feasible"] and high["feasible"]
                        max_residual = max(max_residual, low["residual"], high["residual"])
                        width = max(low["upper"] - low["lower"], high["upper"] - high["lower"])
                        max_width = max(max_width, width)
                        unresolved_optimizations += int(not low["resolved"]) + int(not high["resolved"])
                        computed.append((p.pair, low["lower"], -high["lower"], width))
                    bound_cache[key] = computed
                current = {}
                for pair, low, high, width in bound_cache[key]:
                    rawlow, rawhigh = low, high
                    if parent is not None:
                        pl, ph = previous[parent][pair]
                        low, high = max(low, pl), min(high, ph)
                    current[pair] = (low, high)
                    p = pairs[pairs.pair == pair].iloc[0]
                    actual = truth_values[p.A] - truth_values[p.B]
                    assert low <= actual + 1e-7 and high >= actual - 1e-7 and low <= high + 1e-7
                    label_code = (
                        1 if low > cfg["order_tolerance"] else -1 if high < -cfg["order_tolerance"] else 0
                    )
                    results.append(
                        dict(
                            state=sid,
                            pair=pair,
                            lower=low,
                            upper=high,
                            raw_lower=rawlow,
                            raw_upper=rawhigh,
                            truth_margin=actual,
                            certified_order=label_code,
                            optimization_width=width,
                        )
                    )
                previous[sid] = current
                states.append(
                    dict(
                        state=sid,
                        truth=truth_name,
                        prior_cost_ratio=priorK,
                        label=label,
                        allocation=allocation,
                        strategy=strategy,
                        parameter_queries=queries,
                        cost_ratio_bound=K,
                        parent=parent or "",
                        exact_cost_field=exact_cost,
                    )
                )
                return sid

            qlo, qhi = np.full(len(tasks), 0.5), np.ones(len(tasks))
            base = evaluate("baseline", priorK, prior_lo, prior_hi, qlo, qhi)
            baseline_id = base
            mean_cost = evaluate("normalized_mean_cost", priorK, prior_lo, prior_hi, qlo, qhi, parent=base)
            refinedK = min(priorK, true_c.max() / true_c.min() + cfg["measurement_range_padding"])
            clo, chi = np.full(len(h), 1 / refinedK), np.full(len(h), refinedK)
            hetero = evaluate("cost_heterogeneity", refinedK, clo, chi, qlo, qhi, parent=mean_cost)
            meanq = float(weights @ true_q)
            half = cfg["measurement_mean_halfwidth"]
            mat, rhs = mean_rows(w, max(0.5, meanq - half), min(1, meanq + half))
            mean_state = evaluate("mean_recognition", refinedK, clo, chi, qlo, qhi, mat, rhs, parent=hetero)
            qlo = np.full(len(tasks), max(0.5, true_q.min() - cfg["measurement_range_padding"]))
            qhi = np.full(len(tasks), min(1.0, true_q.max() + cfg["measurement_range_padding"]))
            range_state = evaluate(
                "recognition_heterogeneity", refinedK, clo, chi, qlo, qhi, mat, rhs, parent=mean_state
            )
            known = evaluate(
                "full_cost_field_known",
                refinedK,
                true_c,
                true_c,
                qlo,
                qhi,
                mat,
                rhs,
                parent=range_state,
                exact_cost=True,
            )
            matched_mean = float(np.mean(true_q[match]))
            mw = match.astype(float) / match.sum()
            mm = np.vstack([mat, mw, -mw])
            rr = np.r_[rhs, matched_mean + half, -matched_mean + half]
            matched_state = evaluate(
                "matched_mean_recognition",
                refinedK,
                true_c,
                true_c,
                qlo,
                qhi,
                mm,
                rr,
                parent=known,
                exact_cost=True,
            )
            matched_cost = np.array([true_c[hindex[g]] for g in tasks[match]])
            moment = np.zeros(len(tasks))
            moment[match] = (matched_cost - matched_cost.mean()) / match.sum()
            target = float(moment @ true_q)
            evaluate(
                "conditional_cost_recognition_crossmoment",
                refinedK,
                true_c,
                true_c,
                qlo,
                qhi,
                np.vstack([mm, moment, -moment]),
                np.r_[rr, target + half, -target + half],
                parent=matched_state,
                exact_cost=True,
            )
            for strategy, qo, co in rankings:
                for allocation in cfg["measurement_allocations"]:
                    parent = base
                    for queries in cfg["measurement_query_counts"]:
                        nc = (
                            queries
                            if allocation == "cost_only"
                            else 0
                            if allocation == "recognition_only"
                            else queries // 2
                        )
                        nq = queries - nc
                        cl, ch = apply_query_intervals(
                            true_c, co[:nc], prior_lo, prior_hi, cfg["measurement_cost_halfwidth"]
                        )
                        ql, qh = apply_query_intervals(
                            true_q,
                            qo[:nq],
                            np.full(len(tasks), 0.5),
                            np.ones(len(tasks)),
                            cfg["measurement_q_halfwidth"],
                        )
                        parent = evaluate(
                            "case_intervals",
                            priorK,
                            cl,
                            ch,
                            ql,
                            qh,
                            parent=parent,
                            allocation=allocation,
                            strategy=strategy,
                            queries=queries,
                        )
            print(
                f"measurement {truth_name}, K={priorK:g}: {state_no} states; {time.time() - start:.1f}s",
                flush=True,
            )
        # Global optimum only for the stated frozen linear width surrogate.
        actual_width = np.minimum(1.0, true_q + cfg["measurement_q_halfwidth"]) - np.maximum(
            0.5, true_q - cfg["measurement_q_halfwidth"]
        )
        weights_gradient = np.abs(contrasts).sum(axis=0)
        actual_gain = (0.5 - actual_width) * weights_gradient
        oracle = np.argsort(-actual_gain, kind="stable")
        for strategy, qo, co in rankings:
            for count in cfg["measurement_query_counts"]:
                surrogate.append(
                    dict(
                        truth=truth_name,
                        strategy=strategy,
                        queries=count,
                        actual_linear_width_reduction=float(actual_gain[qo[:count]].sum()),
                        minimax_guaranteed_linear_reduction=float(qscore[qo[:count]].sum()),
                        outcome_known_surrogate_upper=float(actual_gain[oracle[:count]].sum()),
                    )
                )
    pd.DataFrame(states).to_csv(T / "measurement_states.csv", index=False)
    pd.DataFrame(results).to_csv(T / "measurement_intervals.csv", index=False)
    pd.DataFrame(surrogate).to_csv(T / "measurement_surrogate_optimality.csv", index=False)
    precision = []
    for count in cfg["measurement_query_counts"]:
        delta = 0.05 / count
        precision.append(
            dict(
                total_investigations=count,
                distinct_cases_if_one_each=count,
                simultaneous_lower_after_one_success=delta,
                repeated_successes_per_case_for_floor_05=math.floor(math.log(delta) / math.log(0.5)) + 1,
                repeated_successes_per_case_for_floor_09=math.ceil(math.log(delta) / math.log(0.9)),
                hoeffding_mean_radius=math.sqrt(math.log(40) / (2 * count)),
                mean_samples_for_halfwidth_0025=math.ceil(math.log(40) / (2 * 0.025**2)),
            )
        )
    pd.DataFrame(precision).to_csv(T / "human_measurement_precision_gap.csv", index=False)
    report = dict(
        states=len(states),
        pair_intervals=len(results),
        max_lp_residual=max_residual,
        max_optimization_width=max_width,
        node_limited_optimizations=unresolved_optimizations,
        unique_bound_states=len(bound_cache),
        protected_files_unchanged=integrity(),
        protected_files_at_start=protected,
        elapsed_seconds=time.time() - start,
        unit="hypothetical scalar parameter intervals, not human audits",
    )
    (ROOT / "measurement_execution.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()
