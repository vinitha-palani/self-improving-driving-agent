# First feedback-memory experiment

One local-model-generated lesson was proposed from development failure g069_1.
The failure and reflection question were explicitly selected and framed by the
experimenter. This is a bounded model-generated memory experiment, not an autonomous
learning loop. No model weights were changed.

The fixed driving prompt was retained and the proposed lesson appended as memory.
No other controller, checkpoint, decoding, image, or timing settings changed.
The verification set was fixed at 24 development episodes before replay.

## Conclusive early rejection

6 episodes completed before the experiment was stopped. Baseline:
6 completed, 0 contacts.
Candidate memory: 4 completed,
2 contacts. These are matched partial-set counts, not
24-episode performance estimates. An interrupted episode is excluded.

New contacts occurred in g013_1, g004_1. In g004_1, the candidate chose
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
