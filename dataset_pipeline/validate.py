"""Integrity tests only: does not summarize held-out outcomes."""
import csv,json,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from PIL import Image
def validate(root):
    root=Path(root);ss=json.loads((root/'scenarios.json').read_text())
    ep=list(csv.DictReader((root/'episodes.csv').open()))
    ob=list(csv.DictReader((root/'observations.csv').open()))
    issues=[];groups=defaultdict(set);hashsplits=defaultdict(set);byep=defaultdict(list)
    for s in ss:groups[s['group_id']].add(s['split'])
    assert all(len(v)==1 for v in groups.values())
    assert len({s['scenario_id'] for s in ss})==len(ss)
    assert len(ep)==2*len(ss)
    assert len({e['episode_id'] for e in ep})==len(ep)
    scenario={s['scenario_id']:s for s in ss}
    for row in ob:
        f=root/row['image'];assert f.is_file()
        with Image.open(f) as im:assert im.size==(320,240) and im.mode=='RGB';im.verify()
        assert hashlib.sha256(f.read_bytes()).hexdigest()==row['image_sha256']
        for k in ['speed_kmh','progress_m','lane_width_m','time_s']:assert row[k] and float('-inf')<float(row[k])<float('inf')
        s=scenario[row['scenario_id']]
        assert bool(row['pedestrian_longitudinal_gap_m'])==s['pedestrian']
        assert bool(row['pedestrian_lateral_m'])==s['pedestrian']
        assert row['split']==s['split']
        expected_occupied = bool(s['pedestrian'] and float(row['pedestrian_longitudinal_gap_m'])>-3 and abs(float(row['pedestrian_lateral_m']))<2.2)
        assert (row['corridor_occupied']=='True')==expected_occupied
        assert row['action']==('STOP' if row['policy']=='yield' and expected_occupied else 'GO')
        byep[row['episode_id']].append(row)
        hashsplits[row['image_sha256']].add(row['split'])
    for e in ep:
        r=byep[e['episode_id']]
        assert len(r)==int(e['frames'])
        ts=[float(x['time_s']) for x in r];assert ts[0]==0 and all(b>a for a,b in zip(ts,ts[1:]))
        assert ts[-1]==float(e['duration_s'])
        assert float(e['duration_s'])<=30
        if e['outcome']=='success':assert float(e['final_progress_m'])>=float(e['distance_m'])+12
        if e['outcome']=='collision':assert r[-1]['crash_human']=='True'
        assert not e['outcome']=='other_termination'
        if e['pedestrian']=='True' and float(e['duration_s'])>float(e['wait_s'])+1:
            assert max(abs(float(x['pedestrian_lateral_m'])) for x in r)>.25, 'Scripted pedestrian failed to move: '+e['episode_id']
    result=dict(passed=True,scenarios=len(ss),episodes=len(ep),frames=len(ob),split_scenarios=dict(Counter(s['split'] for s in ss)),
       unique_image_hashes=len(hashsplits),cross_split_duplicate_hashes=sum(len(v)>1 for v in hashsplits.values()),
       missing_required_values=0,structural_nulls='Pedestrian gap and lateral position are absent on clear-road episodes.',
       checks=['decode/dimensions','hashes','schema and finite values','unique IDs','group isolation','timestamps','terminal consistency','no unexpected termination','scripted pedestrian movement','action and occupancy consistency'])
    (root/'validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':
    import sys;validate(sys.argv[1])
