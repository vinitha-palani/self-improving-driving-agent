import tempfile
import unittest
import json
from pathlib import Path
from analysis.summarize_run import summarize
from experiments.storage import atomic_json, mark_complete

class SummaryTests(unittest.TestCase):
    def test_terminal_frames_excluded_and_partial_episodes_ignored(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);atomic_json(root/'run.json',{'config':{}})
            episode=root/'g000_0_vlm';episode.mkdir()
            atomic_json(episode/'summary.json',dict(scenario=dict(group_id=0,pedestrian=False),
                policy='vlm',outcome='success',duration_s=2,final_progress_m=22))
            events=[dict(terminal=False,action='STOP',invalid=False,inference_seconds=1),
                    dict(terminal=False,action='GO',invalid=False,inference_seconds=3),
                    dict(terminal=True,action=None,invalid=False,inference_seconds=0)]
            (episode/'events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
            mark_complete(episode);(root/'g001_partial').mkdir()
            result=summarize(root)
            self.assertEqual(result['completed_episodes'],1)
            self.assertEqual(result['total_decisions'],2)
            self.assertEqual(result['mean_inference_seconds'],2)
            self.assertEqual(result['episodes'][0]['stop_to_go'],1)
