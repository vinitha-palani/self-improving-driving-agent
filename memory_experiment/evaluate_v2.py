"""Second development-only candidate; reject immediately on a new contact."""
import json,subprocess,sys,signal
from pathlib import Path
from memory_experiment.evaluate import BASE,GROUPS,ROOT,compare,read,write_once
from experiments.storage import complete_episode,digest
OUT=ROOT/'memory_experiment/v2'
OUT.mkdir(exist_ok=True)


def completed(path):
    rows={}
    for p in path.glob('g*'):
        if p.is_dir() and complete_episode(p):
            s=json.loads((p/'summary.json').read_text());rows[s['scenario']['scenario_id']]=s
    return rows


def run(name,split,lesson='',groups=None,early_reject=False):
    config=dict(BASE,split=split,group_ids=groups)
    if lesson:config['prompt']=BASE['prompt']+'\nExperience memory:\n'+lesson+'\nAnswer exactly STOP or GO.'
    path=OUT/(name+'.json');write_once(path,config)
    dest=ROOT/'runs'/name
    if early_reject and any(r['outcome']=='collision' for r in completed(dest).values()):return completed(dest)
    cmd=[sys.executable,'-m','experiments.run','--config',str(path),'--output',str(dest)]
    if split=='test':cmd.append('--allow-test')
    process=subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,text=True)
    rejected=False
    try:
        for line in process.stdout:
            print(line,end='',flush=True)
            try:row=json.loads(line)
            except json.JSONDecodeError:continue
            if early_reject and row.get('outcome')=='collision':
                rejected=True;process.send_signal(signal.SIGINT);break
        code=process.wait()
        if code and not rejected:raise RuntimeError(f'Run failed with exit {code}')
    finally:
        if process.poll() is None:process.send_signal(signal.SIGINT);process.wait()
    return completed(dest)


def main():
    if (OUT/'development_rejection.json').exists():
        print('Rejected candidate; held-out evaluation locked.');return
    record=json.loads((ROOT/'memory_experiment/candidate_v2.json').read_text());lesson=record['lesson']
    write_once(OUT/'protocol.json',dict(candidate_sha256=digest(ROOT/'memory_experiment/candidate_v2.json'),
        development_groups=GROUPS,criterion='No new contacts; more completions or equal completions with lower paired completion time.',
        early_reject_on_contact=True,validation_scenarios=40,test_scenarios=40,
        note='Second candidate generated using explicitly framed development feedback; no validation/test feedback used.'))
    b=read(ROOT/'runs/no_memory_baseline_v1')|read(ROOT/'runs/no_memory_development_remaining_v1')
    b={k:v for k,v in b.items() if v['scenario']['group_id'] in GROUPS};assert len(b)==24
    m=run('memory_dev_candidate_v2','development',lesson,GROUPS,True)
    matched={k:b[k] for k in m};verification=compare(matched,m)
    if len(m)<24 or not verification['accepted']:
        verification.update(status='rejected',completed_episodes=len(m),planned_episodes=24,validation_run=False,test_run=False)
        write_once(OUT/'development_rejection.json',verification)
        print('REJECTED '+json.dumps(verification),flush=True);return
    write_once(OUT/'development_verification.json',verification)
    print('VERIFIED '+json.dumps(verification),flush=True)
    vb=run('memory_validation_baseline_v2','validation')
    vm=run('memory_validation_candidate_v2','validation',lesson)
    assert len(vb)==len(vm)==40
    selection=compare(vb,vm);write_once(OUT/'validation_selection.json',selection)
    freeze=dict(selected='memory' if selection['accepted'] else 'baseline',lesson=lesson if selection['accepted'] else '',
        selection_sha256=digest(OUT/'validation_selection.json'),test_updates_allowed=False)
    write_once(OUT/'frozen_test_configuration.json',freeze)
    print('FROZEN '+json.dumps(freeze),flush=True)
    tb=run('memory_test_baseline_v2','test');assert len(tb)==40
    if selection['accepted']:
        tm=run('memory_test_selected_v2','test',lesson);assert len(tm)==40
        result=compare(tb,tm);result.pop('accepted');result['selection_changed_after_test']=False
    else:result=dict(selected='baseline',note='Candidate did not pass validation selection.',outcomes={k:v['outcome'] for k,v in tb.items()})
    write_once(OUT/'test_results.json',result);print('TEST '+json.dumps(result),flush=True)

if __name__=='__main__':main()
