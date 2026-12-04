import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path.cwd()
metrics=json.loads((ROOT/'final_evaluation/results/held_out_results.json').read_text())['metrics']
fig,ax=plt.subplots(figsize=(6.4,3.6))
labels=['Validation VLM','Validation reference','Test VLM','Test reference']
keys=['validation_vlm','validation_yield','test_vlm','test_yield']
left=[0]*4
for outcome,label,color in [('success','Completed','#337f99'),('timeout','Timeout','#a5a5a5'),('collision','Contact','#ce6b48')]:
    vals=[metrics[k]['outcomes'].get(outcome,0) for k in keys]
    ax.barh(labels,vals,left=left,label=label,color=color)
    for i,v in enumerate(vals):
        if v:ax.text(left[i]+v/2,i,str(v),ha='center',va='center',fontsize=11)
    left=[a+b for a,b in zip(left,vals)]
ax.invert_yaxis();ax.set_xlim(0,40);ax.set_xlabel('Episodes per split (40)')
ax.spines[['top','right']].set_visible(False)
ax.legend(loc='upper center',bbox_to_anchor=(.5,1.2),ncol=3,frameon=False,fontsize=10)
fig.tight_layout();figure=ROOT/'deliverables/results/Held_Out_Outcomes.png';fig.savefig(figure,dpi=220);plt.close(fig)

