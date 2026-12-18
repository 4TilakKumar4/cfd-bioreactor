# S2: bubble calibration (d_b) from the one-way runs, moved sparge outlet

Generated 2026-12-09T11:56 by `scripts/s2_bubbles.py` (`results/s2_bubbles.json`). Model results compared with Xu et al. (2017): one point is fitted (d_b at 300 rpm), the others are predictions (a test, not a validation).

**Status:** one-way model checked against two-phase F at 300 rpm (model-to-model, within 15 %; with the trapped-gas caveat below); speed trend to be checked at 500 rpm (F 500 pending).

**Framing (user 2026-12-07):** S2 (this report, fixed bubble size: the baseline) and S2b (`results/s2b_breakup.md`, break-up model d_b = min(C ε^−0.4, 4 mm)) are reported on equal footing, with Xu et al.'s own correlation as a third comparison. Neither brings 500 rpm within 2 σ of Table 2; S2b narrows the miss.

**Table 2, y_h(0) = 5 %** (median [95 %], miss in σ_total):

| rpm | measured | S2 fixed d_b (2.86 mm) | S2b break-up, cap 4 mm | Xu correlation |
|---|---|---|---|---|
| 300 | 2.00 | 2.00 [1.76–2.23] (fit) | 2.01 [1.80–2.24] (fit) | 2.12, +6 %, +1.0 σ |
| 400 | 2.40 | 2.25 [1.99–2.51], -1.0 σ | 2.42 [2.09–2.84], +0.1 σ | 2.63, +10 %, +1.6 σ |
| 500 | 3.70 | 2.44 [2.17–2.72], -5.6 σ **FLAG** | 2.78 [2.33–3.35], -4.1 σ **FLAG** | 3.11, -16 %, -2.6 σ |

**Fig. 1a, y_h(0) = 5 %** (median [95 %], miss in σ_total):

| rpm | measured | S2 fixed d_b (2.22 mm) | S2b break-up, cap 4 mm | Xu correlation |
|---|---|---|---|---|
| 300 | 2.18 | 2.18 [1.90–2.45] (fit) | 2.18 [1.91–2.45] (fit) | 2.12, -3 %, -0.4 σ |
| 400 | 2.66 | 2.43 [2.13–2.76], -1.3 σ | 2.70 [2.25–3.18], +0.2 σ | 2.63, -1 %, -0.2 σ |
| 500 | 3.81 | 2.63 [2.31–2.96], -5.0 σ **FLAG** | 3.15 [2.52–3.81], -2.8 σ **FLAG** | 3.11, -18 %, -3.0 σ |

Xu's correlation kLa = 0.31 (P/V)^0.25 G_g^0.61 (Xu et al. 2017, Fig. 1d; P/V from Table 2; values given by the user) also under-predicts 500 rpm (−16 % against Table 2), consistent with Xu's Fig. 1d.

**Bubble / surface split, data-implied vs model** (bubble part ≈ sparger only − headspace only at 10 mL/min, Fig. 1b; additivity approximation; the same estimator applied to the models; details in `results/s2b_breakup.md`):

| rpm | data bubble part ± σ | S2 | S2b | data headspace only | model headspace only |
|---|---|---|---|---|---|
| 150 | 0.65 ± 0.12 | - | - | 0.91 | - |
| 350 | 0.87 ± 0.17 | 0.67 (-1.2 σ) | 0.73 (-0.8 σ) | 1.46 | 1.46 |
| 500 | 2.00 ± 0.25 | 0.67 (-5.2 σ) | 0.96 (-4.1 σ) | 1.78 | 1.77 |

The surface part (headspace only) matches (350 rpm by construction: S1's calibration point; 500 rpm a prediction); the 500 rpm shortfall lies in the bubble part (data +130 % from 350 to 500 rpm, S2 +1 %, S2b +31 %).

## Set-up

- **Bubbles:** one-way bubble runs on the mesh-0.71 single-phase flow with the sparge-tube outlet moved to r = 20 mm (`cases/bubble_oneway/segment_m071_<rpm>rpm_tube20_1way`; segment outline, probe, 200 mL, 10 mL/min, d_b 3 mm, linear transport with a fixed slip). Gas field: mean of the fields written in the last 1 s. ε per cell from the single-phase reference (`cases/twophase_refs/segment_m071_<rpm>rpm_tube20`).
- kLa_b = Σ k_L a V / V_L with a = 6α/d_b and k_L = (2/√π) √D (ε/ν)^¼ (Higbie / Kolmogorov, Xing et al. 2024 Eq. 5; D 3.05e-9 m²/s, ν 6.96e-7 m²/s). V_L = meshed liquid volume.
- **Surface:** kLa_s = c_s × (S1's kLa_s per unit c_s at the speed): step C, mesh 1.41, **old sparge tube** (`speed_sweep_200mL.csv`, segment outline, steady variant). The tube changes N_p by under 2 % (bridge runs; moved vs old outlet at 300 rpm on mesh 0.71: −0.58 %, `results/tube_move_np.json`). c_s from S1 (0.0665 at every y_h(0)), refitted per Monte Carlo draw on S1's perturbed calibration point.
- **Simulated measurement** (`scripts/kla_ode.py`): air sparged at 10 mL/min, no headspace flow (Table 2 condition), V_h 150 mL, V_L 200 mL, DO(0) 0, 12 s samples, run until DO > 90 % (cap 8 h; Xu's stopping rule), slope of ln(100 − DO) over 20–80 %; y_h(0) = 0, 5, 10 % of air. Apparent kLa tabulated on a (kLa_b, kLa_s) grid; largest difference from direct runs 0.08 %.
- **Calibration:** d_b at 300 rpm so that the simulated measurement gives Table 2's 2.0 h⁻¹, rescaling a = 6α/d_b at fixed holdup: kLa_b(d_b) = kLa_b(3 mm) × 3 mm / d_b. **Assumption:** the holdup is roughly independent of bubble size, which holds approximately for 2–5 mm bubbles in water (their rise velocity is nearly constant). The same d_b is used at 400 and 500 rpm (no retuning).
- **Uncertainty (as S1):** σ_total = √(reading² + (0.06 kLa)²). Table 2 reading uncertainty 0.03 h⁻¹ (values given to 0.1 h⁻¹: rounding ±0.05, uniform). Fig. 1a reading uncertainties from `data/xu2017_fig1a.csv`. Monte Carlo 500 draws (seed 20261207): S1's calibration point, the S2 calibration point and every tested point perturbed by N(0, σ_total); c_s and d_b refitted per draw. Flag: |median − measured| > 2 σ_total. **Trapped-gas uncertainty on a (11.6 %):** per draw and speed, kLa_b × U(1 − 0.116, 1), independent across speeds (true a between F 300's without-trapped value and its whole-tank upper bound; a common factor would cancel in the d_b calibration, so independent factors are the conservative case). Intervals without it: see the comparison below the Table 2 results.

## Bubble kLa from the one-way runs (d_b = 3 mm)

| rpm | holdup | a (m²/m³) | k_L, gas-weighted (m/s) | **kLa_b (h⁻¹)** | kLa_b without outlet cells | outlet cells (α > 1) | tank ε (m²/s³) |
|---|---|---|---|---|---|---|---|
| 300 | 2.040e-04 | 0.408 | 0.000642 | **0.944** | 0.883 | 24 | 0.00682 |
| 400 | 1.912e-04 | 0.382 | 0.00079 | **1.088** | 1.062 | 10 | 0.0159 |
| 500 | 1.810e-04 | 0.362 | 0.000914 | **1.192** | 1.182 | 4 | 0.0308 |

Holdup and a match `bubble.json` (300 rpm: 2.040e-04, 0.408 m²/m³).

## Table 2 (primary target): calibrate at 300 rpm, predict 400 and 500 rpm

**y_h(0) = 0 % of air:** c_s 0.0665 (95 % 0.0558–0.0770); **d_b = 2.82 mm** (median 2.67, 95 % 1.87–5.05 mm; 500 of 500 draws fitted).

| rpm | Table 2 (h⁻¹) | σ_total | kLa_b | kLa_s | true sum | simulated (nominal) | median [95 %] | miss / σ | within 2σ (draws) | run (h) | flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 300 | 2.00 (fit) | 0.12 | 1.00 | 1.49 | 2.50 | 2.00 | 2.00 [1.75–2.24] | - | - | 1.18 |  |
| 400 | 2.40 | 0.15 | 1.16 | 1.83 | 2.99 | 2.24 | 2.24 [1.99–2.49] | -1.1 | 76 % | 1.05 |  |
| 500 | 3.70 | 0.22 | 1.27 | 2.17 | 3.44 | 2.43 | 2.43 [2.18–2.67] | -5.7 | 0 % | 0.96 | **FLAG** |

**y_h(0) = 5 % of air:** c_s 0.0665 (95 % 0.0563–0.0787); **d_b = 2.86 mm** (median 2.71, 95 % 1.90–5.14 mm; 500 of 500 draws fitted).

| rpm | Table 2 (h⁻¹) | σ_total | kLa_b | kLa_s | true sum | simulated (nominal) | median [95 %] | miss / σ | within 2σ (draws) | run (h) | flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 300 | 2.00 (fit) | 0.12 | 0.99 | 1.49 | 2.48 | 2.00 | 2.00 [1.76–2.23] | - | - | 1.17 |  |
| 400 | 2.40 | 0.15 | 1.14 | 1.83 | 2.98 | 2.25 | 2.25 [1.99–2.51] | -1.0 | 78 % | 1.04 |  |
| 500 | 3.70 | 0.22 | 1.25 | 2.17 | 3.42 | 2.44 | 2.44 [2.17–2.72] | -5.6 | 0 % | 0.96 | **FLAG** |

**y_h(0) = 10 % of air:** c_s 0.0665 (95 % 0.0561–0.0772); **d_b = 2.90 mm** (median 2.71, 95 % 1.89–4.66 mm; 500 of 500 draws fitted).

| rpm | Table 2 (h⁻¹) | σ_total | kLa_b | kLa_s | true sum | simulated (nominal) | median [95 %] | miss / σ | within 2σ (draws) | run (h) | flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 300 | 2.00 (fit) | 0.12 | 0.98 | 1.49 | 2.47 | 2.00 | 2.01 [1.78–2.23] | - | - | 1.17 |  |
| 400 | 2.40 | 0.15 | 1.12 | 1.83 | 2.96 | 2.25 | 2.26 [2.03–2.52] | -0.9 | 78 % | 1.04 |  |
| 500 | 3.70 | 0.22 | 1.23 | 2.17 | 3.40 | 2.45 | 2.45 [2.22–2.73] | -5.6 | 0 % | 0.95 | **FLAG** |

**Effect of the trapped-gas uncertainty** (Table 2, median [95 %]):

| y_h(0) | rpm | with | without |
|---|---|---|---|
| 0 % | 400 | 2.24 [1.99–2.49] | 2.24 [1.99–2.50] |
| 0 % | 500 | 2.43 [2.18–2.67] | 2.43 [2.18–2.68] |
| 5 % | 400 | 2.25 [1.99–2.51] | 2.25 [2.00–2.49] |
| 5 % | 500 | 2.44 [2.17–2.72] | 2.44 [2.19–2.68] |
| 10 % | 400 | 2.26 [2.03–2.52] | 2.26 [2.03–2.50] |
| 10 % | 500 | 2.45 [2.22–2.73] | 2.45 [2.22–2.70] |

**Diagnostic: d_b that each speed would need on its own** (nominal, Table 2; shows the speed trend the single d_b cannot follow):

| y_h(0) | 300 rpm | 400 rpm | 500 rpm | kLa_b needed at 500 rpm (h⁻¹) vs one-way 3 mm value |
|---|---|---|---|---|
| 0 % | 2.82 mm | 2.27 mm | 1.00 mm | 3.59 vs 1.19 |
| 5 % | 2.86 mm | 2.33 mm | 1.02 mm | 3.49 vs 1.19 |
| 10 % | 2.90 mm | 2.38 mm | 1.05 mm | 3.40 vs 1.19 |

## Second data set: Fig. 1a at 10 mL/min

Fig. 1a values at the same conditions (300 rpm 2.18 ± 0.06, 400 rpm 2.66 ± 0.06, 500 rpm 3.81 ± 0.06 h⁻¹; `data/xu2017_fig1a.csv`) differ from Table 2 by 3–10 % (Xu's reproducibility is ±10 %).

(i) The Table-2 calibration against the Fig. 1a values:

| y_h(0) | rpm | Fig. 1a | σ_total | Table-2 fit, median | miss / σ | flag |
|---|---|---|---|---|---|---|
| 0 % | 300 | 2.18 | 0.14 | 2.00 | -1.3 |  |
| 0 % | 400 | 2.66 | 0.17 | 2.24 | -2.5 | **FLAG** |
| 0 % | 500 | 3.81 | 0.24 | 2.43 | -5.8 | **FLAG** |
| 5 % | 300 | 2.18 | 0.14 | 2.00 | -1.3 |  |
| 5 % | 400 | 2.66 | 0.17 | 2.25 | -2.4 | **FLAG** |
| 5 % | 500 | 3.81 | 0.24 | 2.44 | -5.8 | **FLAG** |
| 10 % | 300 | 2.18 | 0.14 | 2.01 | -1.2 |  |
| 10 % | 400 | 2.66 | 0.17 | 2.26 | -2.3 | **FLAG** |
| 10 % | 500 | 3.81 | 0.24 | 2.45 | -5.7 | **FLAG** |

## (ii) Fig. 1a: calibrated on its own 300 rpm value, predicting 400 and 500 rpm

**y_h(0) = 0 % of air:** c_s 0.0665 (95 % 0.0558–0.0770); **d_b = 2.19 mm** (median 2.08, 95 % 1.52–3.49 mm; 500 of 500 draws fitted).

| rpm | Fig. 1a (h⁻¹) | σ_total | kLa_b | kLa_s | true sum | simulated (nominal) | median [95 %] | miss / σ | within 2σ (draws) | run (h) | flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 300 | 2.18 (fit) | 0.14 | 1.29 | 1.49 | 2.78 | 2.18 | 2.18 [1.89–2.46] | - | - | 1.07 |  |
| 400 | 2.66 | 0.17 | 1.49 | 1.83 | 3.33 | 2.43 | 2.43 [2.13–2.73] | -1.4 | 67 % | 0.95 |  |
| 500 | 3.81 | 0.24 | 1.63 | 2.17 | 3.80 | 2.62 | 2.62 [2.33–2.91] | -5.0 | 0 % | 0.89 | **FLAG** |

**y_h(0) = 5 % of air:** c_s 0.0665 (95 % 0.0563–0.0787); **d_b = 2.22 mm** (median 2.10, 95 % 1.52–3.56 mm; 500 of 500 draws fitted).

| rpm | Fig. 1a (h⁻¹) | σ_total | kLa_b | kLa_s | true sum | simulated (nominal) | median [95 %] | miss / σ | within 2σ (draws) | run (h) | flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 300 | 2.18 (fit) | 0.14 | 1.27 | 1.49 | 2.76 | 2.18 | 2.18 [1.90–2.45] | - | - | 1.07 |  |
| 400 | 2.66 | 0.17 | 1.47 | 1.83 | 3.30 | 2.44 | 2.43 [2.13–2.76] | -1.3 | 72 % | 0.95 |  |
| 500 | 3.81 | 0.24 | 1.61 | 2.17 | 3.78 | 2.63 | 2.63 [2.31–2.96] | -5.0 | 0 % | 0.88 | **FLAG** |

**y_h(0) = 10 % of air:** c_s 0.0665 (95 % 0.0561–0.0772); **d_b = 2.26 mm** (median 2.12, 95 % 1.54–3.32 mm; 500 of 500 draws fitted).

| rpm | Fig. 1a (h⁻¹) | σ_total | kLa_b | kLa_s | true sum | simulated (nominal) | median [95 %] | miss / σ | within 2σ (draws) | run (h) | flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 300 | 2.18 (fit) | 0.14 | 1.25 | 1.49 | 2.74 | 2.18 | 2.19 [1.93–2.45] | - | - | 1.06 |  |
| 400 | 2.66 | 0.17 | 1.44 | 1.83 | 3.28 | 2.44 | 2.45 [2.17–2.76] | -1.2 | 70 % | 0.95 |  |
| 500 | 3.81 | 0.24 | 1.58 | 2.17 | 3.75 | 2.64 | 2.65 [2.37–2.98] | -4.9 | 0 % | 0.87 | **FLAG** |

## Sensitivity: kLa_b without the one-way outlet cells

The one-way model holds gas at α > 1 in a few cells at the outlet (forced inflow, linear transport). Leaving them out:

| y_h(0) | d_b (mm) | 400 rpm median | 500 rpm median |
|---|---|---|---|
| 0 % | 2.64 (whole tank 2.82) | 2.27 | 2.47 |
| 5 % | 2.68 (whole tank 2.86) | 2.27 | 2.48 |
| 10 % | 2.72 (whole tank 2.90) | 2.29 | 2.49 |

## One-way vs two-phase

F 300 (two-phase, moved outlet, fix attempt 1 with no blending) ran without a crash to t = 1.28 s and met the 2 % stop rule. **Accepted with a caveat (user 2026-12-07):** the trapped-gas share (gas in cells with α > 0.3, excluding the inlet's own face cells) levelled off at 10.4–11 % from 0.8 s (about 230 cells, stable), just above the 10 % limit. That limit was a heuristic set for this check, not a physical criterion. Main result: the values without trapped cells; whole-tank values: upper bound (`cases/twophase/segment_m071_300rpm_tube20_2p/twophase_report.md`):

| F 300 | holdup | a (m²/m³) |
|---|---|---|
| without trapped and inlet cells (main) | 2.01e-04 | 0.40 |
| whole tank (upper bound) | 2.28e-04 | 0.46 |

(last written field, t = 1.28 s; the difference in a, 11.6 % mean over 6 fields from 0.8 s, is carried as an uncertainty above.)

One-way vs two-phase at 300 rpm (`results/bubble_oneway_compare.md`: holdup and a by height, with and without outlet, inlet and trapped cells; 15 % rule; F fields 0.8, 0.9, 1, 1.1, 1.2, 1.282653 s): **one-way passes.**

| region | holdup one-way / F | a one-way / F |
|---|---|---|
| whole tank | -9 % | -9 % |
| without outlet, inlet and trapped cells (222) | -5 % | -6 % |

This is a model-to-model check (F is not measured data). The d_b calibration at 300 rpm absorbs any overall offset in a, so the 300 rpm agreement supports the level of the one-way gas field but not its speed trend; the trend is tested by F 500 (ratio a(500)/a(300), F vs one-way).

### Speed trend at 500 rpm (headline check): holdup ratio 500/300, F vs one-way

**Hypothesis tested:** at higher speed the impellers capture and recirculate bubbles, raising the holdup more (or lowering it less) than the one-way model (fixed slip, no momentum coupling) shows. If F's holdup ratio 500/300 is clearly above the one-way ratio, the one-way model under-predicts the speed trend of the bubble part, for S2 and S2b alike. The a ratio is also given (for F, a ∝ α at a near-fixed size); F 400 runs if it differs by more than 15 % (as queued).

F 500 (500 rpm two-phase): not usable: acceptance rule (user 2026-12-08) failed: (a) free-gas holdup +4.5 % between the last two 0.25 s windows (limit 2 %); (b) trapped cells only 29 % of the continuing build-up over the last 0.5 s (limit 80 %); stopped at t = 1.92 s (writeNow). results/f500_acceptance_check.md

#### F 500 at 1.92 s as a lower bound (user 2026-12-09)

Generated 2026-12-09T09:33 by `scripts/f500_lower_bound.py` (results/f500_lower_bound.json). F 500 (`studies/2026-12_kla/cases/twophase/segment_m071_500rpm_tube20_2p`) was stopped at t = 1.92 s before it settled (results/f500_acceptance_check.md: the free-gas holdup was still rising, about 15 % per second), so its values at 1.92 s (one saved time, not a window mean) are a **lower bound** of the settled values, and the F ratio 500/300 below is a lower bound too. F 300: its averaging window 0.78–1.28 s (results/bubble_oneway_compare.json). One-way: d_b fixed 3 mm, fields of the last 1 s; F: d from d.air. 10 mL/min, mesh 0.71, same source flows. Excluded at 500 rpm: 4 one-way outlet, 24 inlet and 240 trapped cells (300 rpm: 194 trapped; each speed's own cells). Model vs model only.

| region | quantity | F 500 (≥, 1.92 s) | one-way 500 | F 300 | one-way 300 | F 500/300 (≥) | one-way 500/300 | one-way/F at 500 (≤) |
|---|---|---|---|---|---|---|---|---|
| whole tank | holdup | 2.459e-04 | 1.810e-04 | 2.245e-04 | 2.040e-04 | 1.095 | 0.887 | 0.736 |
| whole tank | a (m²/m³) | 0.492 | 0.362 | 0.449 | 0.408 | 1.095 | 0.887 | 0.735 |
| without outlet, inlet and trapped cells | holdup | 2.169e-04 | 1.735e-04 | 2.018e-04 | 1.908e-04 | 1.075 | 0.909 | 0.800 |
| without outlet, inlet and trapped cells | a (m²/m³) | 0.434 | 0.347 | 0.404 | 0.382 | 1.075 | 0.909 | 0.799 |

Reading: without the excluded cells the one-way holdup ratio 500/300 is 0.91, F's is at least 1.07 (whole tank 0.89 vs ≥ 1.10). Since F was still rising, F's settled ratio would be higher still, so the one-way ratio is at most 0.85× F's: the one-way model predicts a FALL in holdup from 300 to 500 rpm (-9 %) where F shows a rise of at least +7 %. At 500 rpm the one-way holdup is at most 0.80× F's without the excluded cells (0.74× whole tank): outside the 15 % rule even against this lower bound.

Lower bound only: F 500 is not usable as a settled value (user acceptance rule 2026-12-08, failed). No 500 rpm two-phase value is used in any calibration or prediction.


#### What-if: 500 rpm prediction with F 500's holdup lower bound (lower bound, not calibrated)

Generated 2026-12-09 11:56 by `scripts/f500_whatif.py` (results/f500_whatif.json).

**Lower-bound what-if from an unsettled run: NOT a calibrated prediction.** F 500 was stopped at 1.92 s before its holdup settled, and failed the acceptance rule; nothing here enters any calibration.

Holdup ratio F 500 (1.92 s, lower bound) / one-way 500 rpm: **R ≥ 1.25** (x ≥ 0.25) on free gas (outlet, inlet and trapped cells excluded on both sides; main), R ≥ 1.36 over the whole tank (includes F's trapped gas, which is not free; reference only). Source: results/f500_lower_bound.json.

Applied to the bubble part kLa_b at 500 rpm only (kLa_b ∝ holdup at the same k_L and bubble size); kLa_s, the 300 rpm calibration and y_h(0) = 5 % unchanged; apparent kLa recomputed with the same DO-probe model. The 95 % range is the S2 / S2b range scaled by the nominal ratio (approximate; the Monte Carlo was not re-run).

| calibration, model | measured (h⁻¹) | as reported: median [95 %] | what-if, R ≥ 1.25 (free gas): ≥ median [95 %] | vs measured | what-if, R ≥ 1.36 (whole tank) |
|---|---|---|---|---|---|
| Table 2, S2 fixed d_b | 3.70 | 2.44 [2.17–2.72] | ≥ 2.60 [2.32–2.90] (+7 %) | -30 %, -4.9 σ | ≥ 2.67 (-28 %, -4.6 σ) |
| Table 2, S2b break-up, cap 4 mm | 3.70 | 2.78 [2.33–3.35] | ≥ 3.04 [2.54–3.65] (+9 %) | -18 %, -3.0 σ | ≥ 3.15 (-15 %, -2.5 σ) |
| Fig. 1a, S2 fixed d_b | 3.81 | 2.63 [2.31–2.96] | ≥ 2.85 [2.50–3.20] (+8 %) | -25 %, -4.1 σ | ≥ 2.94 (-23 %, -3.7 σ) |
| Fig. 1a, S2b break-up, cap 4 mm | 3.81 | 3.15 [2.52–3.81] | ≥ 3.52 [2.81–4.25] (+12 %) | -8 %, -1.2 σ | ≥ 3.69 (-3 %, -0.5 σ) |

Reading: if F's settled free-gas holdup is at least its 1.92 s value, the one-way under-estimate of the 500 rpm holdup would raise the 500 rpm prediction by at least 7 % (S2) and 9 % (S2b) against Table 2. On this lower bound alone S2 stays 30 % and S2b 18 % below Table 2 (Fig. 1a: see the table). The gap would close further only if F's holdup keeps rising, which this run cannot show. Model vs model; how far the settled holdup lies above the 1.92 s value is unknown.

**F 400 deliberately not run (user 2026-12-09).** The queue rule (start F 400 when the 500 rpm check fails) was overridden on purpose: S2b already matches 400 rpm (+0.1 σ), F 400 would probably not settle in the time left (F 500 did not), and a 400 rpm run would not test the 500 rpm gap.

## Finding

One d_b fitted at 300 rpm predicts 400 rpm within about 1 σ but misses 500 rpm by about 5–6 σ (Table 2: median 2.43 vs 3.7 h⁻¹; Fig. 1a calibration: 2.62 vs 3.81). The measured kLa rises 85 % from 300 to 500 rpm; the one-way kLa_b at fixed d_b rises 26 % (0.94 → 1.19 h⁻¹) because the one-way holdup falls with speed (2.04e-04 → 1.81e-04) while k_L rises with ε^¼. Fitting each speed on its own would need d_b 2.8 / 2.3 / 1.0 mm (y_h(0) = 0). Candidate causes (not tested here): smaller bubbles at higher ε (break-up; fixed d_b in the one-way model), gas recirculated by the impellers raising the holdup (the one-way model has a fixed slip and no capture by the impeller flow), or extra surface transfer at 500 rpm (surface aeration) beyond the S1 surface model. The two-phase runs test the second (two-way coupling, gas carried by the impeller flow) through the ratio a(500)/a(300); their bubble size is fixed too, so they cannot test the first. At 300 rpm the one-way model is within 9 % of F (whole tank), so two-way coupling does not change the level there.

## Notes

- d_b absorbs every bias common to all speeds (k_L form, one-way vs two-way coupling, surface model, headspace start). The test is the speed trend: whether one d_b fitted at 300 rpm predicts 400 and 500 rpm.
- kLa_b and kLa_s come from different meshes and tubes (bubbles: mesh 0.71, moved outlet; surface: mesh 1.41, old tube).
- Bubble size is a fitted parameter here, not a measurement; the calibrated d_b is a model-consistent effective size.
- Model results vs digitised and tabulated measurements; nothing here is validated.
