# Rung 3e: conforming MRF (snapped cylindrical zone boundaries), single phase

**Purpose.** Find out whether rung 3's energy excess (P_ε / P_shaft = 2.51) comes from the **shape** of the MRF zone
boundary. Rung 3 used a `cylinderToCell` staircase; here the zone boundary is a true cylinder, snapped by
snappyHexMesh. Everything else is as rung 3 L2. RUNG3F_AMI.md Phase 2.

**Geometry.** Ambr 250 target vessel, 200 mL, 4 baffles. Two 3-blade 45° PBTs (D = 26 mm, z = 17 and 47 mm), as in
rung 3. The mesh is `../rung3f_ambrBladesAMI/mesh` (Phase 1), copied by Allrun: 249,709 cells. The blade-adjacent
cells are identical to rung 3 L2's.

**Models.** steady `simpleFoam`, standard k–ε, water (ν = 1e-6 m²/s); MRF zones `rotorLower` and `rotorUpper`
(+31.416 rad/s about +z, as rung 3); schemes, solvers, `0.orig` and function objects (`../common/functions`) as
rung 3 L2. 3000 iterations.

**What changed from rung 3 (L2):**
- the zone boundaries are snapped cylinders, not stair-steps (the cells near the interfaces differ; there are
  +24 % cells because of the surface refinement there);
- the sparge-outlet plate is removed;
- the zones are named `rotorLower` and `rotorUpper`.

**Bladeless null test:** `bladeless/` (its own README).

Run: `openfoam ./Allrun` (~25 min serial). Results: `results/rung3e_report.md`.
