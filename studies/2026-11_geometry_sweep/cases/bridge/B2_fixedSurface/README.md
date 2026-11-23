# B2: B1 + the v2 hardware, old blades (bridge run 2)

**Purpose.** Isolate the effect of the hardware geometry (GEOMETRY_SWEEP.md §3.1).
**Geometry.** Built by `../../../scripts/build_case_v2.py --blades old` from `config/geometry_v2.yaml`:
- impellers at **24 / 54 mm**;
- the rung 3 rectangular PBT blades (`scripts/make_pbt_stl.py`, 0.2 D along the blade, zero thickness, 45°);
- hubs Ø5 × 5 mm;
- shaft Ø4 mm from the floor to the free surface (a rotatingWallVelocity outside the zones);
- a stationary bearing-boss cone (Ø12 mm × 10 mm);
- a stationary sparge tube (OD 3 mm). It runs vertically at r = 26 mm, 45° between two baffles, has one bend at z = 14.87 mm, then runs horizontally to r = 8 mm and ends in a 45° down-inward cut. The closed outlet is the patch `sparger`.
- fixed rotor zones r = 16 mm, z = 17.37–30.63 and 47.37–60.63 mm. These are sized for the worst-case sweep blade; the tube top is 1 mm below the lower zone.

The vessel is the professor's tapered vessel, 200 mL, with a flat free surface at 67.52 mm. All hardware dimensions are "assumed" (`results/parameters_derived.md`).
**Models.** As B1: 37 °C water, steady `simpleFoam`, standard k–ε, conforming MRF, rung 3e schemes and solvers. Function objects: `cases/common/functions`, plus the v2-height disc monitors (`config/flowPattern_v2`) and the shaft torque.
**What changed from B1:** the impeller heights, the shaft, hubs, boss, sparge tube and the rotor-zone extents. The fluid and the blades are unchanged.
Run: `openfoam ./Allrun` (meshes first).
