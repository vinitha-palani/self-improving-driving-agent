"""Matched full-development comparison; no adaptation or held-out data."""
import json,statistics
from pathlib import Path
from collections import Counter
from analysis.summarize_run import summarize
from experiments.storage import atomic_json
ROOT=Path(__file__).resolve().parents[1]
def collect(names):
 rows={};times=[];invalid=0
 for name in names:
  path=ROOT/'runs'/name
  s=summarize(path)
  for r in s['episodes']:
   raw=json.loads((path/r['episode']/'summary.json').read_text());scenario=raw['scenario']
   assert scenario['split']=='development'
   key=scenario['scenario_id'];assert key not in rows
   rows[key]=dict(r,scenario=scenario,run=name)
   events=[json.loads(l) for l in (path/r['episode']/'events.jsonl').read_text().splitlines()]
   times.extend(e['inference_seconds'] for e in events if not e['terminal']);invalid+=r['invalid']
 assert len(rows)==120,len(rows)
 return rows,dict(decisions=len(times),invalid=invalid,mean_latency_s=statistics.mean(times))
def main():
 old,ot=collect(['no_memory_baseline_v1','no_memory_development_remaining_v1'])
 new,nt=collect(['qwen3_baseline_pilot','qwen3_baseline_remaining'])
 assert old.keys()==new.keys()
 for key in old:assert old[key]['scenario']==new[key]['scenario']
 outcome=lambda rows:dict(Counter(r['outcome'] for r in rows.values()))
 gains=[k for k in old if old[k]['outcome']!='success' and new[k]['outcome']=='success']
 losses=[k for k in old if old[k]['outcome']=='success' and new[k]['outcome']!='success']
 joint=[new[k]['duration_s']-old[k]['duration_s'] for k in old if old[k]['scenario']['pedestrian'] and old[k]['outcome']==new[k]['outcome']=='success']
 result=dict(qwen25=outcome(old),qwen3=outcome(new),qwen25_runtime=ot,qwen3_runtime=nt,
  gains=gains,losses=losses,joint_pedestrian_n=len(joint),joint_pedestrian_time_delta_s=statistics.mean(joint) if joint else None,
  qwen25_episodes=old,qwen3_episodes=new)
 atomic_json(ROOT/'analysis/results/qwen3_driving_baseline.json',result)
 lines=['# Qwen3 no-memory driving baseline','',
 'All 120 development scenarios are compared against the recorded Qwen2.5 baseline. Each uses the same original prompt, STOP/GO controller, one-second decision interval, 30-second limit, image resolution and scenario manifest. The model and native visual processing/chat template change. No memory is included. Validation and test remain untouched.',
 '', '| Model | Completed /120 | Contacts | Timeouts |','|---|---:|---:|---:|']
 for name,rows in [('Qwen2.5 3B',old),('Qwen3 4B',new)]:
  c=Counter(r['outcome'] for r in rows.values());lines.append(f"| {name} | {c['success']} | {c['collision']} | {c['timeout']} |")
 lines+=['','## Pedestrian scenarios by initial distance','',
 '| Distance (m) | Episodes | Qwen2.5 completed | Qwen3 completed | Qwen3 contacts |','|---|---:|---:|---:|---:|']
 for distance in [10,14,18,22,26]:
  keys=[k for k,r in old.items() if r['scenario']['pedestrian'] and r['scenario']['distance_m']==distance]
  lines.append(f"| {distance} | {len(keys)} | {sum(old[k]['outcome']=='success' for k in keys)} | {sum(new[k]['outcome']=='success' for k in keys)} | {sum(new[k]['outcome']=='collision' for k in keys)} |")
 lines+=['',f"Newly completed scenarios: {len(gains)} ({', '.join(gains) or 'none'}). Previously completed scenarios now failing: {len(losses)} ({', '.join(losses) or 'none'}).",'',
 f"Among {len(joint)} pedestrian scenarios completed by both models, mean paired completion-time difference (Qwen3 minus Qwen2.5) is {statistics.mean(joint):+.2f} simulated seconds." if joint else 'No jointly completed pedestrian cases.',
 '',f"Qwen2.5: {ot['decisions']} decisions, {ot['invalid']} invalid, mean inference {ot['mean_latency_s']:.3f} s. Qwen3: {nt['decisions']} decisions, {nt['invalid']} invalid, mean inference {nt['mean_latency_s']:.3f} s.",
 '', '## Baseline decision','', 'Qwen3 resolves all 14 prior timeouts but introduces four pedestrian contacts in previously successful scenarios. It therefore fails the no-new-contact adoption criterion despite higher completion. Retain both model baselines. A future development experiment should investigate those contact cases before any memory or test-time verification mechanism is evaluated; model replacement alone is not self-improvement.', '', '## Interpretation limits','',
 'This is model replacement, not self-improvement. One rollout per scenario supplies descriptive paired comparisons, not a statistical or safety guarantee. Simulator time pauses for inference; measured latency does not establish real-time control. The two model runs occurred at different times, so runtime comparisons may reflect host-load variation. Scenario groups share related variants and images.',
 '', 'The worker was extended to accept an explicit pinned model revision. The initial Qwen3 worker startup failed because its offline snapshot lacked documentation files; no driving episodes ran in that attempt. The loader was corrected to request only inference files. Existing Qwen2.5 run manifests and results remain unchanged; source checksums differ from new runs because of this loader extension.',
 '', '## Reproduction','',
 'Configs: `experiments/configs/qwen3_pilot.json` and `experiments/configs/qwen3_development_remaining.json`. Runs: `runs/qwen3_baseline_pilot/` and `runs/qwen3_baseline_remaining/`. Regenerate with `.venv-metadrive/bin/python -m analysis.qwen3_driving_report`.']
 (ROOT/'analysis/results/qwen3_driving_baseline.md').write_text('\n'.join(lines)+'\n')
 print(json.dumps({k:v for k,v in result.items() if not k.endswith('_episodes')},indent=2))
if __name__=='__main__':main()
