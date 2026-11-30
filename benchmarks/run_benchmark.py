import argparse, json, time, platform, resource
from pathlib import Path
import numpy as np
from metadrive import MetaDriveEnv
from metadrive.policy.idm_policy import IDMPolicy
from metadrive.component.sensors.rgb_camera import RGBCamera

p = argparse.ArgumentParser()
p.add_argument('--camera', action='store_true')
p.add_argument('--density', type=float, default=0.1)
p.add_argument('--steps', type=int, default=300)
p.add_argument('--width', type=int, default=320)
p.add_argument('--height', type=int, default=240)
a = p.parse_args()
name = f"{'rgb' if a.camera else 'state'}_{a.density}_{a.width}x{a.height}"
out = Path(__file__).resolve().parent
config = dict(map='SSS', num_scenarios=1, start_seed=42, traffic_density=a.density,
              agent_policy=IDMPolicy, use_render=False, log_level=40,
              show_terrain=False, show_interface=False, show_logo=False, show_fps=False)
if a.camera:
    config.update(image_observation=True, image_on_cuda=False,
                  sensors={'rgb_camera': (RGBCamera, a.width, a.height)},
                  vehicle_config={'image_source': 'rgb_camera'})
env = MetaDriveEnv(config)
try:
    start = time.perf_counter()
    obs, _ = env.reset(seed=42)
    init = time.perf_counter() - start
    times, counts, resets = [], [], 0
    for step in range(a.steps + 20):
        start = time.perf_counter()
        obs, reward, done, truncated, info = env.step([0, 0])
        elapsed = time.perf_counter() - start
        if step >= 20:
            times.append(elapsed)
            counts.append(len(env.engine.traffic_manager.vehicles))
        if a.camera and step == 30:
            import cv2
            frame = obs['image'][..., -1]
            if frame.max() <= 1: frame = frame * 255
            cv2.imwrite(str(out / f'{name}.png'), frame.astype(np.uint8))
        if done or truncated:
            obs, _ = env.reset(seed=42)
            resets += 1
    result = dict(mode=name, machine=platform.machine(), python=platform.python_version(),
                  steps=len(times), warmup_steps=20, init_seconds=init, resets=resets,
                  env_steps_per_second=len(times)/sum(times),
                  median_step_ms=float(np.median(times)*1000),
                  p95_step_ms=float(np.percentile(times,95)*1000),
                  mean_traffic_vehicles=float(np.mean(counts)),
                  simulated_seconds_per_step=env.config['decision_repeat']*env.config['physics_world_step_size'],
                  peak_process_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024**2,
                  config_notes='IDM policy; straight 3-block road; resets excluded; no VLM inference')
    if a.camera: result['image_shape'] = list(obs['image'].shape)
    (out / f'{name}.json').write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))
finally:
    env.close()
