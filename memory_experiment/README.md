# Feedback-memory experiments

Two bounded, human-guided reflection experiments were run using the frozen local
Qwen model. The experimenter selected the development failure, supplied simulator
feedback, and framed the requested lesson. The model produced the text. Neither
trial constitutes fully autonomous self-improvement or neural-network training.

- `candidate.json`: first lesson and exact reflection prompt.
- `protocol.json`: first verification protocol, fixed before replay.
- `early_rejection.json`: six matched completed episodes; rejected after two contacts.
- `candidate_v2.json`: revised lesson and full corrective reflection prompt.
- `v2/protocol.json`: second verification protocol.
- `v2/development_rejection.json`: four matched completed episodes; one contact.

`evaluate.py` and `evaluate_v2.py` implement development verification, conditional
validation selection, and freezing before final test. Both now exit on their saved
rejection records. The second evaluator automatically interrupts remaining replay
when a contact is observed; unfinished episodes are excluded. Validation and test
were not run because neither candidate passed development verification.

The baseline has no contacts across the entire 24-episode replay set, so observing
any candidate contact conclusively fails the no-increase criterion regardless of
remaining episodes. Early-stopped counts are not full-set performance estimates.

The current result is negative: these short appended lessons degraded behavior.
Do not label either candidate as accepted memory or deploy it as the selected agent.
A future development experiment should separate visual path-occupancy diagnosis
from memory retrieval, with a new versioned protocol. Do not tune using held-out
validation/test outcomes or overwrite these candidate records.

Generated simulator logs and images remain in `runs/memory_dev_candidate_v1` and
`runs/memory_dev_candidate_v2`. Both reuse the existing experiment worker and
controller without modifying them. The baseline prompt is preserved verbatim;
only an experience-memory paragraph and repeated output-format instruction were
appended. Thus these experiments test the complete prompt augmentation, not an
isolated claim about any one word in the lesson.
