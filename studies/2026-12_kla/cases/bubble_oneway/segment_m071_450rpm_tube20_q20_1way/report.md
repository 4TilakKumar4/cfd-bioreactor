# One-way bubble model: test on the mesh-0.71 single-phase case (item 6c)

Generated 2026-12-09 02:15 by `scripts/bubble_oneway.py` from `cases/bubble_oneway/segment_m071_450rpm_tube20_q20_1way/bubble.json`. Frozen flow of `segment_m071_450rpm_tube20`; d_b 3.0 mm, u_slip 0.2985 m/s (Schiller-Naumann terminal velocity), D = nut/0.7, 20 mL/min. Model output only; to be compared with the two-phase run F (`bubble_oneway.py compare`).

| quantity | value | note |
|---|---|---|
| simulated time | 6.00 s | averages over the last 1 s |
| holdup (volume-mean alpha) | 0.000365 | change between the two halves of the window +0.00 % |
| gas in tank | 0.0730 mL | in 1.9983 mL, out 1.9269 mL |
| gas balance error | +0.08 % of the gas in | (V_tank - (in - out)) / in |
| inflow / outflow at the end | 20.00 / 20.00 mL/min | |
| tank-mean a = 6 alpha / d_b | 0.73 m²/m³ | all cells |
| holdup / a without the alpha > 1 cells | 0.000356 / 0.711 m²/m³ | the bubbly region only (last written field) |
| alpha max / cells with alpha < 0 | 2.8 / 0 | |
| cells with alpha > 1 / their share of the gas | 26 / 2.6 % | gas stored at the sparger outlet (inflow forced, outflow limited by the hindered slip); a linear-transport artefact |
| FOAM FATAL or NaN | False | wall 0.0 min |

## a by height (2 mm bins)

| z (mm) | alpha | a (m²/m³) |
|---|---|---|
| 0-2 | 4.81e-15 | 9.62e-12 |
| 2-4 | 4.19e-13 | 8.39e-10 |
| 4-6 | 3.19e-11 | 6.37e-08 |
| 6-8 | 2.33e-09 | 4.67e-06 |
| 8-10 | 1.50e-07 | 0.000299 |
| 10-12 | 2.76e-04 | 0.551 |
| 12-14 | 1.28e-03 | 2.56 |
| 14-16 | 5.70e-04 | 1.14 |
| 16-18 | 4.12e-04 | 0.825 |
| 18-20 | 3.87e-04 | 0.773 |
| 20-22 | 3.93e-04 | 0.785 |
| 22-24 | 3.93e-04 | 0.786 |
| 24-26 | 3.93e-04 | 0.786 |
| 26-28 | 3.86e-04 | 0.773 |
| 28-30 | 3.74e-04 | 0.749 |
| 30-32 | 3.63e-04 | 0.726 |
| 32-34 | 3.57e-04 | 0.714 |
| 34-36 | 3.51e-04 | 0.702 |
| 36-38 | 3.34e-04 | 0.669 |
| 38-40 | 3.43e-04 | 0.687 |
| 40-42 | 3.42e-04 | 0.685 |
| 42-44 | 3.40e-04 | 0.68 |
| 44-46 | 3.38e-04 | 0.676 |
| 46-48 | 3.65e-04 | 0.73 |
| 48-50 | 7.42e-04 | 1.48 |
| 50-52 | 6.27e-04 | 1.25 |
| 52-54 | 5.32e-04 | 1.06 |
| 54-56 | 4.07e-04 | 0.815 |
| 56-58 | 3.57e-04 | 0.714 |
| 58-60 | 3.24e-04 | 0.648 |
| 60-62 | 3.36e-04 | 0.673 |
| 62-64 | 3.56e-04 | 0.712 |
| 64-66 | 3.56e-04 | 0.713 |
| 66-68 | 3.64e-04 | 0.729 |
| 68-70 | 3.46e-04 | 0.691 |
