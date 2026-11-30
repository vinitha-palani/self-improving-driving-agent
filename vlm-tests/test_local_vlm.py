"""Local image inference benchmark, not a driving policy or accuracy evaluation."""
import json, time, resource, platform
from pathlib import Path
from importlib.metadata import version
import mlx.core as mx
from mlx_vlm import load, generate
from mlx_vlm.prompt_utils import apply_chat_template
from huggingface_hub import snapshot_download
root = Path(__file__).resolve().parent.parent
repo = 'mlx-community/Qwen2.5-VL-3B-Instruct-4bit'
path = snapshot_download(repo, local_files_only=True)
start = time.perf_counter()
model, processor = load(path)
mx.synchronize()
load_seconds = time.perf_counter() - start
print(f'Model loaded in {load_seconds:.2f}s', flush=True)
runs = []
for image_name in ['rgb_0.1_320x240.png', 'rgb_0.5_640x480.png', 'rgb_0.5_640x480.png']:
    question = ('Describe the visible road scene in at most 50 words. Mention vehicles and whether any pedestrians are visibly identifiable. Do not infer hidden objects or claim it is safe to drive.')
    prompt = apply_chat_template(processor, model.config, question, num_images=1)
    start = time.perf_counter()
    response = generate(model, processor, prompt, image=str(root/'benchmarks'/image_name), max_tokens=100, temperature=0.0, verbose=False)
    mx.synchronize()
    row = dict(image=image_name, wall_seconds=time.perf_counter()-start,
               text=response.text, prompt_tokens=response.prompt_tokens,
               generated_tokens=response.generation_tokens, generation_tps=response.generation_tps,
               peak_mlx_memory_gb=response.peak_memory)
    runs.append(row)
    print(json.dumps(row), flush=True)
    report = dict(model=repo, snapshot=Path(path).name, python=platform.python_version(),
                  mlx=version('mlx'), mlx_vlm=version('mlx-vlm'), load_seconds=load_seconds,
                  peak_process_rss_gb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e9,
                  runs=runs, note='Saved camera images; simulator not running concurrently. No accuracy benchmark.')
    (root/'vlm-tests'/'results.json').write_text(json.dumps(report, indent=2))
