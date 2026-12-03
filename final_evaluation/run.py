"""Sequential, resumable held-out evaluation with a precommitted freeze."""
import json,subprocess,sys
from pathlib import Path
from experiments.storage import digest,complete_episode,atomic_json
ROOT=Path(__file__).resolve().parents[1]
freeze=ROOT/'final_evaluation/freeze.json'
protocol=json.loads(freeze.read_text())
for source,expected in protocol['sources'].items():
    assert digest(ROOT/source)==expected,('Frozen source changed',source)
assert subprocess.check_output(['git','-C',str(ROOT/'metadrive-src'),'rev-parse','HEAD'],text=True).strip()==protocol['metadrive_commit']
for split in ['validation','test']:
    config=protocol['configs'][split];path=ROOT/config['path']
    assert digest(path)==config['sha256'],'Frozen configuration changed'
    out=ROOT/'runs'/('final_'+split+'_v1')
    args=[sys.executable,'-m','experiments.run','--config',str(path),'--output',str(out)]
    if split=='test':args.append('--allow-test')
    subprocess.run(args,cwd=ROOT,check=True)
    for sid in config['scenario_ids']:
        for policy in ['vlm','yield']:
            assert complete_episode(out/(sid+'_'+policy)),('Missing or corrupt episode',sid,policy)
    atomic_json(ROOT/'final_evaluation'/(split+'_completion.json'),dict(split=split,episodes=80,freeze_sha256=digest(freeze),all_checksums_verified=True))
    print('COMPLETE '+split,flush=True)
