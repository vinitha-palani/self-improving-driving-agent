# Frozen held-out evaluation

The final policy is the pinned Qwen2.5-VL-3B-Instruct 4-bit model with the original driving prompt, no memory, one decision per simulated second, and the existing STOP/GO controller. Both proposed memory updates were rejected during development. The retained policy is therefore identical to the no-memory baseline; no separate adapted policy or improvement claim is reported.

The freeze was committed as a2fa0d0 before held-out execution. Validation and test each contain 40 scenarios from 20 disjoint groups, with clear-road and pedestrian variants. The configuration was not changed after either split. The privileged geometric yielding reference uses simulator information unavailable to the VLM.

| Split | Policy | Completed | Pedestrian contacts | Timeouts | Other terminations |
|---|---|---:|---:|---:|---:|
| validation | vlm | 37/40 | 0 | 3 | 0 |
| validation | yield | 40/40 | 0 | 0 | 0 |
| test | vlm | 33/40 | 1 | 6 | 0 |
| test | yield | 40/40 | 0 | 0 | 0 |

## Frozen VLM by scene type

| Split | Scene | Completed | Contacts | Timeouts |
|---|---|---:|---:|---:|
| validation | clear | 20/20 | 0 | 0 |
| validation | pedestrian | 17/20 | 0 | 3 |
| test | clear | 20/20 | 0 | 0 |
| test | pedestrian | 13/20 | 1 | 6 |

## Timing and response validity

| Split | Model calls | Invalid outputs | Mean inference (s) | Median inference (s) | Paired pedestrian completion-time difference (s) |
|---|---:|---:|---:|---:|---:|
| validation | 683 | 0 | 1.060 | 1.046 | +8.01 |
| test | 676 | 0 | 1.040 | 1.033 | +5.28 |

Time differences are VLM minus reference, restricted to pedestrian scenarios both completed; they exclude failures and are not overall efficiency estimates. The simulator pauses for inference, so latency does not establish real-time driving performance.

## Incomplete or contact episodes

| Split | Scenario | Outcome | Distance (m) | Speed (km/h) | Wait (s) |
|---|---|---|---:|---:|---:|
| validation | g048_1 | timeout | 18 | 14 | 6 |
| validation | g064_1 | timeout | 22 | 10 | 8 |
| validation | g094_1 | timeout | 26 | 18 | 8 |
| test | g019_1 | collision | 10 | 22 | 8 |
| test | g024_1 | timeout | 14 | 10 | 8 |
| test | g054_1 | timeout | 18 | 18 | 8 |
| test | g060_1 | timeout | 22 | 10 | 0 |
| test | g082_1 | timeout | 26 | 10 | 4 |
| test | g084_1 | timeout | 26 | 10 | 8 |
| test | g088_1 | timeout | 26 | 14 | 6 |

## Conclusion and limits

This held-out evaluation characterizes the retained frozen policy. It does not demonstrate self-improvement: neither candidate memory update passed development verification, and no adapted policy advanced to held-out testing. Verification prevented adoption of two harmful updates. Qwen3 model replacement improved development completion but introduced contacts and was not adopted.

Each scenario was run once per policy. Related clear/pedestrian variants share a group, and many images share the same simple road appearance. The holdout covers unseen parameter combinations within the simulated design, not novel road topology, dense urban traffic, or transfer to physical vehicles. Zero observed contacts, if present, must not be interpreted as a safety guarantee. Counts are descriptive; no statistical superiority claim is made.

No prompts, controller settings, memory, or model weights may be tuned based on these outcomes. Any future development must disclose prior access to these partitions and establish a new evaluation set before claiming fresh held-out evidence.

## Reproduction

Protocol and hashes: `final_evaluation/freeze.json`. Execute with `.venv-metadrive/bin/python -m final_evaluation.run` in a graphics-capable macOS session. Rebuild this report with `.venv-metadrive/bin/python -m final_evaluation.analyze`. Exact episodes and source completion hashes are saved in `final_evaluation/results/held_out_results.json`; image/action logs remain under `runs/final_validation_v1/` and `runs/final_test_v1/`.
