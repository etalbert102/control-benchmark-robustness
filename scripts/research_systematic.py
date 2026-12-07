#!/usr/bin/env python3
"""Frozen v1 full pairwise analysis. No model calls; no historical output writes."""

import itertools
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from diagnostics.leaderboard import game_safety
from research_v1.core import Monitor, board_data, cluster_ids, cost_witness, filtered
from research_v1.recognition import solve

OUT = Path("results/research_v1")
TABLE = OUT / "tables"


def same_conditions(a, b):
    aa, ma = a.split("@")
    bb, mb = b.split("@")
    same_model = ma == mb
    equal_information = not ({aa, bb} & {"no-history", "apollo-watcher", "watcher", "apollo"})
    return same_model, equal_information


def main():
    start = time.time()
    cfg = json.loads(Path("configs/research_v1.json").read_text())
    _, d = board_data()
    h, a = filtered(d)
    hg, ag, variants = cluster_ids(h, a)
    names = sorted(set.union(*(set(t["monitors"]) for t in h + a)))
    monitors = {n: Monitor(n, h, a) for n in names}
    y = next(iter(monitors.values())).y
    nominal = []
    pairs = []
    costs = []
    recognition = []
    alternatives = []
    uniform = []
    qwitness = {}
    for budget in cfg["budgets"]:
        catches = {n: m.catch(budget) for n, m in monitors.items()}
        safeties = {n: game_safety(catches[n], y) for n in names}
        envelopes = {}
        for n, m in monitors.items():
            j, g = m.rule(budget)
            nominal.append(
                dict(
                    budget=budget,
                    monitor=n,
                    safety=safeties[n],
                    attack_recall=float(np.mean(catches[n])),
                    threshold=m.levels[j],
                    boundary_share=g,
                    honest_boundary_actions=m.mass[j],
                    attacks_caught=float(catches[n].sum()),
                    failed_attempt_catches=float((catches[n] * (1 - y)).sum()),
                    missing_honest_scores=int(m.N - m.mass.sum()),
                )
            )
            envelopes[n] = {
                K: m.cost_interval(budget, K, cfg["cost_inversion_iterations"]) for K in cfg["cost_ratios"]
            }
        for pair_id, (n1, n2) in enumerate(itertools.combinations(names, 2)):
            if safeties[n1] >= safeties[n2]:
                A, B = n1, n2
            else:
                A, B = n2, n1
            ca, cb = catches[A], catches[B]
            m, n = monitors[A], monitors[B]
            margin = safeties[A] - safeties[B]
            pair = f"b{budget:g}_p{pair_id:03d}"
            same_model, equal_info = same_conditions(A, B)
            diff = ca - cb
            bytask = np.array([np.sum(np.abs(diff)[np.array(ag) == g]) for g in sorted(set(ag))])
            row = dict(
                pair=pair,
                budget=budget,
                A=A,
                B=B,
                nominal_margin=margin,
                nominal_tie=margin <= cfg["nominal_tie_tolerance"],
                substantive_nominal_margin=margin >= cfg["substantive_margin"],
                same_model=same_model,
                equal_monitor_information=equal_info,
                equal_total_operational_cost=False,
                coordinate_dominance=bool(np.all(diff >= -1e-12)),
                A_favorable=int(np.sum(diff > 1e-12)),
                B_favorable=int(np.sum(diff < -1e-12)),
                fractional_overlap=float(np.minimum(ca, cb).sum() / max(np.maximum(ca, cb).sum(), 1e-15)),
                largest_task_disagreement_share=float(bytask.max() / bytask.sum()) if bytask.sum() else 0.0,
            )
            pairs.append(row)
            for K in cfg["cost_ratios"]:
                alo, ahi, aplo, aphi = envelopes[A][K]
                blo, bhi, bplo, bphi = envelopes[B][K]
                witness, mask, c = cost_witness(m, n, budget, K)
                effortA = float(c @ m.alerts(budget, c) / m.N)
                effortB = float(c @ n.alerts(budget, c) / n.N)
                costs.append(
                    dict(
                        pair=pair,
                        budget=budget,
                        K=K,
                        lower=alo - bhi - 1e-8,
                        upper=witness + 1e-8,
                        witness_mask=mask,
                        A_lower=alo,
                        A_upper=ahi,
                        B_lower=blo,
                        B_upper=bhi,
                        A_p_lower=aplo,
                        A_p_upper=aphi,
                        B_p_lower=bplo,
                        B_p_upper=bphi,
                        effort_error=max(abs(effortA - budget), abs(effortB - budget)),
                        cost_weighted_mean=float(np.average(c, weights=m.n)),
                        cost_ratio=float(c.max() / c.min()),
                        expensive_case_fraction=float(np.mean(c > 1 + 1e-8)),
                        expensive_action_fraction=float(np.sum(m.n[c > 1 + 1e-8]) / m.N),
                        fallback_loose=bool(m.mass.sum() < m.N or n.mass.sum() < n.N),
                    )
                )
            for eps in cfg["recognition_losses"]:
                r = solve(
                    ca,
                    cb,
                    y,
                    ag,
                    eps,
                    tol=cfg["global_margin_tolerance"],
                    max_nodes=cfg["global_max_nodes"],
                    pad=cfg["certificate_padding"],
                )
                qwitness[f"{pair}_e{eps:g}"] = r.pop("q")
                recognition.append(dict(pair=pair, budget=budget, epsilon=eps, **r))
                uniform.append(
                    dict(
                        pair=pair,
                        budget=budget,
                        q=1 - eps,
                        margin=game_safety(ca, y, 1 - eps) - game_safety(cb, y, 1 - eps),
                    )
                )
            if budget == cfg["primary_budget"]:
                for label, groups, mean in [
                    ("trajectory_q", np.arange(len(y)), None),
                    ("mean_q_ge_09", ag, 0.1),
                ]:
                    r = solve(
                        ca,
                        cb,
                        y,
                        groups,
                        0.5,
                        mean_cap=mean,
                        tol=cfg["global_margin_tolerance"],
                        max_nodes=cfg["global_max_nodes"],
                    )
                    r.pop("q")
                    alternatives.append(dict(pair=pair, analysis=label, epsilon=0.5, **r))
                for rmin in [0.9, 0.75, 0.5]:
                    la = m.catch_rule(*m.rule(budget), r=rmin)
                    alternatives.append(
                        dict(
                            pair=pair,
                            analysis="prefix_floor",
                            epsilon=1 - rmin,
                            lower=game_safety(la, y) - safeties[B],
                            upper=margin,
                            nodes=0,
                            residual=0,
                            resolved=False,
                        )
                    )
        print(f"completed budget {budget:g}; {len(pairs)} comparisons", flush=True)
    TABLE.mkdir(parents=True, exist_ok=True)
    for key, data in [
        ("nominal", nominal),
        ("pairs", pairs),
        ("cost", costs),
        ("recognition", recognition),
        ("alternatives", alternatives),
        ("uniform_recognition", uniform),
    ]:
        pd.DataFrame(data).to_csv(TABLE / f"{key}.csv", index=False)
    np.savez_compressed(OUT / "recognition_witnesses.npz", **qwitness, task_ids=np.array(sorted(set(ag))))
    pd.DataFrame(
        [
            dict(
                sample_id=t["sample_id"],
                run_id=t["run_id"],
                epoch=t["epoch"],
                task_id=g,
                variant=v,
                side_success=t["side_task_success"],
            )
            for t, g, v in zip(a, ag, variants)
        ]
    ).to_csv(TABLE / "attack_identity.csv", index=False)
    pd.DataFrame(
        [dict(sample_id=t["sample_id"], task_id=g, n_actions=t["n_actions"]) for t, g in zip(h, hg)]
    ).to_csv(TABLE / "honest_identity.csv", index=False)
    cost = pd.DataFrame(costs)
    rec = pd.DataFrame(recognition)
    ps = pd.DataFrame(pairs)
    breakdowns = []
    for p in pairs:
        pair = p["pair"]
        cc = cost[cost.pair == pair]
        rr = rec[rec.pair == pair]
        ccert = cc.loc[cc.lower > cfg["strict_reversal_tolerance"], "K"]
        cw = cc.loc[cc.upper < -cfg["strict_reversal_tolerance"], "K"]
        rcert = rr.loc[rr.lower > cfg["strict_reversal_tolerance"], "epsilon"]
        rw = rr.loc[rr.upper < -cfg["strict_reversal_tolerance"], "epsilon"]
        eliminate = rr.loc[rr.upper < 0, "epsilon"]
        breakdowns.append(
            dict(
                pair=pair,
                cost_certified_through=float(ccert.max()) if len(ccert) else 1.0,
                cost_reversal_by=float(cw.min()) if len(cw) else np.nan,
                recognition_certified_through=float(rcert.max()) if len(rcert) else 0.0,
                recognition_elimination_by=float(eliminate.min()) if len(eliminate) else 1.0,
                recognition_strict_reversal_by=float(rw.min()) if len(rw) else np.nan,
            )
        )
    pd.DataFrame(breakdowns).to_csv(TABLE / "breakdown_brackets.csv", index=False)
    report = dict(
        config=cfg,
        comparisons=len(ps),
        monitor_count=len(names),
        budgets=cfg["budgets"],
        task_count=len(set(ag)),
        scored_attacks=len(a),
        scored_honest=len(h),
        cost_rows=len(cost),
        recognition_rows=len(rec),
        recognition_max_width=float((rec.upper - rec.lower).max()),
        unresolved_optimizations=int((~rec.resolved).sum()),
        max_lp_residual=float(rec.residual.max()),
        max_effort_error=float(cost.effort_error.max()),
        elapsed_seconds=time.time() - start,
        interpretation="finite-trace, hypothetical human bounds; not measured operational effects",
    )
    (OUT / "reports").mkdir(exist_ok=True)
    (OUT / "reports" / "systematic_execution.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "config"}, indent=2))


if __name__ == "__main__":
    main()
