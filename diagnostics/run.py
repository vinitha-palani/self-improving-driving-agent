import json,random
from pathlib import Path
from experiments.worker import LocalWorker
from experiments.storage import digest,initialize_run,atomic_json
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'diagnostics/protocol.json';protocol=json.loads(p.read_text())
out=ROOT/'runs/fixed_image_diagnostic_v1'
initialize_run(out,dict(protocol_sha256=digest(p),worker_sha256=digest(ROOT/'feasibility/model_worker.py'),
 runner_sha256=digest(Path(__file__)),seed=590,max_tokens=12,temperature=0,
 model='mlx-community/Qwen2.5-VL-3B-Instruct-4bit'))
requests=[(image,name,prompt) for image in protocol['images'] for name,prompt in protocol['prompts'].items()]
random.Random(590).shuffle(requests)
worker=LocalWorker(ROOT,dict(python='.venv-vlm/bin/python',timeout_s=120),out)
try:
 for i,(image,name,prompt) in enumerate(requests):
  dest=out/(image['id']+'_'+name+'.json')
  if dest.exists():continue
  path=ROOT/image['image'];assert digest(path)==image['image_sha256']
  result=worker.decide(path,prompt);raw=result['raw'].strip().upper().strip('.!')
  prediction=raw if name=='perception' else {'STOP':'BLOCKED','GO':'CLEAR'}.get(raw,'INVALID')
  atomic_json(dest,dict(image_id=image['id'],kind=image['kind'],condition=name,
   expected=image['expected'],prediction=prediction,correct=prediction==image['expected'],raw=result['raw'],
   inference_seconds=result['inference_seconds']))
  print(f'{i+1}/{len(requests)} {image["id"]} {name} {raw}',flush=True)
finally:worker.close()
