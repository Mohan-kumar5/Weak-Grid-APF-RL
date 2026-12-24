# Weak-Grid APF RL
**Open research toolkit for adaptive harmonic mitigation in converter-rich electrical networks**

Weak grids, nonlinear loads and renewable converters present challenging harmonic and control interactions. This project combines original MATLAB/Simulink APF experiments, independent reproducibility checks, a free portable harmonic-network benchmark, offline gain replay, and a roadmap toward industrially relevant validation.

> Research prototype only. No hardware deployment, certified performance, verified commercial adoption, or grid-code conformity is claimed.

## Start in five minutes (free, no MATLAB)

Python 3.10+; no third-party packages needed.

```sh
python -B -m unittest discover -v
python -B validate_publication.py
python -B validate_sim_results.py
python -B harmonic_demo.py --input example_cases.json
```

Edit a copy of [example_cases.json](example_cases.json) to evaluate custom **balanced three-wire** harmonic spectra, nominal voltage/rating, SCR, X/R, 50/60 Hz and current-budget assumptions. The output is a simplified analytic screening result, not an equipment command or design rating.

Regenerate individual studies into a separate output directory:

```sh
python -B apf_benchmark.py --output ./local-run
python -B network_sweep.py --output ./local-run
python -B offline_policy.py --output ./local-run
python -B audit_models.py --output ./local-run/model_audit.json
```

## Evidence map

| Research component | Evidence | Where to find it |
|---|---|---|
| Historical direct-gain experiments | 32 recorded verification runs, 15 paired RL/fixed comparisons | [original verification](verify_results.csv), [initial benchmark](BENCHMARK_FINDINGS.md) |
| Archived grouped prediction | 189 rows, nine entire-condition folds | [summary](benchmark_summary.json), [predictions](grouped_cv_predictions.csv) |
| New synthetic harmonic network | 960 cases, 50/60 Hz × SCR × X/R × severity × current budget | [network summary](network_summary.json), [case records](synthetic_network_cases.csv) |
| New logged-action policy replay | Nine withheld conditions, candidate outcomes used only after selection | [policy summary](policy_summary.json), [folds](policy_folds.csv) |
| Model provenance | Three original SLX files read as ZIP/XML; saved parameters and gate-path checks | [audit](model_audit.json), [script](audit_models.py) |
| Fresh MATLAB R2024b replication | See [fresh simulation report](FRESH_SIMULATIONS.md) and [machine-readable summary](fresh_sim_summary.json) | [direct](fresh_verification.csv), [LUT/gate-off](fresh_lut_gateoff.csv) |
| Automated verification | [test log](industry_test_results.txt), [generated evidence verification](evidence_verification.txt) | `python -B -m unittest discover -v` |

## What we learned

- Archived RL-selected direct-gain mean phase-A THD 2.809% vs 2.857% for high-Kp PI (10/15 lower, five higher). The average improvement is small.
- The synthetic ideal current-constrained allocation has lower modeled PCC voltage THD than proportional allocation in all 528 nonzero partial-budget synthetic cases; this is a mathematical result within a linear model and not a deployable converter-control strategy.
- Offline gain replay uses a different original default PI baseline on archived sweep candidates. The selected logged action reduced the exploratory scoring objective in nine of nine conditions; no new RL training or online controller is claimed.
- Fresh MATLAB reproductions preserve all old data; see the simulation report. The source model uses prescribed harmonic-injection expressions rather than a validated complete wind-turbine model. The original gate-off bridge remains electrically connected. These findings are documented, not hidden.

## Research architecture and roadmap

```text
Scenario & evidence schema
           |
    +------+----------------------+
    |                             |
Free harmonic screening        MATLAB/Simulink EMT plant
    |                             |
Static bounded allocation      Fixed PI / lookup / new baselines
    +--------------+--------------+
                   |
        Offline assessment & reproducibility
                   |
    Future: robust learning / stability / HIL / independent review
```

[Industry literature and global scope](INDUSTRY_RESEARCH.md) · [Mathematical methods](METHODS.md) · [Validation matrix](VALIDATION_MATRIX.md) · [Roadmap](ROADMAP.md) · [Safety boundary](SAFETY_CASE.md).

Long-term use cases include renewable-rich weak distribution networks, industrial drives, EV charging, data centers and remote microgrids. Extend to unbalance, realistic converter plant models, resonant multi-node networks, current/thermal limits, dynamic disturbance handling, interoperable data and supervised HIL. None of these future systems is validated merely by the current experiments.

## MATLAB reproduction (separate working copy)

The original models were saved and run in MATLAB R2024b with relevant installed Simulink/Simscape Electrical libraries. Work on a disposable copy; original historical scripts may write result CSVs. Use a new output folder for each run.

```matlab
reproduce_apf('fresh-run',32)
reproduce_lut('lut-fresh',15)
prospective_apf('prospective-fresh',8)
```

[Reproduction guide](REPRODUCIBILITY.md) · [fresh simulation report](FRESH_SIMULATIONS.md) · [runtime environment](matlab_runtime_environment.txt). The newer scripts retain the original phase-A THD measurement for comparability, add three-phase metrics where indicated and use explicit status/error fields. Full independent turbine/generator physics, controller stability, waveform validation and standards-aligned measurement remain future work.

## Contribute and cite

Please try the [independent replication challenge](REPLICATION.md); reproducible corrections and negative results are welcome. See [contribution guide](CONTRIBUTING.md), [citation metadata](CITATION.cff), [change log](CHANGELOG.md) and [security/safety guidance](SECURITY.md).

MIT covers original contributions. MATLAB/Simulink and third-party libraries have separate licenses. No vendor, utility or standards organization endorses this project.

