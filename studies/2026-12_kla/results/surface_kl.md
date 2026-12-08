# Surface mass-transfer coefficient per speed (item 6a)

Generated 2026-12-06 08:34 by `scripts/surface_kl.py` from `speed_sweep_200mL.csv` (segment outline, baseline heights, 200 mL). k_L,s = c_s √D (ε/ν)^¼ with D = 3.05e-9 m²/s, ν = 6.96e-7 m²/s; ε = area-weighted ε of the cell layer under the free surface (steady MRF k-ε); kLa_s = k_L,s A_s / V_L with the meshed surface area and V_L = 200 mL. c_s is not calibrated yet (S1): values are per unit c_s. Model output only.

AMI correction: not available yet (step D has not produced ami.json).

| rpm | ε_surf (m²/s³) | A_s (cm²) | k_L,s / c_s (m/s) | kLa_s / c_s (h⁻¹) | with AMI ratio: k_L,s / c_s | kLa_s / c_s (h⁻¹) |
|---|---|---|---|---|---|---|
| 150 | 0.000261 | 30.64 | 2.431e-04 | 13.407 | - | - |
| 200 | 0.000608 | 30.64 | 3.002e-04 | 16.559 | - | - |
| 300 | 0.00204 | 30.64 | 4.066e-04 | 22.427 | - | - |
| 350 | 0.00319 | 30.64 | 4.544e-04 | 25.064 | - | - |
| 400 | 0.00469 | 30.64 | 5.002e-04 | 27.593 | - | - |
| 500 | 0.00917 | 30.64 | 5.917e-04 | 32.639 | - | - |
| 650 | 0.0206 | 30.64 | 7.240e-04 | 39.934 | - | - |

Cases: `segment_probe_z23.8_150rpm`, `segment_probe_z23.8_200rpm`, `segment_probe_z23.8_300rpm`, `segment_probe_z23.8_350rpm`, `segment_probe_z23.8_400rpm`, `segment_probe_z23.8_500rpm`, `segment_probe_z23.8_650rpm`; A_s from each case's surface_turb.json.
