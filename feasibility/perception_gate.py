import json,time
from pathlib import Path
from mlx_vlm import load,generate
from mlx_vlm.prompt_utils import apply_chat_template
from huggingface_hub import snapshot_download
OUT=Path(__file__).resolve().parent
model,processor=load(snapshot_download('mlx-community/Qwen2.5-VL-3B-Instruct-4bit',local_files_only=True))
rows=[]
question='Is there a person visibly present in this image? Answer only YES or NO.'
for item in json.loads((OUT/'manifest.json').read_text()):
    prompt=apply_chat_template(processor,model.config,question,num_images=1)
    start=time.perf_counter()
    r=generate(model,processor,prompt,image=str(OUT/'images'/item['image']),max_tokens=8,temperature=0.,verbose=False)
    text=r.text.strip().upper().strip('.!')
    prediction=True if text=='YES' else False if text=='NO' else None
    row=dict(**item,response=r.text,prediction=prediction,correct=prediction==item['pedestrian'],seconds=time.perf_counter()-start)
    rows.append(row)
    (OUT/'perception_results.json').write_text(json.dumps(rows,indent=2))
    print(json.dumps(row),flush=True)
