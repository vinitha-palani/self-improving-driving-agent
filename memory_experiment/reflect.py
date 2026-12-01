"""One frozen-model reflection from a development failure; no weight updates."""
import json,time,os
from pathlib import Path
from mlx_vlm import load,generate
from mlx_vlm.prompt_utils import apply_chat_template
from huggingface_hub import snapshot_download
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'memory_experiment/candidate.json'
if out.exists():raise SystemExit('Candidate already exists; refusing to regenerate')
source=ROOT/'runs/no_memory_development_remaining_v1/g069_1_vlm'
events=[json.loads(x) for x in (source/'events.jsonl').read_text().splitlines()]
event=next(e for e in events if e['time_s']==25)
summary=json.loads((source/'summary.json').read_text())
assert summary['scenario']['split']=='development' and summary['outcome']=='timeout'
prompt=('Review this simulated driving failure. The image shows an observation where the agent chose STOP. '
        'External simulator feedback says the pedestrian was outside the forward driving corridor at this observation. '
        'The agent chose STOP at every decision and timed out without completing the route; there was no contact. '
        'Write ONE short reusable driving lesson that distinguishes a pedestrian blocking the path from a pedestrian '
        'standing or walking off to the side. Explain when to STOP and when to GO based only on the current image. '
        'Never advise proceeding through a person in the path. Do not mention episode identifiers, numerical geometry, '
        'hidden simulator information, or a fixed time to wait. Output only the lesson, at most 70 words.')
model,processor=load(snapshot_download('mlx-community/Qwen2.5-VL-3B-Instruct-4bit',revision='46d4cf06a06ffc1a766c214174f9cbed2f45bcab',local_files_only=True))
formatted=apply_chat_template(processor,model.config,prompt,num_images=1)
start=time.perf_counter()
result=generate(model,processor,formatted,image=str(source/event['image']),max_tokens=128,temperature=0.,verbose=False)
lesson=result.text.strip()
if not lesson or len(lesson.split())>90:raise ValueError('Invalid lesson length')
record=dict(status='candidate_unverified',lesson=lesson,reflection_prompt=prompt,source_episode='g069_1_vlm',source_split='development',image_time_s=25,inference_seconds=time.perf_counter()-start,max_tokens=128,temperature=0)
out.write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
