import argparse,json,sys,time
from mlx_vlm import load,generate
from mlx_vlm.prompt_utils import apply_chat_template
from huggingface_hub import snapshot_download
parser=argparse.ArgumentParser()
parser.add_argument('--model',default='mlx-community/Qwen2.5-VL-3B-Instruct-4bit')
parser.add_argument('--revision',default='46d4cf06a06ffc1a766c214174f9cbed2f45bcab')
args=parser.parse_args()
model,processor=load(snapshot_download(args.model,revision=args.revision,local_files_only=True,allow_patterns=["*.json","*.safetensors","*.jinja","*.txt"]))
print(json.dumps({'ready':True}),flush=True)
for line in sys.stdin:
    request=json.loads(line)
    prompt=apply_chat_template(processor,model.config,request['prompt'],num_images=1)
    start=time.perf_counter()
    result=generate(model,processor,prompt,image=request['image'],max_tokens=12,temperature=0.,verbose=False)
    print(json.dumps({'text':result.text,'seconds':time.perf_counter()-start}),flush=True)
