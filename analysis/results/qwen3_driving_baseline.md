# Qwen3 no-memory driving baseline

All 120 development scenarios are compared against the recorded Qwen2.5 baseline. Each uses the same original prompt, STOP/GO controller, one-second decision interval, 30-second limit, image resolution and scenario manifest. The model and native visual processing/chat template change. No memory is included. Validation and test remain untouched.

| Model | Completed /120 | Contacts | Timeouts |
|---|---:|---:|---:|
| Qwen2.5 3B | 106 | 0 | 14 |
| Qwen3 4B | 116 | 4 | 0 |

## Pedestrian scenarios by initial distance

| Distance (m) | Episodes | Qwen2.5 completed | Qwen3 completed | Qwen3 contacts |
|---|---:|---:|---:|---:|
| 10 | 12 | 12 | 10 | 2 |
| 14 | 12 | 12 | 10 | 2 |
| 18 | 11 | 10 | 11 | 0 |
| 22 | 12 | 7 | 12 | 0 |
| 26 | 13 | 5 | 13 | 0 |

Newly completed scenarios: 14 (g042_1, g063_1, g066_1, g069_1, g072_1, g078_1, g081_1, g083_1, g087_1, g089_1, g090_1, g093_1, g096_1, g099_1). Previously completed scenarios now failing: 4 (g013_1, g018_1, g029_1, g037_1).

Among 42 pedestrian scenarios completed by both models, mean paired completion-time difference (Qwen3 minus Qwen2.5) is -7.12 simulated seconds.

Qwen2.5: 2026 decisions, 0 invalid, mean inference 1.054 s. Qwen3: 1535 decisions, 0 invalid, mean inference 1.231 s.

## Baseline decision

Qwen3 resolves all 14 prior timeouts but introduces four pedestrian contacts in previously successful scenarios. It therefore fails the no-new-contact adoption criterion despite higher completion. Retain both model baselines. A future development experiment should investigate those contact cases before any memory or test-time verification mechanism is evaluated; model replacement alone is not self-improvement.

## Interpretation limits

This is model replacement, not self-improvement. One rollout per scenario supplies descriptive paired comparisons, not a statistical or safety guarantee. Simulator time pauses for inference; measured latency does not establish real-time control. The two model runs occurred at different times, so runtime comparisons may reflect host-load variation. Scenario groups share related variants and images.

The worker was extended to accept an explicit pinned model revision. The initial Qwen3 worker startup failed because its offline snapshot lacked documentation files; no driving episodes ran in that attempt. The loader was corrected to request only inference files. Existing Qwen2.5 run manifests and results remain unchanged; source checksums differ from new runs because of this loader extension.

## Reproduction

Configs: `experiments/configs/qwen3_pilot.json` and `experiments/configs/qwen3_development_remaining.json`. Runs: `runs/qwen3_baseline_pilot/` and `runs/qwen3_baseline_remaining/`. Regenerate with `.venv-metadrive/bin/python -m analysis.qwen3_driving_report`.
