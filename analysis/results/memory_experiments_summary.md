# Feedback-memory development verification

December 1, 2026. Two model-generated, human-guided lessons were tested against
matched no-memory development episodes. Both used the same frozen checkpoint,
controller, one-second action interval and simulator scenario seeds.

| Candidate | Completed replay episodes | Baseline completions / contacts | Candidate completions / contacts | Decision |
|---|---:|---:|---:|---|
| 1: distinguish blocking from roadside pedestrians | 6 of 24 planned | 6 / 0 | 4 / 2 | Rejected |
| 2: preserve STOP, re-evaluate each image before resuming | 4 of 24 planned | 4 / 0 | 3 / 1 | Rejected |

These are early-stopped matched counts, not full 24-episode performance estimates.
Candidate one was stopped after inspection revealed new contacts. Candidate two
was stopped automatically at its first contact. Because the full replay baseline
has zero contacts, further candidate episodes could not reverse the failed
no-increase-in-contacts criterion. Interrupted episodes are excluded.

Both lessons caused contact in g004_1, an in-lane pedestrian scene. Candidate one
also caused contact in g013_1. The first candidate repeatedly selected GO in g004_1
while the pedestrian remained ahead. The unchanged no-memory baseline completed
these scenes without contact. Earlier completion in a different episode did not
justify accepting these regressions.

## Held-out evaluation status

Neither lesson qualified as verified memory. Validation and test were not run.
The code supports validation selection followed by a frozen test comparison once
a future development candidate passes. No held-out performance or generalization
claim can be made from these trials.

## What the evidence supports

The current hypothesis is not supported by these two prompt-memory variants.
Plausible verbal advice can degrade the small vision model's decisions, and the
verifier successfully prevented adoption. This is useful negative evidence about
the present approach, not proof that every memory mechanism will fail.

The next development step should diagnose image-conditioned path occupancy and
prompt sensitivity before further lesson searches. In particular, compare decisions
on the same blocked/clear images with and without appended memory. Any structured
perception stage or geometric override would be a new system intervention requiring
its own baseline and cannot be presented as memory-only improvement.

Candidate text, exact reflection prompts, protocols and rejection records are in
`memory_experiment/`. Source episode selection and reflection framing were supplied
by the experimenter; these trials are human-guided, not an autonomous reflection loop.
