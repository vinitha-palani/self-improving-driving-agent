# Two-view development driving comparison

| Outcome | Original | Two-view |
|---|---:|---:|
| success | 11 | 11 |
| timeout | 5 | 5 |
| collision | 0 | 0 |
| other_termination | 0 | 0 |

Same 16 development scenarios, original prompt, frozen Qwen2.5 model, 1-second decisions, 30-second episode limit, and unchanged controller. Baseline episodes are reused from the existing audited development runs. Simulator time pauses during inference; extra inference cost does not model real-time reaction delay.

| Scenario | Original | Two-view |
|---|---|---|
| g000_0_vlm | success | success |
| g000_1_vlm | success | success |
| g004_0_vlm | success | success |
| g004_1_vlm | success | success |
| g013_0_vlm | success | success |
| g013_1_vlm | success | success |
| g042_0_vlm | success | success |
| g042_1_vlm | timeout | timeout |
| g063_0_vlm | success | success |
| g063_1_vlm | timeout | timeout |
| g069_0_vlm | success | success |
| g069_1_vlm | timeout | timeout |
| g081_0_vlm | success | success |
| g081_1_vlm | timeout | timeout |
| g099_0_vlm | success | success |
| g099_1_vlm | timeout | timeout |

Among 11 jointly successful episodes, mean simulated completion delay was 1.591 seconds; 4 completed more slowly with augmentation.

Conclusion: this fixed augmentation produced no completion or contact benefit on this development subset, while increasing inference cost and delaying some completions. It is not adopted into the frozen agent.

This is a bounded, exploratory development diagnostic. No memory or parameter update occurred, and the existing held-out evaluation remains unchanged. Improvements here would require fresh held-out evaluation before claiming generalization.
