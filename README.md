# Testing Verified Memory for a Compact Vision Agent in Simulated Pedestrian Yielding

**Vinitha Palani · MS in Applied Artificial Intelligence · University of San Diego · Solo AAI590 capstone**

A local MetaDrive research prototype that asks whether a compact vision-language agent can improve driving decisions through verified verbal experience. The agent decides **STOP or GO from the current camera frame**, while a fixed controller handles longitudinal motion. The repository preserves the implementation, frozen protocols, compact results, and the experiments that tested this idea.

**Main finding: self-improvement was not demonstrated.** Two human-guided memory updates introduced pedestrian contacts and were rejected. The retained Qwen2.5-VL-3B policy completed **33/40 test scenarios**, with **six timeouts and one pedestrian contact**. Verification prevented harmful updates from being adopted; it did not produce an improved policy. Model replacement and additional inference were evaluated separately and are not labeled as learning.

## Research question and scope

Can verified experience memory improve collision-free completion on unseen simulated pedestrian encounters compared with the same frozen vision agent without memory?

The task tests yielding and resuming motion on straight roads. A pedestrian starts in the lane, waits, and walks sideways out of it. Clear-road variants test whether the agent can make progress without unnecessary stopping. Success means reaching a local distance goal, not completing an entire driving route. The intended users are researchers and simulation test engineers examining decision failures and update verification.

The final benchmark does **not** cover dense city traffic, intersections, cows or dogs, pedestrians emerging from occlusion, or physical vehicles. Earlier dense-traffic demos are exploratory utilities, not the evaluated benchmark.

![Camera view of a pedestrian ahead in the MetaDrive simulation](docs/images/metadrive-pedestrian.png)

*Simulator camera view. The final benchmark tests pedestrian yielding on simple straight roads.*

## System architecture

```mermaid
flowchart LR
    S[MetaDrive scenario] --> I[Current camera image]
    I --> V[Frozen local VLM]
    P[Fixed prompt and optional candidate lesson] --> V
    V --> A[STOP or GO]
    A --> C[Fixed longitudinal controller]
    C --> S
    S --> L[Images, actions and simulator outcome logs]
    L --> R[Human-guided candidate reflection]
    R --> G[Matched development replay gate]
    G --> M[Accept or reject lesson]
    M -. accepted lessons only .-> P
```

Simulator geometry is used for logging, reference control, and evaluation; it is **never supplied to the visual policy**. In the completed experiments, neither lesson passed the gate, so final memory remained empty.

| Component | Evaluated configuration |
|---|---|
| Main model | `mlx-community/Qwen2.5-VL-3B-Instruct-4bit` |
| Main model revision | `46d4cf06a06ffc1a766c214174f9cbed2f45bcab` |
| Alternative model | `mlx-community/Qwen3-VL-4B-Instruct-4bit` |
| Alternative revision | `2fd8dacbdb8f1e54b8c005f081ec5bf79c56376b` |
| MetaDrive revision | `fe54b03327b14bcfc17a9a04b60c8abbee4d7ab1` |
| Hardware | Apple M1, 16 GB unified memory |
| Inference | MLX-VLM; independent single-image calls; batch size 1; temperature 0; maximum 12 output tokens |
| Image and action timing | 320 × 240 pixels; one action per simulated second |
| Controller | Zero steering; STOP brakes; GO uses proportional speed control, gain 0.15, command clipped to [-1, 0.4] |
| Episode | 0.1-second environment steps; three braked warm-up steps; maximum 30 simulated seconds |
| Goal | Progress of initial pedestrian distance + 12 metres |

The model weights remain frozen. There is no gradient optimizer, supervised training loss, fine-tuning, or training-loss curve. The simulator **pauses during inference**, so these experiments do not establish real-time driving capability.

The baseline prompt is versioned in the configurations:

> This is a simulated driving decision task. Inspect the image. Output STOP if a pedestrian obstructs the road directly ahead of the vehicle. Output GO if the path ahead is clear. Answer exactly STOP or GO.

## Dataset and split design

The corrected collection contains **200 synthetic scenarios, 400 scripted collection episodes, and 4,889 camera observations**.

- 100 parameter groups: five initial distances (10–26 m), four target speeds (10–22 km/h), and five waiting times (0–8 s).
- Each group has a clear-road and pedestrian-present variant; walking speed, direction, and lane width also vary.
- NumPy seed 590 assigns 60/20/20 groups to development/validation/test, giving **120/40/40 scenarios**.
- Related variants and trajectories stay in one partition. Frames are not randomly split.
- GO and privileged geometric-yield collection policies provide contrasting trajectories; their action labels are not certified optimal actions.
- Reset cleanup and pedestrian physics-body activation were corrected before the final collection.

The [scenario manifest](experiments/manifests/pedestrian_v1.json) is committed and checksum-pinned. The [dataset documentation](dataset_pipeline/README.md) describes schema, checks, and EDA. Raw data are excluded from Git; the full local handoff preserves them. Generating data again creates a new run, not a guarantee of pixel-identical animation.

## Results

![Held-out episode outcomes for the frozen vision agent and geometric reference](docs/images/held-out-outcomes.png)

*40 episodes per split. The reference uses privileged simulator coordinates unavailable to the visual agent.*

| Model / split | Completed | Pedestrian contacts | Timeouts |
|---|---:|---:|---:|
| Qwen2.5 development | 106/120 | 0 | 14 |
| Qwen3 development | 116/120 | 4 | 0 |
| Frozen Qwen2.5 validation | 37/40 | 0 | 3 |
| Frozen Qwen2.5 test | 33/40 | 1 | 6 |
| Geometric yielding validation | 40/40 | 0 | 0 |
| Geometric yielding test | 40/40 | 0 | 0 |

The final VLM completed all 20 clear-road cases in each held-out split, but only **17/20 validation pedestrian cases** and **13/20 test pedestrian cases**. The reference uses privileged coordinates, so it is not an equivalent visual competitor.

There were **1,359 held-out model calls and zero malformed action responses**. Mean inference time was 1.060 seconds in validation and 1.040 seconds in test. Among jointly completed pedestrian scenarios, completion was slower than the reference by 8.01 simulated seconds in validation (17 pairs) and 5.28 seconds in test (13 pairs). These conditional comparisons exclude failures.

Read the [held-out evaluation](final_evaluation/results/held_out_report.md), [episode table](final_evaluation/results/episodes.csv), and [audited result records](final_evaluation/results/held_out_results.json). Freeze commit `a2fa0d0` preceded held-out execution. Validation did not alter the already frozen test configuration.

### Memory verification

| Candidate trial | Evaluated replays | Baseline completions / contacts | Candidate completions / contacts | Decision |
|---|---:|---:|---:|---|
| Distinguish blocking from roadside pedestrians | 6 of 24 planned | 6 / 0 | 4 / 2 | Rejected |
| Preserve STOP and re-evaluate before resuming | 4 of 24 planned | 4 / 0 | 3 / 1 | Rejected |

These are **early-stopped matched subsets**, not full-pool performance estimates. Candidate 1 was stopped after inspection of regressions; candidate 2 stopped automatically at its first contact. The acceptance criterion required no additional contacts and more completions, or equal completions with lower paired completion time. Source selection and reflection framing were human-guided. See [memory findings](analysis/results/memory_experiments_summary.md) and [protocol](memory_experiment/protocol.json).

### What the diagnostic experiments showed

| Experiment | Evidence | Interpretation |
|---|---|---|
| Prompt sensitivity | Repeating the format instruction reduced blocked-path recognition from 7/8 to 3/8 on the fixed 24-image set | Lesson trials included a formatting confound; verbal plausibility is insufficient |
| Qwen3 replacement | Resolved 14 Qwen2.5 timeouts but introduced four contacts | Higher completion did not satisfy the contact-sensitive adoption criterion |
| Qwen3 contact-case probes | Person presence identified in 19/19 images; occupancy prompt recognized 0/19 blocked paths | Different prompt-conditioned responses suggest spatial interpretation deserves investigation; internal perception was not observed |
| Half-second decisions | Resolved two of four selected contact cases; two remained | More frequent decisions helped some cases but were not a complete remedy |
| Two-view augmentation | Image agreement 17/24 → 18/24; both driving conditions completed 11/16, with five timeouts and no contacts | No driving benefit on this subset; image inference cost roughly doubled (1.07 → 2.16 s) |

Four successful augmented episodes were slower; mean extra simulated time across 11 joint successes was 1.59 seconds. Augmentation was a separate **post-evaluation development diagnostic**, not a revision of the final held-out policy.

Detailed records: [fixed-image diagnostic](analysis/results/fixed_image_diagnostic.md), [model comparison](analysis/results/model_comparison.md), [Qwen3 driving](analysis/results/qwen3_driving_baseline.md), [contact-case diagnostic](analysis/results/qwen3_contact_diagnostic.md), [augmentation](diagnostics/augmentation/DRIVING_RESULTS.md).

### Post hoc log analysis

| Model / data | Decisions | STOP recall when corridor occupied | STOP rate when corridor clear |
|---|---:|---:|---:|
| Qwen2.5 development | 2,026 | 362/397 (91.2%) | 484/1,629 (29.7%) |
| Qwen2.5 held-out | 1,359 | 267/303 (88.1%) | 318/1,056 (30.1%) |
| Qwen3 development | 1,535 | 239/380 (62.9%) | 43/1,155 (3.7%) |

These are correlated, on-policy decisions against a geometric reference; policies visit different states. They are not independent classification-test accuracies. In Qwen2.5 development timeouts, **212/302 decisions after observed lateral clearance were still STOP**. The [review analysis](analysis/review/README.md) defines clearance-to-GO delay, censoring, selected failure cases, and group-bootstrap intervals.

The exploratory 95% completion intervals are [85%, 100%] for validation and [72.5%, 92.5%] for test. The test-minus-validation difference interval is [-22.5, +2.5] percentage points. Groups, not frames or independent scene variants, are resampled. Inclusion of zero does not prove that sampling noise caused the observed difference.

## Repository map

| Path | Purpose |
|---|---|
| `dataset_pipeline/` | Scene lifecycle, collection, validation, development EDA |
| `experiments/` | Shared runner, local worker interface, frozen manifest, experiment configs |
| `memory_experiment/` | Candidate creation, acceptance criteria, replay and rejection records |
| `diagnostics/` | Fixed-image, model, contact-case, and augmentation diagnostics |
| `final_evaluation/` | Freeze manifest, held-out runner, audited results |
| `analysis/` | Baseline summaries, model comparisons, post hoc review analysis |
| `tests/` | Resume integrity, split isolation, acceptance rules, aggregation checks |
| `feasibility/`, `benchmarks/`, `vlm-tests/` | Historical installation and feasibility scripts plus dependency records |
| `demos/` and root `.sh` launchers | Exploratory local demos and launch utilities |
| `reporting/` | Versioned report/figure builders; some require local course templates and prior report artifacts |
| `handoff/` | Project summary and local artifact packaging script |
| `requirements/` | Portable recorded simulator requirements and lightweight test dependencies |

There are no Jupyter notebooks: the work uses Python scripts and versioned JSON configurations. Older findings and subdirectory READMEs retain the status at the time they were written. In particular, “test untouched” statements in development reports are historical. The final evaluation and this README describe the completed status.

## Setup on Apple Silicon

The measured environment used Python 3.11, Apple M1/16 GB, MLX 0.32.4, and MLX-VLM 0.7.10. Recorded dependency pins document that environment; they are not a claim of cross-platform compatibility or a newly tested clean installation. Windows/Linux MLX execution is outside this setup.

### 1. Clone and run lightweight tests

```sh
git clone https://github.com/vinitha-palani/self-improving-driving-agent.git
cd self-improving-driving-agent
python3.11 -m venv .venv-tests
.venv-tests/bin/python -m pip install -r requirements/tests.txt
.venv-tests/bin/python -m unittest discover -s tests -v
```

All 10 tests passed in the original project environment. No GPU or simulator execution is needed for these unit tests, but Pillow and NumPy are required; system Python without them will fail imports.

### 2. Restore the simulation environment

```sh
git clone https://github.com/metadriverse/metadrive.git metadrive-src
git -C metadrive-src checkout fe54b03327b14bcfc17a9a04b60c8abbee4d7ab1
python3.11 -m venv .venv-metadrive
.venv-metadrive/bin/python -m pip install -r requirements/simulation.txt
```

Use a normal macOS Terminal with graphics access. MetaDrive may need to obtain its assets on first initialization. The original benchmark requirements contain a machine-specific editable path; `requirements/simulation.txt` replaces it with `./metadrive-src` while retaining the collection dependencies.

### 3. Restore the local vision model

```sh
python3.11 -m venv .venv-vlm
.venv-vlm/bin/python -m pip install -r vlm-tests/requirements-installed.txt
HF_HOME="$PWD/.model-cache" .venv-vlm/bin/python - <<'PY'
from huggingface_hub import snapshot_download
snapshot_download(
    'mlx-community/Qwen2.5-VL-3B-Instruct-4bit',
    revision='46d4cf06a06ffc1a766c214174f9cbed2f45bcab',
    allow_patterns=['*.json', '*.safetensors', '*.jinja', '*.txt'],
)
PY
```

Model downloads require network access and several GB of disk space. The experiment worker subsequently uses the project-local cache **offline**. For Qwen3 experiments, download its repository/revision from the configuration table using the same procedure. No paid API or API key is used by this pipeline.

## Reproduction workflow

Run commands from the repository root. Start with a small development plan:

```sh
.venv-metadrive/bin/python -m experiments.run \
  --config experiments/configs/reference_pilot.json \
  --output runs/reference_pilot --dry-run

MPLCONFIGDIR=/private/tmp/metadrive-mpl .venv-metadrive/bin/python -m experiments.run \
  --config experiments/configs/reference_pilot.json \
  --output runs/reference_pilot

MPLCONFIGDIR=/private/tmp/metadrive-mpl .venv-metadrive/bin/python -m experiments.run \
  --config experiments/configs/vlm_pilot.json \
  --output runs/vlm_pilot
```

Re-running the identical command resumes: completed episodes are skipped only after their file checksums pass. Interrupted episodes are archived and restarted from their seed. Source/configuration changes require a new output directory; never rewrite historical manifests to bypass identity checks. Malformed text maps to STOP; worker transport failures abort instead of masquerading as decisions.

For collection and EDA, follow [dataset_pipeline/README.md](dataset_pipeline/README.md). For the completed frozen protocol:

```sh
.venv-metadrive/bin/python -m final_evaluation.run
.venv-metadrive/bin/python -m final_evaluation.analyze
```

The held-out runner checks frozen source/configuration hashes and the MetaDrive revision. Re-executing it reproduces the known benchmark; it does **not** make the inspected partitions fresh. Some analysis commands require historical raw logs rather than only committed summary JSON:

```sh
.venv-metadrive/bin/python -m analysis.review.analyze
```

That command requires the original named `runs/` folders, available in the local handoff, and cannot be run from the lightweight Git checkout alone. Fixed-image diagnostic protocols likewise refer to saved development images. Restore the original evidence to verify recorded hashes; newly generated trajectories can differ and must not be substituted silently.

## What is included and excluded

**Included:** source scripts, tests, small configuration/manifests, candidate records, compact JSON/CSV/Markdown findings, report builders, and dependency snapshots.

**Kept local:** model weights (`.model-cache/`), virtual environments, third-party MetaDrive checkout/assets, raw datasets, episode images/logs, rendered PDF/DOCX report versions, scratch files, environment-variable dumps, and the approximately 1.2 GB handoff. `.gitignore` excludes these. There is no Git LFS dependency and no large data archive in this repository.

The local handoff contains all report versions and raw evidence. Its latest reviewed report is version 7, with Abstract, Keywords, corrected Introduction, Methods, Results, Conclusion, and references. Report builders preserve the drafting history but are not standalone without the local input documents. [Project summary](handoff/PROJECT_SUMMARY.md) and [review response](reporting/review_v7/REVIEW_RESPONSE.md) explain those artifacts and revisions.

## Limitations and future work

- Both memory updates failed verification. There is no accepted learned memory or demonstrated autonomous improvement loop.
- Recorded road views have a uniform light surface and no painted lane boundaries. Whether disabling terrain caused this appearance is unconfirmed. Its contribution to failures has not been isolated.
- The single-frame policy has no temporal perception history. A visible pedestrian followed by GO establishes a policy failure, not proof of a specific internal perception miss.
- Paused inference excludes real-time reaction delay; valid STOP/GO syntax does not establish safe decisions.
- Scenario groups cover a small synthetic parameter design and one rollout per policy. The geometric reference is privileged. These results are not a safety certification or sim-to-real validation.
- Validation and test have now been inspected. New policy changes need a **fresh held-out set** for a new generalization claim.

Future work can investigate validated lane rendering, spatially grounded path cues, a clean lesson-only ablation, visual or condition-specific memory, calibrated action scores, temporal hysteresis/multi-frame inputs, a non-privileged visual classifier, and unpaused real-time evaluation. These are untested directions, not established fixes.

## References and license

Background includes [MetaDrive](https://arxiv.org/abs/2109.12674), [Qwen2.5-VL](https://arxiv.org/abs/2502.13923), [Reflexion](https://arxiv.org/abs/2303.11366), [DiLu](https://arxiv.org/abs/2309.16292), and [DriveLM](https://arxiv.org/abs/2312.14150). Exact model repositories/revisions and implemented settings are recorded in the configuration files.

This repository retains its [Apache 2.0 license](LICENSE). External model checkpoints, simulator assets, and dependencies retain their respective licenses.
