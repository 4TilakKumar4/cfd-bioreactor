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

## Mesh 1.41: k-ω SST and enlarged rotor zones (queue 12-08, user 2026-12-08)

Generated 2026-12-09 05:10 by `scripts/queue_20261208.py` (results/uncertainty_v3_m141.json). Steady MRF, 200 mL, 300 rpm, segment, pH probe, mesh 1.41 (step E above used the standard mesh 1.0). Rotor zones: 1.5 D (19.65 mm) is blocked by the probe clearance rule (probe inner edge r 19.5 mm; 1 mm rule + 0.25 mm margin), so 18.25 mm (1.39 D) as in E. Model results only.

| case | what | cells | N_p lower | N_p upper | **N_p total** | vs base | P_ε/P_shaft | checks | wall (h) |
|---|---|---|---|---|---|---|---|---|---|
| mesh4_s141 | k-ε base (mesh 1.41, done 2026-12-05) | 800706 | 1.0713 | 0.8074 | **1.8787** | +0.00 % | 0.728 | OK | 1.39 |
| sst_m141 | k-ω SST, mesh of mesh4_s141 | 800706 | 1.0936 | 0.8092 | **1.9028** | +1.28 % | 0.431 | FAILED-CHECKS | 2.88 |
| zones_m141 | rotor zones r 18.25 mm (1.39 D), mesh 1.41 | 865246 | 1.0551 | 0.8298 | **1.8849** | +0.33 % | 0.729 | OK | 1.41 |

### k-ω SST at mesh 1.41, fix attempt 2 (the last; user 2026-12-09): **indicative (steady SST does not converge to 0.5%; averaged)**

Generated 2026-12-09 11:17 by `scripts/sst_attempt2.py` (results/uncertainty_v3_m141.json, key sst_m141_attempt2).
Continued from 6000 with under-relaxation U 0.7 → 0.5, k/ω 0.7 → 0.5 (SIMPLEC unchanged), up to 4000 more
iterations with a 2 h cap; ran to iteration 10000,
wall 1.78 h. Values = mean over the last 2000 iterations
(iterations 8001-10000 (2000 torque / 200 tank-average samples)); in brackets min to max over the same window (the oscillation amplitude, taken as the uncertainty) and
± half of it in %. The 0.5 % convergence check over the last 20 %: torque_lower 0.38 %, torque_upper 1.13 %, mean_magU 2.05 %, mean_eps 1.95 %
(FAILED-CHECKS). Model results only; no further attempts (user).

| quantity | k-ω SST, mean (min to max; ± half-amplitude) | k-ε base mesh4_s141 |
|---|---|---|
| N_p lower | 1.1009 (1.0570 to 1.1389; ±3.7 %) | 1.0713 |
| N_p upper | 0.8155 (0.7680 to 0.8520; ±5.2 %) | 0.8074 |
| **N_p total** | **1.9164 (1.8264 to 1.9716; ±3.8 %)** | **1.8787** |
| mean ε (m²/s³) | 6.400e-03 (6.085e-03 to 6.635e-03; ±4.3 %) | (see mesh4_s141) |
| P_ε/P_shaft | 0.433 (0.415 to 0.462; ±5.4 %) | 0.728 |

Total N_p vs the k-ε base: +2.01 %. SST's P_ε/P_shaft stays well below k-ε's: with ε = 0.09 k ω the
SST dissipation in the tank accounts for less of the shaft power (where the rest goes, e.g. near-wall cells or numerical
dissipation, was not tested), so mean ε from SST is not a like-for-like substitute
for k-ε's in the kLa models.
