# Impeller-height sensitivity test: AMI with tracer at 24/54 mm and 17/47 mm (PROVISIONAL)

> **This is a sensitivity test of the impeller heights, not a geometry estimate.** The real heights are not known from measurement; 24/54 mm is the study's best-information value and 17/47 mm is the rung 3 value. The comparison shows how much N_p, the loop pattern and the mixing time depend on the heights, all else equal. Neither column is a prediction for the real vessel.

Generated 2026-11-23 12:19 by `scripts/ami_heights_report.py`. Model results only; nothing is compared with measured data. 1.34, 1.47 and 4.4 s are reference values.

**Set-up (both).** Blade θ 30°, t 1.5 mm, w/D 0.40; shaft, hubs, boss, sparge tube; 250 mL (free surface set per case); 441 rpm; 37 °C water; standard k–ε. Steady MRF run (simpleFoam), then AMI (pimpleFoam, rotating mesh, 1° per step) started from it; settled by the 2 % rule (two consecutive 14-revolution windows, both impellers); tracer slug on the axis 3 mm below the surface, Sc_t 0.7 and 0.9, run to mixed + 2 s (at least 6 s). **Only difference:** impellers, cylindrical rotor zones (r 16 mm, same axial extent around each impeller), sparge-tube outlet (same 1.25 mm design clearance below the lower zone) and the flow monitors moved down 7 mm together. Tracer cap: 10 s at 24/54 mm, 12 s at 17/47 mm. Probes at the same absolute positions: the 'between impellers' probe (z 39 mm) is at mid-height for 24/54 mm but 8 mm below the upper impeller for 17/47 mm.

## Side by side

| quantity | 24/54 mm | 17/47 mm | change |
|---|---|---|---|
| steady MRF N_p total | 1.337 | 1.201 | -10.1 % |
| steady MRF N_p lower / upper | 0.743 / 0.594 | 0.594 / 0.608 | – |
| steady stream-function M | 0.872 | 0.875 | +0.003 |
| steady discharge angle lower / upper (° from straight down) | 63.6 / -3.3 | 39.2 / -1.9 | – |
| AMI settled at (2 % rule) | 6.59 s | 6.15 s | – |
| **AMI N_p total, mean after settling** | 1.512 | 1.376 | -9.0 % |
| AMI N_p lower / upper, after settling | 0.850 / 0.662 | 0.715 / 0.661 | – |
| AMI N_p total, settle window (ami.json) | 1.483 | 1.335 | -10.0 % |
| AMI N_p vs 1.34 / 1.47 (after settling) | +12.8 % / +2.9 % | +2.7 % / -6.4 % | – |
| AMI vs steady N_p | +13.1 % | +14.5 % | – |
| trend of total N_p after settling | -0.04 %/s | +0.16 %/s | – |
| stream-function M, mean of snapshots after settling | 0.820 | 0.746 | -0.075 |
| M range (snapshots, n, spacing) | 0.69–0.97 (21, 1.0 s) | 0.61–0.86 (23, 0.5 s) | – |
| **M intermittency**: share of snapshots with M < 0.8 | 33 % | 70 % | – |
| M_disc_v2 per revolution (monitors): 10 / 50 / 90 % | 0.52 / 0.65 / 0.83 | 0.48 / 0.60 / 0.72 | – |
| M_disc_v2 per revolution, CoV | 18 % | 15 % | – |
| **torque–M correlation** r (N_p vs M_disc_v2), per revolution | -0.74 | -0.68 | – |
| torque–M correlation r, per ~2 s window (n) | -0.86 (10) | -0.91 (5) | – |
| θ₉₅ floor DO spot, Sc_t 0.7 | 9.40 s (+114 % vs 4.4 s) | 7.08 s (+61 % vs 4.4 s) | -25 % |
| θ₉₅ floor DO spot, Sc_t 0.9 | 9.45 s (+115 % vs 4.4 s) | 7.04 s (+60 % vs 4.4 s) | -26 % |
| θ₉₅ between impellers (r 8 mm, z 39 mm), Sc_t 0.7 | 6.89 s (+57 % vs 4.4 s) | 5.68 s (+29 % vs 4.4 s) | -18 % |
| θ₉₅ between impellers (r 8 mm, z 39 mm), Sc_t 0.9 | 6.91 s (+57 % vs 4.4 s) | 5.77 s (+31 % vs 4.4 s) | -16 % |
| θ₉₅ near surface by the wall, Sc_t 0.7 | 8.83 s (+101 % vs 4.4 s) | 8.62 s (+96 % vs 4.4 s) | -2 % |
| θ₉₅ near surface by the wall, Sc_t 0.9 | 8.92 s (+103 % vs 4.4 s) | 8.74 s (+99 % vs 4.4 s) | -2 % |
| **θ₉₅ whole volume (CoV), Sc_t 0.7** | 8.57 s (+95 % vs 4.4 s) | 8.48 s (+93 % vs 4.4 s) | -1 % |
| **θ₉₅ whole volume (CoV), Sc_t 0.9** | 8.94 s (+103 % vs 4.4 s) | 8.82 s (+100 % vs 4.4 s) | -1 % |

*24/54 mm:* tracer ran 10.0 s after injection; values held < 2 s before the end (Sc_t 0.7), not confirmed by the hold rule: floor DO spot, near surface by the wall, whole volume (CoV).

*17/47 mm:* tracer ran 10.8 s after injection; every value held at least 2 s (Sc_t 0.7).

## Torque per ~2 s window after settling

| window | 24/54 N_p total | 24/54 M_disc_v2 | 17/47 N_p total | 17/47 M_disc_v2 |
|---|---|---|---|---|
| 1 | 1.510 | 0.649 | 1.356 | 0.614 |
| 2 | 1.493 | 0.697 | 1.392 | 0.567 |
| 3 | 1.530 | 0.649 | 1.367 | 0.601 |
| 4 | 1.508 | 0.678 | 1.372 | 0.599 |
| 5 | 1.532 | 0.611 | 1.383 | 0.597 |
| 6 | 1.526 | 0.625 | – | – |
| 7 | 1.524 | 0.603 | – | – |
| 8 | 1.518 | 0.610 | – | – |
| 9 | 1.501 | 0.734 | – | – |
| 10 | 1.485 | 0.734 | – | – |

Window 1 starts at each case's settle time; 14 revolutions each. Every revolution and every M snapshot: `results/figures/ami/ami_heights_*_per_rev.csv`, `ami_heights_*_M.csv`; figures `ami_heights_torque.png`, `ami_heights_M.png`.
