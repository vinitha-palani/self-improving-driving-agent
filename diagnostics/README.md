# Fixed-image prompt diagnostic

Run `python -m diagnostics.prepare`, `python -m diagnostics.run`, and
`python -m diagnostics.analyze` from the project root with `.venv-metadrive/bin/python`.
The second command launches the offline MLX worker and requires GPU access.

The protocol contains 24 development images × five conditions. It is immutable
on subsequent preparation. Images were inspected before inference. Ground truth
uses simulator corridor geometry and should be described as a diagnostic reference,
particularly for visually ambiguous lateral-clearance images on unmarked roads.

`results.json` preserves every raw response and per-condition breakdown. Source
images and checksum-protected individual responses remain in local `runs/`.
No validation/test images were used. The prospective Qwen3-VL comparison has not
been run; this diagnostic concerns the original Qwen2.5-VL-3B model only.
