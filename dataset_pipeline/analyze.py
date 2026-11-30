"""Development-only EDA; validation/test receive integrity checks, not outcome analysis."""
import json
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'datasets/pedestrian_v1';O=D/'eda';O.mkdir(exist_ok=True)
s=pd.DataFrame(json.loads((D/'scenarios.json').read_text()))
e=pd.read_csv(D/'episodes.csv');f=pd.read_csv(D/'observations.csv')
ed=e[e.split=='development'].copy();fd=f[f.split=='development'].copy();sd=s[s.split=='development'].copy()
# All EDA numerical/behavioral relationships below use development only.
ed.groupby(['policy','pedestrian','outcome']).size().rename('episodes').to_csv(O/'outcomes.csv')
sd.drop_duplicates('group_id')[['distance_m','target_speed_kmh','wait_s','pedestrian_speed_mps']].corr().to_csv(O/'scenario_correlations.csv')
cols=['time_s','speed_kmh','progress_m','pedestrian_longitudinal_gap_m','pedestrian_lateral_m']
fd[cols].corr().to_csv(O/'observation_correlations.csv')
per=fd.groupby('episode_id').agg(mean_speed_kmh=('speed_kmh','mean'),stop_fraction=('action',lambda a:(a=='STOP').mean()))
ec=ed.merge(per,on='episode_id')
ec[['distance_m','target_speed_kmh','wait_s','duration_s','final_progress_m','mean_speed_kmh','stop_fraction']].corr().to_csv(O/'episode_correlations.csv')
go=ed[(ed.policy=='go') & ed.pedestrian].copy()
go.groupby('wait_s').collision.agg(['sum','count','mean']).to_csv(O/'go_collision_by_wait.csv')
# Correlations are descriptive for dependent synthetic trajectories, not significance tests.
result=dict(development_episodes=len(ed),development_frames=len(fd),
  outcomes=ed.groupby(['policy','pedestrian','outcome']).size().reset_index(name='n').to_dict('records'),
  duration=ed.duration_s.describe().to_dict(),frames_per_episode=ed.frames.describe().to_dict(),
  lane_width=fd.lane_width_m.describe().to_dict(),stop_fraction=float((fd.action=='STOP').mean()),
  structural_null_gap=int(fd.pedestrian_longitudinal_gap_m.isna().sum()),
  duplicate_rows_by_image=int(fd.image_sha256.duplicated().sum()),
  unique_images=int(fd.image_sha256.nunique()),
  input_ranges={c:[float(sd[c].min()),float(sd[c].max())] for c in ['distance_m','target_speed_kmh','wait_s','pedestrian_speed_mps']})
(O/'summary.json').write_text(json.dumps(result,indent=2))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(3.6,3.0))
counts=ed.groupby(['policy','outcome']).size().unstack(fill_value=0)
counts=counts.reindex(columns=['success','collision','timeout'],fill_value=0)
counts.plot.bar(ax=ax,stacked=True,color=['#397f9b','#d0694a','#aaaaaa'],rot=0)
ax.set(xlabel='Collection policy',ylabel='Development episodes')
ax.legend(fontsize=8,loc='upper left',bbox_to_anchor=(0,1.2),ncol=3,frameon=False)
fig.tight_layout();fig.savefig(O/'outcomes.png',dpi=240,bbox_inches='tight');plt.close(fig)
cor=ec[['duration_s','mean_speed_kmh','stop_fraction','final_progress_m']].corr()
labels=['Duration','Mean speed','Stop fraction','Progress']
fig,ax=plt.subplots(figsize=(3.8,3.7));im=ax.imshow(cor,vmin=-1,vmax=1,cmap='RdBu_r')
ax.set_xticks(range(4),labels,rotation=45,ha='right');ax.set_yticks(range(4),labels)
for i in range(4):
 for j in range(4):ax.text(j,i,f'{cor.iloc[i,j]:.2f}',ha='center',va='center',fontsize=10,color='white' if abs(cor.iloc[i,j])>.65 else 'black')
fig.tight_layout();fig.savefig(O/'correlations.png',dpi=240,bbox_inches='tight');plt.close(fig)
# Example images only from development; unaltered frames.
from PIL import Image,ImageDraw
sample=fd[fd.episode_id.str.contains('_1_yield')]
eid=sample.episode_id.iloc[0]
sel=sample[sample.episode_id==eid]
inds=np.linspace(0,len(sel)-1,3).astype(int)
canvas=Image.new('RGB',(960,270),'white');draw=ImageDraw.Draw(canvas)
for j,i in enumerate(inds):
 row=sel.iloc[i];canvas.paste(Image.open(D/row.image),(320*j,0));draw.text((320*j+5,247),f"{eid} | t={row.time_s:.1f}s | {row.action}",fill='black')
canvas.save(O/'sequence.png')
print(json.dumps(result,indent=2))
