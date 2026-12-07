# Post hoc review analysis

Post hoc; on-policy frames are correlated and policies visit different states. Corridor is a geometric reference, not a validated optimal-action label. No tuning or new rollouts.

| Model / split | Decisions | Blocked STOP / blocked | Clear STOP / clear |
|---|---:|---:|---:|
| qwen25_development | 2026 | 362/397 (91.2%) | 484/1629 (29.7%) |
| qwen25_held_out | 1359 | 267/303 (88.1%) | 318/1056 (30.1%) |
| qwen3_development | 1535 | 239/380 (62.9%) | 43/1155 (3.7%) |

Clearance uses the first nonterminal sampled frame with absolute pedestrian lateral offset >=2.2 m. Delay ends at the first subsequent GO command, not actual vehicle movement. Sampling is one second. Cases without a GO before episode end are censored, not assigned a zero delay. Conditional medians exclude censored cases. This is not a complete unnecessary-waiting measure.

- qwen25_development: 60 observed exits; 59 subsequent GO; 1 censored; conditional median delay 4.0 s.
- qwen25_validation: 20 observed exits; 20 subsequent GO; 0 censored; conditional median delay 7.0 s.
- qwen25_test: 19 observed exits; 18 subsequent GO; 1 censored; conditional median delay 5.5 s.

Development timeouts: 212/302 decisions after observed lateral exit were STOP.

Grouped bootstrap (20,000 resamples, seed 590): {"validation": {"completion": 0.925, "percentile_95": [0.85, 1.0]}, "test": {"completion": 0.825, "percentile_95": [0.725, 0.925]}, "test_minus_validation_95": [-0.22499999999999998, 0.025000000000000022], "replicates": 20000, "seed": 590}

These exploratory intervals resample the 20 scenario groups in each split. They are conditional on this small fixed scenario design and do not cover rollout randomness, model selection, or real-world deployment. The difference interval, not overlap alone, describes uncertainty in the split gap.
