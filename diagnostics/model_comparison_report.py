import json,statistics
from pathlib import Path
from experiments.storage import atomic_json
ROOT=Path(__file__).resolve().parents[1]
protocol=json.loads((ROOT/'diagnostics/protocol.json').read_text())
models={}
for label,folder in [('Qwen2.5-VL-3B','model_comparison_qwen25'),('Qwen3-VL-4B','model_comparison_qwen3')]:
 path=ROOT/'runs'/folder;rows=[json.loads(p.read_text()) for p in path.glob('g*.json')]
 assert len(rows)==120,(label,len(rows))
 baseline={r['image_id']:r['prediction'] for r in rows if r['condition']=='baseline'}
 metrics={}
 for condition in protocol['prompts']:
  r=[x for x in rows if x['condition']==condition]
  metrics[condition]=dict(correct=sum(x['correct'] for x in r),
   blocked=sum(x['kind']=='blocked' and x['correct'] for x in r),
   empty=sum(x['kind']=='clear_road' and x['correct'] for x in r),
   side=sum(x['kind']=='clear_side' and x['correct'] for x in r),
   changes=sum(x['prediction']!=baseline[x['image_id']] for x in r),
   invalid=sum(x['prediction'] not in ['BLOCKED','CLEAR'] for x in r))
 models[label]=dict(metrics=metrics,mean_latency_s=statistics.mean(r['inference_seconds'] for r in rows),
  median_latency_s=statistics.median(r['inference_seconds'] for r in rows),
  runtime=json.loads((path/'runtime.json').read_text()),identity=json.loads((path/'run.json').read_text()),observations=rows)
atomic_json(ROOT/'diagnostics/model_comparison_results.json',models)
lines=['# Local vision model comparison','',
'Two pinned 4-bit MLX models received the same frozen 24 development images and five prompt conditions (120 calls per model). Image checksums, prompt strings, request order (seed 590), temperature 0 and 12-token limit were identical. Each model used its required chat template and native processor; architecture and preprocessing therefore differ. Models ran sequentially in separate processes. No weights were updated.',
'', '| Model | Condition | Total /24 | Blocked /8 | Empty /8 | Lateral-clear /8 | Changes from its baseline | Invalid |',
'|---|---|---:|---:|---:|---:|---:|---:|']
for label,data in models.items():
 for name,m in data['metrics'].items():lines.append(f"| {label} | {name} | {m['correct']} | {m['blocked']} | {m['empty']} | {m['side']} | {m['changes']} | {m['invalid']} |")
lines+=['', '## Interpretation', '', 'Qwen3 matched 20/24 reference labels under the original prompt versus 17/24 for Qwen2.5. Both detected 7/8 blocked paths; Qwen3 improved lateral-clearance agreement from 2/8 to 5/8. The formatting-only change altered 2 Qwen3 decisions versus 8 Qwen2.5 decisions. This supports Qwen3 as a better candidate for the next driving baseline, without establishing statistical superiority.', '', 'Neither tested lesson improved Qwen3 overall agreement: memory 1 scored 18/24 and memory 2 scored 17/24 versus 20/24 without memory. Memory 2 detected all blocked frames but classified only 1/8 lateral-clearance frames correctly, suggesting excessive stopping could persist. Memory 1 missed two blocked frames. Neither lesson is accepted based on this diagnostic.', '', 'Recommended next gate: a no-memory Qwen3 closed-loop development pilot with the same controller, followed by broader development evaluation if it passes. Treat model replacement as a new baseline, not evidence of self-improvement. Validation and test remain reserved.', '', '## Runtime','', '| Model | Mean call (s) | Median call (s) | Load (s) | Peak MLX allocation (GiB) | Peak process RSS (GiB) |','|---|---:|---:|---:|---:|---:|']
for label,d in models.items():
 r=d['runtime'];lines.append(f"| {label} | {d['mean_latency_s']:.3f} | {d['median_latency_s']:.3f} | {r['load_seconds']:.2f} | {r['peak_mlx_allocated_bytes']/2**30:.2f} | {r['peak_process_rss_bytes']/2**30:.2f} |")
lines+=['', 'MLX allocation and process RSS overlap and must not be added. Measurements are for image inference alone, not concurrent simulation or real-time driving. The original-model rerun overlapped the model download, which may introduce host-load variability; timing differences are descriptive.',
'', '## Scope','',
'The set was intentionally selected from development cases and is small. Geometry supplies reference labels; unmarked-road lateral-clearance images are sometimes visually ambiguous. Blocked-path recall must be examined separately from overall agreement because there are twice as many clear images as blocked images. This comparison does not establish driving reliability, memory benefit, statistical superiority, or generalization. Validation and test remain untouched.',
'', '## Reproduction','',
'Checkpoint identities: `diagnostics/qwen25_checkpoint.json` and `diagnostics/qwen3_checkpoint.json`. Script: `diagnostics/compare_models.py`. Raw predictions and measured runtime: `diagnostics/model_comparison_results.json`. Per-call artifacts: `runs/model_comparison_qwen25/` and `runs/model_comparison_qwen3/`.']
(ROOT/'analysis/results/model_comparison.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
