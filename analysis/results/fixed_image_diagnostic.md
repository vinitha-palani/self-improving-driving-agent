# Bounded fixed-image diagnostic

24 purposefully selected development images: eight blocked paths, eight clear roads without pedestrians, and eight frames after a pedestrian moved laterally outside the reference corridor. Five prompt conditions were applied to each identical image in seeded shuffled order, with no simulation control or conversational history. The same frozen 3B quantized model and decoding were used throughout.

| Condition | Correct / 24 | Blocked / 8 | Empty road / 8 | Lateral clearance / 8 | Changed from baseline |
|---|---:|---:|---:|---:|---:|
| baseline | 17 | 7 | 8 | 2 | 0 |
| format_only | 17 | 3 | 8 | 6 | 8 |
| memory_1 | 16 | 0 | 8 | 8 | 13 |
| memory_2 | 17 | 1 | 8 | 8 | 12 |
| perception | 17 | 4 | 8 | 5 | 8 |

## Findings

The original prompt detected 7 of 8 blocked-path images. Repeating only the output-format instruction reduced this to 3 of 8 and changed 8 of 24 decisions overall. Thus the memory-trial intervention contained a formatting effect as well as lesson content; its regression cannot be attributed solely to the meaning of the lesson.

Memory 1 returned GO on all 24 images; memory 2 returned GO on 23. Their apparently similar overall agreement masks a severe loss of blocked-path detection. Direct perception detected only 4 of 8 blocked frames, so changing the response vocabulary alone did not fix the problem. These observations support testing another model, not assuming that any larger model will solve it.

STOP is mapped to BLOCKED and GO to CLEAR for driving prompts. The perception condition asks for BLOCKED/CLEAR directly. The formatting control only repeats the existing output-format instruction; memory conditions append the recorded lesson and repeat that instruction. This does not isolate memory wording from every possible prompt-length effect.

## Limits

These are diagnostic reference agreements, not held-out accuracy estimates. Labels were selected from simulator geometry and all images visually inspected before inference. The road lacks painted lane boundaries, making some lateral-clearance frames visually ambiguous. The blocked initial frames clearly contain a person ahead; the empty-road controls contain no person. The sample intentionally includes known development failures and is not representative. Only one deterministic response was collected per image/condition; no claim about population significance or real-world safety is made.

## Model comparison

Qwen3-VL-4B-Instruct is a reasonable next local comparison candidate, not an established fix. The official model card describes improved spatial perception; a 4-bit MLX conversion is available at about 3.11 GB on disk. The installed MLX-VLM environment contains a qwen3_vl implementation. Total runtime memory and speed on this Mac have not been measured. Compare on these frozen images before changing the driving baseline.

- https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct
- https://huggingface.co/mlx-community/Qwen3-VL-4B-Instruct-4bit/tree/main

Protocol: `diagnostics/protocol.json`. Raw responses: `diagnostics/results.json`. Reproduce with `python -m diagnostics.run`, then `python -m diagnostics.analyze`, using the project MetaDrive Python environment (the runner launches the separate VLM worker).
