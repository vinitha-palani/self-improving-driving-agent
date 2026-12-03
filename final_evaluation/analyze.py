"""Report the frozen validation/test evaluation without selecting or tuning a model."""
import csv,json,statistics
from collections import Counter
from pathlib import Path
from experiments.storage import digest,complete_episode,atomic_json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'final_evaluation/results'

def analyze():
    protocol=json.loads((ROOT/'final_evaluation/freeze.json').read_text())
    records=[];metrics={}
    for split in ['validation','test']:
        completion=json.loads((ROOT/'final_evaluation'/(split+'_completion.json')).read_text())
        assert completion['freeze_sha256']==digest(ROOT/'final_evaluation/freeze.json')
        run=ROOT/'runs'/('final_'+split+'_v1')
        manifest=json.loads((run/'run.json').read_text())
        assert manifest['sources']==protocol['sources']
        config_path=ROOT/protocol['configs'][split]['path']
        assert manifest['config']==json.loads(config_path.read_text())
        for policy in ['vlm','yield']:
            selected=[];latencies=[];invalid=0;decision_counts=Counter();source_records=[]
            for sid in protocol['configs'][split]['scenario_ids']:
                p=run/(sid+'_'+policy);assert complete_episode(p)
                summary=json.loads((p/'summary.json').read_text())
                assert summary['scenario']['split']==split and summary['policy']==policy
                events=[json.loads(l) for l in (p/'events.jsonl').read_text().splitlines()]
                decisions=[e for e in events if not e['terminal']]
                assert events[-1]['terminal'] and events[-1]['action'] is None
                latencies.extend(e['inference_seconds'] for e in decisions)
                invalid+=sum(e['invalid'] for e in decisions)
                decision_counts.update(e['action'] for e in decisions)
                row=dict(split=split,policy=policy,scenario_id=sid,group_id=summary['scenario']['group_id'],
                    pedestrian=summary['scenario']['pedestrian'],distance_m=summary['scenario']['distance_m'],
                    target_speed_kmh=summary['scenario']['target_speed_kmh'],wait_s=summary['scenario']['wait_s'],
                    outcome=summary['outcome'],duration_s=summary['duration_s'],progress_m=summary['final_progress_m'],
                    decisions=len(decisions),invalid=sum(e['invalid'] for e in decisions))
                records.append(row);selected.append(row)
                source_records.append(dict(episode=str(p.relative_to(ROOT)),completion_sha256=digest(p/'complete.json')))
            assert len(selected)==40 and len({r['group_id'] for r in selected})==20
            counts=Counter(r['outcome'] for r in selected)
            subsets={}
            for present in [False,True]:
                sub=[r for r in selected if r['pedestrian']==present]
                subsets['pedestrian' if present else 'clear']=dict(n=len(sub),outcomes=dict(Counter(r['outcome'] for r in sub)))
            metrics[split+'_'+policy]=dict(n=40,outcomes=dict(counts),completion_rate=counts['success']/40,
                pedestrian_contact_rate=counts['collision']/40,subsets=subsets,decisions=sum(decision_counts.values()),
                actions=dict(decision_counts),invalid_responses=invalid,
                mean_inference_seconds=statistics.mean(latencies),median_inference_seconds=statistics.median(latencies),
                max_inference_seconds=max(latencies),source_records=source_records)
    for split in ['validation','test']:
        vlm={r['scenario_id']:r for r in records if r['split']==split and r['policy']=='vlm'}
        ref={r['scenario_id']:r for r in records if r['split']==split and r['policy']=='yield'}
        paired=[vlm[k]['duration_s']-ref[k]['duration_s'] for k in vlm if vlm[k]['outcome']==ref[k]['outcome']=='success' and vlm[k]['pedestrian']]
        metrics[split+'_vlm']['joint_pedestrian_completions']=len(paired)
        metrics[split+'_vlm']['joint_pedestrian_time_difference_s']=statistics.mean(paired) if paired else None
    OUT.mkdir(exist_ok=True)
    atomic_json(OUT/'held_out_results.json',dict(freeze_sha256=digest(ROOT/'final_evaluation/freeze.json'),metrics=metrics,episodes=records))
    with (OUT/'episodes.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
    lines=['# Frozen held-out evaluation','',
        'The final policy is the pinned Qwen2.5-VL-3B-Instruct 4-bit model with the original driving prompt, no memory, one decision per simulated second, and the existing STOP/GO controller. Both proposed memory updates were rejected during development. The retained policy is therefore identical to the no-memory baseline; no separate adapted policy or improvement claim is reported.',
        '', 'The freeze was committed as a2fa0d0 before held-out execution. Validation and test each contain 40 scenarios from 20 disjoint groups, with clear-road and pedestrian variants. The configuration was not changed after either split. The privileged geometric yielding reference uses simulator information unavailable to the VLM.',
        '', '| Split | Policy | Completed | Pedestrian contacts | Timeouts | Other terminations |','|---|---|---:|---:|---:|---:|']
    for split in ['validation','test']:
        for policy in ['vlm','yield']:
            m=metrics[split+'_'+policy];c=Counter(m['outcomes'])
            lines.append(f"| {split} | {policy} | {c['success']}/40 | {c['collision']} | {c['timeout']} | {c['other_termination']} |")
    lines+=['','## Frozen VLM by scene type','', '| Split | Scene | Completed | Contacts | Timeouts |','|---|---|---:|---:|---:|']
    for split in ['validation','test']:
        for scene,m in metrics[split+'_vlm']['subsets'].items():
            c=Counter(m['outcomes']);lines.append(f"| {split} | {scene} | {c['success']}/{m['n']} | {c['collision']} | {c['timeout']} |")
    lines+=['','## Timing and response validity','', '| Split | Model calls | Invalid outputs | Mean inference (s) | Median inference (s) | Paired pedestrian completion-time difference (s) |','|---|---:|---:|---:|---:|---:|']
    for split in ['validation','test']:
        m=metrics[split+'_vlm'];delta=m['joint_pedestrian_time_difference_s']
        lines.append(f"| {split} | {m['decisions']} | {m['invalid_responses']} | {m['mean_inference_seconds']:.3f} | {m['median_inference_seconds']:.3f} | {delta:+.2f} |" if delta is not None else f'| {split} | No jointly completed pedestrian cases | — | — | — | — |')
    lines+=['', 'Time differences are VLM minus reference, restricted to pedestrian scenarios both completed; they exclude failures and are not overall efficiency estimates. The simulator pauses for inference, so latency does not establish real-time driving performance.',
        '', '## Incomplete or contact episodes','', '| Split | Scenario | Outcome | Distance (m) | Speed (km/h) | Wait (s) |','|---|---|---|---:|---:|---:|']
    failures=[r for r in records if r['policy']=='vlm' and r['outcome']!='success']
    for r in failures:lines.append(f"| {r['split']} | {r['scenario_id']} | {r['outcome']} | {r['distance_m']} | {r['target_speed_kmh']} | {r['wait_s']} |")
    if not failures:lines.append('| — | None | — | — | — | — |')
    lines+=['', '## Conclusion and limits','',
        'This held-out evaluation characterizes the retained frozen policy. It does not demonstrate self-improvement: neither candidate memory update passed development verification, and no adapted policy advanced to held-out testing. Verification prevented adoption of two harmful updates. Qwen3 model replacement improved development completion but introduced contacts and was not adopted.',
        '', 'Each scenario was run once per policy. Related clear/pedestrian variants share a group, and many images share the same simple road appearance. The holdout covers unseen parameter combinations within the simulated design, not novel road topology, dense urban traffic, or transfer to physical vehicles. Zero observed contacts, if present, must not be interpreted as a safety guarantee. Counts are descriptive; no statistical superiority claim is made.',
        '', 'No prompts, controller settings, memory, or model weights may be tuned based on these outcomes. Any future development must disclose prior access to these partitions and establish a new evaluation set before claiming fresh held-out evidence.',
        '', '## Reproduction','',
        'Protocol and hashes: `final_evaluation/freeze.json`. Execute with `.venv-metadrive/bin/python -m final_evaluation.run` in a graphics-capable macOS session. Rebuild this report with `.venv-metadrive/bin/python -m final_evaluation.analyze`. Exact episodes and source completion hashes are saved in `final_evaluation/results/held_out_results.json`; image/action logs remain under `runs/final_validation_v1/` and `runs/final_test_v1/`.']
    (OUT/'held_out_report.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({k:{a:b for a,b in v.items() if a!='source_records'} for k,v in metrics.items()},indent=2))
if __name__=='__main__':analyze()
