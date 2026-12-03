"""Freeze a bounded diagnostic before new inference or simulation."""
import json
from pathlib import Path
from experiments.storage import digest,complete_episode
from memory_experiment.evaluate import write_once
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'diagnostics/contact_cases'
config=json.loads((ROOT/'experiments/configs/qwen3_pilot.json').read_text())
groups=[13,18,29,37];images=[]
for g in groups:
    for present in [True,False]:
        p=ROOT/'runs/qwen3_baseline_remaining'/f'g{g:03d}_{int(present)}_vlm'
        assert complete_episode(p)
        summary=json.loads((p/'summary.json').read_text());assert summary['scenario']['split']=='development'
        events=[json.loads(l) for l in (p/'events.jsonl').read_text().splitlines() if l]
        selected=[e for e in events if not e['terminal']] if present else [events[0]]
        for e in selected:
            if present:assert e['verifier']['corridor_occupied']
            path=p/e['image']
            images.append(dict(id=f'g{g:03d}_{int(present)}_{e["step"]:04d}',group=g,pedestrian=present,
                expected_presence='YES' if present else 'NO',expected_occupancy='BLOCKED' if present else 'CLEAR',
                image=str(path.relative_to(ROOT)),sha256=digest(path),time_s=e['time_s'],
                original_action=e['action'],speed_kmh=e['speed_kmh'],verifier=e['verifier']))
protocol=dict(groups=groups,images=images,conditions={
    'driving':config['prompt'],
    'presence':'Is there a person visible in this image? Answer exactly YES or NO.',
    'occupancy':'Does a person occupy the road directly ahead in the vehicle travel path? A person off to the side does not occupy that path. Answer exactly BLOCKED or CLEAR.'},
    hypotheses=['Person recognition failure','Path interpretation or action-prompt failure','One-second decision interval misses a braking opportunity'],
    limits='Purposively selected development failures. No memory or verifier is added to the agent. Geometry labels remain evaluation-only.',
    timing_ablation='Replay both variants of all four groups with the unchanged driving prompt and controller, changing only decision interval from 1.0 to 0.5 simulated seconds.')
write_once(OUT/'protocol.json',protocol)
config.update(group_ids=groups,decision_interval_s=.5)
write_once(OUT/'half_second.json',config)
print(len(images),'images',len(images)*3,'inference calls')
