# B1: rung 3e exactly, but water at 37 °C (bridge run 1)

**Purpose.** Isolate the effect of the fluid properties alone (GEOMETRY_SWEEP.md §3.1).
**Geometry.** Rung 3e unchanged: the mesh is `cases/rung3f_ambrBladesAMI/mesh` (249,709 cells, read only, copied); impellers at 17 / 47 mm; rung 3 rectangular PBT blades (0.2 D along the blade, zero thickness, 45°); no shaft, boss or tube; 200 mL.
**Models.** Steady `simpleFoam`, standard k–ε, MRF zones `rotorLower` / `rotorUpper` (300 rpm). Schemes, solvers and 0.orig are rung 3e's; function objects come from `cases/common/functions`.
**What changed from rung 3e:** ν = 6.96e-7 m²/s (was 1e-6) and the force objects' rhoInf = 993.3 kg/m³ (was 1000), for water at 37 °C. Re = ND²/ν = 4,860 (was 3,380). Nothing else.
Run: `openfoam ./Allrun`.
