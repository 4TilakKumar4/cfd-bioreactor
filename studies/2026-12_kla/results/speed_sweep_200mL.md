# Speed sweep at 200 mL (step C, mesh 1.41): N_p and blade y⁺

Generated 2026-12-06 11:54 by `scripts/yplus_sweep.py` from `results/speed_sweep_200mL.csv` (cases in `cases/sweep200/`; steady MRF k-ε, segment outline, pH probe, down-pumping, water 37 °C, 3000 iterations, mesh background scale 1.41). 350 rpm cases: the add-on of 2026-12-06. y⁺ from each case's final `yPlus` field on the blade faces of both impellers (area-weighted mean; face min, 5th and 95th percentiles, max). Torque split from the forces function objects (z moment, mean of the last 20 % of iterations). Model results only.

## baseline heights 23.8/53.8 mm

| rpm | Re | N_p total | N_p lower / upper | N_p pressure | N_p viscous | viscous share | blade y⁺ mean | y⁺ min – p5 – p95 – max | blade area with y⁺ > 11.53 | status |
|---|---|---|---|---|---|---|---|---|---|---|
| 150 | 2466 | 2.094 | 1.191 / 0.903 | 1.431 | 0.663 | 31.6 % | 2.06 | 0.10 – 0.81 – 4.1 – 8.8 | 0.0 % | OK |
| 200 | 3288 | 1.994 | 1.134 / 0.860 | 1.427 | 0.567 | 28.4 % | 2.51 | 0.13 – 1.02 – 4.9 – 10.4 | 0.0 % | OK |
| 300 | 4931 | 1.879 | 1.071 / 0.807 | 1.435 | 0.444 | 23.6 % | 3.29 | 0.15 – 1.39 – 6.3 – 13.2 | 0.0 % | OK |
| 350 | 5753 | 1.835 | 1.048 / 0.787 | 1.435 | 0.400 | 21.8 % | 3.62 | 0.15 – 1.55 – 6.9 – 15.4 | 0.0 % | OK |
| 400 | 6575 | 1.800 | 1.031 / 0.769 | 1.436 | 0.364 | 20.2 % | 3.94 | 0.16 – 1.69 – 7.5 – 17.5 | 0.1 % | OK |
| 500 | 8219 | 1.748 | 1.001 / 0.747 | 1.440 | 0.308 | 17.6 % | 4.53 | 0.16 – 1.97 – 8.5 – 22.1 | 0.7 % | OK |
| 650 | 10685 | 1.701 | 0.975 / 0.726 | 1.450 | 0.252 | 14.8 % | 5.38 | 0.20 – 2.32 – 11.7 – 29.0 | 3.5 % | OK |

150 → 650 rpm: N_p 2.09 → 1.70 (-19 %); pressure part 1.43 → 1.45 (+1 %), viscous part 0.66 → 0.25 (-62 %); blade y⁺ mean 2.1 → 5.4; log-law share of the blade area 0 % → 3 %. Log-log slopes vs Re: N_p -0.143, pressure part +0.009, viscous part -0.658.

## heights 17/47 mm

| rpm | Re | N_p total | N_p lower / upper | N_p pressure | N_p viscous | viscous share | blade y⁺ mean | y⁺ min – p5 – p95 – max | blade area with y⁺ > 11.53 | status |
|---|---|---|---|---|---|---|---|---|---|---|
| 150 | 2466 | 2.079 | 1.168 / 0.911 | 1.409 | 0.670 | 32.2 % | 2.07 | 0.07 – 0.82 – 4.1 – 9.6 | 0.0 % | OK |
| 200 | 3288 | 1.764 | 0.883 / 0.881 | 1.183 | 0.581 | 33.0 % | 2.47 | 0.09 – 1.00 – 4.8 – 11.2 | 0.0 % | OK |
| 300 | 4931 | 1.635 | 0.809 / 0.825 | 1.184 | 0.450 | 27.5 % | 3.22 | 0.11 – 1.34 – 6.2 – 14.1 | 0.0 % | OK |
| 350 | 5753 | 1.589 | 0.786 / 0.803 | 1.184 | 0.404 | 25.5 % | 3.55 | 0.13 – 1.49 – 6.8 – 16.7 | 0.1 % | OK |
| 400 | 6575 | 1.554 | 0.768 / 0.786 | 1.187 | 0.367 | 23.6 % | 3.86 | 0.15 – 1.64 – 7.3 – 19.3 | 0.2 % | OK |
| 500 | 8219 | 1.505 | 0.743 / 0.762 | 1.194 | 0.310 | 20.6 % | 4.44 | 0.21 – 1.90 – 8.4 – 24.6 | 0.8 % | OK |
| 650 | 10685 | 1.457 | 0.718 / 0.739 | 1.204 | 0.253 | 17.4 % | 5.29 | 0.28 – 2.25 – 11.7 – 32.6 | 3.5 % | OK |

150 → 650 rpm: N_p 2.08 → 1.46 (-30 %); pressure part 1.41 → 1.20 (-15 %), viscous part 0.67 → 0.25 (-62 %); blade y⁺ mean 2.1 → 5.3; log-law share of the blade area 0 % → 3 %. Log-log slopes vs Re: N_p -0.226, pressure part -0.077, viscous part -0.667.

## Comparison with Miranda et al. (2026)

Miranda et al. report N_p flat above Re ≈ 2000 (fully turbulent). The whole sweep is above that: Re 2466 at 150 rpm to 10685 at 650 rpm. The model's N_p falls by 19 % over this range (2.09 → 1.70), so the model does not reproduce the flat trend.

What the torque split shows (baseline heights):
- **The pressure part of N_p is flat**: 1.43 at 150 rpm, 1.45 at 650 rpm (log-log slope vs Re +0.009), as Miranda et al. find for N_p as a whole.
- **The whole decline is in the viscous (skin-friction) part**: 0.66 → 0.25, slope -0.66 vs Re (close to a laminar-boundary-layer Re^-0.5 scaling). Its share of N_p falls from 32 % at 150 rpm to 15 % at 650 rpm.
- **Blade y⁺ is low**: area mean 2.1 at 150 rpm to 5.4 at 650 rpm, max 29. 97–100 % of the blade area is below y⁺ 11.53, where the stepwise nutkWallFunction uses its laminar branch (ν_t,wall = 0). The wall shear is then the laminar ν ∂u/∂n from a first cell at y⁺ 2–5: the boundary layer is neither resolved (y⁺ ~ 1) nor wall-function modelled (y⁺ > 30).
- Reading: a viscous share of 15–32 % is high for a pitched-blade impeller at these Re, where form drag usually dominates; the Re-dependent part of the model's N_p comes from this near-wall treatment, while the pressure part behaves as the measurements do. This is an interpretation of model output, not a measured split. Testing it needs a near-wall change (for example k-ω SST with the blade layer resolved to y⁺ ~ 1, or continuous wall-function blending) at two speeds: not run, because that changes the turbulence model / wall treatment and needs your decision.
- Consequence for the gate: at 441 rpm the model's total N_p is 15 % below the paper with the probe (results/gate_v3.md); if the friction part is overpredicted, the pressure part is further below the paper than the total suggests.

Notes: y⁺ is face-based at the final iteration (steady MRF). N_p from check_case_v3.py (both impellers; the shaft is not included). At 17/47 mm the viscous part falls the same way, and the pressure part also drops (−15 % from 150 to 650 rpm).

Sparge tube: C (and S1, which uses C) keeps the original tube with its outlet at r = 8 mm. The two-phase work (F, its references and the one-way runs) moved the outlet to r = 20 mm on 2026-12-06 (results/sparger_move_proposal.md); the tube changes N_p by under 2 % (2026-11 bridge runs, studies/2026-11_geometry_sweep/results/bridge_splits_report.md: tube +1.7 %, outlet r 15 -> 8 mm +0.1 %).
