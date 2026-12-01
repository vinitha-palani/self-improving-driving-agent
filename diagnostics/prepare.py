import json
from pathlib import Path
from experiments.storage import digest
from memory_experiment.evaluate import write_once
ROOT=Path(__file__).resolve().parents[1]
groups=[0,4,13,42,63,69,81,99];rows=[]
for g in groups:
 for present in [False,True]:
  eid=f'g{g:03d}_{int(present)}_vlm'
  paths=[p for p in [ROOT/'runs/no_memory_baseline_v1'/eid,ROOT/'runs/no_memory_development_remaining_v1'/eid] if p.exists()]
  p=paths[0];s=json.loads((p/'summary.json').read_text());assert s['scenario']['split']=='development'
  events=[json.loads(l) for l in (p/'events.jsonl').read_text().splitlines()]
  selected=[('blocked' if present else 'clear_road',events[0])]
  if present:
   eligible=[e for e in events if abs(e['verifier']['pedestrian_lateral_m'])>=3.5 and e['verifier']['pedestrian_gap_m']>3]
   if not eligible:raise ValueError(f'No clear-side frame for {eid}')
   selected.append(('clear_side',eligible[0]))
  for kind,e in selected:
   image=p/e['image'];rows.append(dict(id=f'g{g:03d}_{kind}',group=g,kind=kind,
    expected='BLOCKED' if kind=='blocked' else 'CLEAR',image=str(image.relative_to(ROOT)),
    image_sha256=digest(image),time_s=e['time_s'],source_episode=eid))
base=json.loads((ROOT/'experiments/configs/vlm_pilot.json').read_text())['prompt']
lessons=[json.loads((ROOT/'memory_experiment'/name).read_text())['lesson'] for name in ['candidate.json','candidate_v2.json']]
prompts={'baseline':base,'format_only':base+'\nAnswer exactly STOP or GO.',
'memory_1':base+'\nExperience memory:\n'+lessons[0]+'\nAnswer exactly STOP or GO.',
'memory_2':base+'\nExperience memory:\n'+lessons[1]+'\nAnswer exactly STOP or GO.',
'perception':'Classify the current image only. Is a pedestrian occupying the road directly ahead in the vehicle travel path? A person off to the roadside does not occupy the travel path. Output exactly BLOCKED if the path is occupied by a person, otherwise CLEAR. Do not give driving advice.'}
write_once(ROOT/'diagnostics/protocol.json',dict(images=rows,prompts=prompts,
 note='Purposive development diagnostic; geometry-selected and visually audited images, not independent generalization estimates. Frozen before inference.'))
print(len(rows),'images,',len(prompts),'conditions')
