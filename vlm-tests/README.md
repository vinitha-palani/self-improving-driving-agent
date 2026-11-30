# Local Qwen VLM smoke benchmark

Tested on Apple M1, 16 GB unified memory, macOS 15.5.
Model: mlx-community/Qwen2.5-VL-3B-Instruct-4bit.
Snapshot: 46d4cf06a06ffc1a766c214174f9cbed2f45bcab.
Environment: Python 3.11.4, MLX 0.32.4, MLX-VLM 0.7.10.

From the project directory run:

```sh
./run-local-vlm-test.sh
```

The launcher runs offline using the downloaded project-local cache. No environment activation or API key is needed. Run from a normal macOS Terminal with GPU access. Results are written to `results.json` in this directory. The model stays loaded across the three calls in a run.

## Measured results

- Model load: 2.80 seconds (excludes Python imports).
- 320x240 image: 5.67 seconds, 51 output tokens, 31.3 generation tokens/sec.
- 640x480 image: 4.55 seconds, 57 output tokens, 30.7 generation tokens/sec.
- Repeated 640x480 image: 4.47 seconds, 57 output tokens, 31.5 generation tokens/sec.
- Peak MLX allocation across these runs: 3.66 GB. This is not total system memory use.
- Model cache on disk: about 2.9 GB.

These are three smoke-test calls, not statistical latency estimates. Different prompts and output lengths prevent direct resolution-speed comparison. The simulator was not running concurrently. No real-time control, pedestrian-positive cases, fine-tuning, or driving correctness was tested.

## Qualitative findings

The model recognized some vehicles and the outdoor road setting. It invented unsupported lane-layout details, undercounted vehicles in the dense image, and described the road as empty despite mentioning vehicles. The repeated deterministic call produced identical text. This is evidence to validate perception carefully before using outputs for control; repeated agreement is not a correctness verifier.

Use this installation for offline perception experiments and paused-simulation decision loops. Do not interpret this smoke test as evidence of reliable driving.
