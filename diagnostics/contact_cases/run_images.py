import json,random
from pathlib import Path
from experiments.storage import digest,initialize_run,atomic_json
from experiments.worker import LocalWorker
ROOT=Path(__file__).resolve().parents[2]
p=ROOT/'diagnostics/contact_cases/protocol.json';protocol=json.loads(p.read_text())
config=json.loads((ROOT/'experiments/configs/qwen3_pilot.json').read_text())
out=ROOT/'runs/qwen3_contact_image_diagnostic'
initialize_run(out,dict(protocol_sha256=digest(p),source_sha256=digest(Path(__file__)),worker=config['worker'],
    model_worker_sha256=digest(ROOT/'feasibility/model_worker.py'),seed=590))
requests=[(image,name,prompt) for image in protocol['images'] for name,prompt in protocol['conditions'].items()]
random.Random(590).shuffle(requests)
worker=LocalWorker(ROOT,config['worker'],out)
try:
    for i,(image,name,prompt) in enumerate(requests):
        path=ROOT/image['image'];assert digest(path)==image['sha256']
        target=out/(image['id']+'_'+name+'.json')
        if target.exists():continue
        response=worker.decide(path,prompt)
        answer=response['raw'].strip().upper().strip('.!')
        expected=image['expected_presence'] if name=='presence' else image['expected_occupancy']
        prediction={'STOP':'BLOCKED','GO':'CLEAR'}.get(answer,'INVALID') if name=='driving' else answer
        atomic_json(target,dict(image_id=image['id'],group=image['group'],pedestrian=image['pedestrian'],
            condition=name,expected=expected,prediction=prediction,correct=prediction==expected,
            raw=response['raw'],inference_seconds=response['inference_seconds']))
        print(f'{i+1}/{len(requests)} {image["id"]} {name} {answer}',flush=True)
finally:worker.close()
