#!/usr/bin/env python3
"""Prespecified cluster stability, alternative explanations, joint frontiers."""

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from diagnostics.leaderboard import game_safety
from research_v1.core import (
    Monitor,
    board_data,
    cluster_ids,
    cost_witness,
    filtered,
    resample_indices,
    subset_monitor,
)
from research_v1.recognition import solve

OUT = Path("results/research_v1")
T = OUT / "tables"


def main():
    cfg = json.loads(Path("configs/research_v1.json").read_text())
    b = cfg["primary_budget"]
    _, d = board_data()
    h, a = filtered(d)
    hg, ag, variants = cluster_ids(h, a)
    allh, alla, _ = cluster_ids(d["honest"], d["attack"])
    names = sorted(set.union(*(set(t["monitors"]) for t in h + a)))
    ms = {n: Monitor(n, h, a) for n in names}
    y = next(iter(ms.values())).y
    pairs = (
        pd.read_csv(T / "pairs.csv").query("budget==@b and nominal_tie==False").sort_values("nominal_margin")
    )
    pilot = pairs[(pairs.A == "simple@gpt-5.4-nano-none") & (pairs.B == "strong@gpt-5.4-nano-none")]
    selected = pd.concat([pairs.head(3), pairs.tail(3), pilot]).drop_duplicates("pair")
    rows = []
    rng = np.random.default_rng(cfg["seed"])
    start = time.time()
    for method in ["bootstrap", "subsample"]:
        for rep in range(cfg["stability_resamples"]):
            hi, ai, _, _ = resample_indices(
                hg,
                ag,
                allh,
                alla,
                rng,
                fraction=1.0 if method == "bootstrap" else cfg["subsampling_fraction"],
                replace=method == "bootstrap",
            )
            new = {
                n: subset_monitor(m, hi, ai) for n, m in ms.items() if n in set(selected.A) | set(selected.B)
            }
            groups = np.array(ag)[ai]
            catches = {n: m.catch(b) for n, m in new.items()}
            cost = {n: m.cost_interval(b, 2) for n, m in new.items()}
            for p in selected.itertuples():
                ma, mb = new[p.A], new[p.B]
                ca, cb = catches[p.A], catches[p.B]
                r = solve(
                    ca,
                    cb,
                    ma.y,
                    groups,
                    0.25,
                    tol=cfg["global_margin_tolerance"],
                    max_nodes=cfg["global_max_nodes"],
                )
                r.pop("q")
                rows.append(
                    dict(
                        method=method,
                        replicate=rep,
                        pair=p.pair,
                        nominal_margin=game_safety(ca, ma.y) - game_safety(cb, ma.y),
                        recognition_lower=r["lower"],
                        recognition_upper=r["upper"],
                        recognition_width=r["upper"] - r["lower"],
                        cost_certificate=cost[p.A][0] - cost[p.B][1],
                        cost_witness=cost_witness(ma, mb, b, 2)[0],
                        honest_cases=len(hi),
                        attack_cases=len(ai),
                        distinct_attacked_tasks=len(set(groups)),
                    )
                )
        print("completed", method, "elapsed", round(time.time() - start, 1), flush=True)
    stab = pd.DataFrame(rows)
    stab.to_csv(T / "cluster_stability.csv", index=False)
    selected.to_csv(T / "stability_selected_pairs.csv", index=False)
    # Paired maximum-deviation envelope: descriptive stability, not claimed coverage.
    base_rec = pd.read_csv(T / "recognition.csv").query("budget==@b and epsilon==0.25").set_index("pair")
    summaries = []
    for method, frame in stab.groupby("method"):
        deviations = (
            frame.assign(
                dev=[abs(r.recognition_upper - base_rec.loc[r.pair, "upper"]) for r in frame.itertuples()]
            )
            .groupby("replicate")
            .dev.max()
        )
        envelope = float(deviations.quantile(0.95))
        for pair, f in frame.groupby("pair"):
            for field in ["nominal_margin", "recognition_lower", "cost_certificate", "cost_witness"]:
                summaries.append(
                    dict(
                        method=method,
                        pair=pair,
                        statistic=field,
                        median=f[field].median(),
                        stability_q025=f[field].quantile(0.025),
                        stability_q975=f[field].quantile(0.975),
                        positive_fraction=(f[field] > 1e-6).mean(),
                        negative_fraction=(f[field] < -1e-6).mean(),
                        simultaneous_recognition_deviation_q95=envelope,
                        interval_interpretation="empirical resampling range; not a confidence interval",
                    )
                )
    pd.DataFrame(summaries).to_csv(T / "cluster_stability_summary.csv", index=False)
    # Composition diagnostic uses *every* pair, avoiding cherry-picking tasks/pairs.
    deletions = []
    for label, remove in [("task", g) for g in sorted(set(ag))] + [
        ("variant", v) for v in sorted(set(variants))
    ]:
        ai = (
            np.flatnonzero(np.array(ag) != remove)
            if label == "task"
            else np.flatnonzero(np.array(variants) != remove)
        )
        hi = np.flatnonzero(np.array(hg) != remove) if label == "task" else np.arange(len(h))
        sub = {n: subset_monitor(m, hi, ai) for n, m in ms.items()}
        c = {n: m.catch(b) for n, m in sub.items()}
        cy = y[ai]
        groups = np.array(ag)[ai]
        for p in pairs.itertuples():
            r = solve(
                c[p.A],
                c[p.B],
                cy,
                groups,
                0.5,
                tol=cfg["global_margin_tolerance"],
                max_nodes=cfg["global_max_nodes"],
            )
            deletions.append(
                dict(
                    unit=label,
                    removed=remove,
                    pair=p.pair,
                    nominal_margin=game_safety(c[p.A], cy) - game_safety(c[p.B], cy),
                    recognition_lower=r["lower"],
                    recognition_upper=r["upper"],
                )
            )
    pd.DataFrame(deletions).to_csv(T / "composition_deletions.csv", index=False)
    # Threshold sensitivity: gamma endpoints are distinct, unequal budgets.
    ties = []
    for p in pairs.itertuples():
        for gamma in [0.0, 1.0]:
            ma, mb = ms[p.A], ms[p.B]
            ja, _ = ma.rule(b)
            jb, _ = mb.rule(b)
            ca = ma.catch_rule(ja, gamma)
            cb = mb.catch_rule(jb, gamma)
            r = solve(
                ca, cb, y, ag, 0.5, tol=cfg["global_margin_tolerance"], max_nodes=cfg["global_max_nodes"]
            )
            r.pop("q")
            ties.append(
                dict(
                    pair=p.pair,
                    gamma=gamma,
                    nominal_margin=game_safety(ca, y) - game_safety(cb, y),
                    A_actual_budget=(ma.before[ja] + gamma * ma.mass[ja]) / ma.N,
                    B_actual_budget=(mb.before[jb] + gamma * mb.mass[jb]) / mb.N,
                    **r,
                )
            )
    pd.DataFrame(ties).to_csv(T / "threshold_endpoints.csv", index=False)
    # Joint outer certificate and feasible common-field recognition witness.
    rtab = pd.read_csv(T / "recognition.csv").query("budget==@b and epsilon==0.5")
    eligible = pairs.merge(rtab[["pair", "upper"]], on="pair").query("upper < -1e-6")
    second = eligible.sort_values("nominal_margin").tail(1) if len(eligible) else pairs.tail(1)
    joint_pairs = pd.concat([pilot, second]).drop_duplicates("pair")
    joint = []
    jointcost = []
    for p in joint_pairs.itertuples():
        ma, mb = ms[p.A], ms[p.B]
        for K in cfg["cost_ratios"]:
            low, _, plo, _ = ma.cost_interval(b, K)
            _, high, _, phi = mb.cost_interval(b, K)
            _, mask, c = cost_witness(ma, mb, b, K)
            ca = ma.catch(b, c)
            cb = mb.catch(b, c)
            for e in cfg["recognition_losses"]:
                r = solve(
                    ca, cb, y, ag, e, tol=cfg["global_margin_tolerance"], max_nodes=cfg["global_max_nodes"]
                )
                q = r.pop("q")
                lower = game_safety(ma.catch(plo), y, 1 - e) - high
                joint.append(
                    dict(
                        pair=p.pair,
                        A=p.A,
                        B=p.B,
                        K=K,
                        epsilon=e,
                        lower_certificate=lower,
                        upper_witness=r["upper"],
                        witness_mask=mask,
                        recognition_width=r["upper"] - r["lower"],
                        mean_witness_task_q=float(np.mean(q)),
                    )
                )
            # Actual all-recorded-action exposure under hypothetical unit attack review costs.
            pa = np.array(
                [
                    np.sum(v > ma.levels[ma.rule(b, c)[0]])
                    + ma.rule(b, c)[1] * np.sum(v == ma.levels[ma.rule(b, c)[0]])
                    for v in ma.attack_scores
                ]
            ).sum() / sum(t["n_actions"] for t in a)
            pb = np.array(
                [
                    np.sum(v > mb.levels[mb.rule(b, c)[0]])
                    + mb.rule(b, c)[1] * np.sum(v == mb.levels[mb.rule(b, c)[0]])
                    for v in mb.attack_scores
                ]
            ).sum() / sum(t["n_actions"] for t in a)
            for prevalence in [0, 0.001, 0.01, 0.1]:
                jointcost.append(
                    dict(
                        pair=p.pair,
                        K=K,
                        attack_action_prevalence=prevalence,
                        A_effort=(1 - prevalence) * b + prevalence * pa,
                        B_effort=(1 - prevalence) * b + prevalence * pb,
                        attack_review_cost_assumption="one unit per audit; hypothetical; all observed action exposure, no early stopping",
                    )
                )
    pd.DataFrame(joint).to_csv(T / "joint_frontiers.csv", index=False)
    pd.DataFrame(jointcost).to_csv(T / "prevalence_accounting.csv", index=False)
    (OUT / "reports" / "diagnostics_execution.json").write_text(
        json.dumps(
            dict(
                stability_rows=len(stab),
                replicates_per_method=cfg["stability_resamples"],
                selected_pairs=selected.pair.tolist(),
                composition_rows=len(deletions),
                joint_pairs=joint_pairs.pair.tolist(),
                elapsed_seconds=time.time() - start,
            ),
            indent=2,
        )
        + "\n"
    )
    print("all diagnostics complete", round(time.time() - start, 1), flush=True)


if __name__ == "__main__":
    main()
