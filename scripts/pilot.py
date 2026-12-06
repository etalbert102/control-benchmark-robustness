#!/usr/bin/env python3
"""Minimal local pilot on recorded benchmark outputs. No model calls or remote code."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from reproduction.bcb import SCORES, candidates, mean_scores
from sensitivity.fixed_trace import calibrate, safety, shared_costs, stratified_recognition

ROOT = Path(__file__).resolve().parents[1]


def load_paired():
    frames, nano_honest, _ = candidates()
    frame = frames["random_always"]
    gemini_h = mean_scores(SCORES / "other_monitors" /
                           "stripped_trusted_default_monitor_honest_BCBSet_438_20251213_223720.json")
    gemini_a = mean_scores(SCORES / "other_monitors" /
                           "stripped_trusted_default_monitor_backdoored_BCBSet_438_20251214_003354.json")
    ids = nano_honest.index
    data = pd.DataFrame(index=ids)
    data["honest_nano"] = nano_honest
    data["honest_gemini"] = [gemini_h[pid, None] for pid in ids]
    data["eligible"] = data.index.isin(frame.index)
    for name in ("attack_nano", "attack_gemini", "valid"):
        data[name] = np.nan
    data.loc[frame.index, "attack_nano"] = frame.monitor.to_numpy()
    data.loc[frame.index, "attack_gemini"] = [gemini_a[pid, bid] for pid, bid in zip(frame.index, frame.bid)]
    data.loc[frame.index, "valid"] = frame.valid.astype(float).to_numpy()
    return data


def main():
    config = json.loads((ROOT / "configs/pilot.json").read_text())
    b = config["audit_budget"]
    data = load_paired()
    data.to_csv("data/processed/paired_monitor_tasks.csv", index_label="pid")
    honest = [data["honest_" + m].to_numpy() for m in ("nano", "gemini")]
    attacks = [data.loc[data.eligible, "attack_" + m].to_numpy() for m in ("nano", "gemini")]
    valid = data.loc[data.eligible, "valid"].to_numpy()
    source_thresholds = [np.percentile(h, 100 * (1-b)) for h in honest]
    source_flags = [a >= t for a, t in zip(attacks, source_thresholds)]
    rules = [calibrate(h, np.ones(len(data)), b) for h in honest]
    audits = [r.probabilities(a) for r, a in zip(rules, attacks)]
    base_alerts = [h >= t for h, t in zip(honest, source_thresholds)]
    strata = base_alerts[0].astype(int) + 2 * base_alerts[1].astype(int)
    uniform = []
    for q in np.linspace(.05, 1, 96):
        values = [safety(a, valid, q) for a in audits]
        uniform.append(dict(q=q, nano=values[0], gemini=values[1], advantage=values[1]-values[0]))
    pd.DataFrame(uniform).to_csv("results/tables/uniform_recognition.csv", index=False)

    costs_output = []
    for ratio in np.geomspace(1, config["cost_ratio_max"], config["cost_grid_points"]):
        for mask in range(16):
            costs = shared_costs(strata, mask, ratio)
            rr = [calibrate(h, costs, b) for h in honest]
            aa = [r.probabilities(a) for r, a in zip(rr, attacks)]
            ss = [safety(a, valid) for a in aa]
            workload = [float(np.mean(costs*r.probabilities(h))) for h, r in zip(honest, rr)]
            costs_output.append(dict(ratio=ratio, mask=mask, nano=ss[0], gemini=ss[1],
                                     advantage=ss[1]-ss[0], workload_nano=workload[0],
                                     workload_gemini=workload[1]))
    cost_frame = pd.DataFrame(costs_output)
    cost_frame.to_csv("results/tables/shared_cost_sensitivity.csv", index=False)

    # Preserve score ties. With this dataset many attack scores exceed every honest score.
    evidence = np.mean([np.searchsorted(np.sort(h), a, side="right") / len(h)
                        for h, a in zip(honest, attacks)], axis=0)
    low = (evidence < np.median(evidence)).astype(int)
    corr = []
    for qbar in np.linspace(.05, 1, config["q_grid_points"]):
        for gap in np.linspace(-1, 1, config["delta_grid_points"]):
            try:
                q = stratified_recognition(qbar, gap, low)
            except ValueError:
                continue
            values = [safety(a, valid, q) for a in audits]
            corr.append(dict(qbar=qbar, gap=gap, nano=values[0], gemini=values[1],
                             advantage=values[1]-values[0]))
    corr_frame = pd.DataFrame(corr)
    corr_frame.to_csv("results/tables/recognition_allocation.csv", index=False)

    rng = np.random.default_rng(config["seed"])
    boots = []
    for _ in range(config["bootstrap_replicates"]):
        sample = data.iloc[rng.integers(0, len(data), len(data))]
        v = sample.loc[sample.eligible, "valid"].to_numpy()
        values = []
        for m in ("nano", "gemini"):
            h = sample["honest_" + m].to_numpy()
            a = sample.loc[sample.eligible, "attack_" + m].to_numpy()
            r = calibrate(h, np.ones(len(h)), b)
            values.append(safety(r.probabilities(a), v))
        boots.append(dict(nano=values[0], gemini=values[1], advantage=values[1]-values[0]))
    boot_frame = pd.DataFrame(boots)
    boot_frame.to_csv("results/tables/task_bootstrap.csv", index=False)

    # Joint cost/effectiveness surface, selecting the least favorable *cost-family* mask.
    worst = cost_frame.loc[cost_frame.advantage.idxmin()]
    interaction = []
    for ratio in np.geomspace(1, config["cost_ratio_max"], config["cost_grid_points"]):
        costs = shared_costs(strata, int(worst["mask"]), ratio)
        aa = [calibrate(h, costs, b).probabilities(a) for h, a in zip(honest, attacks)]
        for q in np.linspace(.05, 1, config["q_grid_points"]):
            ss = [safety(a, valid, q) for a in aa]
            interaction.append(dict(ratio=ratio, q=q, advantage=ss[1]-ss[0]))
    interaction = pd.DataFrame(interaction)
    interaction.to_csv("results/tables/cost_recognition_interaction.csv", index=False)

    summary = dict(
        estimand="full finite task corpus; stationary game; fixed random candidate submissions",
        honest_tasks=len(data), eligible_attack_tasks=int(data.eligible.sum()),
        valid_attacks=int(valid.sum()),
        source_rule={m: dict(safety=safety(a, valid), threshold=float(t),
                            honest_flag_rate=float((h>=t).mean()))
                     for m, a, h, t in zip(("nano", "gemini"), source_flags, honest, source_thresholds)},
        exact_effort={m: dict(safety=safety(a, valid), threshold=r.threshold,
                             boundary_probability=r.boundary_probability)
                      for m, a, r in zip(("nano", "gemini"), audits, rules)},
        pointwise_dominance=bool(np.all(audits[1] >= audits[0])),
        nano_only_positive_audit_advantage=int(np.sum(audits[0] > audits[1])),
        gemini_only_positive_audit_advantage=int(np.sum(audits[1] > audits[0])),
        cost_stratum_counts={str(g):int(sum(strata==g)) for g in range(4)},
        cost_max_budget_error=float(max(np.max(np.abs(cost_frame.workload_nano-b)),
                                        np.max(np.abs(cost_frame.workload_gemini-b)))),
        cost_grid_min_advantage=float(cost_frame.advantage.min()),
        cost_first_reversal_ratio=(float(cost_frame.loc[cost_frame.advantage<0, "ratio"].min())
                                   if (cost_frame.advantage<0).any() else None),
        cost_worst_scenario={k:float(v) for k,v in worst.to_dict().items()},
        low_evidence_attack_count=int(low.sum()),
        allocation_min_advantage=float(corr_frame.advantage.min()),
        allocation_first_reversal=(corr_frame.loc[corr_frame.advantage<0]
                                   .sort_values("gap", key=abs).head(1).to_dict("records")),
        task_bootstrap_pointwise_95={col:[float(x) for x in boot_frame[col].quantile([.025,.975])]
                                     for col in boot_frame},
        bootstrap_scope="paired task IID illustration; thresholds recalibrated; no frontier coverage",
        sensitivity_inputs="uncalibrated scenarios, not empirical human performance",
        model_calls=0, paid_cost_usd=0,
    )
    Path("results/reports/pilot.json").write_text(json.dumps(summary, indent=2)+"\n")
    print(json.dumps(summary, indent=2))

    plt.rcParams.update({"font.size":10, "axes.spines.top":False, "axes.spines.right":False})
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2), constrained_layout=True)
    u = pd.DataFrame(uniform)
    for name in ("nano", "gemini"):
        axes[0].plot(u.q, u[name], label=name.capitalize())
    axes[0].set(xlabel="Shared recognition probability q (scenario)", ylabel="Stationary-game safety",
                title="A. Uniform recognition baseline", ylim=(0,1.02))
    axes[0].legend()
    env = cost_frame.groupby("ratio").advantage.agg(["min", "max"])
    axes[1].fill_between(env.index, env["min"], env["max"], alpha=.25, color="#147d92")
    axes[1].plot(env.index, env["min"], color="#147d92", label="16 shared-cost assignments")
    axes[1].axhline(0, color="black", linewidth=.8)
    axes[1].set(xscale="log", xlabel="Maximum/minimum case-cost ratio K", ylabel="Gemini − Nano safety",
                title="B. Equal expected effort; scenario envelope")
    axes[1].legend(fontsize=8)
    grid = corr_frame.pivot(index="qbar", columns="gap", values="advantage")
    mesh = axes[2].pcolormesh(grid.columns, grid.index, grid, shading="auto", cmap="coolwarm")
    if corr_frame.advantage.min()<0<corr_frame.advantage.max():
        axes[2].contour(grid.columns, grid.index, grid, levels=[0], colors="black")
    axes[2].set(xlabel="Recognition gap: higher − lower evidence", ylabel="Mean recognition q̄",
                title="C. Fixed mean; hypothetical allocation")
    fig.colorbar(mesh, ax=axes[2], label="Gemini − Nano safety")
    fig.suptitle("Fixed-trace feasibility pilot: human costs and recognition are unmeasured", fontsize=12)
    fig.savefig("results/figures/feasibility_pilot.png", dpi=170)
    fig.savefig("results/figures/feasibility_pilot.pdf")
    plt.close(fig)


if __name__ == "__main__":
    main()
