"""Bounded memory experiment with development verification and frozen held-out selection."""
import json,subprocess,sys,statistics
from pathlib import Path
from experiments.storage import atomic_json,digest,complete_episode
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'memory_experiment'
GROUPS=[0,4,13,20,42,63,66,69,78,81,90,99]
BASE=json.loads((ROOT/'experiments/configs/vlm_pilot.json').read_text())

def write_once(path,data):
    if path.exists():
        if json.loads(path.read_text())!=data:raise ValueError('Frozen record mismatch: '+str(path))
    else:atomic_json(path,data)

def run(name,split,lesson='',groups=None):
    config=dict(BASE,split=split,group_ids=groups)
    if lesson:config['prompt']=BASE['prompt']+'\nExperience memory:\n'+lesson+'\nAnswer exactly STOP or GO.'
    path=OUT/(name+'.json');write_once(path,config)
    args=[sys.executable,'-m','experiments.run','--config',str(path),'--output',str(ROOT/'runs'/name)]
    if split=='test':args.append('--allow-test')
    subprocess.run(args,cwd=ROOT,check=True)
    return read(ROOT/'runs'/name)

def read(path):
    rows={}
    for dest in sorted(path.glob('g*')):
        if not dest.is_dir():continue
        if not complete_episode(dest):raise ValueError('Incomplete '+str(dest))
        s=json.loads((dest/'summary.json').read_text());rows[s['scenario']['scenario_id']]=s
    return rows

def compare(base,candidate):
    assert base.keys()==candidate.keys() and base
    def metric(rows):
        return dict(n=len(rows),success=sum(r['outcome']=='success' for r in rows.values()),
                    contacts=sum(r['outcome']=='collision' for r in rows.values()),
                    timeouts=sum(r['outcome']=='timeout' for r in rows.values()))
    b=metric(base);c=metric(candidate)
    joint=[candidate[k]['duration_s']-base[k]['duration_s'] for k in base
           if candidate[k]['outcome']==base[k]['outcome']=='success']
    delta=statistics.mean(joint) if joint else None
    # Same acceptance rule as the Methods draft; equality requires better paired efficiency.
    accept=c['contacts']<=b['contacts'] and (c['success']>b['success'] or
            (c['success']==b['success'] and delta is not None and delta<0))
    return dict(baseline=b,memory=c,paired_completion_time_delta_s=delta,
        jointly_completed=len(joint),accepted=accept,
        gained=[k for k in base if base[k]['outcome']!='success' and candidate[k]['outcome']=='success'],
        lost=[k for k in base if base[k]['outcome']=='success' and candidate[k]['outcome']!='success'])

def main():
    if (OUT/'early_rejection.json').exists():
        print('Candidate rejected by completed development evidence; held-out evaluation remains locked.',flush=True)
        return
    candidate=json.loads((OUT/'candidate.json').read_text());lesson=candidate['lesson']
    protocol=dict(version=1,candidate_sha256=digest(OUT/'candidate.json'),development_groups=GROUPS,
        candidates=1,criterion='No increase in contacts; more completions, or equal completions and lower paired completion time.',
        validation_selection='Compare frozen baseline and development-verified lesson on all 40 validation scenarios; use same criterion.',
        test='Freeze selection before running all 40 test scenarios. No revisions after test.',
        note='One model-generated lesson from a manually selected and explicitly framed development failure. No weight updates.')
    write_once(OUT/'protocol.json',protocol)
    base=read(ROOT/'runs/no_memory_baseline_v1')|read(ROOT/'runs/no_memory_development_remaining_v1')
    base={k:v for k,v in base.items() if v['scenario']['group_id'] in GROUPS}
    assert len(base)==24 and all(v['scenario']['split']=='development' for v in base.values())
    developed=run('memory_dev_candidate_v1','development',lesson,GROUPS)
    verification=compare(base,developed);write_once(OUT/'development_verification.json',verification)
    print('DEVELOPMENT_VERIFICATION '+json.dumps(verification),flush=True)
    if not verification['accepted']:
        print('Candidate rejected; no memory configuration qualifies for held-out evaluation.',flush=True)
        return
    vb=run('memory_validation_baseline_v1','validation')
    vm=run('memory_validation_candidate_v1','validation',lesson)
    selection=compare(vb,vm);write_once(OUT/'validation_selection.json',selection)
    frozen=dict(selected='memory' if selection['accepted'] else 'baseline',
        lesson=lesson if selection['accepted'] else '',protocol_sha256=digest(OUT/'protocol.json'),
        selection_sha256=digest(OUT/'validation_selection.json'),test_updates_allowed=False)
    write_once(OUT/'frozen_test_configuration.json',frozen)
    print('FROZEN_TEST_SELECTION '+json.dumps(frozen),flush=True)
    tb=run('memory_test_baseline_v1','test')
    if selection['accepted']:
        tm=run('memory_test_selected_v1','test',lesson)
        result=compare(tb,tm);result['accepted']=None # Test is reporting only; never selection.
    else:
        result=dict(selected='baseline',outcomes={k:v['outcome'] for k,v in tb.items()},note='Memory rejected on validation; no memory model advanced to test.')
    write_once(OUT/'test_results.json',result)
    print('TEST_RESULTS '+json.dumps(result),flush=True)

if __name__=='__main__':main()
