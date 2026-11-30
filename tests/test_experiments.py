import json
from pathlib import Path
import tempfile
import unittest
from experiments.storage import atomic_json, initialize_run, complete_episode, mark_complete
from experiments.run import load_plan, ROOT


class ResumeTests(unittest.TestCase):
    def test_resume_and_changed_identity(self):
        with tempfile.TemporaryDirectory() as temp:
            run = Path(temp)/'run'
            initialize_run(run, {'config':1})
            initialize_run(run, {'config':1})
            with self.assertRaises(ValueError):
                initialize_run(run, {'config':2})

    def test_only_complete_intact_episodes_can_skip(self):
        with tempfile.TemporaryDirectory() as temp:
            episode = Path(temp)
            atomic_json(episode/'summary.json', {'outcome':'success'})
            self.assertFalse(complete_episode(episode))
            (episode/'image.png').write_bytes(b'fixture')
            mark_complete(episode)
            self.assertTrue(complete_episode(episode))
            (episode/'image.png').write_bytes(b'corruption')
            with self.assertRaises(ValueError):
                complete_episode(episode)

    def test_frozen_paired_selection(self):
        _, rows = load_plan(ROOT/'experiments/configs/reference_pilot.json')
        self.assertEqual(len(rows),12)
        for group in {r['group_id'] for r in rows}:
            pair = [r for r in rows if r['group_id']==group]
            self.assertEqual({r['pedestrian'] for r in pair},{False,True})
            self.assertEqual({r['split'] for r in pair},{'development'})

    def test_reject_bad_timing_checksum_and_cross_split_selection(self):
        config = json.loads((ROOT/'experiments/configs/reference_pilot.json').read_text())
        for patch in [{'decision_interval_s':.15}, {'manifest_sha256':'invalid'},
                      {'group_ids':[999]}, {'policies':['go','go']}]:
            with self.subTest(patch=patch), tempfile.TemporaryDirectory() as temp:
                path=Path(temp)/'config.json'
                atomic_json(path,dict(config,**patch))
                with self.assertRaises(ValueError):load_plan(path)

if __name__=='__main__':unittest.main()
