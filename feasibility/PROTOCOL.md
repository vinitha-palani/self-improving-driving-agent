# Feasibility protocol and limits

Purpose: decide whether the existing M1 + MetaDrive + local Qwen 3B stack merits further work. This is a smoke/pilot study, not the final capstone benchmark.

1. Environment: straight road, no background traffic, low-speed controller (15 km/h target). A pedestrian starts in the lane, waits six simulated seconds, then walks sideways at 1.2 m/s. Success is passing a local endpoint 12 m beyond its initial longitudinal position; this is not full-route completion. Timeout: 25 simulated seconds. Compare always-stop, always-go, and privileged reference that waits until the pedestrian clears the lane. Repeat exact scenarios twice.
2. Perception: 40 paired observations at 640x480; 20 with pedestrians and 20 without. Distances 8/12/18/24/30 m for development and 10/15/21/27/33 m for validation; lateral offset 0 or 1 m. Same background. Negative images are effectively repeated controls, not 20 independent scenes. Question and deterministic decoding fixed before results. No occlusion cases in this easy first gate.
3. Closed loop: 20 episodes; 10 development and 10 validation with distinct distances. Model sees camera image only, returns STOP or GO every second of simulated time. Simulator pauses during inference. Invalid outputs map to STOP and are logged. Both actions use the same straight-road controller. Labels and pedestrian timing are not provided to the model.
4. Feedback usefulness: only propose changes using development failures. Any manual correction must be labeled manual engineering, not autonomous self-improvement. Reserve final test scenarios for future work; current validation is a feasibility pilot.

Metrics: collision, local-goal completion, timeout, invalid decisions, model latency. A successful outcome is not proof that all actions were safe. No real-world deployment or Bengaluru-traffic claim is supported by these tests.

## Adaptive pilot change

Original direct-driving prompt was stopped early after its first completed development episode: 25 STOP decisions on a clear road, zero progress, timeout. An in-progress second episode was interrupted and is excluded. The planned 20-episode baseline was therefore not completed.

A manually authored diagnostic prompt now frames the task as pedestrian presence mapped to STOP/GO. It conservatively stops for any visible person, not only a person in the path; this is a change in decision semantics and is not a clean prompt-only performance comparison. This tests a possible perception-to-action fallback, not self-improvement. Pilot reduced to eight episodes (four development, four validation) to avoid repeating a systematic failure. No learned memory or weight update is used.
