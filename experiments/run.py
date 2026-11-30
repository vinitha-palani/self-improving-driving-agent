"""Run from the project root: .venv-metadrive/bin/python -m experiments.run --config ..."""
import argparse
import fcntl
import json
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path
from .storage import atomic_json, digest, initialize_run, complete_episode, mark_complete

ROOT = Path(__file__).resolve().parents[1]
POLICIES = {'stop', 'go', 'yield', 'vlm'}


def load_plan(config_path):
    config = json.loads(config_path.read_text())
    if config['split'] not in {'development', 'validation', 'test'}:
        raise ValueError('Unknown split')
    policies = config['policies']
    if not policies or len(set(policies)) != len(policies) or not set(policies) <= POLICIES:
        raise ValueError('Policies must be unique and supported')
    for key in ('decision_interval_s', 'max_episode_s'):
        value = config[key]
        if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0 or abs(value*10-round(value*10)) > 1e-8:
            raise ValueError(f'{key} must be a positive multiple of 0.1 seconds')
    if config['max_episode_s'] > 30:
        raise ValueError('Main protocol has a 30-second maximum')
    manifest = ROOT / config['manifest']
    if digest(manifest) != config['manifest_sha256']:
        raise ValueError('Frozen scenario manifest checksum mismatch')
    scenarios = json.loads(manifest.read_text())
    ids = [s['scenario_id'] for s in scenarios]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate scenario identifiers')
    groups = {}
    for s in scenarios:
        groups.setdefault(s['group_id'], set()).add(s['split'])
    if any(len(v) != 1 for v in groups.values()):
        raise ValueError('Scenario group crosses partitions')
    selected = [s for s in scenarios if s['split'] == config['split']]
    if config.get('group_ids') is not None:
        wanted = config['group_ids']
        if len(wanted) != len(set(wanted)) or not set(wanted) <= {s['group_id'] for s in selected}:
            raise ValueError('Requested groups are not unique members of this split')
        selected = [s for s in selected if s['group_id'] in wanted]
    if not selected:
        raise ValueError('No scenarios selected')
    if 'vlm' in policies and not config.get('prompt', '').strip():
        raise ValueError('A VLM prompt is required')
    return config, selected


def run_episode(env, scenario, policy, config, destination, worker):
    import cv2
    import numpy as np
    from dataset_pipeline.environment import reset_scene, move_pedestrian, control
    destination.mkdir(parents=True)
    (destination/'images').mkdir()
    obs, lane, origin, walker = reset_scene(env, scenario)
    decision_every = round(config['decision_interval_s'] * 10)
    limit = round(config['max_episode_s'] * 10)
    action = 'STOP'
    info = {}
    decisions = 0
    result = 'timeout'
    start = time.monotonic()
    try:
        with (destination/'events.jsonl').open('w') as log:
            def record(step, terminal=False):
                image = np.rint(obs['image'][...,-1]*255).clip(0,255).astype('uint8')
                if image.shape != (240,320,3) or np.std(image) <= 2:
                    raise ValueError('Invalid camera observation')
                image_path = destination/'images'/f'{step:04d}.png'
                if not cv2.imwrite(str(image_path), image):
                    raise IOError('Could not write image')
                long, _ = lane.local_coordinates(env.agent.position)
                pl, py = lane.local_coordinates(walker.position) if walker else (None,None)
                gap = float(pl-long) if walker else None
                event = dict(step=step, time_s=round(step*.1,2), terminal=terminal,
                    speed_kmh=float(env.agent.speed_km_h), progress_m=float(long-origin),
                    image=str(image_path.relative_to(destination)), image_sha256=digest(image_path),
                    verifier=dict(pedestrian_gap_m=gap, pedestrian_lateral_m=float(py) if walker else None,
                        corridor_occupied=bool(walker and gap > -3 and abs(py) < 2.2),
                        crash_human=bool(info.get('crash_human',False))))
                # Only image and fixed prompt cross the worker boundary. Verifier state never does.
                if terminal:
                    event.update(action=None, raw=None, invalid=False, inference_seconds=0.)
                elif policy == 'vlm':
                    event.update(worker.decide(image_path.resolve(), config['prompt']))
                else:
                    stop = policy == 'stop' or (policy == 'yield' and event['verifier']['corridor_occupied'])
                    event.update(action='STOP' if stop else 'GO', raw=None, invalid=False, inference_seconds=0.)
                log.write(json.dumps(event, allow_nan=False)+'\n');log.flush()
                return event
            for step in range(limit):
                if step % decision_every == 0:
                    event = record(step)
                    action = event['action'];decisions += 1
                move_pedestrian(walker, scenario, step)
                obs, _, done, truncated, info = env.step(control(action, scenario['target_speed_kmh'], env.agent.speed_km_h))
                progress = float(lane.local_coordinates(env.agent.position)[0]-origin)
                terminal = True
                if info.get('crash_human'): result = 'collision'
                elif progress >= scenario['distance_m']+12: result = 'success'
                elif done or truncated: result = 'other_termination'
                else: terminal = False
                if terminal or step+1 == limit:
                    record(step+1, terminal=True)
                    break
        summary = dict(scenario=scenario, policy=policy, outcome=result, duration_s=round((step+1)*.1,2),
            final_progress_m=progress, decisions=decisions, wall_seconds=time.monotonic()-start)
        atomic_json(destination/'summary.json', summary)
        mark_complete(destination)
        return summary
    finally:
        if walker:
            env.engine.clear_objects([walker.id])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--allow-test', action='store_true', help='Explicitly unlock final-test execution')
    args = parser.parse_args()
    config, scenarios = load_plan(args.config)
    if config['split'] == 'test' and not args.allow_test:
        parser.error('Test split is reserved. Use --allow-test only after freezing the final agent.')
    print(json.dumps({'split':config['split'], 'scenarios':len(scenarios),
        'episodes':len(scenarios)*len(config['policies']), 'groups':sorted({s['group_id'] for s in scenarios})}), flush=True)
    if args.dry_run:
        return
    source_paths = sorted((ROOT/'experiments').glob('*.py')) + [ROOT/'dataset_pipeline/environment.py', ROOT/'feasibility/model_worker.py']
    identity = dict(schema_version=1, config=config, python=sys.version,
        sources={str(p.relative_to(ROOT)):digest(p) for p in source_paths},
        metadrive_commit=subprocess.check_output(['git','-C',str(ROOT/'metadrive-src'),'rev-parse','HEAD'],text=True).strip())
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.with_name(output.name+'.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        initialize_run(output, identity)
        tasks = []
        for scenario in scenarios:
            for policy in config['policies']:
                dest = output / (scenario['scenario_id']+'_'+policy)
                if complete_episode(dest):
                    continue
                if dest.exists():
                    archive = output/'interrupted';archive.mkdir(exist_ok=True)
                    shutil.move(str(dest),str(archive/(dest.name+'_'+str(time.time_ns()))))
                tasks.append((scenario, policy, dest))
        if not tasks:
            print('All episodes complete and checksums verified.');return
        from dataset_pipeline.environment import env_create
        from .worker import LocalWorker
        env = None; worker = None
        try:
            if any(policy == 'vlm' for _,policy,_ in tasks):
                worker = LocalWorker(ROOT,config['worker'],output)
            env = env_create()
            for scenario,policy,dest in tasks:
                try:
                    summary = run_episode(env,scenario,policy,config,dest,worker)
                except BaseException as exc:
                    if dest.exists():
                        atomic_json(dest/'error.json',dict(type=type(exc).__name__,message=str(exc)))
                    raise
                print(json.dumps(summary),flush=True)
        finally:
            if env: env.close()
            if worker: worker.close()

if __name__ == '__main__':
    main()
