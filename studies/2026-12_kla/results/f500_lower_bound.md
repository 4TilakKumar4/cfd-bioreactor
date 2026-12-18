# F 500 at 1.92 s as a lower bound: vs the one-way model and F 300 (user 2026-12-09)

Generated 2026-12-09T09:33 by `scripts/f500_lower_bound.py` (results/f500_lower_bound.json). F 500 (`studies/2026-12_kla/cases/twophase/segment_m071_500rpm_tube20_2p`) was stopped at t = 1.92 s before it settled (results/f500_acceptance_check.md: the free-gas holdup was still rising, about 15 % per second), so its values at 1.92 s (one saved time, not a window mean) are a **lower bound** of the settled values, and the F ratio 500/300 below is a lower bound too. F 300: its averaging window 0.78–1.28 s (results/bubble_oneway_compare.json). One-way: d_b fixed 3 mm, fields of the last 1 s; F: d from d.air. 10 mL/min, mesh 0.71, same source flows. Excluded at 500 rpm: 4 one-way outlet, 24 inlet and 240 trapped cells (300 rpm: 194 trapped; each speed's own cells). Model vs model only.

| region | quantity | F 500 (≥, 1.92 s) | one-way 500 | F 300 | one-way 300 | F 500/300 (≥) | one-way 500/300 | one-way/F at 500 (≤) |
|---|---|---|---|---|---|---|---|---|
| whole tank | holdup | 2.459e-04 | 1.810e-04 | 2.245e-04 | 2.040e-04 | 1.095 | 0.887 | 0.736 |
| whole tank | a (m²/m³) | 0.492 | 0.362 | 0.449 | 0.408 | 1.095 | 0.887 | 0.735 |
| without outlet, inlet and trapped cells | holdup | 2.169e-04 | 1.735e-04 | 2.018e-04 | 1.908e-04 | 1.075 | 0.909 | 0.800 |
| without outlet, inlet and trapped cells | a (m²/m³) | 0.434 | 0.347 | 0.404 | 0.382 | 1.075 | 0.909 | 0.799 |

Reading: without the excluded cells the one-way holdup ratio 500/300 is 0.91, F's is at least 1.07 (whole tank 0.89 vs ≥ 1.10). Since F was still rising, F's settled ratio would be higher still, so the one-way ratio is at most 0.85× F's: the one-way model predicts a FALL in holdup from 300 to 500 rpm (-9 %) where F shows a rise of at least +7 %. At 500 rpm the one-way holdup is at most 0.80× F's without the excluded cells (0.74× whole tank): outside the 15 % rule even against this lower bound.

Lower bound only: F 500 is not usable as a settled value (user acceptance rule 2026-12-08, failed). No 500 rpm two-phase value is used in any calibration or prediction.
