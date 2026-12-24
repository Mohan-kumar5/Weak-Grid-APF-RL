# Methods: open harmonic screening and logged-policy benchmark

## Analytic model: assumptions and derivation
All harmonic phasors are **per-phase RMS amperes**. The balanced, three-wire network has nominal line-to-line RMS voltage V, rating S and SCR. A simple R-L source equivalent referred to the PCC is

- short-circuit capacity = SCR × S;
- fundamental impedance magnitude = V²/(SCR × S);
- R = |Z1| / sqrt(1 + (X/R)²), X1 = R × (X/R), L = X1/(2πf);
- Zh = R + jhX1.

For harmonic h, PCC disturbance voltage is Zh(Ih - Ch), with load current Ih and ideal compensating current Ch. Normalize total RMS harmonic voltage against assumed nominal fundamental V/sqrt(3). This does not solve fundamental voltage drop, reactive power or system dynamics.

For a fair constraint on total harmonic compensation RMS current B, first compare proportional cancellation Ch = αIh where α = min(1, B/||I||). Then minimize

    J = sum_h |Zh|² |Ih - Ch|²
    subject to sum_h |Ch|² <= B².

By the stationary conditions of this convex allocation objective, Ch = wh/(wh + λ) Ih, wh = |Zh|²; λ >= 0 is adjusted to meet the RMS constraint. For B >= ||I||, choose full cancellation and λ=0. The reference implementation bisects λ using normalized weights, returns an allocation within budget, and evaluates no/flat/weighted cases.

This result is an ideal mathematical comparison within the simplified model, not a demonstration of a feasible converter, an RL algorithm, actual stability or superiority in an industrial system. The comparison intentionally neglects shunt capacitors, network resonance, background voltage harmonics, transformer leakage/line capacitance unless folded into source impedance, switching/thermal constraints, harmonics outside the chosen set, current phase tracking errors, interharmonics and unbalance. The actual Simulink model retains its own network elements and cannot be treated as numerically identical.

The 960 synthetic cases cover 2 frequencies × 6 SCR × 4 X/R × 5 harmonic-severity levels × 4 current budgets. The 50/60 Hz variants hold the nominal impedance and X/R fixed, implying different physical inductance. Their equality under ideal steady-state phasors is expected. Research extension: fixed L comparisons, background harmonics, multi-node resonance, and multi-objective current and voltage distortion.

## Logged-action policy replay (not online RL)
The archived 189-row sweep evaluates nine conditions and 21 candidate gain vectors per condition. In each fold:
1. Remove the entire target condition from training.
2. Compute training-only ranges of wind, SCR and four gain features. Predict an illustrative cost with fixed five-nearest-neighbor averaging.
3. Select among the logged candidate gain vectors at the withheld condition using **predicted cost only**. The candidate menu is known; the measured outcomes are not used until evaluation.
4. Evaluate the selected logged action, original default PI, expected uniform-candidate cost and oracle minimum within that exact logged menu.

Cost = THD + 0.1 × |DCmean - 800| + 0.1 × DCstd + 10 × I(screen fails), where the exploratory screen is |DCmean - 800| > 8 V or DCstd > 8 V. These arbitrary research costs mix units intentionally; they are not design ratings or hard safety constraints. No policy is applied to live equipment or an unseen action. The test suite confirms changing held-out outcomes cannot change predictions/selection.

The archived sweep is not the same high-Kp verification dataset. Its original default gain baseline is intentionally labeled; do not compare the replay improvement directly with the high-Kp results. A stronger future policy must compare equally tuned robust controllers, explore constrained actions only in validated simulations, and evaluate frozen prospective conditions and transitions.

## Fresh EMT reproduction and prospective study
Use the original simulated plant and separate immutable archived CSVs. Historical metric: 0.20–0.24 s, 20 kHz resampling, 50 Hz harmonics 2–50. Fresh direct results reproduce the original numerical metric; additional LUT and prospective scripts log all three phases and DC-link statistics. The original model may be a wind-related harmonic proxy; generalization beyond its structure needs new plant models.

