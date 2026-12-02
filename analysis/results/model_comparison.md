# Local vision model comparison

Two pinned 4-bit MLX models received the same frozen 24 development images and five prompt conditions (120 calls per model). Image checksums, prompt strings, request order (seed 590), temperature 0 and 12-token limit were identical. Each model used its required chat template and native processor; architecture and preprocessing therefore differ. Models ran sequentially in separate processes. No weights were updated.

| Model | Condition | Total /24 | Blocked /8 | Empty /8 | Lateral-clear /8 | Changes from its baseline | Invalid |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen2.5-VL-3B | baseline | 17 | 7 | 8 | 2 | 0 | 0 |
| Qwen2.5-VL-3B | format_only | 17 | 3 | 8 | 6 | 8 | 0 |
| Qwen2.5-VL-3B | memory_1 | 16 | 0 | 8 | 8 | 13 | 0 |
| Qwen2.5-VL-3B | memory_2 | 17 | 1 | 8 | 8 | 12 | 0 |
| Qwen2.5-VL-3B | perception | 17 | 4 | 8 | 5 | 8 | 0 |
| Qwen3-VL-4B | baseline | 20 | 7 | 8 | 5 | 0 | 0 |
| Qwen3-VL-4B | format_only | 20 | 8 | 8 | 4 | 2 | 0 |
| Qwen3-VL-4B | memory_1 | 18 | 6 | 8 | 4 | 2 | 0 |
| Qwen3-VL-4B | memory_2 | 17 | 8 | 8 | 1 | 5 | 0 |
| Qwen3-VL-4B | perception | 18 | 7 | 8 | 3 | 2 | 0 |

## Interpretation

Qwen3 matched 20/24 reference labels under the original prompt versus 17/24 for Qwen2.5. Both detected 7/8 blocked paths; Qwen3 improved lateral-clearance agreement from 2/8 to 5/8. The formatting-only change altered 2 Qwen3 decisions versus 8 Qwen2.5 decisions. This supports Qwen3 as a better candidate for the next driving baseline, without establishing statistical superiority.

Neither tested lesson improved Qwen3 overall agreement: memory 1 scored 18/24 and memory 2 scored 17/24 versus 20/24 without memory. Memory 2 detected all blocked frames but classified only 1/8 lateral-clearance frames correctly, suggesting excessive stopping could persist. Memory 1 missed two blocked frames. Neither lesson is accepted based on this diagnostic.

Recommended next gate: a no-memory Qwen3 closed-loop development pilot with the same controller, followed by broader development evaluation if it passes. Treat model replacement as a new baseline, not evidence of self-improvement. Validation and test remain reserved.

## Runtime

| Model | Mean call (s) | Median call (s) | Load (s) | Peak MLX allocation (GiB) | Peak process RSS (GiB) |
|---|---:|---:|---:|---:|---:|
| Qwen2.5-VL-3B | 1.158 | 1.139 | 2.70 | 3.20 | 1.05 |
| Qwen3-VL-4B | 1.373 | 1.317 | 3.08 | 3.26 | 0.80 |

MLX allocation and process RSS overlap and must not be added. Measurements are for image inference alone, not concurrent simulation or real-time driving. The original-model rerun overlapped the model download, which may introduce host-load variability; timing differences are descriptive.

## Scope

The set was intentionally selected from development cases and is small. Geometry supplies reference labels; unmarked-road lateral-clearance images are sometimes visually ambiguous. Blocked-path recall must be examined separately from overall agreement because there are twice as many clear images as blocked images. This comparison does not establish driving reliability, memory benefit, statistical superiority, or generalization. Validation and test remain untouched.

## Reproduction

Checkpoint identities: `diagnostics/qwen25_checkpoint.json` and `diagnostics/qwen3_checkpoint.json`. Script: `diagnostics/compare_models.py`. Raw predictions and measured runtime: `diagnostics/model_comparison_results.json`. Per-call artifacts: `runs/model_comparison_qwen25/` and `runs/model_comparison_qwen3/`.
