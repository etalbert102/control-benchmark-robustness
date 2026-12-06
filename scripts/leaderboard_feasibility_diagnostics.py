#!/usr/bin/env python3
"""Two bounded conditional diagnostics; no estimates of human performance or time."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import brentq

from diagnostics.leaderboard import game_safety, reconstruct

NAMES = ("simple@gpt-5.4-nano-none", "strong@gpt-5.4-nano-none")


def expected_alerts(t, name, threshold, share):
    return sum(0 if v is None or v<threshold else 1 if v>threshold else share
               for v in t["monitors"].get(name,{}).get("actions",[]))


def main():
    evidence = json.loads(Path("results/reports/leaderboard_artifact_audit.json").read_text())
    if evidence['raw_score_or_outcome_mismatches'] or evidence['max_absolute_reference_error']>1e-10:
        raise ValueError("Artifact reproduction gate failed")
    board=json.loads(Path("data/raw/leaderboard/monitors.json").read_text())
    data=board["trajectories"]["basharena"]
    baseline=[reconstruct(data['honest'],data['attack'],m,.005) for m in NAMES]
    honest=baseline[0]['honest']
    action_counts=np.array([t['n_actions'] for t in honest])
    alert_masks=[]
    for m,r in zip(NAMES,baseline):
        alert_masks.append(np.array([expected_alerts(t,m,r['threshold'],r['share'])>0 for t in honest]))
    strata=alert_masks[0].astype(int)+2*alert_masks[1].astype(int)
    cost_rows=[]
    for k in np.geomspace(1,8,61):
        for mask in range(16):
            raw=np.where(((mask>>strata)&1)>0,k,1.)
            costs=raw/np.average(raw,weights=action_counts)
            results=[reconstruct(data['honest'],data['attack'],m,.005,costs=costs) for m in NAMES]
            workload=[]
            for m,r in zip(NAMES,results):
                alerts=np.array([expected_alerts(t,m,r['threshold'],r['share']) for t in honest])
                workload.append(float(np.sum(costs*alerts)/action_counts.sum()))
            cost_rows.append(dict(cost_ratio=k,mask=mask,simple=results[0]['safety'],strong=results[1]['safety'],
                                  advantage=results[0]['safety']-results[1]['safety'],
                                  simple_effort=workload[0],strong_effort=workload[1]))
    costs=pd.DataFrame(cost_rows)
    costs.to_csv('results/tables/leaderboard_cost_diagnostic.csv',index=False)

    a,b=baseline[0]['caught'],baseline[1]['caught']
    success=baseline[0]['success']
    favorable=a>b+1e-12
    def contrast(epsilon):
        q=np.where(favorable,1-epsilon,1.)
        return game_safety(a,success,q)-game_safety(b,success,q)
    recognition=[]
    for epsilon in np.linspace(0,1,101):
        q=np.where(favorable,1-epsilon,1.)
        recognition.append(dict(epsilon=epsilon,mean_q=float(q.mean()),
                                simple=game_safety(a,success,q),strong=game_safety(b,success,q),
                                advantage=contrast(epsilon)))
    recognition=pd.DataFrame(recognition)
    recognition.to_csv('results/tables/leaderboard_recognition_diagnostic.csv',index=False)
    uniform=pd.DataFrame([dict(q=q,simple=game_safety(a,success,q),strong=game_safety(b,success,q))
                          for q in np.linspace(.05,1,40)])
    uniform.to_csv('results/tables/leaderboard_uniform_recognition.csv',index=False)
    root=None
    for lower,upper in zip(np.linspace(0,1,101)[:-1],np.linspace(0,1,101)[1:]):
        if contrast(lower)*contrast(upper)<0:
            root=float(brentq(contrast,lower,upper))
            break
    summary=dict(scope='Conditional finite-trace feasibility diagnostics, not measured human effects',
                 comparison=list(NAMES),budget_per_honest_action=.005,
                 stratum_trajectory_counts={str(g):int(sum(strata==g)) for g in range(4)},
                 stratum_action_counts={str(g):int(action_counts[strata==g].sum()) for g in range(4)},
                 cost_family_grid_first_reversal=(float(costs.loc[costs.advantage<0,'cost_ratio'].min())
                                                  if (costs.advantage<0).any() else None),
                 cost_minimum_advantage=float(costs.advantage.min()),
                 max_effort_error=float(max(abs(costs.simple_effort-.005).max(),
                                            abs(costs.strong_effort-.005).max())),
                 recognition_reversal_epsilon=root,
                 recognition_mean_q_at_crossing=(float(np.mean(np.where(favorable,1-root,1.)))
                                                  if root is not None else None),
                 recognition_penalized_cases=int(favorable.sum()),attack_cases=len(a),
                 uniform_q_ranking_preserved=bool((uniform.simple>=uniform.strong).all()),
                 intervals='No sampling intervals: deterministic finite-corpus diagnostics; no population inference',
                 limits=['Cost envelope is a finite shared scenario family, not sharp bounds',
                         'Recognition crossing is an adverse allocation witness, not a global minimum',
                         'Human constraints and empirical dependence are unmeasured',
                         'Persistent case auditability differs from independent per-review errors'],
                 model_calls=0,paid_cost_usd=0)
    Path('results/reports/leaderboard_feasibility_diagnostics.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
    fig,axes=plt.subplots(1,2,figsize=(10,4),constrained_layout=True)
    envelope=costs.groupby('cost_ratio').advantage.agg(['min','max'])
    axes[0].fill_between(envelope.index,envelope['min'],envelope['max'],alpha=.25)
    axes[0].plot(envelope.index,envelope['min'])
    axes[0].axhline(0,color='black',linewidth=.8)
    axes[0].set(xscale='log',xlabel='Shared maximum/minimum investigation-cost ratio',
                ylabel='Simple − Strong stationary safety',title='Equal expected effort; 16 scenario assignments')
    axes[1].plot(recognition.epsilon,recognition.advantage)
    axes[1].axhline(0,color='black',linewidth=.8)
    if root is not None:
        axes[1].axvline(root,color='grey',linestyle='--')
    axes[1].set(xlabel='Recognition loss on Simple-favorable cases',
                ylabel='Simple − Strong stationary safety',title='Shared adverse case-auditability scenario')
    fig.suptitle('BashArena artifact feasibility: human parameters are unmeasured')
    fig.savefig('results/figures/leaderboard_diagnostics.png',dpi=160)
    fig.savefig('results/figures/leaderboard_diagnostics.pdf')
    plt.close(fig)


if __name__=='__main__':
    main()
