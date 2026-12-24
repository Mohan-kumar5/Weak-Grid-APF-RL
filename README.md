# Weak-Grid APF RL | Adaptive harmonic mitigation research

An open MATLAB/Simulink research project exploring active power filters (APFs), weak-grid wind integration, and adaptive PI gain selection. The long-term goal is a **reproducible, independently reviewable platform** for robust power-quality control in inverter-rich networks.

## Start here

- [Research roadmap](ROADMAP.md) — from reproduction through rigorous benchmark design, constrained learning, stability analysis, and supervised HIL.
- [Reproduction guide](REPRODUCIBILITY.md) — free offline Python workflow and original MATLAB/Simulink workflow.
- [New benchmark findings](BENCHMARK_FINDINGS.md) — transparent negative and positive results from archived simulations.
- [Contribution guide](CONTRIBUTING.md) — expectations for reproducible evidence and review.

## Architecture

Wind power system + equivalent weak AC network → point of common coupling → voltage and DC-link measurements → PI-controlled APF compensation. Original model evaluates gain combinations across short-circuit ratio and normalized wind output. RL-selected gains are stored in CSV and lookup-table MAT files; the original end-to-end training pipeline is not present. The model set includes no-APF, direct-gain and lookup-table variants.

## Reproduce the free offline benchmark

Python 3.10+ (no third-party packages).
```sh
python -m unittest -v test_apf
python apf_benchmark.py --output ./local-run
```

- **11 independent automated tests passed** (synthetic harmonics and dataset invariants).
- **189 archived sweep rows**, evaluated using nine entire-condition hold-out folds with three offline predictors.
- **32 verification records**, including 15 paired direct RL/fixed cases and two designated held-out cases; **15 LUT records**.
- [JSON summary](benchmark_summary.json), [paired comparison](paired_benchmark.csv), [CV predictions](grouped_cv_predictions.csv), [test log](test_results.txt).

| Archived simulation method | Conditions | Mean voltage THD | Maximum |
|---|---:|---:|---:|
| Direct RL-selected | 15 | 2.809% | 7.076% |
| Fixed high-Kp | 15 | 2.857% | 7.137% |
| Lookup-table APF | 15 | 2.807% | 7.101% |

Direct RL was lower than fixed in 10 of 15 cases; five were higher. The small average advantage is not proof of superiority or compliance. The new portable analysis and tests do not rerun Simulink or train a policy.

## Original models and data

- model_stage1.slx, model_lut2.slx, model_noapf.slx
- MATLAB sweep, verification and lookup scripts; CSV gain tables, MAT lookup data and recorded results
- wind-sweep plot and historical saved-data analysis

MATLAB/Simulink and required block libraries are needed for EMT reproduction; exact toolbox and release dependencies remain to be documented by a controlled rerun. Keep historical data intact; use a disposable copy for original scripts.

## Project status and limitations

Academic prototype; no physical validation, peer review, adoption or grid-code compliance claim. Original 50 Hz method uses a two-cycle coherent window and exploratory 5% reference; applicable PCC voltage class, instrumentation and measurement periods must be assessed separately. Future work: full RL training reproduction, fair multi-controller comparisons, unseen scenarios, robust stability and constraints, hardware-in-loop under qualified supervision.

MIT license covers original project contributions. MATLAB/Simulink and third-party block libraries have separate licenses.

