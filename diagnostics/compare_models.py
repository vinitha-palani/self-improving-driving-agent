"""Repeat the frozen diagnostic with a pinned local checkpoint and fresh timing."""
import argparse,json,random,time,resource
from pathlib import Path
from mlx_vlm import load,generate
from mlx_vlm.prompt_utils import apply_chat_template
import mlx.core as mx
from experiments.storage import digest,initialize_run,atomic_json
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--checkpoint',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args();checkpoint=json.loads(args.checkpoint.read_text());p=ROOT/'diagnostics/protocol.json';protocol=json.loads(p.read_text())
out=args.output.resolve()
identity=dict(model=checkpoint['model'],revision=checkpoint['revision'],protocol_sha256=digest(p),
    runner_sha256=digest(Path(__file__)),seed=590,temperature=0.,max_tokens=12)
initialize_run(out,identity)
requests=[(image,name,prompt) for image in protocol['images'] for name,prompt in protocol['prompts'].items()]
random.Random(590).shuffle(requests)
if all((out/(im['id']+'_'+name+'.json')).exists() for im,name,_ in requests):
 print('Already complete.');raise SystemExit
start=time.perf_counter();model,processor=load(checkpoint['snapshot']);load_s=time.perf_counter()-start
for i,(im,name,prompt) in enumerate(requests):
 dest=out/(im['id']+'_'+name+'.json')
 if dest.exists():continue
 path=ROOT/im['image'];assert digest(path)==im['image_sha256']
 formatted=apply_chat_template(processor,model.config,prompt,num_images=1)
 start=time.perf_counter()
 result=generate(model,processor,formatted,image=str(path),max_tokens=12,temperature=0.,verbose=False)
 elapsed=time.perf_counter()-start
 raw=result.text.strip().upper().strip('.!')
 prediction=raw if name=='perception' else {'STOP':'BLOCKED','GO':'CLEAR'}.get(raw,'INVALID')
 atomic_json(dest,dict(image_id=im['id'],kind=im['kind'],condition=name,expected=im['expected'],
    prediction=prediction,correct=prediction==im['expected'],raw=result.text,inference_seconds=elapsed))
 print(f'{i+1}/120 {im["id"]} {name} {raw}',flush=True)
atomic_json(out/'runtime.json',dict(load_seconds=load_s,peak_mlx_allocated_bytes=mx.get_peak_memory(),
    peak_process_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    note='macOS process peak RSS and MLX peak allocation overlap; do not add them. Resume timing covers the final process only.'))
