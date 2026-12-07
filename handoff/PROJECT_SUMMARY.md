# Capstone project handoff

Vinitha Palani · University of San Diego · Solo AAI590 project
Snapshot created: December 4, 2026; reviewed update: December 7, 2026

## Start here

The latest cumulative report is in **latest_report/** as PDF and editable Word. It contains Introduction, Data Summary, Literature Review, Experimental Methods, Results, Conclusion, references, and figures. It is a course draft, not a claim of deployment readiness. The reviewed version adds Abstract and Keywords, reconciles the Introduction with implemented work, and includes post hoc log analysis and explicit rendering limitations.

**Main conclusion:** the project built and evaluated a reproducible local vision-agent driving pipeline, but did not demonstrate self-improvement. Two proposed memory lessons introduced pedestrian contacts and were rejected. The retained frozen Qwen2.5 policy completed 33/40 test scenarios, with six timeouts and one pedestrian contact. Later augmentation diagnostics did not change this frozen evaluation.

## Folder guide

| Location | Contents |
|---|---|
| latest_report/ | Version 7 PDF and DOCX for convenient access |
| project/deliverables/ | Every saved deliverable version, plus figures |
| project/output/pdf/ | CRISP-DM project management plan |
| historical_drafts/ | Earlier manuscript previews, draft PDFs, and template render retained from scratch work |
| project/ | Code, configurations, protocols, manifests, and supporting documentation with original relative paths |
| project/analysis/results/ | Development findings and model comparisons |
| project/final_evaluation/results/ | Audited validation/test results, episode CSV, and evaluation report |
| project/diagnostics/augmentation/ | Image and driving augmentation findings |
| project/datasets/ | Generated dataset files and collection evidence |
| project/runs/ | Raw experimental episodes, images, decisions, completion checksums, and worker logs |
| project/benchmarks/, feasibility/, vlm-tests/ | Local simulator/model feasibility and benchmarking evidence |
| project_history.bundle | Git history and committed source; no remote push is involved |
| SNAPSHOT.json | Exact source revision, simulator revision, and exclusions |
| FILE_MANIFEST.json | File inventory, sizes, and SHA-256 checksums |

Historical README files and findings describe their state when written. Statements such as “memory adaptation is planned” or “test untouched” in those files are historical, not the final status. Use this summary and final_evaluation/results/held_out_report.md for the final evaluation status.

## Work completed

1. Explored retail checkout verification and public-space monitoring, then scoped the capstone to a simulated pedestrian-yielding task with measurable feedback. Dense Bangalore-like traffic was considered but is not represented by the final benchmark.
2. Installed and benchmarked MetaDrive and local MLX vision-language inference on an Apple M1 Mac with 16 GB memory. Built demo and feasibility scripts.
3. Built a corrected collection environment, addressing reset cleanup and pedestrian physics-body activation. Generated 200 scenarios and 400 scripted episodes containing 4,889 camera observations.
4. Froze scenario groups into 120 development, 40 validation, and 40 test scenarios. Paired clear-road/pedestrian variants remain together. Performed development-only exploratory analysis and structural data checks.
5. Implemented a shared experiment runner with STOP/GO actions, fixed controller, pinned model/configuration identities, resumable logs, and checksum-verified completion markers.
6. Established the Qwen2.5 no-memory baseline and scripted references. Tested two human-guided model-generated memory lessons using matched development replay and contact-sensitive acceptance criteria.
7. Diagnosed prompt sensitivity on 24 fixed development images. Compared Qwen3-VL-4B on the same images and prompt conditions, then evaluated its full development driving baseline.
8. Investigated four Qwen3 contact cases using presence/occupancy prompts and a half-second action interval.
9. Froze the retained Qwen2.5 configuration before evaluating both held-out splits. Did not tune from their results.
10. Conducted a separate bounded test-time augmentation diagnostic after held-out evaluation, using original images and a fixed enlarged crop. Completed its gated 16-scenario development driving comparison.
11. Produced successive course report drafts, the CRISP-DM plan, reproducible report scripts, and the cumulative Results/Conclusion report. Ten code tests passed at the last experiment verification.

## Core experimental results

| Experiment | Completed | Contacts | Timeouts |
|---|---:|---:|---:|
| Qwen2.5 development | 106/120 | 0 | 14 |
| Qwen3 development | 116/120 | 4 | 0 |
| Frozen Qwen2.5 validation | 37/40 | 0 | 3 |
| Frozen Qwen2.5 test | 33/40 | 1 | 6 |
| Geometric yielding validation | 40/40 | 0 | 0 |
| Geometric yielding test | 40/40 | 0 | 0 |

The final VLM completed 20/20 clear-road cases in each held-out split, but only 17/20 validation pedestrian cases and 13/20 test pedestrian cases. Test contact occurred in g019_1. The geometric reference uses privileged information unavailable to the VLM and is not an equivalent visual competitor.

Memory candidate 1 completed 4/6 evaluated replay episodes with two contacts; its matched baseline completed 6/6 without contact. Candidate 2 completed 3/4 with one contact; baseline completed 4/4 without contact. These were early-stopped subsets of a planned 24-episode pool. No candidate memory was accepted, and no independent adapted policy reached held-out evaluation. Candidate generation was human-guided rather than an autonomous learning loop.

The 24-image Qwen2.5 diagnostic found 17 correct baseline decisions. Repeating the output-format instruction changed eight decisions and reduced blocked-path recognition from 7/8 to 3/8. Lesson conditions also repeated that instruction, so lesson meaning alone cannot explain the regression.

Qwen3 increased completion but introduced four contacts. On 19 selected pre-contact images, the presence prompt identified a person in all images, while the occupancy prompt recognized no blocked paths. These are prompt-conditioned outputs, not direct access to internal model representations. Half-second decisions resolved two of four selected contacts, leaving two.

Augmentation improved image agreement from 17/24 to 18/24, with no new false STOPs, but both driving conditions completed 11/16 scenarios with five timeouts and no contacts. Four successful episodes were slower; mean added simulated time among 11 joint successes was 1.59 seconds. Image inference cost roughly doubled from 1.07 to 2.16 seconds. Augmentation was not adopted.

## Final system and boundaries

- Qwen2.5-VL-3B-Instruct, 4-bit MLX, frozen weights and empty memory; pinned revision is recorded in final_evaluation/freeze.json.
- Current 320x240 camera image, original fixed prompt, independent requests, temperature 0, 12 generated tokens maximum, batch size one.
- One action per simulated second, zero steering, fixed proportional speed controller, 30-second limit, and a local progress goal.
- No gradient training, optimizer, loss curve, or demonstrated persistent learning. Model replacement, more frequent actions, and extra image views are not themselves self-improvement.
- Simulation pauses for inference. Held-out mean model latency was about 1.04–1.06 seconds, so results do not establish real-time vehicle control.
- The benchmark uses simple straight roads and scripted pedestrian departure from the lane, not dense traffic, cows/dogs, urban intersections, or real-world deployment.
- Each scenario has one evaluated rollout per policy. Counts are descriptive; no statistical superiority or safety guarantee is claimed.

## Report versions

- Introduction draft: project/deliverables/introduction/
- Data Summary standalone and cumulative drafts: project/deliverables/data_summary/
- Version 3 Background/Literature Review: project/deliverables/background/
- Versions 4 and 5 Experimental Methods: project/deliverables/methods/
- Version 6 Results and Conclusion: project/deliverables/results/
- Version 7 reviewed cumulative report: project/deliverables/review/ and latest_report/
- CRISP-DM project management plan: project/output/pdf/

## Reproduction and remaining work

Run code from **project/** after restoring the documented Python environments, pinned model checkpoints, and MetaDrive checkout. The model cache, virtual environments, third-party checkout, and environment-variable dump are intentionally not duplicated. Requirements and setup notes are preserved in the project. This folder is an evidence/source snapshot, not a ready-to-run installed environment. Archived report builders may reference original local course-template locations.

The Git bundle can be cloned into a separate directory using `git clone project_history.bundle restored_code`. Generated reports, dataset, and raw runs are stored alongside the bundle because they were excluded from Git.

No further tuning of the existing held-out splits should be presented as fresh generalization evidence. Future work should use a new held-out set and examine path representations, condition-specific memory, and independent verification. Before final course submission, incorporate any further instructor feedback and complete the presentation and repository packaging requirements. A recorded final presentation is not included because none was created in this workspace.

## Review revision

The reviewed title is **Testing Verified Memory for a Compact Vision Agent in Simulated Pedestrian Yielding**. The added audit reproduces frame-level corridor agreement rates and documents delayed resumption. It corrects the reviewer’s g060_1 remaining-distance estimate to 15.36 m and avoids attributing action failures to an unobserved internal perception mechanism. Grouped bootstrap intervals replace independent-episode Wilson intervals. See project/reporting/review_v7/REVIEW_RESPONSE.md and project/analysis/review/. No frozen policy settings or original evaluation outcomes changed.
