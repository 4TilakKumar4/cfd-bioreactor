# Impeller-height sensitivity test: AMI with tracer at 24/54 mm and 17/47 mm (PROVISIONAL)

> **This is a sensitivity test of the impeller heights, not a geometry estimate.** The real heights are not known from measurement; 24/54 mm is the study's best-information value and 17/47 mm is the rung 3 value. The comparison shows how much N_p, the loop pattern and the mixing time depend on the heights, all else equal. Neither column is a prediction for the real vessel.

Generated 2026-11-22 22:08 by `scripts/ami_heights_report.py` (TEST: 24/54 mm in both columns). Model results only; nothing is compared with measured data. 1.34, 1.47 and 4.4 s are reference values.

**Set-up (both).** Blade θ 30°, t 1.5 mm, w/D 0.40; shaft, hubs, boss, sparge tube; 250 mL (free surface set per case); 441 rpm; 37 °C water; standard k–ε. Steady MRF run (simpleFoam), then AMI (pimpleFoam, rotating mesh, 1° per step) started from it; settled by the 2 % rule (two consecutive 14-revolution windows, both impellers); tracer slug on the axis 3 mm below the surface, Sc_t 0.7 and 0.9, run to mixed + 2 s (at least 6 s). **Only difference:** impellers, cylindrical rotor zones (r 16 mm, same axial extent around each impeller), sparge-tube outlet (same 1.25 mm design clearance below the lower zone) and the flow monitors moved down 7 mm together. Tracer cap: 10 s at 24/54 mm, 12 s at 17/47 mm. Probes at the same absolute positions: the 'between impellers' probe (z 39 mm) is at mid-height for 24/54 mm but 8 mm below the upper impeller for 17/47 mm.

## Side by side

| quantity | 24/54 mm | 17/47 mm | change |
|---|---|---|---|
| steady MRF N_p total | 1.337 | 1.337 | +0.0 % |
| steady MRF N_p lower / upper | 0.743 / 0.594 | 0.743 / 0.594 | – |
| steady stream-function M | 0.872 | 0.872 | +0.000 |
| steady discharge angle lower / upper (° from straight down) | 63.6 / -3.3 | 63.6 / -3.3 | – |
| AMI settled at (2 % rule) | 6.59 s | 6.59 s | – |
| **AMI N_p total, mean after settling** | 1.512 | 1.512 | +0.0 % |
| AMI N_p lower / upper, after settling | 0.850 / 0.662 | 0.850 / 0.662 | – |
| AMI N_p total, settle window (ami.json) | 1.483 | 1.483 | +0.0 % |
| AMI N_p vs 1.34 / 1.47 (after settling) | +12.8 % / +2.9 % | +12.8 % / +2.9 % | – |
| AMI vs steady N_p | +13.1 % | +13.1 % | – |
| trend of total N_p after settling | -0.04 %/s | -0.04 %/s | – |
| stream-function M, mean of snapshots after settling | 0.820 | 0.820 | +0.000 |
| M range (snapshots, n, spacing) | 0.69–0.97 (21, 1.0 s) | 0.69–0.97 (21, 1.0 s) | – |
| **M intermittency**: share of snapshots with M < 0.8 | 33 % | 33 % | – |
| M_disc_v2 per revolution (monitors): 10 / 50 / 90 % | 0.52 / 0.65 / 0.83 | 0.52 / 0.65 / 0.83 | – |
| M_disc_v2 per revolution, CoV | 18 % | 18 % | – |
| **torque–M correlation** r (N_p vs M_disc_v2), per revolution | -0.74 | -0.74 | – |
| torque–M correlation r, per ~2 s window (n) | -0.86 (10) | -0.86 (10) | – |
| θ₉₅ floor DO spot, Sc_t 0.7 | 9.40 s (+114 % vs 4.4 s) | 9.40 s (+114 % vs 4.4 s) | +0 % |
| θ₉₅ floor DO spot, Sc_t 0.9 | 9.45 s (+115 % vs 4.4 s) | 9.45 s (+115 % vs 4.4 s) | +0 % |
| θ₉₅ between impellers (r 8 mm, z 39 mm), Sc_t 0.7 | 6.89 s (+57 % vs 4.4 s) | 6.89 s (+57 % vs 4.4 s) | +0 % |
| θ₉₅ between impellers (r 8 mm, z 39 mm), Sc_t 0.9 | 6.91 s (+57 % vs 4.4 s) | 6.91 s (+57 % vs 4.4 s) | +0 % |
| θ₉₅ near surface by the wall, Sc_t 0.7 | 8.83 s (+101 % vs 4.4 s) | 8.83 s (+101 % vs 4.4 s) | +0 % |
| θ₉₅ near surface by the wall, Sc_t 0.9 | 8.92 s (+103 % vs 4.4 s) | 8.92 s (+103 % vs 4.4 s) | +0 % |
| **θ₉₅ whole volume (CoV), Sc_t 0.7** | 8.57 s (+95 % vs 4.4 s) | 8.57 s (+95 % vs 4.4 s) | +0 % |
| **θ₉₅ whole volume (CoV), Sc_t 0.9** | 8.94 s (+103 % vs 4.4 s) | 8.94 s (+103 % vs 4.4 s) | +0 % |

*24/54 mm:* tracer ran 10.0 s after injection; values held < 2 s before the end (Sc_t 0.7), not confirmed by the hold rule: floor DO spot, near surface by the wall, whole volume (CoV).

*17/47 mm:* tracer ran 10.0 s after injection; values held < 2 s before the end (Sc_t 0.7), not confirmed by the hold rule: floor DO spot, near surface by the wall, whole volume (CoV).

## Torque per ~2 s window after settling

| window | 24/54 N_p total | 24/54 M_disc_v2 | 17/47 N_p total | 17/47 M_disc_v2 |
|---|---|---|---|---|
| 1 | 1.510 | 0.649 | 1.510 | 0.649 |
| 2 | 1.493 | 0.697 | 1.493 | 0.697 |
| 3 | 1.530 | 0.649 | 1.530 | 0.649 |
| 4 | 1.508 | 0.678 | 1.508 | 0.678 |
| 5 | 1.532 | 0.611 | 1.532 | 0.611 |
| 6 | 1.526 | 0.625 | 1.526 | 0.625 |
| 7 | 1.524 | 0.603 | 1.524 | 0.603 |
| 8 | 1.518 | 0.610 | 1.518 | 0.610 |
| 9 | 1.501 | 0.734 | 1.501 | 0.734 |
| 10 | 1.485 | 0.734 | 1.485 | 0.734 |

Window 1 starts at each case's settle time; 14 revolutions each. Every revolution and every M snapshot: `results/figures/ami/ami_heights_*_per_rev.csv`, `ami_heights_*_M.csv`; figures `ami_heights_torque.png`, `ami_heights_M.png`.
