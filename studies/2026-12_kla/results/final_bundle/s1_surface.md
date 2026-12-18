# S1: surface constant c_s from Xu Fig. 1b, with data uncertainty

Generated 2026-12-06T11:54 by `scripts/s1_surface.py` (`results/s1_surface.json`). Model results compared with digitised measurements; one point is fitted, the other eight are predictions (a test of the surface model, not a validation).

## Set-up

- Data: `data/xu2017_fig1b.csv` (Xu et al. 2017 Fig. 1b, headspace air only, no sparging, water 200 mL, 37 °C, down-pumping), reading uncertainties from `data/Digitised Data - Xu 2017 Fig 1.md`.
- Calibration point: 350 rpm, headspace 10 mL/min, 1.46 ± 0.04 h⁻¹ (reading).
- Surface model: k_L,s = c_s √D (ε/ν)^¼, kLa_s = k_L,s A_s / V_L; ε = area-weighted ε of the cell layer under the free surface from step C (`speed_sweep_200mL.csv`, segment outline, mesh 1.41, steady MRF k-ε; `results/surface_kl.md`). Calibration speed 350 rpm: its own steady case (added to the sweep on the fifth core); the log-log interpolation between 300 and 400 rpm is shown for comparison below.
- AMI correction: not available yet (step D); only the steady variant is shown.
- Simulated measurement: `scripts/kla_ode.py` (V_h 150 mL, V_L 200 mL, headspace inflow of air at Q, no bubbles, DO(0) = 0, 12 s samples, slope of ln(100 − DO) over 20–80 % DO), for y_h(0) = 0, 5 and 10 % of air. **Each simulated run ends when DO exceeds 90 % (cap 8 h), matching Xu's method** (the experiment was terminated once DO exceeded 90 %); the fit window stays 20–80 %. The nominal run length per point is in the tables (column 'run'); at the slowest points it is several hours.
- Uncertainty: σ_total = √(reading² + (0.06 kLa)²) per point; Monte Carlo 500 draws (seed 20261205): every point perturbed by N(0, σ_total), c_s refitted on the perturbed calibration point, the others predicted. Flag: |median − measured| > 2 σ_total. (Apparent kLa tabulated against kLa_s; interpolation error vs direct runs ≤ 0.04 %.)

## steady surface ε

| y_h(0) | c_s nominal | c_s median [95 %] | points flagged (> 2σ) | mean abs error of the medians |
|---|---|---|---|---|
| 0 % | 0.0665 | 0.0664 [0.0558, 0.0780] | 1 / 8 | 5.7 % |
| 5 % | 0.0665 | 0.0668 [0.0557, 0.0799] | 1 / 8 | 5.5 % |
| 10 % | 0.0665 | 0.0665 [0.0555, 0.0786] | 1 / 8 | 5.6 % |

Calibration speed from its own case vs interpolated (log-log, 300–400 rpm), steady ε:

| y_h(0) | kLa_s/c_s at cal. (h⁻¹): own case | interpolated | difference | c_s nominal: own case | interpolated | flagged: own case | interpolated | mean abs error: own case | interpolated |
|---|---|---|---|---|---|---|---|---|---|
| 0 % | 25.0642 | 25.0617 | -0.0 % | 0.0665 | 0.0665 | 1 / 8 | 1 / 8 | 5.7 % | 5.7 % |
| 5 % | 25.0642 | 25.0617 | -0.0 % | 0.0665 | 0.0665 | 1 / 8 | 1 / 8 | 5.5 % | 5.5 % |
| 10 % | 25.0642 | 25.0617 | -0.0 % | 0.0665 | 0.0665 | 1 / 8 | 1 / 8 | 5.6 % | 5.6 % |

### steady, y_h(0) = 0 % of air

| rpm | Q_hs (mL/min) | measured (h⁻¹) ± reading | σ_total | predicted nominal | predicted median [95 %] | miss (median − measured) | miss / σ | draws within 2σ | run (h) | flag |
|---|---|---|---|---|---|---|---|---|---|---|
| 150 | 2.5 | 0.64 ± 0.04 | 0.055 | 0.60 | 0.60 [0.54, 0.65] | -0.04 | -0.8 | 83 % | 4.2 |  |
| 350 | 2.5 | 0.80 ± 0.04 | 0.062 | 0.78 | 0.78 [0.73, 0.82] | -0.02 | -0.4 | 91 % | 3.2 |  |
| 500 | 2.5 | 0.87 ± 0.03 | 0.060 | 0.84 | 0.84 [0.80, 0.87] | -0.03 | -0.5 | 91 % | 3.0 |  |
| 150 | 5 | 0.81 ± 0.05 | 0.070 | 0.77 | 0.77 [0.67, 0.86] | -0.04 | -0.6 | 85 % | 3.3 |  |
| 350 | 5 | 0.96 ± 0.05 | 0.076 | 1.15 | 1.15 [1.04, 1.25] | +0.19 | +2.5 | 37 % | 2.2 | **> 2σ** |
| 500 | 5 | 1.30 ± 0.03 | 0.084 | 1.31 | 1.31 [1.20, 1.41] | +0.01 | +0.2 | 91 % | 1.9 |  |
| 150 | 10 | 0.91 ± 0.03 | 0.062 | 0.86 | 0.86 [0.73, 0.99] | -0.05 | -0.8 | 74 % | 2.9 |  |
| 350 | 10 | 1.46 ± 0.04 | 0.096 | 1.46 | 1.46 [1.27, 1.64] | -0.00 | -0.0 | 100 % | 1.7 | calibration |
| 500 | 10 | 1.78 ± 0.03 | 0.111 | 1.77 | 1.77 [1.56, 1.96] | -0.01 | -0.1 | 85 % | 1.4 |  |

### steady, y_h(0) = 5 % of air

| rpm | Q_hs (mL/min) | measured (h⁻¹) ± reading | σ_total | predicted nominal | predicted median [95 %] | miss (median − measured) | miss / σ | draws within 2σ | run (h) | flag |
|---|---|---|---|---|---|---|---|---|---|---|
| 150 | 2.5 | 0.64 ± 0.04 | 0.055 | 0.60 | 0.60 [0.54, 0.65] | -0.04 | -0.8 | 87 % | 4.2 |  |
| 350 | 2.5 | 0.80 ± 0.04 | 0.062 | 0.78 | 0.78 [0.73, 0.82] | -0.02 | -0.3 | 91 % | 3.2 |  |
| 500 | 2.5 | 0.87 ± 0.03 | 0.060 | 0.84 | 0.84 [0.80, 0.87] | -0.03 | -0.5 | 94 % | 3.0 |  |
| 150 | 5 | 0.81 ± 0.05 | 0.070 | 0.77 | 0.77 [0.67, 0.88] | -0.04 | -0.6 | 86 % | 3.3 |  |
| 350 | 5 | 0.96 ± 0.05 | 0.076 | 1.15 | 1.15 [1.04, 1.26] | +0.19 | +2.5 | 35 % | 2.2 | **> 2σ** |
| 500 | 5 | 1.30 ± 0.03 | 0.084 | 1.31 | 1.32 [1.20, 1.42] | +0.02 | +0.2 | 87 % | 1.9 |  |
| 150 | 10 | 0.91 ± 0.03 | 0.062 | 0.86 | 0.86 [0.73, 1.01] | -0.05 | -0.7 | 75 % | 2.9 |  |
| 350 | 10 | 1.46 ± 0.04 | 0.096 | 1.46 | 1.46 [1.27, 1.67] | +0.00 | +0.1 | 100 % | 1.7 | calibration |
| 500 | 10 | 1.78 ± 0.03 | 0.111 | 1.77 | 1.77 [1.56, 1.99] | -0.01 | -0.1 | 83 % | 1.4 |  |

### steady, y_h(0) = 10 % of air

| rpm | Q_hs (mL/min) | measured (h⁻¹) ± reading | σ_total | predicted nominal | predicted median [95 %] | miss (median − measured) | miss / σ | draws within 2σ | run (h) | flag |
|---|---|---|---|---|---|---|---|---|---|---|
| 150 | 2.5 | 0.64 ± 0.04 | 0.055 | 0.60 | 0.60 [0.54, 0.65] | -0.04 | -0.8 | 85 % | 4.1 |  |
| 350 | 2.5 | 0.80 ± 0.04 | 0.062 | 0.78 | 0.78 [0.73, 0.82] | -0.02 | -0.3 | 94 % | 3.1 |  |
| 500 | 2.5 | 0.87 ± 0.03 | 0.060 | 0.84 | 0.84 [0.80, 0.87] | -0.03 | -0.5 | 90 % | 2.9 |  |
| 150 | 5 | 0.81 ± 0.05 | 0.070 | 0.77 | 0.77 [0.67, 0.87] | -0.04 | -0.6 | 85 % | 3.2 |  |
| 350 | 5 | 0.96 ± 0.05 | 0.076 | 1.15 | 1.15 [1.04, 1.26] | +0.19 | +2.5 | 35 % | 2.1 | **> 2σ** |
| 500 | 5 | 1.30 ± 0.03 | 0.084 | 1.32 | 1.32 [1.20, 1.42] | +0.02 | +0.2 | 92 % | 1.9 |  |
| 150 | 10 | 0.91 ± 0.03 | 0.062 | 0.86 | 0.86 [0.73, 1.00] | -0.05 | -0.8 | 76 % | 2.9 |  |
| 350 | 10 | 1.46 ± 0.04 | 0.096 | 1.46 | 1.46 [1.27, 1.65] | +0.00 | +0.0 | 100 % | 1.7 | calibration |
| 500 | 10 | 1.78 ± 0.03 | 0.111 | 1.77 | 1.77 [1.56, 1.97] | -0.01 | -0.1 | 84 % | 1.4 |  |

## 350 rpm, 5 mL/min re-checked against Fig. 1c

The Fig. 1b marker for this point is partly hidden, so its reading (0.96 ± 0.05 h⁻¹) is uncertain. Fig. 1c shows the same condition (headspace, 5 mL/min, down-pumping, 350 rpm): **1.05 ± 0.03 h⁻¹** (`data/xu2017_fig1c.csv`), σ_total 0.070 h⁻¹ with the same 6 % scatter. Same predictions as above, compared with both readings:

| variant | y_h(0) | predicted median [95 %] | vs Fig. 1b: miss / σ | vs Fig. 1c: miss (h⁻¹) | miss / σ | > 2σ |
|---|---|---|---|---|---|---|
| steady | 0 % | 1.15 [1.04, 1.25] | +2.5 | +0.10 | +1.4 | no |
| steady | 5 % | 1.15 [1.04, 1.26] | +2.5 | +0.10 | +1.5 | no |
| steady | 10 % | 1.15 [1.04, 1.26] | +2.5 | +0.10 | +1.5 | no |

The two panels differ by up to 0.2 h⁻¹ for the same condition (`data/Digitised Data - Xu 2017 Fig 1.md`), which is the run-to-run scatter behind the 6 % term. The flag on this point in the tables above depends on which reading is used.

## c_s against Lamont and Scott

Fitted c_s = **0.0665** (all variants and y_h(0) 0–10 %; 95 % interval from the data uncertainty 0.0558–0.0780). Lamont and Scott's eddy-cell model has the same form, k_L = c √D (ε/ν)^¼, with c ≈ 0.4. The fitted value is **0.17 times** theirs (6.0 times smaller).

c_s is therefore an **empirical constant of this model**, not Lamont and Scott's constant: it absorbs everything the surface model gets wrong at this scale, and it should not be carried to another vessel or mesh without refitting.

Likely cause: the near-surface ε. The free surface is modelled as a flat rigid lid (slip wall), and the k-ε model has no free-surface damping. The ε of the first cell layer is close to the bulk value, because the turbulence there isn't damped as it is at a real surface, where surface-normal fluctuations die out and the eddies that renew the surface are weaker. Because k_L ∝ ε^¼, matching c = 0.4 would need the near-surface ε to be about (0.4 / c_s)⁴ ≈ 1311 times smaller than the model's (at 350 rpm, ε_surf = 0.00319 m²/s³). That factor is too large to come from ε alone; part of the gap can also come from the surface area (flat meshed area vs the real meniscus), from how deep the averaging layer is, and from the range of conditions behind the 0.4. These are not separated here.

## Uncertainty sources

Included in the Monte Carlo:
- **Reading uncertainty** of the digitised markers (±0.03–0.05 h⁻¹ for these nine points; `reading_unc_h`).
- **Experimental scatter, 6 %** of kLa: estimated from Xu's repeated conditions (duplicates at 450 rpm, Fig. 1b vs 1c, Table 2 vs Fig. 1a). It dominates σ_total for all points above ~0.6 h⁻¹. Through the calibration point it moves c_s, so every prediction carries it.
Shown as separate cases, not sampled:
- **Initial headspace oxygen y_h(0)** (0, 5, 10 % of air): not reported by Xu; a lower start lowers the apparent kLa, most at low headspace flow (slow refresh).
- **AMI correction of the near-surface ε**: one ratio measured at 300 rpm (step D) applied at all speeds; k_L,s scales with its fourth root. Because c_s is refitted, the c_s fit largely absorbs the ratio: it cancels at the calibration point and only changes the predictions through the shape of the headspace response, so the AMI variant is not an independent test.
Not included (model side; to be assessed separately):
- Mesh uncertainty of ε (mesh 1.41: ~1–1.5 % in N_p, `results/meshstudy4_report.md`; k_L ∝ ε^¼ -> < 0.5 %).
- Steady RANS near-surface ε and its speed dependence; the calibration speed's own case vs the interpolation is compared above; a flat free surface (no vortex) for A_s.
- Measurement length: the simulated run follows Xu's rule (stop when DO > 90 %, fit 20–80 %). The fit uses only 20–80 % DO, so the stop at 90 % gives the same slope as any longer run; it would matter only for a run cut off below 80 %.
- ODE assumptions: well-mixed headspace of 150 mL (from the vessel's 350 mL total), no DO sensor lag, DO(0) = 0 (Xu: < 5 %), D_O2 = 3.05e-9 m²/s, Henry's law constant at 37 °C.
- Model form: one constant c_s for all speeds and flows; the flow dependence comes only from the headspace dynamics.

Sparge tube: S1 uses the surface values of C, which keeps the original tube with its outlet at r = 8 mm. The two-phase work (F, its references and the one-way runs) moved the outlet to r = 20 mm on 2026-12-06 (results/sparger_move_proposal.md); the tube changes N_p by under 2 % (2026-11 bridge runs, studies/2026-11_geometry_sweep/results/bridge_splits_report.md: tube +1.7 %, outlet r 15 -> 8 mm +0.1 %).
