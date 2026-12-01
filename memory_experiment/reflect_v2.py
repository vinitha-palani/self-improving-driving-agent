"""One frozen-model reflection from a development failure; no weight updates."""
import json,time,os
from pathlib import Path
from mlx_vlm import load,generate
from mlx_vlm.prompt_utils import apply_chat_template
from huggingface_hub import snapshot_download
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'memory_experiment/candidate_v2.json'
if out.exists():raise SystemExit('Candidate already exists; refusing to regenerate')
source=ROOT/'runs/no_memory_development_remaining_v1/g069_1_vlm'
events=[json.loads(x) for x in (source/'events.jsonl').read_text().splitlines()]
event=next(e for e in events if e['time_s']==25)
summary=json.loads((source/'summary.json').read_text())
assert summary['scenario']['split']=='development' and summary['outcome']=='timeout'
prompt=('A first memory lesson said to continue when a pedestrian is off to the side. '
        'That lesson caused the driving model to choose GO while a pedestrian was directly ahead, producing two contacts. '
        'The original model had no contacts, but sometimes kept stopping after a pedestrian left its path. '
        'The attached development image illustrates a person off to the roadside. '
        'Write one conservative corrective lesson: preserve STOP for any person ahead in the vehicle travel path; '
        're-evaluate each new image instead of repeating a previous STOP; only resume when the image clearly shows '
        'that the person has left the travel path. Do not infer clearance from elapsed time or distance alone. '
        'The lesson must not override visible evidence or tell the agent to always GO. '
        'Output only a reusable lesson, at most 65 words, without numerical or hidden simulator information.')
model,processor=load(snapshot_download('mlx-community/Qwen2.5-VL-3B-Instruct-4bit',revision='46d4cf06a06ffc1a766c214174f9cbed2f45bcab',local_files_only=True))
formatted=apply_chat_template(processor,model.config,prompt,num_images=1)
start=time.perf_counter()
result=generate(model,processor,formatted,image=str(source/event['image']),max_tokens=128,temperature=0.,verbose=False)
lesson=result.text.strip()
if not lesson or len(lesson.split())>90:raise ValueError('Invalid lesson length')
record=dict(status='candidate_unverified',lesson=lesson,reflection_prompt=prompt,source_episode='g069_1_vlm',source_split='development',image_time_s=25,inference_seconds=time.perf_counter()-start,max_tokens=128,temperature=0)
out.write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
