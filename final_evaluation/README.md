# Final frozen evaluation

The policy and procedure were committed in `a2fa0d0` before held-out inference.
Qwen2.5-VL-3B-Instruct 4-bit, original prompt, empty memory and one-second decisions
were retained after development. No adaptation candidate passed verification.

Both splits are complete: 40 validation scenarios and 40 test scenarios, each with
VLM and privileged yielding reference (160 total episodes). The source/configuration
freeze was enforced and every episode completion checksum was verified. Validation
was not used to change the already frozen test configuration.

- Validation VLM: 37 completions, 3 timeouts, 0 pedestrian contacts.
- Test VLM: 33 completions, 6 timeouts, 1 pedestrian contact.
- Yielding reference: 40 completions per split, no contacts or timeouts.

The reference sees privileged simulator geometry; it is not a visually equivalent
model. Baseline and retained policy are identical, not two independent conditions.
These results do not demonstrate self-improvement or real-world safety.

Read `results/held_out_report.md` and `results/episodes.csv`. The JSON result records
source episode checksum manifests. Raw images/events remain in the ignored local
`runs/final_validation_v1` and `runs/final_test_v1` directories.

Commands from project root:

```sh
.venv-metadrive/bin/python -m final_evaluation.run
.venv-metadrive/bin/python -m final_evaluation.analyze
```

The first command resumes only unchanged runs and verifies completed episodes
without rerunning them. Actual simulation needs macOS graphics/GPU access.
Do not tune using these results or relabel these partitions as untouched in future
experiments. Any further work must disclose prior exposure and use a fresh holdout
for a new generalization claim.
