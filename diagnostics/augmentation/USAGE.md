# Reproduce the bounded augmentation experiment

From the repository root:

```sh
.venv-metadrive/bin/python -m diagnostics.augmentation.run --prepare-only
.venv-metadrive/bin/python -m diagnostics.augmentation.run
.venv-metadrive/bin/python -m diagnostics.augmentation.analyze
# Only permitted if the predefined image gate passes:
.venv-metadrive/bin/python -m diagnostics.augmentation.drive
.venv-metadrive/bin/python -m diagnostics.augmentation.driving_report
```

The local model must already be cached. MLX and MetaDrive require access to the Mac GPU/graphics environment. Output directories are fixed to prevent accidental mixing of experiments. Completed inference and episode records are checksum-verified before reuse. The shared runner and final held-out configuration are unchanged; the driving adapter installs the two-view worker only within its own process. Its code hashes are pinned in driving.json.

Protocol: 24 existing development diagnostic images, 48 fresh independent image requests, followed only after a successful gate by 16 predefined development driving episodes. Crop rectangle (left=80, top=80, right=240, bottom=200) is resized from 160x120 to 320x240 with bicubic interpolation. Each view uses the original driving prompt and frozen Qwen2.5 checkpoint. STOP from either view vetoes GO; malformed output maps to STOP and fails the image gate. No scene coordinates enter inference.

The image gate was fixed before inference: correct at least one original missed obstruction, introduce no new false STOPs, and produce no malformed responses. No alternative crop or prompt is selected after inspecting results. All baseline driving episodes are existing completed development episodes matched by exact scenario dictionary. Their checksum manifests are included in driving_results.json.

Limitations: images and development scenarios were previously inspected. Cropping can remove needed context. The STOP-veto rule cannot resolve existing false STOPs on the same image. The two views share model errors. Simulator time pauses during model calls, so wall-clock inference costs are not equivalent to real-world stopping delays. This experiment does not update memory or weights and cannot demonstrate self-improvement. Held-out results remain the original frozen results.
