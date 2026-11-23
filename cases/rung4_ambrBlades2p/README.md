# rung4_ambrBlades2p: Ambr 250, two-phase Euler-Euler, meshed pitched blades

> [!warning] PROVISIONAL
> The MRF zones inject energy (rung 2: 9.6 mW with no blades; rung 2b with omega = 0: none). No conforming-MRF
> mesh (rung 2e/3e) exists yet, so this rung uses the rung 3 L2 mesh and everything from it is provisional.

**Purpose.** Add sparged air to the rung 3 model to isolate the gas hydrodynamics (holdup, gas balance,
gassed power) before adding mass transfer in rung 5.

**Status (2026-11-19):** two-way coupled run on the rung 3 **L1** mesh, running since 23:33 (RUNG4_TWOWAY.md;
see `STATUS.md`). The L2 version (2026-11-14) was not launched: the reference top drew air in, and it cost
~49,000 s per simulated second. Now: degassing top (your decision) and the L1 mesh (13,000 s/s).

## Geometry and mesh

**Now the rung 3 L1 mesh** (blade level 1; 169,576 cells; sparger 4.687 mm^2, z = 10.089 mm, U.air 0.07112 m/s;
cells next to blades median 0.555 mm). It was chosen in Phase A for cost (`meshL1/`, `scripts/mesh_metrics.py`),
and the rung 3 L1 solution is copied cell by cell. The checks below were first made on the rung 3 L2 mesh,
used until 2026-11-14: 201,038 cells, same `snappyHexMeshDict`, `topoSetDict` and blade STLs
(`scripts/make_pbt_stl.py`), same MRF zones (r = 16 mm, z = 9-25 and 39-55 mm, +31.416 rad/s about +z,
down-pumping). Only the background `blockMeshDict` patch types come from the reference generator
(`cases/reference/stirredTank_aeration_Ambr250_target/make_target_mesh.py`): an open `freeSurface` top and a
`sparger` patch. Checked:

- identical cell numbering to rung 3 (same owner/neighbour lists for all 606,886 internal faces), so the rung 3
  solution is copied cell by cell (`scripts/map_rung3_fields.py`, no interpolation);
- `sparger` patch: 16 faces, 4.601 mm^2 (reference 4.564 mm^2, +0.8 %), at z = 10.128 mm (snapped 0.03 mm below
  10.16 mm), outward normal -z, so gas enters going up;
- `checkMesh -allGeometry`: same flags as rung 3 L2 (36 small-determinant cells, ~8.3k concave cells from the
  snapped zero-thickness blades).

## Models

| item | setting | source |
|---|---|---|
| solver | `reactingTwoPhaseEulerFoam`, `basicTwoPhaseSystem`, `purePhaseModel` x 2 | reference, without species |
| phases | water continuous (rho0 1027, mu 1.027e-3), air dispersed (perfect gas) | reference |
| bubbles | `isothermal`, d0 = 3 mm | reference |
| drag | Schiller-Naumann, both pairs | reference |
| virtual mass | constant Cvm = 0.5 | reference |
| turbulent dispersion | **Burns, sigma 0.7** (residualAlpha defaults to the dispersed phase's 1e-6; v2606 reads no `Ctd`) | **new** (missing in reference) |
| turbulence | `mixtureKEpsilon` | reference |
| sparger | U.air = 0.07112 m/s, alpha.air = 0.5 -> 10.000 mL/min on the snapped L1 area | reference BCs, rescaled velocity |
| MRF | `nonRotatingPatches (sparger walls)` | reference fix |
| top | **degassing top**: U.water `slip`, alpha.air `inletOutlet` inletValue 0; U.air `pressureInletOutletVelocity`, p_rgh `prghPressure` | changed from reference (decision, RUNG4_TWOWAY.md) |
| time | transient, adjustTimeStep, maxCo 0.5, 3 outer correctors | reference; +1 non-orth. corrector and `limited corrected 0.5` as rung 3 |
| initial field | rung 3 L1 converged U, k, epsilon, nut (U.air = U.water at t = 0) | `scripts/map_rung3_fields.py --src ../rung3_ambrBlades1p/meshStudy/L1` |

Function objects: `../common/functions.twoPhase` (coded impeller forces with p_rgh and phase viscous stress,
tank averages/maxima, gas in/out, discs and probe rings below each impeller, VTK planes). Header of that
file explains why the stock `forces` object cannot be used in this solver.

## What changed from rung 3

Single-phase steady `simpleFoam` -> transient Euler-Euler with gas; symmetryPlane top -> open top; sparge
outlet wall -> sparger inlet patch; forces via a coded object (p_rgh, phase viscous stress).

## Top boundary problem (found in Phase 2)

With the reference top BCs and the rung 3 flow, liquid leaves through the top near the wall and re-enters
elsewhere. Every re-entering face carries pure air (`inletValue 1`), so air is drawn in at about 40 mL/min,
4x the sparge rate, even with the sparger closed. The reference never saw this: its bladeless flow is weak
and its top flux of air stayed positive. Diagnostic `diag_degassingTop/` tests a liquid-slip top.

## Sub-folders

- `singlePhaseCheck/`: Phase 2, sparger closed, 0.015 s from the rung 3 flow.
- `diag_degassingTop/`: diagnostic, as `singlePhaseCheck` but water `slip` and alpha.air inletValue 0 at the top.
- `meshL1/`: Phase A cost test on the L1 mesh (gas on, degassing top, 0.01 s): 13,000 s/s.
  (`singlePhaseCheck/` and `diag_degassingTop/` are on the old L2 mesh.)

## Running

```sh
openfoam ./Allrun          # first call: 0.orig -> 0, rung 3 fields copied, decomposePar (4 ranks), solve
                           # later calls: continue from processor*/ latest time (raise endTime first)
./Allclean                 # remove run output, keep the mesh (./Allclean --mesh removes it too)
python3 ../../scripts/post/rung4_morning.py --csv    # report + ladder rows
```
