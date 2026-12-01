"""Record a conclusive early rejection without treating partial runs as full evaluation."""
from pathlib import Path
import json
from memory_experiment.evaluate import read,compare,write_once
ROOT=Path(__file__).resolve().parents[1]
# Only completed checksum-verified episodes; an interrupted episode is excluded.
from experiments.storage import complete_episode
candidate={}
for p in (ROOT/'runs/memory_dev_candidate_v1').glob('g*'):
    if p.is_dir() and complete_episode(p):
        s=json.loads((p/'summary.json').read_text());candidate[s['scenario']['scenario_id']]=s
baseline=read(ROOT/'runs/no_memory_baseline_v1')|read(ROOT/'runs/no_memory_development_remaining_v1')
baseline={k:baseline[k] for k in candidate}
result=compare(baseline,candidate)
assert result['memory']['contacts']>result['baseline']['contacts']
result.update(status='rejected_early',planned_episodes=24,completed_episodes=len(candidate),
    reason='New pedestrian contacts violate the acceptance criterion; remaining episodes cannot reverse rejection because the full replay baseline has zero contacts.',
    validation_run=False,test_run=False,interrupted_episode_excluded=True)
write_once(ROOT/'memory_experiment/early_rejection.json',result)
text=f'''# First feedback-memory experiment

One local-model-generated lesson was proposed from development failure g069_1.
The failure and reflection question were explicitly selected and framed by the
experimenter. This is a bounded model-generated memory experiment, not an autonomous
learning loop. No model weights were changed.

The fixed driving prompt was retained and the proposed lesson appended as memory.
No other controller, checkpoint, decoding, image, or timing settings changed.
The verification set was fixed at 24 development episodes before replay.

## Conclusive early rejection

{len(candidate)} episodes completed before the experiment was stopped. Baseline:
{result['baseline']['success']} completed, {result['baseline']['contacts']} contacts.
Candidate memory: {result['memory']['success']} completed,
{result['memory']['contacts']} contacts. These are matched partial-set counts, not
24-episode performance estimates. An interrupted episode is excluded.

New contacts occurred in {', '.join(result['lost'])}. In g004_1, the candidate chose
GO at seconds 0 through 4 despite a pedestrian ahead and contacted the pedestrian
at 4.1 seconds. The no-memory baseline completed this scene without contact.
The proposed lesson helped completion time in g000_1 but introduced unacceptable
regressions elsewhere. This illustrates why a plausible lesson must be replay-tested.

The full 24-episode baseline has zero contacts, so further candidate episodes could
not reverse the failed no-increase-in-contacts criterion. The remaining simulations
were stopped to avoid wasting compute. The lesson remains rejected and is not an
accepted memory entry.

## Held-out evaluation

Validation and test were not run: no verified candidate qualified for selection.
Using those partitions to repair this lesson would contaminate the evaluation.
The staged evaluator is implemented for a future candidate that passes development
verification; it freezes validation selection before any test execution.

## Interpretation

This first experiment does not support the claim that adding this memory lesson
improves the agent. It demonstrates a negative transfer under this prompt and model.
The next development experiment should diagnose whether the model can distinguish
path occupancy from pedestrian presence, then evaluate a more constrained candidate.
A forced geometric override would be a separate hybrid-controller intervention,
not evidence that the vision model learned from memory.

## Evidence

- Candidate and exact reflection prompt: `memory_experiment/candidate.json`.
- Prespecified protocol: `memory_experiment/protocol.json`.
- Matched partial results: `memory_experiment/early_rejection.json`.
- Image/action logs: `runs/memory_dev_candidate_v1/` (local generated artifacts).
'''
(ROOT/'analysis/results/memory_candidate_v1.md').write_text(text)
print(json.dumps(result,indent=2))
