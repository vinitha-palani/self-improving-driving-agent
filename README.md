# A self-improving vision agent for simulated driving decisions

Capstone prototype using MetaDrive and local Qwen2.5-VL-3B-Instruct (4-bit MLX).
The current implementation provides data collection, feasibility experiments,
and a shared experiment runner. Feedback-based memory adaptation is planned.

- [Experiment runner and resume instructions](experiments/README.md)
- [Dataset collection and validation](dataset_pipeline/README.md)
- [Feasibility protocol and limitations](feasibility/PROTOCOL.md)
- [Local VLM installation and smoke tests](vlm-tests/README.md)

Run commands from this directory. Virtual environments, model cache and the
MetaDrive checkout are local dependencies and are intentionally excluded from Git.
This is a simulation research prototype, not a real-vehicle driving system.
