# F 300 rpm: gas pocket at the lower impeller (diagnosis)

Generated 2026-12-07T01:37 by `scripts/pocket_diag.py` from the written fields of `studies/2026-12_kla/cases/twophase/segment_m071_300rpm_tube20_2p` (two-phase, mesh 0.71, segment, probe, 200 mL, 300 rpm, 10 mL/min, d_b 3 mm). Pocket = cells with α > 0.3. Model results only.

**Gas flow number** Fl_g = Q_g / (N D³) = 1.85e-03 (Q 10.0 mL/min, N 5 s⁻¹, D 26.2 mm). This is far below the gas flow numbers at which pitched-blade impellers form large gas cavities (user's assessment; no literature threshold is computed here), so a pocket holding several % of the gas is suspect.

Sparger outlet: r 20.0 mm, azimuth 45°, z 13.6 mm.

## Pocket over time

| t (s) | cells α > 0.3 | pocket gas (mm³) | share of gas | α max | centroid r / z (mm) | azimuth (°) | hub region gas (mm³) / α max |
|---|---|---|---|---|---|---|---|
| 0.10 | 35 | 0.77 | 4.6 % | 0.50 | 19.6 / 13.7 | 45 | 0.00 / 0.00 |
| 0.20 | 33 | 0.74 | 2.3 % | 0.50 | 19.6 / 13.7 | 45 | 0.00 / 0.00 |
| 0.30 | 38 | 0.85 | 2.4 % | 0.50 | 19.6 / 13.7 | 45 | 0.00 / 0.00 |
| 0.40 | 71 | 1.24 | 3.3 % | 0.51 | 12.5 / 27.2 | 38 | 0.00 / 0.00 |

## Is it fed straight from the outlet?

Mean α in 2 mm bins of a vertical column above the outlet (r ± 3 mm of the outlet radius, azimuth ± 45° of the outlet's), from the outlet up to the pocket centroid:

- t = 0.10 s (pocket azimuth +0° from the outlet): z 14 mm 2.2e-03
- t = 0.20 s (pocket azimuth +0° from the outlet): z 14 mm 2.7e-04
- t = 0.30 s (pocket azimuth +0° from the outlet): z 14 mm 1.0e-03
- t = 0.40 s (pocket azimuth -7° from the outlet): z 14 mm 4.9e-03, z 16 mm 2.2e-03, z 18 mm 2.1e-03, z 20 mm 1.7e-03, z 22 mm 1.8e-03, z 24 mm 1.9e-03, z 26 mm 2.7e-03

## Liquid velocity and pressure at the pocket

| t (s) | u_z pocket / shell (m/s) | u_θ pocket / shell (m/s) | ωr at the centroid (m/s) | u_r pocket | |U| pocket | p_rgh − mean at the same height (Pa) |
|---|---|---|---|---|---|---|
| 0.10 | -0.014 / -0.012 | +0.011 / +0.031 | 0.615 | +0.010 | 0.021 | -42.4 |
| 0.20 | -0.014 / -0.011 | +0.016 / +0.039 | 0.616 | +0.011 | 0.025 | -43.4 |
| 0.30 | -0.016 / -0.013 | +0.019 / +0.042 | 0.615 | +0.012 | 0.029 | -42.1 |
| 0.40 | -0.041 / -0.039 | +0.064 / +0.066 | 0.394 | +0.005 | 0.081 | -99.2 |

Bubble slip velocity (3 mm, terminal): 0.2985 m/s. A downward liquid velocity close to it holds bubbles in place (they rise at u_z + u_slip ≈ 0); a local pressure minimum (negative p_rgh deviation) collects gas, as in a vortex cavity behind a blade.

Reading guide: pocket directly above the outlet with a continuous α column → fed by the plume; strong downflow (u_z ≈ −u_slip) → held by the liquid; strong low pressure → held by a vortex. These numbers are the model's; the question is whether the model's pocket is physical at Fl_g ~ 2e-3 or a numerical accumulation (see results/d_crash_diagnosis.md for D; F's crash note in STATUS.md).
