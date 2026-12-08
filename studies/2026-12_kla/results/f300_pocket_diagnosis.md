# F 300 rpm: gas pocket at the lower impeller (diagnosis)

Generated 2026-12-06T11:34 by `scripts/pocket_diag.py` from the written fields of `studies/2026-12_kla/cases/twophase/mesh4_s071_2p` (two-phase, mesh 0.71, segment, probe, 200 mL, 300 rpm, 10 mL/min, d_b 3 mm). Pocket = cells with α > 0.3. Model results only.

**Gas flow number** Fl_g = Q_g / (N D³) = 1.85e-03 (Q 10.0 mL/min, N 5 s⁻¹, D 26.2 mm). This is far below the gas flow numbers at which pitched-blade impellers form large gas cavities (user's assessment; no literature threshold is computed here), so a pocket holding several % of the gas is suspect.

Sparger outlet: r 8.0 mm, azimuth 45°, z 13.7 mm.

## Pocket over time

| t (s) | cells α > 0.3 | pocket gas (mm³) | share of gas | α max | centroid r / z (mm) | azimuth (°) | hub region gas (mm³) / α max |
|---|---|---|---|---|---|---|---|
| 0.10 | 117 | 1.54 | 9.2 % | 0.46 | 7.3 / 20.9 | 31 | 9.89 / 0.46 |
| 0.20 | 234 | 3.22 | 9.6 % | 0.57 | 6.1 / 23.1 | 29 | 13.09 / 0.57 |
| 0.30 | 233 | 3.30 | 6.8 % | 0.59 | 5.9 / 24.1 | 30 | 13.90 / 0.59 |

## Is it fed straight from the outlet?

Mean α in 2 mm bins of a vertical column above the outlet (r ± 3 mm of the outlet radius, azimuth ± 45° of the outlet's), from the outlet up to the pocket centroid:

- t = 0.10 s (pocket azimuth -14° from the outlet): z 14 mm 1.4e-02, z 16 mm 4.2e-03, z 18 mm 3.8e-03, z 20 mm 3.2e-03
- t = 0.20 s (pocket azimuth -16° from the outlet): z 14 mm 1.4e-02, z 16 mm 4.2e-03, z 18 mm 4.0e-03, z 20 mm 3.1e-03, z 22 mm 3.5e-03
- t = 0.30 s (pocket azimuth -15° from the outlet): z 14 mm 1.4e-02, z 16 mm 4.2e-03, z 18 mm 4.0e-03, z 20 mm 3.1e-03, z 22 mm 5.7e-03, z 24 mm 2.3e-03

## Liquid velocity and pressure at the pocket

| t (s) | u_z pocket / shell (m/s) | u_θ pocket / shell (m/s) | ωr at the centroid (m/s) | u_r pocket | |U| pocket | p_rgh − mean at the same height (Pa) |
|---|---|---|---|---|---|---|
| 0.10 | -0.030 / -0.015 | +0.129 / +0.094 | 0.229 | +0.092 | 0.166 | -64.3 |
| 0.20 | -0.043 / -0.026 | +0.159 / +0.110 | 0.192 | +0.078 | 0.190 | -76.4 |
| 0.30 | -0.044 / -0.033 | +0.156 / +0.114 | 0.185 | +0.070 | 0.186 | -80.8 |

Bubble slip velocity (3 mm, terminal): 0.2985 m/s. A downward liquid velocity close to it holds bubbles in place (they rise at u_z + u_slip ≈ 0); a local pressure minimum (negative p_rgh deviation) collects gas, as in a vortex cavity behind a blade.

Reading guide: pocket directly above the outlet with a continuous α column → fed by the plume; strong downflow (u_z ≈ −u_slip) → held by the liquid; strong low pressure → held by a vortex. These numbers are the model's; the question is whether the model's pocket is physical at Fl_g ~ 2e-3 or a numerical accumulation (see results/d_crash_diagnosis.md for D; F's crash note in STATUS.md).
