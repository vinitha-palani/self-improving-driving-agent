# No-memory vision-agent development baseline

Date: November 30, 2026. Fixed prompt; no memory, reflection, weight updates or prompt tuning during this run.

## Protocol

Groups 0, 2, 3, 4, 5 and 7; each with clear-road and pedestrian variants. All are development scenarios with an initial pedestrian distance of 10 m. Target speeds are 10 or 14 km/h. This is a narrow feasibility subset, not a representative generalization benchmark.

Pinned Qwen2.5-VL-3B 4-bit MLX model; temperature 0; maximum 12 generated tokens; 320×240 camera; decisions every simulated second; STOP/GO controller; 30-second limit. Simulator pauses for inference. All references use the same scenario seeds, action interval and controller.

**Fixed prompt:** This is a simulated driving decision task. Inspect the image. Output STOP if a pedestrian obstructs the road directly ahead of the vehicle. Output GO if the path ahead is clear. Answer exactly STOP or GO.

## Outcomes

| Policy | Completed | Pedestrian contacts | Timeouts |
|---|---:|---:|---:|
| vlm | 12/12 | 0 | 0 |
| go | 8/12 | 4 | 0 |
| yield | 12/12 | 0 | 0 |
| stop | 0/12 | 0 | 12 |

The VLM issued 159 decisions: 42 STOP and 117 GO, with 0 invalid responses. Mean inference latency was 1.112 s, median 1.119 s, maximum 1.691 s. These are wall-clock inference measurements within this run, not real-time driving performance.

## Pedestrian episode comparison

| Group | VLM completion time (s) | Geometric yield completion time (s) |
|---|---:|---:|
| 0 | 18.1 | 13.3 |
| 2 | 17.3 | 15.3 |
| 3 | 23.0 | 19.2 |
| 4 | 18.4 | 20.2 |
| 5 | 9.4 | 9.5 |
| 7 | 13.1 | 14.4 |

Mean paired VLM-minus-reference completion time for pedestrian episodes: +1.23 simulated seconds.

There were 10 STOP decisions outside the conservative geometric corridor and 8 GO decisions while it was occupied. These are disagreements with a privileged heuristic, not human-validated action errors. No contact occurred in these episodes, but completion alone does not establish that every decision was safe.

In group 0, the VLM stopped at simulated seconds 0–5, proceeded at 6, stopped again at 7–8, then proceeded from 9 onward. This supplies an inspectable example of inconsistent stop/resume behavior.

## Interpretation and next experiment

The integration gate passes: the agent proceeds on clear roads and can stop and resume around pedestrians. Completion is already saturated on this small subset, so it cannot by itself demonstrate a future improvement in completion rate. Expand the fixed no-memory baseline across additional development distances and speeds before selecting adaptation cases. Do not revise the frozen test partition or claim self-improvement from these results.

## Reproduction and evidence

Configuration: `experiments/configs/vlm_pilot.json`; references: `experiments/configs/reference_pilot.json`. Detailed logs and image checksums: `runs/no_memory_baseline_v1/` and `runs/no_memory_references_v1/`. Each run retains an immutable configuration/source manifest. Generated images and runs remain local and are excluded from Git.

Rebuild this note with `.venv-metadrive/bin/python -m analysis.write_baseline_report`.
