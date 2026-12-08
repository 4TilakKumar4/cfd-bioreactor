# One-way bubble model: test on the mesh-0.71 single-phase case (item 6c)

Generated 2026-12-06 13:47 by `scripts/bubble_oneway.py` from `cases/bubble_oneway/segment_m071_400rpm_tube20_1way/bubble.json`. Frozen flow of `segment_m071_400rpm_tube20`; d_b 3.0 mm, u_slip 0.2985 m/s (Schiller-Naumann terminal velocity), D = nut/0.7, 10 mL/min. Model output only; to be compared with the two-phase run F (`bubble_oneway.py compare`).

| quantity | value | note |
|---|---|---|
| simulated time | 6.00 s | averages over the last 1 s |
| holdup (volume-mean alpha) | 0.000191 | change between the two halves of the window +0.05 % |
| gas in tank | 0.0383 mL | in 0.9992 mL, out 0.9617 mL |
| gas balance error | +0.08 % of the gas in | (V_tank - (in - out)) / in |
| inflow / outflow at the end | 10.00 / 10.00 mL/min | |
| tank-mean a = 6 alpha / d_b | 0.382 m²/m³ | all cells |
| holdup / a without the alpha > 1 cells | 0.000189 / 0.377 m²/m³ | the bubbly region only (last written field) |
| alpha max / cells with alpha < 0 | 1.93 / 0 | |
| cells with alpha > 1 / their share of the gas | 10 / 1.3 % | gas stored at the sparger outlet (inflow forced, outflow limited by the hindered slip); a linear-transport artefact |
| FOAM FATAL or NaN | False | wall 0.0 min |

## a by height (2 mm bins)

| z (mm) | alpha | a (m²/m³) |
|---|---|---|
| 0-2 | 2.93e-16 | 5.86e-13 |
| 2-4 | 2.88e-14 | 5.76e-11 |
| 4-6 | 2.48e-12 | 4.96e-09 |
| 6-8 | 2.05e-10 | 4.09e-07 |
| 8-10 | 1.48e-08 | 2.95e-05 |
| 10-12 | 6.76e-05 | 0.135 |
| 12-14 | 6.94e-04 | 1.39 |
| 14-16 | 3.01e-04 | 0.601 |
| 16-18 | 2.10e-04 | 0.421 |
| 18-20 | 1.99e-04 | 0.398 |
| 20-22 | 2.03e-04 | 0.406 |
| 22-24 | 2.04e-04 | 0.408 |
| 24-26 | 2.05e-04 | 0.41 |
| 26-28 | 2.02e-04 | 0.404 |
| 28-30 | 1.96e-04 | 0.393 |
| 30-32 | 1.91e-04 | 0.381 |
| 32-34 | 1.87e-04 | 0.374 |
| 34-36 | 1.83e-04 | 0.367 |
| 36-38 | 1.73e-04 | 0.346 |
| 38-40 | 1.76e-04 | 0.353 |
| 40-42 | 1.76e-04 | 0.351 |
| 42-44 | 1.73e-04 | 0.347 |
| 44-46 | 1.72e-04 | 0.343 |
| 46-48 | 1.85e-04 | 0.37 |
| 48-50 | 4.32e-04 | 0.863 |
| 50-52 | 3.74e-04 | 0.748 |
| 52-54 | 3.19e-04 | 0.637 |
| 54-56 | 2.23e-04 | 0.445 |
| 56-58 | 1.80e-04 | 0.361 |
| 58-60 | 1.63e-04 | 0.326 |
| 60-62 | 1.68e-04 | 0.336 |
| 62-64 | 1.79e-04 | 0.358 |
| 64-66 | 1.78e-04 | 0.357 |
| 66-68 | 1.84e-04 | 0.368 |
| 68-70 | 1.83e-04 | 0.366 |
