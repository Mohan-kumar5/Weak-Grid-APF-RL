# Research programme | Weak-grid APF adaptive control

This project is an early-stage academic simulation framework, not a certified product. The objective is a **reproducible, internationally relevant study** of harmonic mitigation in inverter-rich weak AC networks. Prioritize engineering quality, negative results, and external replication over claims of novelty.

## Research questions
1. When do adaptive PI gains improve PCC voltage distortion over fairly tuned fixed PI parameters?
2. How do SCR, wind output and grid impedance angle change stability, DC-link behavior and harmonics?
3. Can an offline-trained constrained policy generalize to entire unseen operating conditions and uncertainty ranges?
4. Is a smaller, bounded gain scheduler preferable to an RL policy on real-time compute, robustness and interpretability?

## Milestones and evidence gates
| Stage | Scope | Completion evidence |
|---|---|---|
| R0 (recorded) | Original Simulink models, recorded sweeps and verification | Archived files, input checksums |
| R1 (implemented) | Portable harmonic reference and grouped offline benchmark | Repeatable Python tests and saved evidence |
| R2 | Reproduce original 32 verification + 15 LUT runs with documented toolbox versions and unchanged inputs | New full run log, waveform archive, deviations with tolerances |
| R3 | Parameterized EMT benchmark: differing SCR and X/R, wind ramps, load steps, voltage unbalance, measurement noise, parameter drift, 50/60 Hz | Predeclared scenario IDs; controller-independent seeds; failure and runtime logs |
| R4 | Fixed PI, gain scheduling, grid/random search, constrained optimization and explicit RL implementations | Equal experiment budgets, grouped train/validation/test division, ablations, uncertainty |
| R5 | Frequency-domain/EMT stability, saturation and anti-windup, DC link and switching loss trade-offs | Stability margins or validated envelopes; no unsafe extrapolation; conservative reversion |
| R6 | Real-time processor-in-loop, then supervised low-energy hardware-in-loop | Repeatability, measured timing/jitter, fault response and safe test plan |
| R7 | External reproduction and research publication | Reproducible release, independent review, documented contributors and actual citations |

## Planned benchmark
- Preserve the 50 Hz original experiment as a historical baseline. Expand to explicitly separate 60 Hz cases rather than silently changing assumptions.
- Report all phases, PCC voltage THD, individual harmonics, fundamental RMS, current distortion/TDD with the appropriate reference, DC-link deviation/ripple, settling time, saturation and runtime. Distinguish failed runs from missing data.
- Record source/grid voltage and impedance, rated power and SCR definition, control sampling and solver step, PWM frequency, operating point and scenario seed. Sweep ranges are a proposed research design, not validated controller operating limits.
- Evaluate under independent scenarios, not shuffled individual gain rows; reserve a prospective blind grid not reused for tuning. Report worst cases and confidence intervals using scenario-level replicates.
- Do not implement online exploration on live power equipment. Any future HIL or hardware work requires qualified supervision, independent current/voltage protections, isolation, appropriate ratings and documented risk review.

## Standards and review
Read applicable editions and voltage class before drawing conclusions. [IEEE 519-2022](https://standards.ieee.org/ieee/519/10677/) addresses harmonic controls at PCC; [IEC 61000-4-7](https://webstore.iec.ch/en/publication/4228) addresses harmonic/interharmonic instrumentation; [IEC 61000-4-30:2025](https://webstore.iec.ch/en/publication/71611) addresses PQ measurement methods. The original 5% threshold is an exploratory reference only; the two-cycle algorithm is not a standards-compliant instrument. A future standards mapping and accredited measurement review are required.

## Maintainer plan
Use small reviewed changes tied to benchmark evidence; preserve recorded data and document origin, version and license. Solicit genuine academic replication after the reproducible release. No manufactured usage, stars or adoption claims.

