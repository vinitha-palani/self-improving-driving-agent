# Qwen3 contact-case diagnostic

Four development contact cases (groups 13, 18, 29 and 37) were selected before additional inference. The diagnostic uses all 19 pre-contact decision images and four initial clear-road controls. Each identical image receives the unchanged driving prompt, a person-presence question and a path-occupancy question in shuffled order. The model has no conversation history. No memory or online verifier is added. Labels are evaluation-only.

| Question | Correct on 19 pedestrian-path frames | Correct on 4 empty-road controls |
|---|---:|---:|
| driving | 1/19 | 4/4 |
| presence | 19/19 | 4/4 |
| occupancy | 0/19 | 4/4 |

On 18 of the 19 pedestrian images, the presence prompt answered YES while the driving prompt chose GO. On 0, the occupancy prompt answered BLOCKED while the driving prompt chose GO. These are cross-prompt behavioral disagreements, not access to a shared internal perception state.

Repeating the original driving question on the recorded images changed 0 of 23 decisions relative to the original episode logs.

## Timing ablation

The same four groups and their clear-road variants were replayed with the unchanged prompt and controller, changing only the decision interval from 1.0 to 0.5 simulated seconds. This increases observation/action frequency, not reasoning depth or candidate verification. Simulator time pauses for inference.

| Scenario | Qwen3 1 s | Qwen3 0.5 s | Qwen2.5 1 s | Geometric yield 1 s |
|---|---|---|---|---|
| g013_1 | collision (3.8 s) | collision (3.8 s) | success (17.4 s) | success (15.7 s) |
| g018_1 | collision (3.8 s) | success (12.8 s) | success (20.1 s) | success (16.3 s) |
| g029_1 | collision (5.7 s) | collision (7.1 s) | success (21.2 s) | success (18.5 s) |
| g037_1 | collision (4.7 s) | success (11.6 s) | success (18.0 s) | success (14.1 s) |

Half-second clear-road controls: {'success': 4}.

## Findings and next experiment

Person-presence recognition succeeds on all 19 pre-contact images, whereas the path-occupancy question labels none as blocked. The driving question repeats its original decisions exactly. These results indicate a prompt-conditioned relational/path-interpretation weakness on these selected cases, not simply failure to recognize a person. They do not reveal the model’s internal perception state or establish a universal cause.

The half-second interval avoids contacts in groups 18 and 37, but contacts remain in groups 13 and 29. Thus more frequent observations can help, but doubling decision frequency is insufficient. All four empty-road controls still complete successfully. Broader development regression testing is required before adopting this timing change.

Recommended next bounded experiment: clarify the vehicle’s intended path visually and test pedestrian position relative to that path on fixed development images, including both blocked and cleared states. Any path overlay must derive only from vehicle/camera/route information available at decision time, never from pedestrian coordinates or outcome labels. Treat this as an input-representation intervention, not learned memory or proof of self-improvement.

## Interpretation limits

The original contact trajectories contain repeated GO decisions while a pedestrian is visible ahead. None is explained solely by a pedestrian suddenly entering after the last observation. Presence/occupancy questions probe different prompt-conditioned outputs; a correct response to one does not prove the driving prompt has the same internal representation. Faster decisions can change the trajectory and image sequence, so the timing ablation is not an isolated test of numerical integration.

These are deliberately selected failures with correlated frames, not a representative accuracy or generalization estimate. The intervention is not self-improvement. No validation or test scenarios were used. Do not adopt a new prompt or shorter interval based only on these cases; first evaluate clear-road behavior and broader development regressions.

## Reproduction

Run `python -m diagnostics.contact_cases.prepare`, `python -m diagnostics.contact_cases.run_images`, then the experiment runner with `diagnostics/contact_cases/half_second.json`. Generate this report with `python -m diagnostics.contact_cases.analyze`. Use the project MetaDrive Python environment; inference uses the separate local VLM environment. Exact prompts and image checksums are in `diagnostics/contact_cases/protocol.json`.
