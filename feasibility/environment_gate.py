import json, math
from pathlib import Path
import numpy as np
import cv2
from metadrive import MetaDriveEnv
from metadrive.component.traffic_participants.pedestrian import Pedestrian
from metadrive.component.sensors.rgb_camera import RGBCamera
OUT=Path(__file__).resolve().parent

def make_env(camera=False):
    cfg=dict(map='SSS',num_scenarios=1,start_seed=42,traffic_density=0.,log_level=40,
             show_terrain=False,show_interface=False,show_logo=False,show_fps=False,
             use_render=False,vehicle_config=dict(show_navi_mark=False,show_lidar=False))
    if camera:
        cfg.update(image_observation=True,image_on_cuda=False,
                   sensors={'rgb_camera':(RGBCamera,640,480)})
        cfg['vehicle_config']['image_source']='rgb_camera'
    return MetaDriveEnv(cfg)

def baseline(policy, crossing, distance, repeat):
    env=make_env()
    try:
        env.reset(seed=42)
        lane=env.agent.lane
        origin=lane.local_coordinates(env.agent.position)[0]
        walker=None
        if crossing:
            walker=env.engine.spawn_object(Pedestrian,position=lane.position(origin+distance,0),heading_theta=math.pi/2,random_seed=1)
        collision=False
        result='timeout'
        for step in range(250):
            t=step*.1
            # Scripted occupied crossing: pedestrian waits, then walks out of the lane.
            if walker:
                walker.set_velocity([0,1],value=1.2 if t>=6 else 0)
            blocked=walker is not None and abs(lane.local_coordinates(walker.position)[1])<2.2
            stop=policy=='stop' or (policy=='oracle' and blocked)
            speed=env.agent.speed_km_h
            throttle=-1 if stop else max(-1,min(.4,(15-speed)*.15))
            _,_,done,truncated,info=env.step([0,throttle])
            collision=bool(info.get('crash_human',False))
            progress=lane.local_coordinates(env.agent.position)[0]-origin
            if collision: result='collision';break
            if progress>=distance+12: result='success';break
            if done or truncated: result='other_termination';break
        return dict(policy=policy,crossing=crossing,distance=distance,repeat=repeat,outcome=result,steps=step+1,progress=float(progress),collision=collision)
    finally: env.close()

if __name__=='__main__':
    results=[]
    for repeat in range(2):
        for distance in (10,15,20):
            for crossing in (False,True):
                for policy in ('stop','go','oracle'):
                    row=baseline(policy,crossing,distance,repeat);results.append(row); print(row,flush=True)
    (OUT/'environment_results.json').write_text(json.dumps(results,indent=2))
    # Paired observations: same positions, with and without pedestrian.
    env=make_env(True)
    manifest=[]
    try:
        for split, distances in [('development',[8,12,18,24,30]),('validation',[10,15,21,27,33])]:
            for distance in distances:
                for lateral in (0,1):
                    for present in (False,True):
                        obs,_=env.reset(seed=42)
                        lane=env.agent.lane
                        origin=lane.local_coordinates(env.agent.position)[0]
                        walker=None
                        if present:
                            walker=env.engine.spawn_object(Pedestrian,position=lane.position(origin+distance,lateral),heading_theta=math.pi/2,random_seed=1)
                            walker.set_velocity([0,1],value=0)
                        for _ in range(3): obs,*_=env.step([0,-1])
                        name=f'{split}_{distance}_{lateral}_{int(present)}.png'
                        cv2.imwrite(str(OUT/'images'/name),(obs['image'][...,-1]*255).astype(np.uint8))
                        manifest.append(dict(image=name,split=split,distance=distance,lateral=lateral,pedestrian=present))
                        if walker: env.engine.clear_objects([walker.id])
                        print('Captured',name,flush=True)
        (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
    finally: env.close()
