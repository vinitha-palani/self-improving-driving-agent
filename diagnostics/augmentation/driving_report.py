"""Paired descriptive development outcomes; no claims of independent generalization."""
import json
from collections import Counter
from diagnostics.augmentation.run import ROOT,HERE
from experiments.storage import complete_episode,atomic_json,digest
p=json.loads((HERE/'protocol.json').read_text())
rows=[]
for group in p['driving_groups_if_gate_passes']:
    for pedestrian in (0,1):
        name=f'g{group:03d}_{pedestrian}_vlm'
        candidates=[ROOT/'runs'/run/name for run in ('no_memory_baseline_v1','no_memory_development_remaining_v1')]
        baseline=next(x for x in candidates if x.exists())
        augmented=ROOT/'runs/augmentation_driving_v1'/name
        assert complete_episode(baseline) and complete_episode(augmented),name
        a=json.loads((baseline/'summary.json').read_text()); b=json.loads((augmented/'summary.json').read_text())
        assert a['scenario']==b['scenario']
        rows.append(dict(scenario=name,baseline=a['outcome'],augmented=b['outcome'],baseline_seconds=a['duration_s'],augmented_seconds=b['duration_s'],baseline_checksum=digest(baseline/'complete.json'),augmented_checksum=digest(augmented/'complete.json')))
a=dict(Counter(r['baseline'] for r in rows));b=dict(Counter(r['augmented'] for r in rows))
paired=[r for r in rows if r['baseline']==r['augmented']=='success']
delays=[r['augmented_seconds']-r['baseline_seconds'] for r in paired]
result=dict(baseline=a,augmented=b,paired_success_mean_delay_s=sum(delays)/len(delays),slower_successes=sum(d>1e-6 for d in delays),rows=rows,note='Previously inspected development subset; cached baseline comparison. No held-out reruns or tuning.')
atomic_json(HERE/'driving_results.json',result)
text=['# Two-view development driving comparison','', '| Outcome | Original | Two-view |','|---|---:|---:|']
for k in ('success','timeout','collision','other_termination'):
    text.append(f'| {k} | {a.get(k,0)} | {b.get(k,0)} |')
text+=['','Same 16 development scenarios, original prompt, frozen Qwen2.5 model, 1-second decisions, 30-second episode limit, and unchanged controller. Baseline episodes are reused from the existing audited development runs. Simulator time pauses during inference; extra inference cost does not model real-time reaction delay.','', '| Scenario | Original | Two-view |','|---|---|---|']
text += [f"| {r['scenario']} | {r['baseline']} | {r['augmented']} |" for r in rows]
text += ['', f"Among {len(paired)} jointly successful episodes, mean simulated completion delay was {sum(delays)/len(delays):.3f} seconds; {sum(d>1e-6 for d in delays)} completed more slowly with augmentation.", '', 'Conclusion: this fixed augmentation produced no completion or contact benefit on this development subset, while increasing inference cost and delaying some completions. It is not adopted into the frozen agent.']
text+=['','This is a bounded, exploratory development diagnostic. No memory or parameter update occurred, and the existing held-out evaluation remains unchanged. Improvements here would require fresh held-out evaluation before claiming generalization.']
(HERE/'DRIVING_RESULTS.md').write_text('\n'.join(text)+'\n')
print(json.dumps({'baseline':a,'augmented':b},indent=2))
