# Rung 3f: rotating mesh (AMI), single phase, transient

**Purpose.** Find out what N_p and the energy balance look like with **no rotating frame at all**. The mesh has the
same cells as rung 3e (conforming MRF), so 3e → 3f isolates the rotation method (MRF vs rotating mesh).
RUNG3F_AMI.md Phase 3. The full run is on the Windows PC (`RUN_ON_WINDOWS.md`); this Mac ran only a 0.05 s test.

**Geometry.** As rung 3e: Ambr 250 target vessel, 200 mL, 4 baffles, two 3-blade 45° PBTs. Mesh from `mesh/`
(Phase 1, 249,709 cells). The two rotor faceZones (snapped cylinders, r = 16 mm, z = 9–25 and 39–55 mm) become the
cyclicAMI pairs `AMILower1/2` and `AMIUpper1/2` (`system/createBafflesDict.AMI`, then `mergeOrSplitBaffles -split`,
as the v2606 `interFoam/RAS/mixerVesselAMI` tutorial).

**Models.**
- `pimpleFoam`, standard k–ε, water (ν = 1e-6 m²/s).
- `constant/dynamicMeshDict`: `dynamicMotionSolverFvMesh` with `solidBody` + `rotatingMotion` on the cellZones
  `"rotor(Lower|Upper)"`; origin (0 0 0), axis (0 0 1), ω = +31.416 rad/s, the same sense as rung 3.
- Fixed Δt = 5.6e-4 s (1° of blade rotation per step); endTime 6.0 s (30 revolutions); write every 0.5 s,
  purgeWrite 4.
- PIMPLE: 2 outer correctors, 1 pressure corrector, correctPhi, 1 non-orthogonal corrector.
- Initial flow: the converged rung 3e solution, with internal fields copied cell by cell
  (`scripts/copy_internal_fields.py`).
- Function objects (standard only, no coded ones): `forces` per impeller, `tankAverage`, `tankMax`, the y = 0
  `surfaces` plane, residuals, mag(U).
- Decomposition: 6 ranks, `hierarchical` (1 1 6). `processor*` is shipped decomposed.

**What changed from rung 3e:**
- MRF → rotating mesh: no `MRFProperties`. The impeller walls are `movingWallVelocity` (rung 3e: `fixedValue`
  set by MRF), and the interfaces are `cyclicAMI`.
- steady → transient: ddt Euler. The convection schemes are the same interpolations without the steady-state
  `bounded` variant. Solvers have final-iteration variants and a `pcorr` solver for correctPhi.

**Files.** `Allrun.pre` prepares everything on the Mac: AMI mesh, `0/` from rung 3e, decomposition. `Allrun`
runs it with the OpenFOAM scripts (the Mac test). `RUN_ON_WINDOWS.md` lists the Windows commands. The package is
`rung3f_for_windows.tgz` in this folder. Analysis when the results are back: `scripts/post/rung3f_ami.py`.
Test results: `results/rung3e_report.md` ("Rung 3f: Mac test").
