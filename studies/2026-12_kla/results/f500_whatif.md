# F 500 lower-bound what-if for the 500 rpm kLa (user 2026-12-09)

Generated 2026-12-09 11:56 by `scripts/f500_whatif.py` (results/f500_whatif.json).

**Lower-bound what-if from an unsettled run: NOT a calibrated prediction.** F 500 was stopped at 1.92 s before its holdup settled, and failed the acceptance rule; nothing here enters any calibration.

Holdup ratio F 500 (1.92 s, lower bound) / one-way 500 rpm: **R ≥ 1.25** (x ≥ 0.25) on free gas (outlet, inlet and trapped cells excluded on both sides; main), R ≥ 1.36 over the whole tank (includes F's trapped gas, which is not free; reference only). Source: results/f500_lower_bound.json.

Applied to the bubble part kLa_b at 500 rpm only (kLa_b ∝ holdup at the same k_L and bubble size); kLa_s, the 300 rpm calibration and y_h(0) = 5 % unchanged; apparent kLa recomputed with the same DO-probe model. The 95 % range is the S2 / S2b range scaled by the nominal ratio (approximate; the Monte Carlo was not re-run).

| calibration, model | measured (h⁻¹) | as reported: median [95 %] | what-if, R ≥ 1.25 (free gas): ≥ median [95 %] | vs measured | what-if, R ≥ 1.36 (whole tank) |
|---|---|---|---|---|---|
| Table 2, S2 fixed d_b | 3.70 | 2.44 [2.17–2.72] | ≥ 2.60 [2.32–2.90] (+7 %) | -30 %, -4.9 σ | ≥ 2.67 (-28 %, -4.6 σ) |
| Table 2, S2b break-up, cap 4 mm | 3.70 | 2.78 [2.33–3.35] | ≥ 3.04 [2.54–3.65] (+9 %) | -18 %, -3.0 σ | ≥ 3.15 (-15 %, -2.5 σ) |
| Fig. 1a, S2 fixed d_b | 3.81 | 2.63 [2.31–2.96] | ≥ 2.85 [2.50–3.20] (+8 %) | -25 %, -4.1 σ | ≥ 2.94 (-23 %, -3.7 σ) |
| Fig. 1a, S2b break-up, cap 4 mm | 3.81 | 3.15 [2.52–3.81] | ≥ 3.52 [2.81–4.25] (+12 %) | -8 %, -1.2 σ | ≥ 3.69 (-3 %, -0.5 σ) |

Reading: if F's settled free-gas holdup is at least its 1.92 s value, the one-way under-estimate of the 500 rpm holdup would raise the 500 rpm prediction by at least 7 % (S2) and 9 % (S2b) against Table 2. On this lower bound alone S2 stays 30 % and S2b 18 % below Table 2 (Fig. 1a: see the table). The gap would close further only if F's holdup keeps rising, which this run cannot show. Model vs model; how far the settled holdup lies above the 1.92 s value is unknown.

**F 400 deliberately not run (user 2026-12-09).** The queue rule (start F 400 when the 500 rpm check fails) was overridden on purpose: S2b already matches 400 rpm (+0.1 σ), F 400 would probably not settle in the time left (F 500 did not), and a 400 rpm run would not test the 500 rpm gap.
