# Development-only test-time augmentation diagnostic

Frozen Qwen2.5-VL-3B, original prompt, no memory. Original image plus a fixed central crop enlarged to the original resolution. STOP if either independent view says STOP.

| Image category | Original correct | Two-view correct |
|---|---:|---:|
| blocked | 7/8 | 8/8 |
| clear_road | 8/8 | 8/8 |
| clear_side | 2/8 | 2/8 |

Gate: PASS. Corrected missed obstructions: 1; new false STOP decisions: 0.
Mean inference time: original 1.066s; two sequential views 2.158s (excluding crop preparation and model startup).

The gate requires at least one corrected missed obstruction, zero new false STOP decisions, and zero invalid outputs. A fixed development driving comparison is eligible.

These 24 purposively selected, previously inspected development images are diagnostic evidence, not a generalization estimate. Cropping may remove road context and can create misleading apparent alignment. The conservative aggregation cannot correct existing false STOP decisions. Two correlated views do not constitute independent safety verification. This is additional inference compute, not learning or demonstrated self-improvement. Held-out evaluation is unchanged.
