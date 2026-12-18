# One-way bubble model: test on the mesh-0.71 single-phase case (item 6c)

Generated 2026-12-09 02:15 by `scripts/bubble_oneway.py` from `cases/bubble_oneway/segment_m071_450rpm_tube20_q6_1way/bubble.json`. Frozen flow of `segment_m071_450rpm_tube20`; d_b 3.0 mm, u_slip 0.2985 m/s (Schiller-Naumann terminal velocity), D = nut/0.7, 6 mL/min. Model output only; to be compared with the two-phase run F (`bubble_oneway.py compare`).

| quantity | value | note |
|---|---|---|
| simulated time | 6.00 s | averages over the last 1 s |
| holdup (volume-mean alpha) | 0.000114 | change between the two halves of the window +0.04 % |
| gas in tank | 0.0228 mL | in 0.5995 mL, out 0.5772 mL |
| gas balance error | +0.08 % of the gas in | (V_tank - (in - out)) / in |
| inflow / outflow at the end | 6.00 / 6.00 mL/min | |
| tank-mean a = 6 alpha / d_b | 0.228 m²/m³ | all cells |
| holdup / a without the alpha > 1 cells | 0.000114 / 0.227 m²/m³ | the bubbly region only (last written field) |
| alpha max / cells with alpha < 0 | 1.12 / 0 | |
| cells with alpha > 1 / their share of the gas | 1 / 0.1 % | gas stored at the sparger outlet (inflow forced, outflow limited by the hindered slip); a linear-transport artefact |
| FOAM FATAL or NaN | False | wall 0.0 min |

## a by height (2 mm bins)

| z (mm) | alpha | a (m²/m³) |
|---|---|---|
| 0-2 | 1.42e-16 | 2.84e-13 |
| 2-4 | 1.21e-14 | 2.41e-11 |
| 4-6 | 8.91e-13 | 1.78e-09 |
| 6-8 | 6.43e-11 | 1.29e-07 |
| 8-10 | 4.10e-09 | 8.21e-06 |
| 10-12 | 1.80e-05 | 0.0359 |
| 12-14 | 3.68e-04 | 0.735 |
| 14-16 | 1.86e-04 | 0.372 |
| 16-18 | 1.26e-04 | 0.251 |
| 18-20 | 1.19e-04 | 0.238 |
| 20-22 | 1.21e-04 | 0.242 |
| 22-24 | 1.22e-04 | 0.244 |
| 24-26 | 1.23e-04 | 0.245 |
| 26-28 | 1.21e-04 | 0.242 |
| 28-30 | 1.17e-04 | 0.234 |
| 30-32 | 1.13e-04 | 0.226 |
| 32-34 | 1.10e-04 | 0.221 |
| 34-36 | 1.08e-04 | 0.216 |
| 36-38 | 1.03e-04 | 0.205 |
| 38-40 | 1.04e-04 | 0.209 |
| 40-42 | 1.04e-04 | 0.207 |
| 42-44 | 1.03e-04 | 0.206 |
| 44-46 | 1.02e-04 | 0.204 |
| 46-48 | 1.11e-04 | 0.222 |
| 48-50 | 2.91e-04 | 0.582 |
| 50-52 | 2.50e-04 | 0.5 |
| 52-54 | 1.92e-04 | 0.383 |
| 54-56 | 1.29e-04 | 0.258 |
| 56-58 | 1.08e-04 | 0.216 |
| 58-60 | 9.62e-05 | 0.192 |
| 60-62 | 1.01e-04 | 0.201 |
| 62-64 | 1.05e-04 | 0.21 |
| 64-66 | 1.07e-04 | 0.213 |
| 66-68 | 1.10e-04 | 0.221 |
| 68-70 | 1.13e-04 | 0.226 |
