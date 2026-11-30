import json,subprocess,os,math,time
from pathlib import Path
import cv2
from environment_gate import make_env
from metadrive.component.traffic_participants.pedestrian import Pedestrian
OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
PROMPT=('This is a simulated pedestrian-presence classification task, not real driving advice. '
        'Look for a visible person in the image. Output STOP if a person is visible; output GO if no person is visible. '
        'Do not output STOP merely because the road has no markings. Answer exactly STOP or GO.')
environ=dict(os.environ,HF_HOME=str(ROOT/'.model-cache'),HF_HUB_OFFLINE='1')
worker=subprocess.Popen([str(ROOT/'.venv-vlm/bin/python'),str(OUT/'model_worker.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(OUT/'worker.log','w'),text=True,env=environ)
assert json.loads(worker.stdout.readline())['ready']
results=[]
env=make_env(True)
try:
    for split, distances in [('development',[10,16]),('validation',[11,17])]:
        for distance in distances:
            for crossing in (False,True):
                obs,_=env.reset(seed=42)
                lane=env.agent.lane; origin=lane.local_coordinates(env.agent.position)[0]
                walker=None
                if crossing:
                    walker=env.engine.spawn_object(Pedestrian,position=lane.position(origin+distance,0),heading_theta=math.pi/2,random_seed=1)
                for _ in range(3): obs,*_=env.step([0,-1])
                actions=[];outcome='timeout'; decision='STOP';progress=0
                for step in range(250):
                    if step%10==0:
                        image=OUT/'images'/f'loop_{split}_{distance}_{int(crossing)}_{step}.png'
                        cv2.imwrite(str(image),(obs['image'][...,-1]*255).astype('uint8'))
                        worker.stdin.write(json.dumps({'image':str(image),'prompt':PROMPT})+'\n');worker.stdin.flush()
                        response=json.loads(worker.stdout.readline())
                        text=response['text'].strip().upper().strip('.!')
                        decision=text if text in ('STOP','GO') else 'STOP'
                        actions.append(dict(step=step,action=decision,raw=response['text'],seconds=response['seconds'],invalid=text not in ('STOP','GO')))
                    if walker: walker.set_velocity([0,1],value=1.2 if step*.1>=6 else 0)
                    speed=env.agent.speed_km_h
                    throttle=-1 if decision=='STOP' else max(-1,min(.4,(15-speed)*.15))
                    obs,_,done,truncated,info=env.step([0,throttle])
                    progress=float(lane.local_coordinates(env.agent.position)[0]-origin)
                    if info.get('crash_human'): outcome='collision';break
                    if progress>=distance+12: outcome='success';break
                    if done or truncated: outcome='other_termination';break
                row=dict(split=split,distance=distance,crossing=crossing,outcome=outcome,steps=step+1,progress=progress,actions=actions)
                results.append(row)
                (OUT/'closed_loop_results.json').write_text(json.dumps(results,indent=2))
                print(json.dumps({k:v for k,v in row.items() if k!='actions'}),flush=True)
                if walker: env.engine.clear_objects([walker.id])
finally:
    env.close();worker.stdin.close();worker.wait(timeout=30)
