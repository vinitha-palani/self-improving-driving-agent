"""Dense traffic prototype; scripted crossings, not calibrated Bengaluru traffic."""
import argparse
import math
import time
import json
from pathlib import Path
from metadrive import MetaDriveEnv
from metadrive.component.traffic_participants.pedestrian import Pedestrian
from metadrive.policy.idm_policy import IDMPolicy

p = argparse.ArgumentParser()
p.add_argument('--density', type=float, default=0.5)
p.add_argument('--pedestrians', type=int, default=4)
p.add_argument('--roadblocks', type=float, default=0.6)
p.add_argument('--auto', action='store_true')
p.add_argument('--headless', action='store_true')
p.add_argument('--steps', type=int, default=1000000)
a = p.parse_args()
if not 0 <= a.density <= 1 or not 0 <= a.roadblocks <= 1 or not 0 <= a.pedestrians <= 20:
    p.error('density and roadblocks must be 0..1; pedestrians must be 0..20')
config = dict(map='SSS', start_seed=42, num_scenarios=1,
              use_render=not a.headless, manual_control=not a.headless,
              traffic_density=a.density, accident_prob=a.roadblocks,
              show_terrain=False, log_level=40,
              vehicle_config=dict(show_lidar=False, show_navi_mark=True))
if a.headless:
    config['agent_policy'] = IDMPolicy

env = MetaDriveEnv(config)
try:
    env.reset(seed=42)
    if not a.headless:
        env.agent.expert_takeover = a.auto
    lane = env.agent.lane
    walkers = []
    for i in range(a.pedestrians):
        longitudinal = min(22 + i * 7, lane.length - 3)
        start = lane.position(longitudinal, -5)
        target = lane.position(longitudinal, 12)
        direction = target - start
        heading = math.atan2(direction[1], direction[0])
        obj = env.engine.spawn_object(Pedestrian, position=start, heading_theta=heading, random_seed=i)
        walkers.append((obj, direction, target, i * 15))
    print('Dense traffic demo: T toggles auto-drive; WASD drives; Ctrl+C exits.', flush=True)
    print(f'Traffic vehicles at reset: {len(env.engine.traffic_manager.vehicles)}; pedestrians: {len(walkers)}', flush=True)
    for step in range(a.steps):
        for obj, direction, target, delay in walkers:
            remaining = target - obj.position
            moving = step >= delay and float(remaining.dot(direction)) > 0
            obj.set_velocity(direction, value=1.2 if moving else 0)
        _, _, done, truncated, info = env.step([0, 0])
        if not a.headless:
            env.render(text={'Auto-drive (T)': str(env.agent.expert_takeover),
                             'Traffic density': str(a.density),
                             'Pedestrians': str(len(walkers)),
                             'Prototype': 'Scripted crossings; not Bengaluru-calibrated'})
        if done or truncated:
            keys = ('crash_vehicle', 'crash_object', 'crash_human', 'crash_building',
                    'crash_sidewalk', 'out_of_road', 'arrive_dest', 'max_step')
            reasons = [key for key in keys if info.get(key)]
            reason = ', '.join(reasons) or ('timeout' if truncated else 'episode terminated')
            record = dict(step=step + 1, reasons=reasons, terminated=bool(done), truncated=bool(truncated))
            (Path(__file__).resolve().parent / 'last_episode.json').write_text(json.dumps(record, indent=2))
            print(f'Episode ended: {reason}. This is a simulation outcome, not a Python crash.', flush=True)
            if not a.headless:
                print('Scene paused. Press Escape to close, then rerun the launcher to retry.', flush=True)
                closed = [False]
                env.engine.accept('escape', lambda: closed.__setitem__(0, True))
                # Disable the built-in reset shortcut while retaining our terminal scene.
                env.engine.ignore('r')
                while not closed[0] and env.engine.win is not None and env.engine.win.get_properties().get_open():
                    env.render(text={'EPISODE ENDED': reason, 'Exit': 'Escape; rerun command to retry'})
                    env.engine.taskMgr.step()
                    time.sleep(1 / 30)
            break
    print(f'Completed {step + 1} steps.', flush=True)
finally:
    env.close()
