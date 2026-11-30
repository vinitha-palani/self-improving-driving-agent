"""Shared corrected scene lifecycle and controller for collection and experiments."""
import math
from metadrive import MetaDriveEnv
from metadrive.component.traffic_participants.pedestrian import Pedestrian
from metadrive.component.sensors.rgb_camera import RGBCamera


def env_create():
    return MetaDriveEnv(dict(map='SSS', num_scenarios=100, start_seed=1000,
        traffic_density=0., log_level=40, physics_world_step_size=.02, decision_repeat=5,
        random_lane_width=True, show_terrain=False, show_interface=False,
        show_logo=False, show_fps=False, use_render=False, image_observation=True,
        image_on_cuda=False, sensors={'rgb_camera': (RGBCamera, 320, 240)},
        vehicle_config=dict(image_source='rgb_camera', show_navi_mark=False, show_lidar=False)))


def reset_scene(env, scenario):
    obs, _ = env.reset(seed=scenario['seed'])
    lane = env.agent.lane
    origin = lane.local_coordinates(env.agent.position)[0]
    walker = None
    if scenario['pedestrian']:
        walker = env.engine.spawn_object(Pedestrian,
            position=lane.position(origin + scenario['distance_m'], 0),
            heading_theta=scenario['direction'] * math.pi / 2, random_seed=scenario['seed'])
        walker.body.setDeactivationEnabled(False)
        walker.body.setActive(True, True)
        walker.set_velocity([0, scenario['direction']], value=0)
    for _ in range(3):
        obs, *_ = env.step([0, -1])
    return obs, lane, origin, walker


def move_pedestrian(walker, scenario, step):
    if walker:
        walker.set_velocity([0, scenario['direction']], value=(
            scenario['pedestrian_speed_mps'] if step * .1 >= scenario['wait_s'] else 0))


def control(action, target_speed, current_speed):
    return [0, -1 if action == 'STOP' else max(-1., min(.4, (target_speed-current_speed)*.15))]
