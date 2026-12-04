"""Isolated augmentation adapter over the unchanged shared driving runner."""
import json
import sys
from PIL import Image
from diagnostics.augmentation.run import ROOT, HERE, aggregate
from experiments.storage import digest
from experiments.worker import LocalWorker
import experiments.worker as worker_module
from experiments.run import main


class TwoViewWorker(LocalWorker):
    def decide(self, image, prompt):
        original = super().decide(image, prompt)
        crop_path = image.with_name(image.stem + '_crop.png')
        with Image.open(image) as im:
            assert im.size == (320,240)
            im.crop((80,80,240,200)).resize((320,240), Image.Resampling.BICUBIC).save(crop_path)
        crop = super().decide(crop_path, prompt)
        return dict(action=aggregate(original['action'],crop['action']),
            raw={'original':original['raw'],'crop':crop['raw']},
            invalid=original['invalid'] or crop['invalid'],
            inference_seconds=original['inference_seconds']+crop['inference_seconds'],
            views={'original':original,'crop':crop},crop_sha256=digest(crop_path))


if __name__ == '__main__':
    assert json.loads((HERE/'results.json').read_text())['gate_passed']
    config=json.loads((HERE/'driving.json').read_text())
    assert config['split']=='development'
    for name, checksum in config['augmentation_sources'].items():
        assert digest(ROOT/name)==checksum
    worker_module.LocalWorker=TwoViewWorker
    sys.argv=[sys.argv[0],'--config',str(HERE/'driving.json'),'--output',str(ROOT/'runs/augmentation_driving_v1')]
    main()
