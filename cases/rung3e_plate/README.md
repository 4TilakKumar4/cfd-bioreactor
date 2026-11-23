# Rung 3e_plate: rung 3e (conforming MRF) with the sparge-outlet plate restored, single phase

**Purpose.** Cheap control (2026-11-20). Rung 3e's lower-impeller N_p is 8.8 % below rung 3 L2's (0.7702 against 0.8444, `results/rung3e_report.md`). Rung 3e changed two things at once: the zone boundary shape and the removal of the sparge-outlet plate. How much of the −8.8 % was the plate?

**Geometry.** Rung 3e's mesh (`../rung3f_ambrBladesAMI/mesh`, 249,709 cells), plus topoSet and createBaffles, which put the plate back as a zero-thickness `walls` baffle, both sides, as in rung 3 L2.
- The plate is the 2×2-base-cell square on the axis (2.56 × 2.56 mm), now 16 refined faces.
- It sits at **z = 10.410 mm**, the nearest face plane. snappyHexMesh moved the 10.16 mm block plane near the axis, so this is 0.25 mm above rung 3's plate.
- `walls` is in `nonRotatingPatches` of both MRF zones, so the plate is stationary, although it lies inside `rotorLower` (z = 9–25 mm).
- checkMesh fails the same 3 checks as the rung 3e mesh, with the same numbers.

**Models.** As rung 3e: steady `simpleFoam`, standard k–ε, MRF `rotorLower`/`rotorUpper`, 3000 iterations. The function objects come from `../common/functions`, which now includes the flow-pattern monitors.

**What changed from rung 3e:** the plate is restored. Nothing else.

Run: `openfoam ./Allrun` (mesh + solve, ~20 min serial). Result: `results/controls_20261120.md`.
