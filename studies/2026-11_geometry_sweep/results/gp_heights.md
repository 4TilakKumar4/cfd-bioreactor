# Blade-sweep GP with the impeller height as a fourth input

> 17/47 mm is a **sensitivity test** of the impeller heights, not a geometry estimate; 24/54 mm results are conditional on those heights. Model results only (200 mL, 300 rpm, steady MRF); nothing is compared with measured data. PROVISIONAL.

Generated 2026-12-04 11:13 by `scripts/gp_heights.py` from `results/blade_sweep.csv` (39 cases at 17 mm, 39 cases at 24 mm; checks OK / OK-WARN only).

Model: the sweep's GP (squared-exponential ARD kernel, noise term, maximum-likelihood hyperparameters, 3 restarts) with four inputs coded to [−1, 1] on the box θ 30–45°, t 1–1.5 mm, w/D 0.30–0.50, height 17–24 mm (the added w/D 0.15–0.25 cases lie outside the box). Leave-one-out (LOO) errors are the closed-form values for the fitted hyperparameters: each case predicted from all the others.

## total N_p

| fit | cases | LOO RMSE | LOO max | LOO RMSE (%) | LOO max (%) |
|---|---|---|---|---|---|
| 4 inputs, all cases | 78 | 0.0204 | 0.1128 | 1.46 | 7.27 |
| 4 inputs, cases at 17 mm | 39 | 0.0270 | 0.1128 | 1.98 | 7.27 |
| 4 inputs, cases at 24 mm | 39 | 0.0102 | 0.0240 | 0.55 | 1.38 |
| 3 inputs, 17 mm cases only | 39 | 0.0317 | 0.1379 | 2.26 | 8.90 |
| 3 inputs, 24 mm cases only | 39 | 0.0147 | 0.0731 | 0.92 | 4.90 |

Length scales (coded units; larger = smoother / weaker dependence): θ (°) 3.62, t (mm) 20.09, w/D 2.10, height (mm, lower impeller) 4.04; noise sd 0.0113.

Largest LOO residuals (simulated − predicted from the others): th45_t1.2_w0.15_z17_47 +0.1128; th30_t1_w0.30_z17_47 -0.0686; th45_t1.2_w0.20_z17_47 -0.0494; th30_t1.2_w0.30_z17_47 +0.0466; th30_t1.5_w0.30_z17_47 +0.0440.

## lower-impeller N_p

| fit | cases | LOO RMSE | LOO max | LOO RMSE (%) | LOO max (%) |
|---|---|---|---|---|---|
| 4 inputs, all cases | 78 | 0.0181 | 0.0803 | 2.71 | 16.06 |
| 4 inputs, cases at 17 mm | 39 | 0.0239 | 0.0803 | 3.74 | 16.06 |
| 4 inputs, cases at 24 mm | 39 | 0.0091 | 0.0263 | 0.83 | 1.98 |
| 3 inputs, 17 mm cases only | 39 | 0.0245 | 0.0758 | 3.77 | 15.16 |
| 3 inputs, 24 mm cases only | 39 | 0.0100 | 0.0369 | 1.01 | 4.26 |

Length scales (coded units; larger = smoother / weaker dependence): θ (°) 3.08, t (mm) 18.75, w/D 2.14, height (mm, lower impeller) 2.88; noise sd 0.0120.

Largest LOO residuals (simulated − predicted from the others): th30_t1_w0.30_z17_47 -0.0803; th45_t1.2_w0.15_z17_47 +0.0700; th30_t1.2_w0.30_z17_47 +0.0613; th30_t1.5_w0.30_z17_47 +0.0492; th35_t1.5_w0.30_z17_47 -0.0370.

