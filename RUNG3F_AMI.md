# Task: one cylindrical-interface mesh, two tests (rung 3e conforming MRF, rung 3f AMI)

Read `PLAN.md`, `CLAUDE.md`, `results/rung2_report.md`, `results/rung3_report.md` and `results/rung2b_omega0_report.md` first.

## Goal

Find out how much of rung 3's problems come from the **MRF zone boundary shape** and how much from **MRF itself**, using one mesh for both tests:

| Case | Mesh | Rotation | Answers |
|---|---|---|---|
| Rung 3 (exists) | Staircase MRF zones (`cylinderToCell`) | MRF | baseline: total N_p 1.623 (L2), P_ε / P_shaft = 2.51 |
| **Rung 3e** (new, this Mac) | **Cylindrical interfaces** (this task) | MRF | Does a true cylindrical zone boundary remove the energy injection? |
| **Rung 3f** (new, Windows PC) | **Same mesh**, interfaces turned into cyclicAMI | Rotating mesh (AMI) | What do N_p and the energy balance look like with no rotating frame at all? |

Because 3e and 3f share the same cells, the difference between them is the rotation method alone, and the difference between rung 3 and 3e is the zone boundary shape alone.

Single phase, steady (3e) and transient (3f), water, standard k-ε, 300 rpm, rung 3 L2 blade refinement. **Rung 3e and the meshing run on this Mac now; rung 3f's full run happens on a native Windows PC** (OpenFOAM v2606 MinGW build, which cannot compile dynamic code).

## Rules

- Don't modify any existing case. New folders: `cases/rung3e_conformingMRF/` and `cases/rung3f_ambrBladesAMI/`.
- **Heavy work on this Mac only before the gas-off control run (`rung4c_gasOff`) starts.** If that run is already going, do file-writing only and put every meshing and solver command into `RUN_ON_WINDOWS.md` instead.
- Ask before any Mac run expected to take more than 30 min.
- No coded function objects anywhere in rung 3f (the Windows build can't compile them). Standard `forces` works in single phase.
- Check every dictionary keyword against v2606 tutorials (`find $FOAM_TUTORIALS -iname "*AMI*"`; look at the mixer-vessel AMI cases) before using it.

## Phase 1: the mesh (`cases/rung3f_ambrBladesAMI/mesh/`)

1. Start from the rung 3 L2 pipeline: same background `blockMeshDict` (from `make_target_mesh.py`), same impeller STL, same blade refinement.
2. Add **two cylindrical surfaces** (`searchableCylinder` in `snappyHexMeshDict`), one around each impeller: **r = 16 mm, z = 9 to 25 mm and z = 39 to 55 mm** (the rung 3 MRF zones). Use them as **faceZones with cellZones inside** (`cellZoneInside inside`), snapped to the cylinders, as in the AMI mixer tutorials. Name the cellZones `rotorLower` and `rotorUpper`.
3. **Sparger:** this is single phase, and in an AMI run the free-floating sparge outlet would sit inside a rotating region. Remove the sparger patch (make it ordinary fluid). If that is not straightforward, keep it as a wall inside the rotor and note it.
4. `checkMesh`: `Mesh OK`; liquid volume within ±1 % of 200 mL; report max non-orthogonality and skewness vs rung 3 L2.
5. **Check the interfaces are cylinders:** for the faces of each faceZone, report max |n · θ̂| (θ̂ = tangential direction at the face centre); it should be about 0. Report how many faces have it above 0.05. Compare with the rung 3 staircase zones.
6. Report the cell count and the blade-adjacent cell size, compared with rung 3 L2.

Keep the mesh at this stage (faceZones are still internal faces) for rung 3e.

## Phase 2: rung 3e, conforming MRF (this Mac)

1. Copy the Phase 1 mesh into `cases/rung3e_conformingMRF/`. MRF on `rotorLower` and `rotorUpper`, 31.416 rad/s about +z, same sense as rung 3.
2. Everything else as rung 3 L2: `simpleFoam`, k-ε, schemes, `0.orig`, function objects (`forces` per impeller, `tankAverage`, `tankMax`, `yPlus`, `surfaces`).
3. Run to convergence (monitored outputs < 0.5 % change over the last 20 %).
4. **Also run a bladeless version** (`cases/rung3e_conformingMRF/bladeless/`): same cylindrical-interface mesh pipeline **without** the impeller STL, MRF on, 300 rpm. This is the rung 2 null test on a conforming boundary.
5. Report with the post-processing scripts:
   - bladeless: mean |U| / tip speed and P_ε, vs rung 2 (3.3 %, 9.6 mW) and rung 2b (about 0);
   - bladed: per-impeller and total N_p vs rung 3 L2 (1.623) and vs **1.34 (total)**; P_shaft, P_ε and **P_ε / P_shaft** vs rung 3's 2.51; dissipation share inside the rotor zones;
   - slices with the same fixed colour ranges as rung 2 and rung 3.

**Pass criteria (report pass or fail):** bladeless P_ε < 10 % of rung 2's 9.6 mW; bladed P_ε / P_shaft ≤ 1.

## Phase 3: rung 3f, AMI case (prepare here, run on Windows)

1. From the Phase 1 mesh, turn each cylindrical faceZone into a **cyclicAMI patch pair** (`createBaffles`, as in the tutorials). Report the AMI weights from `checkMesh` (should be close to 1 on both sides).
2. `constant/dynamicMeshDict`: `dynamicMotionSolverFvMesh` with `solidBody` motion of `rotorLower` and `rotorUpper`, `rotatingMotion`, origin (0 0 0), axis (0 0 1), omega 31.416 rad/s, same sense as rung 3.
3. Solver `pimpleFoam`, k-ε, water, schemes as close to rung 3 as transient allows. **Fixed Δt = 5.6 × 10⁻⁴ s** (blade tip moves about 1° per step). Report the max Courant number in the test. PIMPLE with 2 outer correctors unless the tutorials suggest otherwise.
4. **Initial flow:** the converged **rung 3e** solution (same cells, so copy the fields directly; no `mapFields` needed).
5. Function objects: standard `forces` per impeller (blade and hub patches), `tankAverage` (volume mean of mag(U), epsilon), `tankMax`, `surfaces` (y = 0 plane). Write fields every 0.5 s, `purgeWrite 4`, **endTime 6.0** (30 revolutions).
6. **Decomposition:** `decomposeParDict` for 6 ranks with **`method hierarchical`** (always available; don't rely on scotch on Windows). Also **decompose it here** and include the `processor*` folders, so the Windows PC doesn't need to run `decomposePar` at all.
7. **Short test on this Mac:** run 0.05 s (about a quarter revolution) on 4 ranks. Check: it runs; AMI weights stay near 1; torque has the same sign as rung 3. Measure cost per simulated second and **estimate the 6 s run on 6 ranks**. Save the test's torque at t = 0.05 s for the Windows reproducibility check. Then reset the case to t = 0.
8. **`RUN_ON_WINDOWS.md`** (Unix line endings), every command in order so it can be run by hand from the MSYS2 terminal of the native v2606 build:
   - check `echo $WM_PROJECT_VERSION` shows v2606;
   - the 0.05 s reproducibility test (run in parallel from the shipped `processor*` folders; compare torque at 0.05 s with the Mac value, expect agreement within about 1 %);
   - the full run, with MS-MPI (`mpiexec -n 6 pimpleFoam -parallel`) and a serial fallback;
   - how to check progress, how to stop cleanly (`stopAt writeNow` in `system/controlDict`), how to restart;
   - what to copy back: `postProcessing/`, `log.*`, the latest time folder (after `reconstructPar -latestTime`).
9. Package: `rung3f_for_windows.tgz` containing the case with mesh, `0/`, `processor*` at time 0, `RUN_ON_WINDOWS.md`; no other time folders or logs. Report its size.

## Phase 4: analysis plan (write the script now, run it when results come back)

`scripts/post/rung3f_ami.py`:
- torque per impeller over time; discard the first 20 revolutions, average over the **last 10 whole revolutions** (AMI torque oscillates with blade passage);
- per-impeller and total N_p vs rung 3, rung 3e and **1.34 (total)**;
- P_shaft vs P_ε (volume integral of ε, cell volumes from `writeCellVolumes`), **P_ε / P_shaft**;
- revolution-to-revolution change of the averaged torque (convergence);
- y = 0 slices with the fixed colour ranges;
- a three-way table: rung 3 (staircase MRF) vs 3e (conforming MRF) vs 3f (AMI), plus ladder rows.

## Report when done

Mesh quality and interface checks; rung 3e bladeless and bladed results against the pass criteria; rung 3f test results, cost and Windows run-time estimate; package location and size. Update `PLAN.md` status.
