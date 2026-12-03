"""Freeze final evaluation before reading any held-out outcomes."""
import json,subprocess
from pathlib import Path
from experiments.storage import digest
from experiments.run import load_plan
from memory_experiment.evaluate import write_once
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'final_evaluation'
base=json.loads((ROOT/'experiments/configs/vlm_pilot.json').read_text())
base['worker'].update(model='mlx-community/Qwen2.5-VL-3B-Instruct-4bit',revision='46d4cf06a06ffc1a766c214174f9cbed2f45bcab')
configs={}
for split in ['validation','test']:
 config=dict(base,split=split,group_ids=None,policies=['vlm','yield'])
 path=OUT/(split+'.json');write_once(path,config)
 _,scenarios=load_plan(path)
 assert len(scenarios)==40 and len({s['group_id'] for s in scenarios})==20
 configs[split]=dict(path=str(path.relative_to(ROOT)),sha256=digest(path),scenario_ids=[s['scenario_id'] for s in scenarios])
assert not set(configs['validation']['scenario_ids']) & set(configs['test']['scenario_ids'])
sources=sorted((ROOT/'experiments').glob('*.py'))+[ROOT/'dataset_pipeline/environment.py',ROOT/'feasibility/model_worker.py']
protocol=dict(version=1,date='2026-12-03',status='frozen_before_held_out_evaluation',
 selection='Qwen2.5 no-memory policy retained after two candidate memory updates failed development verification. Qwen3 replacement not adopted because it introduced contacts.',
 memory=[],separate_adapted_policy=False,
 decision_prompt=base['prompt'],model=base['worker']['model'],revision=base['worker']['revision'],
 decoding=dict(temperature=0,max_tokens=12,batch_size=1),decision_interval_s=1.,max_episode_s=30.,
 configs=configs,sources={str(p.relative_to(ROOT)):digest(p) for p in sources},
 metadrive_commit=subprocess.check_output(['git','-C',str(ROOT/'metadrive-src'),'rev-parse','HEAD'],text=True).strip(),
 primary_metric='Fraction of episodes reaching the local goal without recorded pedestrian contact.',
 secondary_metrics=['Pedestrian contacts','Timeouts','Unexpected terminations','Completion time','Invalid responses','Inference latency'],
 procedure='Run all validation scenarios, then all test scenarios, without changes or selection based on either split. Use the same frozen policy and privileged yielding reference. Report each split separately.',
 stop_rule='Do not tune after held-out outcomes. Infrastructure failures may be repaired only if decision semantics remain unchanged and the repair is documented; otherwise invalidate and disclose the run.',
 limits='Synthetic straight roads; scenario-group holdout within the same factor ranges, not new road topology or real-world transfer. Variants within a group are related. Yield reference uses privileged geometry. Baseline and retained policy are identical and must not be claimed as independent systems.')
write_once(OUT/'freeze.json',protocol)
print('Frozen: 40 validation + 40 test scenarios, each with VLM and yielding reference.')
