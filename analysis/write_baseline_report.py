"""Generate the development baseline note from checksum-verified episode logs."""
import json
import statistics
from pathlib import Path
from analysis.summarize_run import summarize

root=Path(__file__).resolve().parents[1]
v=summarize(root/'runs/no_memory_baseline_v1')
r=summarize(root/'runs/no_memory_references_v1')
assert v['completed_episodes']==12 and r['completed_episodes']==36
rows=v['episodes']+r['episodes']
lines=['# No-memory vision-agent development baseline','',
'Date: November 30, 2026. Fixed prompt; no memory, reflection, weight updates or prompt tuning during this run.',
'', '## Protocol','',
'Groups 0, 2, 3, 4, 5 and 7; each with clear-road and pedestrian variants. All are development scenarios with an initial pedestrian distance of 10 m. Target speeds are 10 or 14 km/h. This is a narrow feasibility subset, not a representative generalization benchmark.',
'', 'Pinned Qwen2.5-VL-3B 4-bit MLX model; temperature 0; maximum 12 generated tokens; 320×240 camera; decisions every simulated second; STOP/GO controller; 30-second limit. Simulator pauses for inference. All references use the same scenario seeds, action interval and controller.',
'', '**Fixed prompt:** '+v['config']['prompt'], '',
'## Outcomes','', '| Policy | Completed | Pedestrian contacts | Timeouts |','|---|---:|---:|---:|']
for policy in ['vlm','go','yield','stop']:
 selected=[x for x in rows if x['policy']==policy]
 lines.append(f"| {policy} | {sum(x['outcome']=='success' for x in selected)}/12 | {sum(x['outcome']=='collision' for x in selected)} | {sum(x['outcome']=='timeout' for x in selected)} |")
lines+=['',f"The VLM issued {v['total_decisions']} decisions: {v['actions']['STOP']} STOP and {v['actions']['GO']} GO, with {v['invalid_decisions']} invalid responses. Mean inference latency was {v['mean_inference_seconds']:.3f} s, median {v['median_inference_seconds']:.3f} s, maximum {v['max_inference_seconds']:.3f} s. These are wall-clock inference measurements within this run, not real-time driving performance.", '', '## Pedestrian episode comparison','', '| Group | VLM completion time (s) | Geometric yield completion time (s) |','|---|---:|---:|']
diffs=[]
for x in v['episodes']:
 if not x['pedestrian']:continue
 y=next(a for a in r['episodes'] if a['pedestrian'] and a['policy']=='yield' and a['group_id']==x['group_id'])
 diffs.append(x['duration_s']-y['duration_s'])
 lines.append(f"| {x['group_id']} | {x['duration_s']:.1f} | {y['duration_s']:.1f} |")
stop_clear=go_occupied=0
for p in (root/'runs/no_memory_baseline_v1').glob('g*/events.jsonl'):
 for line in p.read_text().splitlines():
  e=json.loads(line)
  if e['terminal']:continue
  stop_clear+=e['action']=='STOP' and not e['verifier']['corridor_occupied']
  go_occupied+=e['action']=='GO' and e['verifier']['corridor_occupied']
lines+=['',f'Mean paired VLM-minus-reference completion time for pedestrian episodes: {statistics.mean(diffs):+.2f} simulated seconds.',
'',f'There were {stop_clear} STOP decisions outside the conservative geometric corridor and {go_occupied} GO decisions while it was occupied. These are disagreements with a privileged heuristic, not human-validated action errors. No contact occurred in these episodes, but completion alone does not establish that every decision was safe.',
'', 'In group 0, the VLM stopped at simulated seconds 0–5, proceeded at 6, stopped again at 7–8, then proceeded from 9 onward. This supplies an inspectable example of inconsistent stop/resume behavior.',
'', '## Interpretation and next experiment','',
'The integration gate passes: the agent proceeds on clear roads and can stop and resume around pedestrians. Completion is already saturated on this small subset, so it cannot by itself demonstrate a future improvement in completion rate. Expand the fixed no-memory baseline across additional development distances and speeds before selecting adaptation cases. Do not revise the frozen test partition or claim self-improvement from these results.',
'', '## Reproduction and evidence','',
'Configuration: `experiments/configs/vlm_pilot.json`; references: `experiments/configs/reference_pilot.json`. Detailed logs and image checksums: `runs/no_memory_baseline_v1/` and `runs/no_memory_references_v1/`. Each run retains an immutable configuration/source manifest. Generated images and runs remain local and are excluded from Git.',
'', 'Rebuild this note with `.venv-metadrive/bin/python -m analysis.write_baseline_report`.']
(root/'analysis/results/no_memory_baseline_v1.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
