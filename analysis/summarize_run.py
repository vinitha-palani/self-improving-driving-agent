"""Summarize integrity-checked runs without changing prompts or memory."""
import argparse
import json
import statistics
from collections import Counter
from pathlib import Path
from experiments.storage import complete_episode, atomic_json


def summarize(path):
    manifest=json.loads((path/'run.json').read_text())
    rows=[];latencies=[];actions=Counter();invalid=0
    for episode in sorted(path.glob('g*')):
        if not episode.is_dir() or not complete_episode(episode):continue
        summary=json.loads((episode/'summary.json').read_text())
        events=[json.loads(line) for line in (episode/'events.jsonl').read_text().splitlines()]
        decisions=[e for e in events if not e['terminal']]
        counts=Counter(e['action'] for e in decisions)
        times=[e['inference_seconds'] for e in decisions]
        bad=sum(e['invalid'] for e in decisions)
        actions.update(counts);invalid+=bad;latencies.extend(times)
        rows.append(dict(episode=episode.name,group_id=summary['scenario']['group_id'],
            pedestrian=summary['scenario']['pedestrian'],policy=summary['policy'],
            outcome=summary['outcome'],duration_s=summary['duration_s'],
            progress_m=summary['final_progress_m'],decisions=len(decisions),
            actions=dict(counts),invalid=bad,
            stop_to_go=sum(a['action']=='STOP' and b['action']=='GO' for a,b in zip(decisions,decisions[1:]))))
    subsets={}
    for policy in sorted({r['policy'] for r in rows}):
        for present in [False,True]:
            selected=[r for r in rows if r['policy']==policy and r['pedestrian']==present]
            subsets[f'{policy}_'+('pedestrian' if present else 'clear')]=dict(n=len(selected),outcomes=dict(Counter(r['outcome'] for r in selected)))
    return dict(config=manifest['config'],completed_episodes=len(rows),subsets=subsets,
        actions=dict(actions),invalid_decisions=invalid,total_decisions=len(latencies),
        mean_inference_seconds=statistics.mean(latencies) if latencies else None,
        median_inference_seconds=statistics.median(latencies) if latencies else None,
        max_inference_seconds=max(latencies) if latencies else None,episodes=rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run',type=Path)
    args=parser.parse_args()
    data=summarize(args.run)
    atomic_json(args.run/'analysis.json',data)
    print(json.dumps(data,indent=2))

if __name__=='__main__':main()
