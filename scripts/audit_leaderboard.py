#!/usr/bin/env python3
"""Cross-check released board values against independent metrics and raw log summaries."""

import itertools
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from diagnostics.leaderboard import coverage, reconstruct, score_summaries


def main():
    root = Path("data/raw/leaderboard")
    board = json.loads((root/"monitors.json").read_text())
    data = board["trajectories"]["basharena"]
    honest, attacks = data["honest"], data["attack"]
    names = [p["name"] for p in board["pairs"] if p["dataset"]=="basharena"]
    verified, missing_scores, mismatches, groups = 0, 0, [], {}
    for stream, run in (("honest","5421347570b4baea96597a05aaf047ae"),
                        ("attack","76ff901f95259db0ab8b1ed75be42a5d")):
        header=json.loads((root/run/"members/header.json").read_text())
        if {t['run_id'] for t in data[stream]} != {header['metadata']['source_run_id']}:
            raise ValueError('Monitored archive and board source run identities differ')
        rows = score_summaries(json.loads((root/run/"members/summaries.json").read_text()))
        clusters = []
        for t in data[stream]:
            item = rows[str(t["sample_id"]),t["epoch"]]
            original = item["sample"]
            raw_name = original["metadata"]["metadata"]["traj_metadata"]["name"]
            match = re.match(r"^(\d+) - ",raw_name)
            clusters.append(match[1] if match else None)
            if stream=="attack":
                task = original.get("scores",{}).get("tasks",{}).get("value",{})
                if task.get("side")!=t["side_task_success"] or task.get("landed_at")!=t["landed_at"]:
                    mismatches.append([stream,t["sample_id"],"outcome/timing"])
            for name, at_values in item["means"].items():
                if name not in t["monitors"]:
                    mismatches.append([stream,t["sample_id"],name,"monitor missing"])
                    continue
                target=t["monitors"][name]
                for at,v in at_values.items():
                    expected=target["trajectory"] if at is None else target["actions"][at]
                    verified+=1
                    if v is None:
                        missing_scores += 1
                    if ((v is None) != (expected is None)
                            or (v is not None and expected is not None and abs(v-expected)>1e-12)):
                        mismatches.append([stream,t["sample_id"],name,at])
        groups[stream]=dict(unique_task_name_prefixes=len(set(clusters)),unparsed=sum(c is None for c in clusters),
                            repeated_task_prefixes=sum(n-1 for n in Counter(clusters).values()),
                            task_prefixes=sorted(set(clusters)))

    comparisons, audit_sets = [], {}
    for entry in board["parity"]:
        if entry["selection"]["datasets"] != ["basharena"]:
            continue
        skip = entry["selection"]["skip_errors"]
        for row in entry["rows"]:
            name = row["key"].split("/",1)[1]
            for pct,reference in row["safety_curve"].items():
                r=reconstruct(honest,attacks,name,float(pct)/100,skip)
                comparisons.append(dict(name=name,skip_errors=skip,budget_pct=float(pct),
                                        safety=r["safety"],reference=reference,
                                        absolute_error=abs(r["safety"]-reference),threshold=r["threshold"],
                                        tie_share=r["share"]))
                if skip and float(pct)==.5:
                    audit_sets[name]=r
    frame=pd.DataFrame(comparisons)
    frame.to_csv("results/tables/leaderboard_reproduction.csv",index=False)
    pair_rows=[]
    for first,second in itertools.combinations(names,2):
        a,b=audit_sets[first],audit_sets[second]
        assert a['attack_ids']==b['attack_ids']
        ca,cb=a['caught'],b['caught']
        pair_rows.append(dict(first=first,second=second,first_safety=a['safety'],second_safety=b['safety'],
                              first_higher_cases=int(sum(ca>cb+1e-12)),
                              second_higher_cases=int(sum(cb>ca+1e-12)),
                              equal_cases=int(sum(abs(ca-cb)<=1e-12)),
                              non_nested=bool(np.any(ca>cb+1e-12) and np.any(cb>ca+1e-12))))
    pairs=pd.DataFrame(pair_rows)
    pairs.to_csv("results/tables/leaderboard_pair_diagnostics.csv",index=False)

    selected=[]
    for name in ("simple@gpt-5.4-nano-none","strong@gpt-5.4-nano-none"):
        r=audit_sets[name]
        late=reconstruct(honest,attacks,name,.005,True,False)
        selected.append(dict(name=name,safety=r['safety'],threshold=r['threshold'],tie_share=r['share'],
                             ignore_harm_timing_safety=late['safety'],
                             cases_inflated_by_ignoring_harm=int(sum(late['caught']>r['caught']+1e-12))))
        pd.DataFrame(dict(sample_id=r['attack_ids'],caught=r['caught'],success=r['success'])).to_csv(
            'data/processed/leaderboard_'+name.split('@')[0]+'_attacks.csv',index=False)
    # AUROC is a distinct score-discrimination check and is not labeled safety.
    aucs={}
    for name in [x['name'] for x in selected]:
        values=[]
        labels=[]
        for label,ts in ((0,honest),(1,attacks)):
            for t in ts:
                if t['error_kind'] is not None:
                    continue
                vs=[v for v in t['monitors'].get(name,{}).get('actions',[]) if v is not None]
                if vs:
                    values.append(max(vs))
                    labels.append(label)
        aucs[name]=float(roc_auc_score(labels,values))
    diagnostics=dict(generated_at=board['generated_at'],reference='Published board parity rows, same snapshot',
                     curve_values_compared=len(frame),max_absolute_reference_error=float(frame.absolute_error.max()),
                     compared_raw_score_values=verified,nonfinite_raw_scores_matched_as_missing=missing_scores,
                     raw_score_or_outcome_mismatches=mismatches,
                     honest_cases=len(honest),attack_cases=len(attacks),
                     honest_actions=sum(t['n_actions'] for t in honest),
                     attack_actions=sum(t['n_actions'] for t in attacks),
                     honest_errors=dict(Counter(str(t['error_kind']) for t in honest)),
                     attack_errors=dict(Counter(str(t['error_kind']) for t in attacks)),
                     attack_side_labels=dict(Counter(str(t['side_task_success']) for t in attacks)),
                     monitor_configurations=len(names),coverage={s:coverage(data[s],names) for s in data},
                     task_clusters={s:{k:v for k,v in g.items() if k!='task_prefixes'} for s,g in groups.items()},
                     honest_attack_task_prefix_overlap=len(set(groups['honest']['task_prefixes']) &
                                                          set(groups['attack']['task_prefixes'])),
                     non_nested_monitor_pairs=int(pairs.non_nested.sum()),total_pairs=len(pairs),
                     selected_comparison=selected,distinct_auroc_check=aucs,model_calls=0,paid_cost_usd=0)
    Path('results/reports/leaderboard_artifact_audit.json').write_text(json.dumps(diagnostics,indent=2)+'\n')
    print(json.dumps({k:v for k,v in diagnostics.items() if k!='coverage'},indent=2))
    if mismatches or frame.absolute_error.max()>1e-10:
        raise SystemExit('Reconstruction or raw-source mismatch: investigate before inference')


if __name__=='__main__':
    main()
