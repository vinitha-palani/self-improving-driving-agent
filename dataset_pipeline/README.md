# MetaDrive pedestrian dataset pipeline

Run from the project root with Mac graphics access:

    MPLCONFIGDIR=/private/tmp/metadrive-mpl .venv-metadrive/bin/python dataset_pipeline/generate.py --pilot
    .venv-metadrive/bin/python dataset_pipeline/validate.py datasets/pedestrian_pilot
    MPLCONFIGDIR=/private/tmp/metadrive-mpl .venv-metadrive/bin/python dataset_pipeline/generate.py
    .venv-metadrive/bin/python dataset_pipeline/validate.py datasets/pedestrian_v1
    MPLCONFIGDIR=/private/tmp/metadrive-mpl .venv-metadrive/bin/python dataset_pipeline/analyze.py

Dependency addition: pandas==2.2.3 in the existing MetaDrive environment.
Generation resumes complete episode JSON files. After changing code/config,
archive the output directory before running; do not mix generator versions.

## Design
100 groups = 5 initial distances x 4 target speeds x 5 wait times.
Each group has clear-road and pedestrian variants, with go/yield rollouts:
200 scenarios, 400 episodes. NumPy seed 590 assigns 60/20/20 groups to
development/validation/test. Direction and walking speed vary by group, not
as fully crossed factors. Road width varies by seed; all roads are straight.
The pedestrian starts IN the lane, waits, then exits laterally. This is not
sidewalk-entry, occlusion, dense traffic, or unseen-road-topology coverage.

Go ignores pedestrians and targets the specified speed.
Yield stops while simulator geometry indicates a pedestrian within a 2.2 m
lateral corridor and no more than 3 m behind. This is a conservative privileged
reference, not a learned/VLM policy or a certified safety oracle.
Physics: 0.02 s x 5 substeps; three braked warmup steps before t=0.
Save 320x240 PNGs at t=0, every second, and terminal states (possibly fractional).
The CPU camera provides BGR data; cv2.imwrite stores normal PNG color.
The action field is the intended NEXT collector decision at the captured state;
it is not applied at terminal frames and is not an optimal-action label.
Success means reaching initial distance +12 m, not full-route completion.
Stop at human collision, local success, unexpected termination, or 30 s.

## Data roles
Agent inputs: images, timestamps, ego speed, past permitted observations/actions.
Simulator-only verifier fields: pedestrian forward gap and lateral position,
corridor occupancy, collisions, outcome. Never expose future frames, identifiers,
split labels or scenario wait parameters to the vision agent.
Pedestrian presence means spawned, not necessarily visible in every image.
Gap/lateral position are structurally null on clear roads; never impute them as 0.
Other fields record target speed, walking speed/direction, initial distance,
road width, progress, simulated duration, frame count and image SHA-256.

## Leakage and EDA
Keep paired variants and policies in one split. No random frame splitting.
Analyze development outcomes only. Reserve validation for tuning and test for a
frozen agent. Integrity checks may inspect test schemas without tuning on outcomes.
Retain within-group duplicate images to preserve trajectories. For image-only
training, deduplicate/reweight within development; treat episodes/groups as the
evaluation units, not independent frames. Correlations are descriptive and do
not establish causal effects or statistical significance.

## Audit trail
The first pilot caught missing cleanup of manually spawned pedestrians.
The initial full run revealed pedestrians remaining immobile after the scheduled
wait. Corrected collection disables physics-body deactivation and activates walkers.
Expanded pilot includes all four stalled development cases; validator now checks
movement after the wait, in addition to IDs, splits, timing, images and outcomes.
Initial run is retained in datasets/pedestrian_v1_initial_audit, excluded from EDA.
Repeat tests compare state/outcome reproducibility, not pixel-identical animation.

Outputs: config/scenarios JSON; episode and observation CSV/JSON; images;
runtime metadata; validation.json; development EDA CSVs, figures and summary.json.
This pipeline does not train or demonstrate self-improvement of the vision agent.
