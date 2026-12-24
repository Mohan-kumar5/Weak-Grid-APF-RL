# Benchmark findings | 24 Dec 2026

New offline work, executed using Python 3.13 on Windows. All 11 automated tests passed. Inputs are preserved and hashed in benchmark_summary.json. This is a reproducible analysis of archived simulations, not a newly executed Simulink or hardware experiment.

| Metric | Result |
|---|---:|
| Direct RL-selected gains: 15 mean THD | 2.809% |
| Fixed high-Kp: 15 mean THD | 2.857% |
| RL lowers THD vs fixed | 10/15 cases |
| RL mean paired difference | -0.049 percentage points |
| LUT: 15 mean THD | 2.807% |
| Maximum LUT-vs-direct THD difference | 0.080 percentage points |
| Direct RL above exploratory 5% | 2/15 |
| Fixed above exploratory 5% | 3/15 |
| Two designated holdout cases: surrogate MAE | 0.535 percentage points |

The advantage against the fixed baseline is small; extreme wind conditions remain challenging. Agreement of the LUT and direct runs is encouraging but does not establish controller robustness. The holdout set is too small to establish generalization.

## A new baseline on archived sweeps

Nine whole-condition folds, 189 held-out predictions in aggregate. All figures are THD percentage-point error.

| Predictor | MAE | RMSE |
|---|---:|---:|
| Global train mean | 1.730 | 2.111 |
| Condition-only 5-NN | 1.127 | 1.767 |
| Condition + gain 5-NN | 1.035 | 1.433 |

The simple gain-aware predictor improves this retrospective benchmark but remains inaccurate for many conditions. It is not an RL agent, not an optimization recommendation, and must not control equipment. More independent data, especially at higher wind output, model uncertainty and other grid impedances, is the next step. The grouped evaluation is an offline baseline distinct from the original two held-out RL cases.

See individual paired comparisons and out-of-fold predictions. The Python test output records numerical and data validation. Raw waveforms and physical evidence are not presently available.

