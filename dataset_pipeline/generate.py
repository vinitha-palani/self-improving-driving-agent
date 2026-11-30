"""Seeded MetaDrive dataset. Test outcomes are reserved for later evaluation."""
import argparse,csv,hashlib,json,math,sys,time,subprocess
from pathlib import Path
import numpy as np
import cv2
try:
    from .environment import env_create, reset_scene, move_pedestrian, control
except ImportError:  # Direct script execution
    from environment import env_create, reset_scene, move_pedestrian, control
ROOT=Path(__file__).resolve().parents[1]
def specs():
    rng=np.random.default_rng(590)
    groups=[]
    # 100 distinct parameter combinations; pair clear/crossing within each group.
    for distance in [10,14,18,22,26]:
        for speed in [10,14,18,22]:
            for wait in [0,2,4,6,8]:
                groups.append(dict(distance_m=distance,target_speed_kmh=speed,wait_s=wait))
    order=rng.permutation(100)
    split={int(g):('development' if j<60 else 'validation' if j<80 else 'test') for j,g in enumerate(order)}
    rows=[]
    for g,base in enumerate(groups):
        for present in [False,True]:
            rows.append(dict(scenario_id=f'g{g:03d}_{int(present)}',group_id=g,split=split[g],seed=1000+g,
                pedestrian=present,direction=1 if g%2==0 else -1,pedestrian_speed_mps=[.8,1.2,1.6][g%3],**base))
    return rows
def episode(env,s,policy,out,suffix=''):
    eid=s['scenario_id']+'_'+policy+suffix
    dest=out/'episodes'/eid;dest.mkdir(parents=True,exist_ok=True)
    obs,lane,origin,walker=reset_scene(env,s)
    rows=[];result='timeout';info={};progress=0.
    def state(step):
        long,lat=lane.local_coordinates(env.agent.position)
        pl,py=lane.local_coordinates(walker.position) if walker else (None,None)
        gap=float(pl-long) if walker else None
        blocked=bool(walker and gap>-3 and abs(py)<2.2)
        action='STOP' if policy=='yield' and blocked else 'GO'
        return dict(episode_id=eid,scenario_id=s['scenario_id'],group_id=s['group_id'],split=s['split'],policy=policy,
          step=step,time_s=round(step*.1,2),speed_kmh=float(env.agent.speed_km_h),progress_m=float(long-origin),
          pedestrian_longitudinal_gap_m=gap,pedestrian_lateral_m=float(py) if walker else None,
          lane_width_m=float(lane.width),corridor_occupied=blocked,action=action,
          crash_human=bool(info.get('crash_human',False)))
    def capture(step):
        r=state(step);im=np.rint(obs['image'][...,-1]*255).clip(0,255).astype('uint8')
        assert im.shape==(240,320,3) and np.std(im)>2,'Invalid image'
        path=dest/f'{step:04d}.png';assert cv2.imwrite(str(path),im)
        r.update(image=str(path.relative_to(out)),image_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        rows.append(r)
    capture(0)
    for step in range(300):
        r=state(step)
        move_pedestrian(walker,s,step)
        obs,_,done,trunc,info=env.step(control(r['action'],s['target_speed_kmh'],r['speed_kmh']))
        progress=float(lane.local_coordinates(env.agent.position)[0]-origin)
        terminal=False
        if info.get('crash_human'):result='collision';terminal=True
        elif progress>=s['distance_m']+12:result='success';terminal=True
        elif done or trunc:result='other_termination';terminal=True
        if (step+1)%10==0 or terminal or step==299:capture(step+1)
        if terminal:break
    summary=dict(**s,episode_id=eid,policy=policy,outcome=result,duration_s=round((step+1)*.1,2),
        final_progress_m=progress,frames=len(rows),collision=result=='collision')
    (dest/'observations.json').write_text(json.dumps(rows,indent=2))
    (dest/'summary.json').write_text(json.dumps(summary,indent=2))
    if walker: env.engine.clear_objects([walker.id])
    return summary,rows
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--pilot',action='store_true');args=ap.parse_args()
    out=ROOT/'datasets'/('pedestrian_pilot' if args.pilot else 'pedestrian_v1');out.mkdir(parents=True,exist_ok=True)
    ss=specs()
    if args.pilot: ss=[ss[i] for i in [0,1,8,9,76,77,134,135,178,179,196,197]]
    config=dict(version='1.0',collection_policies=['go','yield'],image_size=[320,240],physics_dt=.02,decision_repeat=5,
         sample_interval_s=1,max_episode_s=30,seed=590,scenario_count=len(ss),warmup_steps=3)
    (out/'config.json').write_text(json.dumps(config,indent=2));(out/'scenarios.json').write_text(json.dumps(ss,indent=2))
    env=env_create();summaries=[];observations=[];start=time.time()
    try:
        for s in ss:
            for policy in ['go','yield']:
                dest=out/'episodes'/(s['scenario_id']+'_'+policy)
                if (dest/'summary.json').exists():
                    su=json.loads((dest/'summary.json').read_text());ob=json.loads((dest/'observations.json').read_text())
                else:su,ob=episode(env,s,policy,out)
                summaries.append(su);observations.extend(ob)
                print(f"{len(summaries)}/{len(ss)*2} {su['episode_id']} {su['outcome']} {su['frames']} frames",flush=True)
        if args.pilot:
            a=next(x for x in summaries if x['episode_id']==ss[1]['scenario_id']+'_yield')
            b,_=episode(env,ss[1],'yield',out,'_repeat')
            check={k: a[k]==b[k] for k in ['outcome','duration_s','final_progress_m','frames']}
            (out/'repeat_check.json').write_text(json.dumps(check,indent=2));assert all(check.values()),check
    finally:env.close()
    for name,rows in [('episodes',summaries),('observations',observations)]:
        with (out/f'{name}.csv').open('w') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (out/'runtime.json').write_text(json.dumps(dict(seconds=time.time()-start,python=sys.version,
      metadrive_commit=subprocess.check_output(['git','-C',str(ROOT/'metadrive-src'),'rev-parse','HEAD'],text=True).strip()),indent=2))
if __name__=='__main__':main()
