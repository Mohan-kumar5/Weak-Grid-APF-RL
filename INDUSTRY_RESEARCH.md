# Industry research brief | December 2026

## Vision: benchmark suite for weak-grid harmonic mitigation

The project should evolve from a single academic APF simulation into a portable, reproducible research toolkit for **network-dependent disturbance mitigation**. Modern converter-dominated networks need more than low THD at one setting: current limits, grid impedance, stability, unbalance, measurement quality and controller fallback all interact. The initial use case is a wind-related harmonic injection proxy; future systems should include PV/BESS inverters, drives, EV charging, data centers and islanded/rural networks. No present results validate those systems.

### Verified existing model and limitations
Static inspection of the three public R2024b SLX models shows:
- A source configured at 11 kV and 50 Hz with SCR-driven short-circuit level; 2 MVA 11/0.4 kV transformer; 100 km distributed line; 400 V load.
- Current-source harmonic proxy for wind-related distortion, fifth/seventh/11th/13th harmonic expressions multiplied by wind. Not a verified full turbine drivetrain, aerodynamic, generator or grid-side converter model.
- 10 kHz PWM, 5 us controller/plant sample time, 800 V nominal DC link, 5 mF capacitor. Some stored 60 Hz auxiliary settings remain; confirm their active role before claiming 60 Hz dynamic coverage.
- Original no-APF variant disconnects the PWM gate signal but leaves the bridge electrically connected. Treat it as gate-off unless isolation and passive conduction are separately verified.
- PI output saturation limits in at least one original model are unbounded; do not use these gains on hardware. No stability margin or protection validation is present.
- Original results log PCC phase-to-ground voltage and DC-link voltage; the historical THD calculation used phase A only. Extend to all phases and current/TDD.

## Research evidence and design implications

| Public source (verified title/abstract or official docs) | Implication for our work |
|---|---|
| [NREL Research Roadmap on Grid-Forming Inverters, NREL/TP-5D00-73476](https://www.nrel.gov/docs/fy21osti/73476.pdf) | Model fidelity, control interactions and validation are essential as inverter penetration increases. Distinguish grid-following APF and future grid-forming devices; do not equate them. |
| [A Stabilization Strategy Based on Grid Current Feedforward for the Harmonic Oscillation of APF System](https://ieeexplore.ieee.org/document/10418935/) | APFs may worsen distortion when load/grid resonance overlaps a compensated harmonic. Add impedance scans, active damping and standalone stability studies; harmonic-only improvements are insufficient. |
| [The Stability Analysis and Control Strategies of Multiparalleled SAPFs: A Comprehensive Overview](https://ieeexplore.ieee.org/document/10214669/) | Multi-filter interaction is a genuine future direction; add coordinated capacity and circulating-current tests before paralleling devices. |
| [A Lyapunov-Function Based Controller for 3-Phase Shunt Active Power Filter and Performance Assessment Considering Different System Scenarios](https://ieeexplore.ieee.org/document/9411846/) | Compare robust nonlinear alternatives and distribution-feeder scenarios, not only a single PI baseline. |
| [A Robust DC-Link Voltage Control Strategy to Enhance the Performance of Shunt Active Power Filters Without Harmonic Detection Schemes](https://ieeexplore.ieee.org/document/6870483/) | DC-link dynamics under sudden load changes and independent harmonic/voltage loops require dedicated transient metrics. |
| [A Robust Three-Phase Shunt Active Power Filter with Frequency Adaptive PR Controller and Sensorless Voltage Control](https://ieeexplore.ieee.org/document/10406769/) | Investigate frequency adaptive proportional-resonant control and unbalanced tests for both 50 and 60 Hz. |
| [Wan, Xu, Dragičević, Safety-Enhanced Self-Learning for Optimal Power Converter Control (2023 preprint)](https://arxiv.org/abs/2312.04158) | Unsafe exploration is unsuitable for physical converter control; learn in simulation, apply hard constraints, and validate offline/HIL before supervised equipment trials. |
| [MathWorks SPS migration guidance](https://in.mathworks.com/help/simscape-electrical/ug/upgrade-sps-models-to-use-simscape-blocks.html) | Preserve existing R2024b baseline; develop a separate native Simscape migration and compare voltage/current traces and numerical convergence. |
| [OpenDSSDirect.py](https://github.com/dss-extensions/OpenDSSDirect.py) and [DSS-Python](https://github.com/dss-extensions/DSS-Python) | Candidate free feeder-level harmonic analysis integration; verify versions/licenses and compare against analytic model before adding optional dependency. Not yet integrated. |

## Architecture and proposed modules

1. **Scenario and data interfaces:** versioned scenario IDs, SI-unit fields, explicit voltage base and SCR/X/R, separate synthetic/EMT/HIL/measurement sources.
2. **Free analytical screening:** balanced R-L harmonic phasor model with current-budget constrained allocation; compare proportional, ideal weighted and no compensation. Deliberately simplified; useful as an interpretable lower-bound baseline.
3. **EMT plant:** parametric source/transformer/feeder, explicit nonlinear load rectifier, PV/wind/BESS averaged and switching models, three-phase/three-wire and four-wire branches. R2024b compatibility then native Simscape migration, alternative open-source feeder adapter.
4. **Controller bank:** existing fixed PI and scheduled gains; symmetrical-component/PR, repetitive control, active damping, MPC and constrained learned gain proposals. Compare same current rating and tuning/data budget.
5. **Offline learning:** grouped scenario data split; contextual replay selects among known candidate actions; future offline policy with explicit states, actions, transitions, reward, independently frozen test scenarios. Reject out-of-support states; independent conservative fallback. No online exploration on a live converter.
6. **Metrics and assurance:** current/voltage harmonic spectrum, DC-link and phase stability, PF, transient settling, saturation, energy loss estimate, runtime/jitter, failure modes and protection. No threshold is certified without applicable standard review.
7. **Digital twin / HIL:** compare waveform predictions to real-time plant simulator, then isolated low-energy laboratory setup under qualified supervision, measured latency and independent hard protections. Do not deploy directly to an energized grid.
8. **Interoperability:** neutral CSV/JSON schemas, versioned data, optional feeder simulator and standardized export. Maintain MATLAB-free unit tests and generated evidence verification.

## International and industry use cases to validate
- India and Europe: 50 Hz weak distribution networks with renewable variability and industrial drives.
- North America: 60 Hz distribution/DER test feeders with distinct voltage and regulation requirements.
- Industrial plants/data centers/EV depot: nonlinear load steps, harmonic current budget, power factor, thermal constraints.
- Remote microgrid: weak/islanded operation, generation/load redistribution, phase imbalance. Distinguish APF from grid-forming voltage control.
- Multiple filters/DERs: network-control interactions, resonance and unequal rating; future research only.

## Standards map (scope, not certification)
- [IEEE 519-2022](https://standards.ieee.org/ieee/519/10677/): PCC harmonic control; apply actual voltage class, measurement and current-distortion reference, not universal 5%.
- [IEC 61000-4-7](https://webstore.iec.ch/en/publication/4228), [IEC 61000-4-30:2025](https://webstore.iec.ch/en/publication/71611): harmonics/interharmonics and PQ measurement instrumentation/methods. Existing two-cycle numerical method is exploratory.
- [IEEE 1547-2018](https://standards.ieee.org/ieee/1547/5915/), [IEEE 1547.1-2020](https://standards.ieee.org/ieee/1547.1/6039/): interconnection and relevant testing for DER interfaces, not automatically a test of a standalone APF.
- India: [CEA grid connectivity regulations](https://www.cea.nic.in/regulations-subcategory/3e846fd1-20fe-4964-8c2e-b15aef3aa712?lang=en) and [distributed generation connectivity](https://www.cea.nic.in/regulations-subcategory/4213ead3-7cfe-46fb-9b7a-4fa1501de6a7?lang=en). Verify applicable version, utility and voltage before any design requirement.

This review identifies research opportunities, not proof of novelty, international approval or an industry-ready product.

