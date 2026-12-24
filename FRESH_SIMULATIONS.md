# Fresh MATLAB simulation evidence | 24 December 2026

All 86 runs were executed on an isolated copy of the public models using MATLAB R2024b (24.2.0.2712019). The original MATLAB files and archived CSVs were preserved. The run scripts, checkpointed CSVs, relevant installed product versions and sanitized run logs are published separately. These are **simulation-only** results; not hardware, interconnection or certification evidence.

## A. Direct reproduction (32 runs)

32/32 original archived operating-point/gain combinations passed the declared screening tolerances (0.1 THD percentage point, 1 V DC mean). Maximum absolute phase-A THD difference was 1.22e-12 percentage points; DC mean and standard deviation matched to numerical precision in the CSV representation. Zero simulation errors. The environment initially warned about a user-path file shadowing the MATLAB mod built-in; remove the user path from the active batch session when reproducing. This warning is disclosed; outputs matched despite it.

- Run: reproduce_apf.m
- [Fresh sim results](fresh_verification.csv)
- [Run log](matlab_direct_run.txt)
- [Model configuration](model_runtime_config.txt), [relevant runtime version](matlab_runtime_environment.txt)

## B. LUT reproduction and gate-off control (30 runs)

The MAT lookup contains a **7×5 interpolated grid**, not just the 5×3 original CSV nodes. The maximum stored MAT gain versus the three-decimal CSV gain at the 15 shared nodes was 0.000497531. A first preflight initially assumed a 5×3 MAT grid; it stopped before simulation. After inspecting the MAT axes and adopting the appropriate rounding tolerance, all 15 LUT and 15 gate-off runs succeeded. Max LUT phase-A THD delta versus archives: around 1.09e-12 pp.

| Case | Number | Mean phase-A THD |
|---|---:|---:|
| LUT APF | 15 | 2.807% |
| PWM gate-off, bridge electrically connected | 15 | 14.956% |

The LUT phase-A metric is lower in 15/15 pairings. These results cannot be used as a fully disconnected APF baseline: the bridge remains electrically connected, potentially allowing passive conduction. The original model label is not proof of electrical isolation.

- [LUT integrity](lut_integrity.txt)
- [Fresh all-phase results](fresh_lut_gateoff.csv)
- [Run log](matlab_lut_run.txt)

## C. Prospective parameter study (24 new simulations)

Eight operating-point combinations were frozen in prospective_scenarios.csv before running the simulations. All use SCR values 2.5/3.5, wind-severity values between archived verification grid nodes, and X/R 2/5/10. Some wind and SCR points are interpolated MAT grid nodes, not necessarily unseen in original training. The scenario file SHA-256 is bf18847159f204a654c48af05004424802f30e7b00334b7d71bc1da8eae3039e.

Same physical model/output measurement; three methods: original low-gain default PI, original high-Kp fixed PI, and bilinearly interpolated original RL-selected gain table. No new tuning was performed against these results.

| Method | Mean worst-phase THD | Largest worst-phase THD |
|---|---:|---:|
| Default PI | 6.972% | 11.377% |
| High-Kp fixed PI | 2.218% | 4.738% |
| Interpolated RL table | 2.130% | 4.561% |

Interpolated RL-table gain selection outperformed original default PI in **8/8** new combinations and the stronger fixed high-Kp baseline in **5/8**. The improvement is modest compared to the stronger baseline: do not claim universal superiority. The observed results support further study of X/R and scenario transfer, not proof of unseen full-plant generalization.

- [Frozen scenarios](prospective_scenarios.csv)
- [24-run results](prospective_results.csv)
- [Run log](matlab_prospective_run.txt)

## D. Verification

Run `python -B validate_sim_results.py` to check the saved 86-run evidence, independent of MATLAB. [Machine-readable summary](fresh_sim_summary.json) includes data/model hashes. Automated tests also check original archived metrics, synthetic cases and model structure. Those tests do not rerun licensed MATLAB simulations.

All results arise in the same prescribed harmonic-source model family. Full wind/PV/BESS plant dynamics, independent simulators, controller saturation/stability, calibrated waveform instrumentation and supervised hardware tests remain required for industry use.

