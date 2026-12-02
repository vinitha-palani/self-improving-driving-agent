# Shared driving experiment runner

Uses the corrected dataset environment (awake pedestrian bodies, reset cleanup,
three braked warmup steps, fixed physics/controller) and a committed copy of the
200-scenario manifest. Configurations pin its SHA-256; splits are never regenerated.

From the project root, in a macOS Terminal with graphics access:

```sh
.venv-metadrive/bin/python -m experiments.run --config experiments/configs/reference_pilot.json --output runs/reference_pilot --dry-run
MPLCONFIGDIR=/private/tmp/metadrive-mpl .venv-metadrive/bin/python -m experiments.run --config experiments/configs/reference_pilot.json --output runs/reference_pilot
MPLCONFIGDIR=/private/tmp/metadrive-mpl .venv-metadrive/bin/python -m experiments.run --config experiments/configs/vlm_pilot.json --output runs/vlm_pilot
```

The reference pilot runs 12 development scenarios × three policies. The VLM pilot
runs the same 12 scenarios using one image and a fixed prompt per decision. It
uses the existing offline model cache, separate VLM virtual environment and
pinned checkpoint. No memory adaptation is implemented in this runner.

`collection_parity.json` runs eight episodes with decisions every 0.1 seconds to
match dataset collection. The pilot policies instead hold actions for one second,
so their outcomes need not match the collector's finer control interval.

Re-run the identical command to resume. Completed episodes are skipped only after
all recorded checksums pass. Interrupted episodes are archived and restarted from
their original seed; mid-episode physics state is not restored. Source/configuration
changes require a new output directory. A filesystem lock prevents simultaneous
writers. Worker startup/inference has a bounded timeout; transport/model failures
abort the episode and leave it resumable. Invalid textual decisions fall back to
STOP and are logged. Test execution requires both a test configuration and the
explicit `--allow-test` flag; do not use it before freezing the final agent.

Each episode contains decision images, flushed `events.jsonl`, atomic
`summary.json`, and a `complete.json` checksum manifest written last. Terminal
observations have no action and never invoke the model. Verifier geometry is
logged separately and is never sent to the VLM. Only the image and fixed prompt
cross the worker boundary. `run.json` records configuration, source checksums,
Python version and MetaDrive commit. Original logs remain in `interrupted/`.

Tests (no graphics/model needed):

```sh
.venv-metadrive/bin/python -m unittest discover -s tests -v
```

Dependencies: existing `.venv-metadrive`, `.venv-vlm`, `metadrive-src`, and
`.model-cache`. See `benchmarks/requirements-installed.txt` and
`vlm-tests/requirements-installed.txt` for installed package snapshots. Models,
third-party source, generated datasets, reports and run artifacts are not committed.

`worker_smoke.json` runs two single-decision episodes to check local worker wiring;
its 0.1-second limit is not a driving evaluation.

## Verification on November 30, 2026

Four automated tests passed for resume identity, corrupted-artifact detection,
paired split selection and invalid configuration rejection. Eight real simulator
reference episodes matched the existing dataset's outcomes and simulated durations;
terminal progress agreed within 0.001 m (collision physics can vary slightly).
Re-running that experiment skipped all eight completed episodes after checksums.
Two single-decision local VLM smoke episodes completed the image → worker → action
→ simulator → log path. These checks establish integration, not driving quality.

## Qwen3 baseline

`qwen3_pilot.json` and `qwen3_development_remaining.json` reproduce the same
120 development scenarios with the original prompt and controller, using the pinned
Qwen3-VL-4B-Instruct 4-bit checkpoint. The worker accepts an explicit model and
revision; omitted arguments retain the original Qwen2.5 defaults. Offline loading
requests inference files only, so absent model-card documentation does not prevent
loading an otherwise complete local checkpoint.

Changing worker source changes the run identity. Historical Qwen2.5 runs remain
intact, but resuming them requires their recorded source version; do not rewrite
their manifests to bypass that check. See `analysis/results/qwen3_driving_baseline.md`
for the paired comparison. No validation or test runs were conducted.
