"""Development-only, resumable two-view diagnostic; never edits frozen evaluation."""
import argparse
import json
from pathlib import Path
import random
from PIL import Image
from experiments.storage import atomic_json, digest, initialize_run, mark_complete, complete_episode
from experiments.worker import LocalWorker

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = ROOT / 'runs/augmentation_v1'


def aggregate(original, crop):
    return 'STOP' if 'STOP' in (original, crop) else 'GO'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    protocol = json.loads((HERE / 'protocol.json').read_text())
    source = ROOT / protocol['source']
    assert digest(source) == protocol['source_sha256']
    manifest = ROOT / protocol['manifest']
    assert digest(manifest) == protocol['manifest_sha256']
    scenarios = json.loads(manifest.read_text())
    images = json.loads(source.read_text())['images']
    assert len(images) == 24
    for entry in images:
        assert all(s['split'] == 'development' for s in scenarios if s['group_id'] == entry['group'])
        assert any(s['group_id'] == entry['group'] for s in scenarios)
        assert digest(ROOT / entry['image']) == entry['image_sha256']
    initialize_run(OUT, {'protocol': digest(HERE / 'protocol.json'), 'runner': digest(Path(__file__)),
                         'worker': digest(ROOT / 'experiments/worker.py'),
                         'model_worker': digest(ROOT / 'feasibility/model_worker.py')})
    requests = []
    for entry in images:
        target = OUT / (entry['id'] + '_crop.png')
        with Image.open(ROOT / entry['image']) as im:
            assert im.size == (320, 240)
            im.crop(tuple(protocol['crop_box'])).resize((320, 240), Image.Resampling.BICUBIC).save(target)
        for view in ('original', 'crop'):
            requests.append((entry, view, ROOT / entry['image'] if view == 'original' else target))
    if args.prepare_only:
        print('Verified 24 development images; prepared 24 fixed crops.')
        return
    random.Random(590).shuffle(requests)
    pending = [(e,v,p) for e,v,p in requests if not complete_episode(OUT / (e['id']+'_'+v))]
    if not pending:
        print('All 48 verified decisions already complete.')
        return
    worker = LocalWorker(ROOT, protocol['worker'], OUT)
    try:
        for entry, view, path in pending:
            dest = OUT / (entry['id']+'_'+view)
            dest.mkdir(exist_ok=True)
            result = worker.decide(path, protocol['prompt'])
            atomic_json(dest / 'result.json', dict(image_id=entry['id'], kind=entry['kind'], view=view,
                expected='STOP' if entry['expected']=='BLOCKED' else 'GO',
                image_sha256=digest(path), **result))
            mark_complete(dest)
            print(entry['id'], view, result['action'], flush=True)
    finally:
        worker.close()

if __name__ == '__main__':
    main()
