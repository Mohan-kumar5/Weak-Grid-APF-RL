# Validation and release gates

Evidence levels: E0 design/assumption; E1 synthetic numerical unit test; E2 archived model outputs/reanalysis; E3 independently rerun same model; E4 new independently tested prospective scenarios; E5 real-time/HIL; E6 supervised hardware measurements, qualified safety and applicable conformity assessment. Passing one level never implies passing the next.

| Requirement | Method | Current evidence | Release gate |
|---|---|---|---|
| Data integrity | SHA-256 inputs, expected unique scenario keys, explicit outcomes | E2, local automated tests | Every public benchmark regenerates from versioned inputs |
| Harmonic algorithm | Synthetic exact reference, 50/60 Hz, DC offset, invalid inputs | E1 | Independent reference comparison and instrument method review |
| Source-grid sweep | SCR 1.5–10, X/R 1–10, 50/60 Hz, distortion severity, APF current budget | E1 analytic 960 cases | Cross-check with independent network/EMT solver |
| Original stage-1 simulation | Same gains, same operating points, fresh run outputs separate from archived data | rerun evidence in fresh verification if present | Complete 32-case table, log failures and differences |
| LUT integrity | All 15 CSV nodes vs MAT breakpoints/table; fresh phase A/B/C waveform metrics | script + recorded results where present | Matched results, tested interpolation and no extrapolation |
| Baseline fairness | Fully isolate APF branch in a separate model; compare gate-off with disconnected | gate-off verified in static audit only | Electrical isolation or exact documented passive path |
| Stability | Impedance/frequency response and nonlinear EMT transients | E0 | Independent stability review, multiple X/R and resonant cases |
| AI generalization | Entire operating-point folds, candidate action replay, future blind conditions | E2 retrospective; no online RL | Reproducible full training, leakage-free blind test, out-of-domain handling |
| Current limits and loss | Same RMS/peak rating across methods; switching/thermal and saturation data | E1 static RMS budget only | Current and thermal envelope plus independently protected fallback |
| Transients | Wind ramps, load step, sag/swell, frequency shifts, sensor noise/dropout | E0 | Overshoot, DC ripple, settling, recovery and failure cases |
| Imbalance | All phases, sequences, neutral current where applicable | E0/E3 only if fresh three-phase metrics run | Explicit unbalanced and four-wire validation |
| PQ measurement | Compare IEC-aligned grouping/window and class against calibrated reference | E0 | Applicable instrument and utility review |
| HIL and hardware | Qualified supervised isolated low-energy tests with separate protections | E0 | Approved risk assessment, repeatable timing/safety data |
| External adoption | Independent reproducibility PRs/issues and published use evidence | not yet verified | Genuine third-party feedback and sustained maintenance |

## Metrics schema
Record scenario ID, controller ID/version, run timestamp, input hash, seed, model hash, evidence class, solver/sample times, operating state (steady/transient), phase THD, individual harmonics, RMS voltage/current, DC-link mean/std/max/min, PF/TDD where applicable, peak/rated-current utilization, runtime, convergence and explicit PASS/FAIL/ERROR statuses. Store raw traces when owned and authorized. Do not substitute predicted values for measured data.

## Pre-registered next study
Freeze 50/60 Hz, SCR [1.5,2,3,4,6,10], X/R [1,2,5,10], parameter tolerances and disturbance profiles; choose a space-filling subset for EMT; independently reserve high-wind/weak-grid and unseen impedance combinations. Establish physical ratings and stability bounds before learning. Never select a policy using blind outcomes; all tuning uses training and validation only. Report paired scenario differences and uncertainty by scenario, not inflated significance from correlated sample points.

