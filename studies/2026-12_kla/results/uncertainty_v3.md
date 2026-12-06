# Numerical uncertainty, geometry v3 baseline (item E, 2026-12-04 night queue)

> Baseline heights 23.8/53.8 mm, outline **segment**, pH probe, 200 mL, 300 rpm, steady MRF, water at 37 °C. Model results only. PROVISIONAL. **Power gate flag:** power gate failed: best outline 'segment' 20.5 % off

Generated 2026-12-05 05:56 by `scripts/run_uncertainty_v3.py` (results/uncertainty_v3.json).

| case | what | cells | N_p lower | N_p upper | **N_p total** | vs medium | P_ε/P_shaft | ε near surface (m²/s³) | checks | wall (h) |
|---|---|---|---|---|---|---|---|---|---|---|
| mesh_coarse | background mesh / 1.25 | 209557 | 0.9997 | 0.7798 | **1.7794** | -0.46 % | 0.551 | 0.00139 | OK | 0.50 |
| mesh_medium | standard mesh (= speed-sweep case) | 344712 | 1.0314 | 0.7563 | **1.7877** | +0.00 % | 0.632 | 0.00169 | OK | 0.82 |
| mesh_fine | background mesh × 1.25 | 576780 | 1.0633 | 0.8023 | **1.8657** | +4.36 % | 0.696 | 0.00243 | OK | 1.26 |
| zones | rotor zones r 18.25 mm (1.39 D; 1.5 D blocked by the probe clearance rule) | 368302 | 1.0299 | 0.7797 | **1.8096** | +1.23 % | 0.629 | 0.00193 | OK | 0.81 |
| sst | k-ω SST, medium mesh | 344712 | 1.0640 | 0.7917 | **1.8557** | +3.80 % | 0.330 | 0.00265 | FAILED-CHECKS | 1.27 |

## Mesh study (total N_p; Celik et al. 2008, J. Fluids Eng. 130:078001)

| quantity | value |
|---|---|
| refinement ratios r21 / r32 (from cell counts) | 1.187 / 1.180 |
| convergence type | divergent |
| fine vs medium | +4.36 % |
| medium vs coarse | +0.47 % |

**Divergent: the change grows with refinement (fine vs medium larger than medium vs coarse), so the meshes are not in the asymptotic range. No apparent order, extrapolation or GCI is quoted (Celik et al. 2008 do not define them for this case).** Mesh uncertainty of the medium mesh: at least the fine-medium difference.

The production mesh of every other run is the medium mesh.
