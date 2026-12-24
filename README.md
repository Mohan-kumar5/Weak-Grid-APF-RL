# Weak-grid Wind Power Active Power Filter with RL-selected PI Gains

MATLAB/Simulink simulation study of power-quality improvement at the point of common coupling in a weak-grid wind-power system. It explores PI-gain search and a lookup table derived from reinforcement-learning-selected gains, comparing an APF case against no-APF and fixed-gain baselines across wind output and short-circuit ratio (SCR).

## What is included

- Simulink stage-1, lookup-table APF and no-APF models
- MATLAB scripts for gain sweeps, validation, lookup-table checks and wind-output comparisons
- Gain-table data, lookup-table MAT file and saved simulation CSVs/plot
- No MATLAB compiler cache, exam/coursework materials, backups, hidden settings or third-party installation files

## Evidence and limitations

The saved verification CSV contains 15 RL-selected cases, 2 held-out cases and 15 high-gain fixed baseline cases. These are recorded simulation outputs; they are not new runs, physical test results or a guarantee of grid-code compliance. Some simulated cases exceed the exploratory 5% THD reference. The trained gain-generation workflow is not included in the supplied folder, so end-to-end RL training reproducibility is not claimed.

## Requirements

MATLAB and Simulink with the required block/toolbox libraries. Exact version/toolboxes are not yet independently verified. Use a copy of the source files for testing; scripts can save generated data or models. No software or model is executed merely by opening this repository.

## Status

Academic simulation work in progress. Reproduction and further validation remain pending.

## License
Original project material is provided under MIT. MATLAB, Simulink and referenced MathWorks libraries are separate third-party products; their licenses still apply. No third-party software license is granted by this repository.


## Independent saved-data analysis

Run python analyze_saved_results.py with Python 3 from the repository root.
It reads verify_results.csv without MATLAB, checks finite values and unique
scenarios, then compares matched RL and fixed-gain cases and reports the
exploratory 5% THD threshold without assuming compliance. See
saved_results_analysis.txt for the actual output. This analyzes saved data;
it does not run Simulink or train an RL policy.
