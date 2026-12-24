# Safety and reliability boundaries

This software is research-only. It does not connect to, command, authorize or protect electrical hardware. Do not use its predicted gains, static allocations or simulation parameters as operational settings.

| Hazard / failure | Why it matters | Proposed engineering mitigation and evidence |
|---|---|---|
| Wrong grid impedance estimate | Wrong compensation and possible resonant instability | Estimate uncertainty, impedance scan, independent stability analysis; reject outside validated envelope |
| Excess converter current | Device or conductor damage | Independent measured overcurrent protection, rating-specific peak and RMS limits, constrained command plus anti-windup; HIL test |
| DC-link over/undervoltage | Capacitor/inverter failure | Supervised protective interlocks, rating-specific voltage bounds, verified fallback; test disturbance and sensor faults |
| Sensor clipping/dropout or phase error | Wrong harmonic/sequence estimate | Plausibility, timestamp and range checks; loss-of-signal fallback, consistency diagnostics |
| Controller or ML out-of-distribution | Unknown response | Hard bounds and support checks, conservative validated policy, no live online exploration |
| Software timing miss | Delayed or phase-shifted current injection | Measured real-time deadline, watchdog and safe fallback independent of ML |
| Multiple converters interact | Oscillation or power-quality degradation | Separate multi-inverter EMT and impedance assessment, staged testing and qualified review |
| Gate-off still connected | Passive diode conduction can compromise baseline | Explicit electrical isolation model and safe lab verification, not a gate-only assumption |
| Incorrect measurement/compliance assertion | False conclusion for utility or equipment | Calibrated instruments, actual PCC/voltage class and standard-specific measurement procedure |

Any future energized work requires trained supervision, isolated low-energy test setup, rated components, independent hardware protections, risk assessment and institutional permission. This project does not assert those items exist or provide a construction/commissioning procedure.

