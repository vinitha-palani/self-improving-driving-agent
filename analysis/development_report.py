"""Aggregate disjoint frozen baseline runs and matched references; development only."""
import json
import statistics
from collections import Counter
from pathlib import Path
from analysis.summarize_run import summarize
from experiments.storage import atomic_json

ROOT=Path(__file__).resolve().parents[1]
RUNS=['no_memory_baseline_v1','no_memory_development_remaining_v1',
      'no_memory_references_v1','no_memory_reference_remaining_v1']


def collect():
    rows=[];seen=set();identities=[];latencies=[];invalid=0;diagnostics=[]
    for name in RUNS:
        path=ROOT/'runs'/name
        summary=summarize(path)
        identity=json.loads((path/'run.json').read_text());identities.append(identity)
        assert identity['config']['split']=='development'
        for row in summary['episodes']:
            key=(row['group_id'],row['pedestrian'],row['policy'])
            assert key not in seen, key
            seen.add(key)
            dest=path/row['episode']
            raw=json.loads((dest/'summary.json').read_text())
            row.update(raw['scenario']);row['run']=name
            rows.append(row)
            if row['policy']!='vlm':continue
            events=[json.loads(l) for l in (dest/'events.jsonl').read_text().splitlines()]
            events=[e for e in events if not e['terminal']]
            latencies.extend(e['inference_seconds'] for e in events)
            invalid+=sum(e['invalid'] for e in events)
            diagnostics.append(dict(scenario=row['scenario_id'],outcome=row['outcome'],
                stop_outside_corridor=sum(e['action']=='STOP' and not e['verifier']['corridor_occupied'] for e in events),
                go_inside_corridor=sum(e['action']=='GO' and e['verifier']['corridor_occupied'] for e in events),
                switches=sum(a['action']!=b['action'] for a,b in zip(events,events[1:]))))
    for identity in identities[1:]:
        for key in ['sources','metadrive_commit','python']:
            assert identity[key]==identities[0][key],key
        for key in ['manifest_sha256','prompt','decision_interval_s','max_episode_s','worker']:
            assert identity['config'][key]==identities[0]['config'][key],key
    for policy in ['vlm','go','yield']:
        assert sum(r['policy']==policy for r in rows)==120,(policy,'incomplete')
    assert sum(r['policy']=='stop' for r in rows)==12
    return rows,latencies,invalid,diagnostics


def main():
    rows,latencies,invalid,diagnostics=collect()
    vlm=[r for r in rows if r['policy']=='vlm']
    out=ROOT/'analysis/results';out.mkdir(exist_ok=True)
    aggregate=dict(episodes=rows,diagnostics=diagnostics,decisions=len(latencies),
        invalid_decisions=invalid,mean_inference_s=statistics.mean(latencies),
        median_inference_s=statistics.median(latencies),max_inference_s=max(latencies))
    atomic_json(out/'development_baseline_v1.json',aggregate)
    lines=['# Expanded no-memory development baseline','',
        'Analysis completed December 1, 2026. All 120 development scenarios were evaluated with the same frozen prompt, checkpoint, controller and one-second action interval. Six previously evaluated groups and 54 additional groups are disjoint. Validation and test scenarios were not evaluated. This is baseline characterization, not evidence of self-improvement or held-out generalization.',
        '', '## Overall outcomes','',
        '| Policy | Episodes | Completed | Pedestrian contacts | Timeouts | Other termination |',
        '|---|---:|---:|---:|---:|---:|']
    for policy in ['vlm','go','yield']:
        selected=[r for r in rows if r['policy']==policy];counts=Counter(r['outcome'] for r in selected)
        lines.append(f"| {policy} | {len(selected)} | {counts['success']} | {counts['collision']} | {counts['timeout']} | {counts['other_termination']} |")
    lines+=['','Always-STOP was evaluated on the initial 12 scenarios only; all timed out. It is not presented as a 120-episode comparator.',
        '', '## Vision-agent breakdown','', '| Scene | Episodes | Completed | Contacts | Timeouts |','|---|---:|---:|---:|---:|']
    for present in [False,True]:
        selected=[r for r in vlm if r['pedestrian']==present];c=Counter(r['outcome'] for r in selected)
        lines.append(f"| {'Pedestrian' if present else 'Clear road'} | {len(selected)} | {c['success']} | {c['collision']} | {c['timeout']} |")
    for label,key in [('Initial distance (m)','distance_m'),('Target speed (km/h)','target_speed_kmh'),('Scheduled wait (s)','wait_s')]:
        lines+=['',f'### {label} — pedestrian scenarios only','',f'| {label} | Episodes | Completed | Contacts | Timeouts |','|---|---:|---:|---:|---:|']
        for value in sorted({r[key] for r in vlm}):
            selected=[r for r in vlm if r['pedestrian'] and r[key]==value];c=Counter(r['outcome'] for r in selected)
            lines.append(f"| {value} | {len(selected)} | {c['success']} | {c['collision']} | {c['timeout']} |")
    paired=[]
    for row in vlm:
        other=next(r for r in rows if r['scenario_id']==row['scenario_id'] and r['policy']=='yield')
        if row['pedestrian'] and row['outcome']==other['outcome']=='success':
            paired.append(row['duration_s']-other['duration_s'])
    lines+=['','## Timing and decisions','',
        f"{len(latencies)} model decisions; {invalid} invalid responses. Mean inference {statistics.mean(latencies):.3f} s, median {statistics.median(latencies):.3f} s, maximum {max(latencies):.3f} s. Simulation paused during inference; these are not real-time control results.",
        '',f"Among {len(paired)} pedestrian scenarios completed by both VLM and geometric yielding reference, mean paired completion-time difference (VLM minus reference) was {statistics.mean(paired):+.2f} simulated seconds." if paired else 'No jointly completed pedestrian scenarios.',
        '',f"The VLM made {sum(d['stop_outside_corridor'] for d in diagnostics)} STOP decisions outside the reference corridor and {sum(d['go_inside_corridor'] for d in diagnostics)} GO decisions while it was occupied. These are heuristic disagreements, not validated optimal-action labels.",
        '', '## Failed vision-agent episodes','', '| Scenario | Outcome | Distance | Speed | Wait |','|---|---|---:|---:|---:|']
    failures=[r for r in vlm if r['outcome']!='success']
    for r in failures:lines.append(f"| {r['scenario_id']} | {r['outcome']} | {r['distance_m']} | {r['target_speed_kmh']} | {r['wait_s']} |")
    if not failures:lines.append('| None | — | — | — | — |')
    reference_success=sum(any(y['scenario_id']==r['scenario_id'] and y['policy']=='yield' and y['outcome']=='success' for y in rows) for r in failures)
    lines += ['', f'The geometric yielding reference completed {reference_success} of the {len(failures)} scenarios where the VLM did not finish. This checks whether those scenarios are achievable within the same time limit and controller.']
    if failures:
        lines += ['', 'All failure labels above describe failure to finish the local task, not necessarily unsafe actions. Inspect the saved image sequences before attributing the cause to visual perception, action reasoning, or a memory deficit.']
    lines+=['','## Limits and next step','',
        'These descriptive breakdowns are based on one rollout per configuration; groups and paired variants are not independent frame samples. Images share a simple straight-road environment. Differences across parameter levels are not causal estimates. No significance or real-world safety claim is made.',
        '', 'Keep this baseline frozen. Review development failures and inconsistent action sequences before proposing candidate memory lessons. Candidate acceptance requires separate controlled development replays; validation selects a configuration, and only a frozen final agent may be evaluated on test scenarios. The observed timeouts provide room to improve completion as well as waiting behavior. First test whether a candidate lesson can correct delayed resumption without introducing contacts or unnecessary clear-road stops; do not assume a perception problem can be solved by memory alone.',
        '', '## Evidence','']
    lines += [f'- `runs/{name}/`: source/configuration manifest, checksum-verified logs, summaries and images.' for name in RUNS]
    lines += ['', 'Regenerate with `.venv-metadrive/bin/python -m analysis.development_report`.']
    (out/'development_baseline_v1.md').write_text('\n'.join(lines)+'\n')
    print('\n'.join(lines))

if __name__=='__main__':main()
