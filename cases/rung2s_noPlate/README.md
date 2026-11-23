# Rung 2s: rung 2 (bladeless, staircase MRF) with the sparge-outlet plate removed, single phase

**Purpose.** Cheap control (2026-11-20). Rung 2's bladeless null test injects P_ε ≈ 9.6 mW (`results/rung2_report.md`), and rung 3e showed the staircase MRF zone boundary is the main cause. Does any of the 9.6 mW come from the closed sparge-outlet plate on the axis inside the lower MRF zone?

**Geometry.** Rung 2's mesh exactly: 72,192 cells, the same `make_target_mesh.py`, blockMesh and topoSet. The only difference is that `createBafflesDict` no longer turns the sparge-outlet faces (a 2×2-cell square on the axis at z = 10.16 mm) into a `walls` baffle. Those faces stay ordinary internal faces, so the `walls` patch has 7,200 faces against rung 2's 7,208.

**Models.** As rung 2: steady `simpleFoam`, standard k–ε, ν = 1e-6 m²/s, staircase `cylinderToCell` MRF zones, 6000 iterations. The function objects are rung 2's, plus `../common/flowPattern`.

**What changed from rung 2:** the plate is removed. Nothing else.

Run: `openfoam ./Allrun` (mesh + solve, ~7 min serial). Result: `results/controls_20261120.md`.
