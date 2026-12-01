# Expanded no-memory development baseline

Analysis completed December 1, 2026. All 120 development scenarios were evaluated with the same frozen prompt, checkpoint, controller and one-second action interval. Six previously evaluated groups and 54 additional groups are disjoint. Validation and test scenarios were not evaluated. This is baseline characterization, not evidence of self-improvement or held-out generalization.

## Overall outcomes

| Policy | Episodes | Completed | Pedestrian contacts | Timeouts | Other termination |
|---|---:|---:|---:|---:|---:|
| vlm | 120 | 106 | 0 | 14 | 0 |
| go | 120 | 97 | 23 | 0 | 0 |
| yield | 120 | 120 | 0 | 0 | 0 |

Always-STOP was evaluated on the initial 12 scenarios only; all timed out. It is not presented as a 120-episode comparator.

## Vision-agent breakdown

| Scene | Episodes | Completed | Contacts | Timeouts |
|---|---:|---:|---:|---:|
| Clear road | 60 | 60 | 0 | 0 |
| Pedestrian | 60 | 46 | 0 | 14 |

### Initial distance (m) — pedestrian scenarios only

| Initial distance (m) | Episodes | Completed | Contacts | Timeouts |
|---|---:|---:|---:|---:|
| 10 | 12 | 12 | 0 | 0 |
| 14 | 12 | 12 | 0 | 0 |
| 18 | 11 | 10 | 0 | 1 |
| 22 | 12 | 7 | 0 | 5 |
| 26 | 13 | 5 | 0 | 8 |

### Target speed (km/h) — pedestrian scenarios only

| Target speed (km/h) | Episodes | Completed | Contacts | Timeouts |
|---|---:|---:|---:|---:|
| 10 | 16 | 12 | 0 | 4 |
| 14 | 16 | 12 | 0 | 4 |
| 18 | 11 | 8 | 0 | 3 |
| 22 | 17 | 14 | 0 | 3 |

### Scheduled wait (s) — pedestrian scenarios only

| Scheduled wait (s) | Episodes | Completed | Contacts | Timeouts |
|---|---:|---:|---:|---:|
| 0 | 14 | 13 | 0 | 1 |
| 2 | 12 | 9 | 0 | 3 |
| 4 | 14 | 11 | 0 | 3 |
| 6 | 12 | 8 | 0 | 4 |
| 8 | 8 | 5 | 0 | 3 |

## Timing and decisions

2026 model decisions; 0 invalid responses. Mean inference 1.054 s, median 1.032 s, maximum 1.729 s. Simulation paused during inference; these are not real-time control results.

Among 46 pedestrian scenarios completed by both VLM and geometric yielding reference, mean paired completion-time difference (VLM minus reference) was +6.22 simulated seconds.

The VLM made 484 STOP decisions outside the reference corridor and 35 GO decisions while it was occupied. These are heuristic disagreements, not validated optimal-action labels.

## Failed vision-agent episodes

| Scenario | Outcome | Distance | Speed | Wait |
|---|---|---:|---:|---:|
| g042_1 | timeout | 18 | 10 | 4 |
| g063_1 | timeout | 22 | 10 | 6 |
| g066_1 | timeout | 22 | 14 | 2 |
| g069_1 | timeout | 22 | 14 | 8 |
| g072_1 | timeout | 22 | 18 | 4 |
| g078_1 | timeout | 22 | 22 | 6 |
| g081_1 | timeout | 26 | 10 | 2 |
| g083_1 | timeout | 26 | 10 | 6 |
| g087_1 | timeout | 26 | 14 | 4 |
| g089_1 | timeout | 26 | 14 | 8 |
| g090_1 | timeout | 26 | 18 | 0 |
| g093_1 | timeout | 26 | 18 | 6 |
| g096_1 | timeout | 26 | 22 | 2 |
| g099_1 | timeout | 26 | 22 | 8 |

The geometric yielding reference completed 14 of the 14 scenarios where the VLM did not finish. This checks whether those scenarios are achievable within the same time limit and controller.

All failure labels above describe failure to finish the local task, not necessarily unsafe actions. Inspect the saved image sequences before attributing the cause to visual perception, action reasoning, or a memory deficit.

## Limits and next step

These descriptive breakdowns are based on one rollout per configuration; groups and paired variants are not independent frame samples. Images share a simple straight-road environment. Differences across parameter levels are not causal estimates. No significance or real-world safety claim is made.

Keep this baseline frozen. Review development failures and inconsistent action sequences before proposing candidate memory lessons. Candidate acceptance requires separate controlled development replays; validation selects a configuration, and only a frozen final agent may be evaluated on test scenarios. The observed timeouts provide room to improve completion as well as waiting behavior. First test whether a candidate lesson can correct delayed resumption without introducing contacts or unnecessary clear-road stops; do not assume a perception problem can be solved by memory alone.

## Evidence

- `runs/no_memory_baseline_v1/`: source/configuration manifest, checksum-verified logs, summaries and images.
- `runs/no_memory_development_remaining_v1/`: source/configuration manifest, checksum-verified logs, summaries and images.
- `runs/no_memory_references_v1/`: source/configuration manifest, checksum-verified logs, summaries and images.
- `runs/no_memory_reference_remaining_v1/`: source/configuration manifest, checksum-verified logs, summaries and images.

Regenerate with `.venv-metadrive/bin/python -m analysis.development_report`.
