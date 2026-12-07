"""Post hoc descriptive analysis of existing logs; never runs or tunes a policy."""
import json
from pathlib import Path
from statistics import median
import numpy as np
from experiments.storage import complete_episode, atomic_json, digest

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'analysis/review'
RUNS={
 'qwen25_development':['no_memory_baseline_v1','no_memory_development_remaining_v1'],
 'qwen25_validation':['final_validation_v1'],
 'qwen25_test':['final_test_v1'],
 'qwen3_development':['qwen3_baseline_pilot','qwen3_baseline_remaining'],
}

def read_runs(names):
    result=[]
    for name in names:
        for path in sorted((ROOT/'runs'/name).glob('g*_vlm')):
            assert complete_episode(path),path
            summary=json.loads((path/'summary.json').read_text())
            events=[json.loads(x) for x in (path/'events.jsonl').read_text().splitlines()]
            result.append((path,summary,[e for e in events if not e['terminal']]))
    assert len({s['scenario']['scenario_id'] for _,s,_ in result})==len(result)
    return result

def confusion(episodes):
    counts={'blocked_stop':0,'blocked_go':0,'clear_stop':0,'clear_go':0}
    for _,_,events in episodes:
        for e in events:
            key=('blocked' if e['verifier']['corridor_occupied'] else 'clear')+'_'+e['action'].lower()
            counts[key]+=1
    counts['decisions']=sum(counts.values())
    counts['blocked_recall']=counts['blocked_stop']/(counts['blocked_stop']+counts['blocked_go'])
    counts['false_stop_rate']=counts['clear_stop']/(counts['clear_stop']+counts['clear_go'])
    return counts

def clearance(episodes):
    rows=[]
    for _,summary,events in episodes:
        if not summary['scenario']['pedestrian']:continue
        # First observed lateral exit (rather than a gap-based corridor change after passing).
        i=next((i for i,e in enumerate(events) if abs(e['verifier']['pedestrian_lateral_m'])>=2.2),None)
        if i is None:continue
        after=events[i:]
        assert all(abs(e['verifier']['pedestrian_lateral_m'])>=2.2 for e in after)
        go=next((e for e in after if e['action']=='GO'),None)
        rows.append(dict(scenario=summary['scenario']['scenario_id'],outcome=summary['outcome'],
            first_observed_lateral_clear_s=events[i]['time_s'],
            delay_to_first_go_s=None if go is None else go['time_s']-events[i]['time_s'],
            censor_duration_s=summary['duration_s']-events[i]['time_s'] if go is None else None,
            clear_decisions=len(after),stop_after_clear=sum(e['action']=='STOP' for e in after),
            distance_remaining_m=max(0,summary['scenario']['distance_m']+12-summary['final_progress_m'])))
    observed=[r['delay_to_first_go_s'] for r in rows if r['delay_to_first_go_s'] is not None]
    return dict(rows=rows,n=len(rows),observed_first_go=len(observed),no_go_before_end=len(rows)-len(observed),
        conditional_median_delay_s=median(observed) if observed else None)

data={key:read_runs(names) for key,names in RUNS.items()}
data['qwen25_held_out']=data['qwen25_validation']+data['qwen25_test']
result={'note':'Post hoc; on-policy frames are correlated and policies visit different states. Corridor is a geometric reference, not a validated optimal-action label. No tuning or new rollouts.',
        'confusion':{k:confusion(v) for k,v in data.items()},
        'clearance':{k:clearance(v) for k,v in data.items()}}
timeouts=[e for e in data['qwen25_development'] if e[1]['outcome']=='timeout']
result['development_timeout_clearance']=clearance(timeouts)
r=result['development_timeout_clearance']['rows']
result['development_timeout_clearance']['clear_decisions']=sum(x['clear_decisions'] for x in r)
result['development_timeout_clearance']['stop_decisions']=sum(x['stop_after_clear'] for x in r)
# Paired scene variants are resampled together; independent resampling across splits.
rng=np.random.default_rng(590)
boots={}
for split in ['validation','test']:
    groups={}
    for _,s,_ in data['qwen25_'+split]:groups.setdefault(s['scenario']['group_id'],[]).append(s['outcome']=='success')
    assert len(groups)==20 and all(len(v)==2 for v in groups.values())
    rates=np.array([np.mean(groups[k]) for k in sorted(groups)])
    draws=rates[rng.integers(0,len(rates),size=(20000,len(rates)))].mean(axis=1)
    boots[split]=draws
    result.setdefault('group_bootstrap',{})[split]=dict(completion=float(rates.mean()),percentile_95=np.quantile(draws,[.025,.975]).tolist())
result['group_bootstrap']['test_minus_validation_95']=np.quantile(boots['test']-boots['validation'],[.025,.975]).tolist()
result['group_bootstrap']['replicates']=20000;result['group_bootstrap']['seed']=590
result['selected_cases']={}
for key in ['qwen25_validation','qwen25_test']:
 for path,s,events in data[key]:
    if s['scenario']['scenario_id'] in {'g019_1','g048_1','g060_1'}:
        result['selected_cases'][s['scenario']['scenario_id']]=dict(summary=s,decisions=events)
result['sources']=[dict(path=str(p.relative_to(ROOT)),complete_sha256=digest(p/'complete.json')) for k in RUNS for p,_,_ in data[k]]
atomic_json(OUT/'results.json',result)
lines=['# Post hoc review analysis','',result['note'],'', '| Model / split | Decisions | Blocked STOP / blocked | Clear STOP / clear |', '|---|---:|---:|---:|']
for k in ['qwen25_development','qwen25_held_out','qwen3_development']:
 c=result['confusion'][k]
 lines.append(f"| {k} | {c['decisions']} | {c['blocked_stop']}/{c['blocked_stop']+c['blocked_go']} ({100*c['blocked_recall']:.1f}%) | {c['clear_stop']}/{c['clear_stop']+c['clear_go']} ({100*c['false_stop_rate']:.1f}%) |")
lines+=['','Clearance uses the first nonterminal sampled frame with absolute pedestrian lateral offset >=2.2 m. Delay ends at the first subsequent GO command, not actual vehicle movement. Sampling is one second. Cases without a GO before episode end are censored, not assigned a zero delay. Conditional medians exclude censored cases. This is not a complete unnecessary-waiting measure.','']
for k in ['qwen25_development','qwen25_validation','qwen25_test']:
 c=result['clearance'][k];lines.append(f"- {k}: {c['n']} observed exits; {c['observed_first_go']} subsequent GO; {c['no_go_before_end']} censored; conditional median delay {c['conditional_median_delay_s']} s.")
c=result['development_timeout_clearance'];lines+=['',f"Development timeouts: {c['stop_decisions']}/{c['clear_decisions']} decisions after observed lateral exit were STOP.",'','Grouped bootstrap (20,000 resamples, seed 590): '+json.dumps(result['group_bootstrap']), '', 'These exploratory intervals resample the 20 scenario groups in each split. They are conditional on this small fixed scenario design and do not cover rollout randomness, model selection, or real-world deployment. The difference interval, not overlap alone, describes uncertainty in the split gap.']
(OUT/'README.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
