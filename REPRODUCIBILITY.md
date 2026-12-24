# Reproduction guide

## Portable offline workflow
Requires Python 3.10+; standard library only. In the repository root:
```sh
python -m unittest -v test_apf
python apf_benchmark.py --output ./local-run
```
Outputs: JSON summary, paired 15-condition CSV, grouped-CV prediction CSV. Compare inputs using SHA-256 in the report; compare floating results with a small tolerance rather than expecting identical JSON byte order across implementations.

The sweep consists of nine wind/SCR groups of 21 rows each (189). The new baseline evaluates one entire condition at a time: remaining eight groups train the predictors; no holdout rows used for scaling. Predictors are global mean, five-nearest-neighbor using condition only, and five-nearest-neighbor using condition and four gain features. Fixed k=5; this is a baseline, not an optimized surrogate or an RL agent. No held-out group used to select hyperparameters. Predictions are only offline diagnostics.

The verification and LUT CSVs are historical outputs. Verification covers direct RL gains, two designated holdout conditions and fixed high-Kp gains; paired analysis compares like wind/SCR. The LUT comparison checks recorded interpolation implementation versus direct gains. No new EMT simulations are implied.

## Original MATLAB/Simulink experiment
Use a disposable copy of the repo because historical scripts write CSVs and some can create models.
1. Record MATLAB release, installed intersection of required block libraries, solver settings and model configuration. Confirm all model dependencies and inspect callbacks before running.
2. Run verify_rl_gains.m for 32 cases using the original CSV gain tables.
3. Run lut_all15.m for 15 LUT cases. Load rl_lookup_all.mat, verify breakpoints and table axes against the CSV.
4. Run wind_sweep.m for selected SCR with the original model pair. Test no-APF and APF measurement signals are the same quantity and point.
5. Record fresh output separately; preserve failed cases and errors. Compare archived results with justified predeclared tolerances. The full RL gain-training pipeline is missing and is a future reconstruction task; do not describe the supplied table as independently reproduced RL training.

## Independent waveform reference
apf_metrics.harmonic_thd projects uniformly sampled, integer-cycle data onto harmonic frequencies. It reports percentage of fundamental peak amplitude; harmonic RMS ratios are the same for coherent sinusoids. It rejects non-finite data, noncoherent windows, insufficient sampling and tiny fundamental. Synthetic tests cover exactly known 3% fifth + 4% seventh (5% THD) at 50 and 60 Hz, DC offsets, pure sine and invalid input. This tests the numerical method only; not live sensing, interharmonic grouping or standard compliance.

## Limits
Original scripts use first signal channel, 20 kHz interpolation, two cycles from 0.20 s, harmonics 2–50, and 800 V reference for the DC link. A variable-step waveform may have interpolation errors; require verified anti-aliasing and steady-state sampling. Do not infer grid code compliance from 5% alone.


## December 24 industry research expansion

Fresh model reruns are documented in FRESH_SIMULATIONS.md. The standalone Python tools now include a configurable analytic harmonic-network model, grouped gain-action replay, static model audit and independent evidence validator. Run `python -B -m unittest discover -v`, `python -B validate_publication.py` and `python -B validate_sim_results.py` for the complete portable suite. The original 32 direct runs and 15 LUT runs were freshly reproduced; 15 gate-off and 24 new prospective cases also ran successfully. Use new separate folders for each MATLAB reproduction. No physical validation or new end-to-end RL training is implied.

