# Steady MRF sensitivities: rotor-zone size, rotor position, turbulence model (2026-12-03)

> Candidate th30_t1.5_w0.40 at 250 mL, 441 rpm, 37 °C water, steady MRF (simpleFoam, 3000 iterations). The 17/47 mm column pair is part of the **impeller-height sensitivity test**, not a geometry estimate; 24/54 mm results are conditional on those heights. Model results only; nothing is compared with measured data. PROVISIONAL.

Generated 2026-12-04 11:13 by `scripts/sens_20261203.py --report`.

**Changes** (each from its baseline, everything else identical):
- **zones 1.5 D**: rotor-zone radius 16 → 19.5 mm. The axial extent is kept (13.26 mm, 2.0 blade heights of this 6.5 mm tall blade, ≥ 1.5 as asked); 5.5 mm clear of the baffles (inner edge r 25 mm), 5.0 mm beside the tube's vertical run, tube top 1.25 mm below the zone (tube rule unchanged). A taller zone (1.5 blade heights above and below the blades) is not possible: the tube would reach the floor and the boss would enter the lower zone.
- **rotor +20° / +40°**: both impellers' blades turned about +z (counter-clockwise seen from above) relative to the baffles and the tube (frozen-rotor position; the blades repeat every 120°).
- **k-ω SST**: on the baseline's own mesh; ω start = ε/(0.09 k) of the baseline start; ε for the energy balance = 0.09 k ω.

## Impellers at 24/54 mm

| quantity | baseline | rotor zones r 19.5 mm (1.5 D) | k-ω SST instead of k-ε | rotor turned +20° | rotor turned +40° |
|---|---|---|---|---|---|
| N_p lower | 0.7433 | 0.7502 (+0.9 %) | 0.7380 (-0.7 %) | 0.7509 (+1.0 %) | 0.7462 (+0.4 %) |
| N_p upper | 0.5938 | 0.6023 (+1.4 %) | 0.6007 (+1.2 %) | 0.5899 (-0.7 %) | 0.6015 (+1.3 %) |
| **N_p total** | 1.3371 | 1.3525 (+1.1 %) | 1.3386 (+0.1 %) | 1.3408 (+0.3 %) | 1.3477 (+0.8 %) |
| P_shaft (mW) | 6.266 | 6.338 (+1.1 %) | 6.273 (+0.1 %) | 6.283 (+0.3 %) | 6.315 (+0.8 %) |
| P_ε, tank-integrated dissipation (mW) | 4.033 | 4.094 (+1.5 %) | 2.766 (-31.4 %) | 4.039 (+0.2 %) | 4.031 (-0.0 %) |
| energy balance P_ε / P_shaft | 0.644 | 0.646 (+0.002) | 0.441 (-0.203) | 0.643 (-0.001) | 0.638 (-0.005) |
| stream-function M | 0.872 | 0.869 (-0.002) | 0.841 (-0.031) | 0.877 (+0.005) | 0.871 (-0.000) |
| disc index M_disc | 1.009 | 1.025 (+0.015) | 0.614 (-0.396) | 1.007 (-0.002) | 1.025 (+0.016) |
| discharge angle lower (° from straight down) | 63.6 | 62.4 (-1.2°) | 57.1 (-6.5°) | 64.0 (+0.4°) | 64.3 (+0.7°) |
| discharge angle upper (°) | -3.3 | -3.2 (+0.1°) | 9.6 (+12.9°) | -3.4 (-0.1°) | -3.6 (-0.3°) |
| checks | OK | OK | FAILED-CHECKS: not converged: torque_upper 0.93 %, mean_eps 1.86 % | OK | OK |
| convergence: change over the last 20 % (%) | torque_lower 0.00, torque_upper 0.00, mean_magU 0.00, mean_eps 0.00 | torque_lower 0.00, torque_upper 0.00, mean_magU 0.00, mean_eps 0.00 | torque_lower 0.42, torque_upper 0.93, mean_magU 0.30, mean_eps 1.86 | torque_lower 0.03, torque_upper 0.08, mean_magU 0.10, mean_eps 0.05 | torque_lower 0.01, torque_upper 0.01, mean_magU 0.01, mean_eps 0.01 |
| cells | 282802 | 316633 | 282802 | 282878 | 282968 |

## Impellers at 17/47 mm

| quantity | baseline | rotor zones r 19.5 mm (1.5 D) | k-ω SST instead of k-ε | rotor turned +20° | rotor turned +40° |
|---|---|---|---|---|---|
| N_p lower | 0.5937 | 0.7426 (+25.1 %) | 0.7132 (+20.1 %) | 0.6017 (+1.4 %) | 0.7319 (+23.3 %) |
| N_p upper | 0.6078 | 0.6138 (+1.0 %) | 0.5711 (-6.0 %) | 0.6072 (-0.1 %) | 0.6062 (-0.3 %) |
| **N_p total** | 1.2015 | 1.3564 (+12.9 %) | 1.2843 (+6.9 %) | 1.2089 (+0.6 %) | 1.3381 (+11.4 %) |
| P_shaft (mW) | 5.630 | 6.356 (+12.9 %) | 6.018 (+6.9 %) | 5.665 (+0.6 %) | 6.270 (+11.4 %) |
| P_ε, tank-integrated dissipation (mW) | 3.796 | 4.213 (+11.0 %) | 2.663 (-29.9 %) | 3.818 (+0.6 %) | 4.121 (+8.5 %) |
| energy balance P_ε / P_shaft | 0.674 | 0.663 (-0.011) | 0.442 (-0.232) | 0.674 (-0.000) | 0.657 (-0.017) |
| stream-function M | 0.875 | 0.869 (-0.006) | 0.835 (-0.040) | 0.881 (+0.006) | 0.866 (-0.008) |
| disc index M_disc | 0.942 | 1.021 (+0.079) | 0.815 (-0.127) | 0.949 (+0.007) | 1.013 (+0.070) |
| discharge angle lower (° from straight down) | 39.2 | 59.8 (+20.6°) | 55.9 (+16.7°) | 40.6 (+1.4°) | 61.9 (+22.7°) |
| discharge angle upper (°) | -1.9 | -3.5 (-1.6°) | 2.0 (+3.9°) | -2.7 (-0.9°) | -3.6 (-1.8°) |
| checks | OK | OK | FAILED-CHECKS: not converged: torque_lower 1.90 %, torque_upper 0.78 %, mean_magU 2.91 %, mean_eps 1.22 % | OK | OK |
| convergence: change over the last 20 % (%) | torque_lower 0.00, torque_upper 0.00, mean_magU 0.00, mean_eps 0.00 | torque_lower 0.06, torque_upper 0.02, mean_magU 0.01, mean_eps 0.07 | torque_lower 1.90, torque_upper 0.78, mean_magU 2.91, mean_eps 1.22 | torque_lower 0.04, torque_upper 0.01, mean_magU 0.03, mean_eps 0.00 | torque_lower 0.00, torque_upper 0.00, mean_magU 0.00, mean_eps 0.00 |
| cells | 287882 | 321665 | 287882 | 288016 | 288040 |

Changes in brackets: relative for N_p and powers, absolute for P_ε/P_shaft, M and the angles. Baseline values: the candidate steady runs' checks.json (24/54 mm: 2026-11-21; 17/47 mm: 2026-11-23). Per-case details: `cases/sensitivity/<case>/checks.json`, `results/sensitivities_20261203.json`.
