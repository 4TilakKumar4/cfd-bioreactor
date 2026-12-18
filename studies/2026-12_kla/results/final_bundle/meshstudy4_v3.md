# Four-mesh study, geometry v3 baseline (user 2026-12-05)

> Baseline heights 23.8/53.8 mm, outline **segment**, pH probe, 200 mL, 300 rpm, steady MRF k-ε, water at 37 °C. Model results only. PROVISIONAL. Follows the divergent three-mesh study in `results/uncertainty_v3.md`.

Generated 2026-12-05 16:13 by `scripts/run_meshstudy4_v3.py` (`results/meshstudy4_v3.json`; scale 1.0 = `cases/uncertainty/mesh_medium/checks.json`).

| mesh | background scale | cells | N_p lower | N_p upper | **N_p total** | vs scale 1.0 | y+ blades mean / max | P_ε/P_shaft | checks | wall (h) |
|---|---|---|---|---|---|---|---|---|---|---|
| mesh4_s071 | 0.71 | 163300 | 0.9901 | 0.7170 | **1.7071** | -4.51 % | 5.929 / 25.286 | 0.521 | OK | 0.33 |
| mesh_medium (E) | 1.0 | 344712 | 1.0314 | 0.7563 | **1.7877** | +0.00 % | 4.701 / 17.247 | 0.632 | OK | 0.82 |
| mesh4_s141 | 1.41 | 800706 | 1.0713 | 0.8074 | **1.8787** | +5.09 % | 3.685 / 13.174 | 0.728 | OK | 1.39 |
| mesh4_s200 | 2.0 | 1921213 | 1.0704 | 0.8296 | **1.9000** | +6.28 % | 2.804 / 9.804 | 0.809 | OK | 3.13 |

## Celik et al. (2008) per triplet (coarse / medium / fine)

**mesh4_s071 / mesh_medium (E) / mesh4_s141**: r21 1.324, r32 1.283; convergence **divergent**
- not monotonic convergence: no apparent order or GCI quoted (the change grows with refinement)

**mesh_medium (E) / mesh4_s141 / mesh4_s200**: r21 1.339, r32 1.324; convergence **monotonic**
- apparent order p 5.23, extrapolated N_p 1.9060, GCI fine 0.39 %, GCI medium 1.81 %

Notes: k-ε with standard wall functions; blade y+ in the buffer layer on every mesh (see table), so part of the mesh dependence may be the wall treatment changing with y+, not discretisation error alone.
