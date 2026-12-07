# Response to capstone review

The review's main packaging concerns and numerical observations were checked against the template, report, source code, and completed episode records. Version 7 incorporates supported changes. No model, prompt, controller, rendering setting, split, or frozen evaluation was changed, and no new driving episodes were generated.

## Changes made

- Added Abstract and Keywords using the existing document's typography and two-column layout.
- Replaced the title with “Testing Verified Memory for a Compact Vision Agent in Simulated Pedestrian Yielding.”
- Rewrote the Introduction in completed-study terms: current frame only, two human-guided candidate lessons, 4,889 observations, and the actual measured outcomes. Removed the promise of a generic unnecessary-waiting metric.
- Referenced Figure 1 in the text and documented the uniform light road surface and absent painted lane boundaries. The effect of `show_terrain=False` remains unconfirmed; no causal attribution is made.
- Added one compact summary table covering development, validation, test, and privileged references.
- Updated the root README, handoff summary, and latest report. Historical drafts remain preserved.
- Recomputed the proposed decision-level analysis from checksum-verified logs. Terminal frames are excluded. Added counts, denominators, trajectory-dependence caveats, and a clearly labeled post hoc clearance-to-GO analysis.
- Added group-bootstrap uncertainty estimates that preserve paired scene variants, rather than treating 40 episodes as independent Bernoulli trials.
- Verified all 10 tests pass in `.venv-metadrive`; documented that interpreter to avoid the reviewer's system-Python/Pillow problem.

## Numerical checks and interpretation corrections

1. The review's rates reproduce exactly: Qwen2.5 development occupied-corridor STOP recall 362/397 (91.2%), false STOP 484/1,629 (29.7%); held-out 267/303 (88.1%) and 318/1,056 (30.1%); Qwen3 development 239/380 (62.9%) and 43/1,155 (3.7%). These are correlated on-policy frames, not independent test-image accuracy and not a controlled identical-state model comparison.
2. Development timeout episodes contain 212 STOP decisions among 302 decisions after observed lateral clearance (70.2%), confirming the review. First-GO delay is a one-second sampled command metric, with no-GO cases censored; it is not total unnecessary waiting or actual restart time.
3. In g019_1 the last four decision calls (6–9 seconds) are GO while the corridor is occupied. Gap is 7.15, 6.79, 5.34, and 2.79 metres. Lateral offset is 0, 0, 0, and 0.96 metres, respectively. Thus the review's “zero throughout” detail is inaccurate. A visible person plus GO establishes a policy failure, not a specific internal perception miss. The benefit of hysteresis is untested.
4. g048_1 reached 20.94 metres, beyond the initial pedestrian longitudinal position of 18 metres but 9.06 metres short of its 30-metre goal. g060_1 reached 18.64 metres toward a 34-metre goal, so it was **15.36 metres short**, not 3.4. Neither should be labeled a near-completion without applying the actual goal definition; “near-miss” also risks implying a narrowly avoided contact.
5. The independent-episode Wilson calculation is not adopted because scene variants share a parameter group. A 20,000-replicate grouped bootstrap (seed 590) gives validation [85%, 100%], test [72.5%, 92.5%], and test-minus-validation difference [-22.5, +2.5] percentage points. The last interval includes zero; this does not prove the difference was caused by noise, and interval overlap alone is not the inference criterion. These are exploratory intervals conditional on the small observed design, not rollout or deployment safety bounds.
6. Contact-based early rejection cannot be reversed by later safe episodes. Completing a larger replay after that criterion fails would not make that candidate acceptable. Future candidates can use larger/diverse pools, but existing partial replay counts remain explicitly labeled, and actual stopping behavior (manual inspection for candidate 1, automatic for candidate 2) is preserved.

## Future work rather than retroactive changes

Validated road rendering, token-score calibration, temporal hysteresis/multi-frame input, a clean lesson-only ablation, visual memory, a non-privileged learned visual baseline, and unpaused real-time simulation are reasonable future investigations. None is claimed to be an established remedy. Training a classifier would require development-only fitting and grouped leakage controls; token scores require measured calibration. Any new generalization claim needs new held-out scenarios. No final presentation recording was created by this review task.

## Reproduce

- `python -m analysis.review.analyze` under `.venv-metadrive` regenerates the audit and raw derived results.
- `reporting/review_v7/build.py` under the bundled document Python creates version 7 from version 6.
- The packaged document renderer generates the submission PDF and page images for visual inspection.
