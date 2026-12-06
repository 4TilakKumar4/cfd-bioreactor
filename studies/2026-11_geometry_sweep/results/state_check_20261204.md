# State check: 17/47 mm steady cases continued from 3000 to 9000 iterations (2026-12-04)

> Diagnostic on COPIES (`cases/sensitivity/statecheck/`); the sweep's own cases and rows are unchanged. 17/47 mm is the impeller-height sensitivity test. Model results only; nothing is compared with measured data. PROVISIONAL.

Generated 2026-12-04 14:12 by `scripts/state_check_20261204.py --report`.

**Question.** At 17/47 mm the lower impeller shows two steady states: *low* (discharge 30–45° from straight down) and *high* (60–73°, as at 24/54 mm). Two cases moved low → high between 3000 and 6000 iterations although the convergence test (change < 0.5 % over the last 20 %) had passed or nearly passed at 3000. Do the others move too if run longer?

Candidate case: 250 mL, 441 rpm; sweep cases: 200 mL, 300 rpm. Lower torque |M_z| (mN m ×1000 = µN m) as the mean of the 300 iterations up to each mark.

| case | N_p total 3000 → 9000 | N_p lower 3000 → 9000 | lower discharge (°) 3000 → 9000 | state at 9000 | |M_z| lower (µN m) at 1500 / 3000 / 4500 / 6000 / 7500 / 9000 | checks at 9000 |
|---|---|---|---|---|---|---|
| th30_t1_w0.30_z17_47 | 1.0282 → 1.0282 (-0.0 %) | 0.4996 → 0.4996 (-0.0 %) | 39.5 → 39.5 | low | 23.5 / 23.5 / 23.5 / 23.5 / 23.5 / 23.5 | OK |
| th30_t1_w0.50_z17_47 | 1.1352 → 1.1352 (-0.0 %) | 0.5376 → 0.5376 (-0.0 %) | 34.1 → 34.1 | low | 25.2 / 25.2 / 25.2 / 25.2 / 25.2 / 25.2 | OK-WARN |
| th30_t1.5_w0.50_z17_47 | 1.2442 → 1.2442 (+0.0 %) | 0.6064 → 0.6064 (+0.0 %) | 37.7 → 37.7 | low | 28.5 / 28.5 / 28.5 / 28.5 / 28.5 / 28.5 | OK |
| th30_t1.5_w0.40_250mL_441rpm_z17_47 | 1.2015 → 1.2015 (+0.0 %) | 0.5937 → 0.5937 (-0.0 %) | 39.2 → 39.2 | low | 60.2 / 60.2 / 60.2 / 60.2 / 60.2 / 60.2 | OK |
| th45_t1_w0.30_z17_47 | 1.8672 → 1.8672 (-0.0 %) | 0.9468 → 0.9468 (-0.0 %) | 37.9 → 37.9 | low | 44.5 / 44.5 / 44.5 / 44.5 / 44.5 / 44.5 | OK |
| th45_t1.5_w0.30_z17_47 | 1.9955 → 1.9955 (+0.0 %) | 1.0439 → 1.0439 (-0.0 %) | 44.7 → 44.7 | low | 49.0 / 49.0 / 49.0 / 49.0 / 49.0 / 49.0 | OK-WARN |
| th45_t1_w0.50_z17_47 | 2.2598 → 2.2598 (+0.0 %) | 1.1086 → 1.1089 (+0.0 %) | 30.6 → 30.6 | low | 52.1 / 52.1 / 52.1 / 52.1 / 52.1 / 52.1 | OK-WARN |
| th45_t1.5_w0.50_z17_47 | 2.3278 → 2.3278 (-0.0 %) | 1.1576 → 1.1576 (-0.0 %) | 33.4 → 33.4 | low | 54.4 / 54.4 / 54.4 / 54.4 / 54.4 / 54.4 | OK |
| th35_t1.2_w0.40_z17_47 | 1.4531 → 1.4531 (+0.0 %) | 0.7048 → 0.7048 (+0.0 %) | 36.8 → 36.8 | low | 33.1 / 33.1 / 33.1 / 33.1 / 33.1 / 33.1 | OK |
| th45_t1.2_w0.25_z17_47 | 1.7673 → 1.7673 (+0.0 %) | 0.9291 → 0.9291 (-0.0 %) | 42.0 → 42.0 | low | 43.6 / 43.6 / 43.6 / 43.6 / 43.6 / 43.6 | OK |
| th40_t1.2_w0.40_z17_47 | 1.7902 → 1.7902 (+0.0 %) | 0.8837 → 0.8837 (-0.0 %) | 36.8 → 36.8 | low | 41.5 / 41.5 / 41.5 / 41.5 / 41.5 / 41.5 | OK-WARN |
| th30_t1.5_w0.40_z17_47 | 1.2291 → 1.2291 (-0.0 %) | 0.6130 → 0.6130 (-0.0 %) | 41.1 → 41.1 | low | 28.8 / 28.8 / 28.8 / 28.8 / 28.8 / 28.8 | OK |

**0 of 12 finished copies moved from the low to the high state** (discharge angle crossing 52°).

## What this means (written 2026-12-04 14:15)

- **The low state is not a slow transient.** All 12 copies held every monitored quantity to 4 significant figures from 3000 to
  9000 iterations; the convergence test was right for them. The steady MRF model has (at least) **two steady solutions at
  17/47 mm**, and which one a run lands in depends on how it gets there, not on how long it runs.
- Runs that ended in the high state (lower discharge 60–73°): zone r 19.5 mm, k-ω SST, rotor +40° (low → high between 3000 and
  6000 iterations), th30_t1.2_w0.30, th30_t1.5_w0.30, th45_t1.2_w0.15 (`results/sensitivities_20261203.md`, `results/blade_sweep.csv`).
  At 24/54 mm every case (39 sweep + 5 sensitivity) is in the high-type state (54–74°).
- The transient (AMI) run at 17/47 mm (`results/ami_heights_sensitivity.md`, 2026-11-23) gave N_p total 1.34–1.38, which matches
  the high state of the candidate (zone r 19.5: 1.356; rotor +40°: 1.338) and not the steady baseline's low state (1.2015).
  One case only; it suggests, but does not show, that the high state is the one the time-dependent flow follows.
- **Consequence:** 35 of the 37 passing 17/47 mm sweep rows (and the 17/47 baseline in the sensitivity table) are low-state
  steady solutions. Their lower-impeller N_p (≈ 0.6–0.8 of the high-state value) and lower discharge angles should not be read as
  the effect of the impeller height alone; the GP refit with height (`results/gp_heights.md`) mixes the two states at 17 mm.
  The 24/54 mm sweep is not affected.
- Not done (needs your decision): re-running the 17/47 mm sweep from a high-state start (e.g. initialised from the 24/54 field
  or the zone-r 19.5 solution), or treating 17/47 with AMI only.
