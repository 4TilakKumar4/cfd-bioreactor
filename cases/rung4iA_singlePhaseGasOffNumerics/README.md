# Rung 4iA: single-phase solver with the gas-off control's numerics (isolation test, PROVISIONAL)

**Purpose.** The gas-off control (`../rung4c_gasOff`, reactingTwoPhaseEulerFoam, no gas) shows the rung 4 torque rise and
nu_t growth; rung 3t staircase (`../rung3t_staircase`, pimpleFoam) does not. This test keeps the single-phase solver and
standard k-epsilon of rung 3t and takes three settings from the gas-off control: if it shows the rise, the cause is among
these three; if not, they are ruled out. Report: `results/twophase_isolation.md`.

**Geometry.** Ambr 250 target vessel, two 4-blade PBTs, rung 3 L1 cells (169,576), staircase MRF zones (300 rpm).
`constant/polyMesh` copied from `../rung4c_gasOff` (rung 3t's mesh with the sparger patch: 16 wall faces become a closed
`sparger` patch, one hub face differs, ~2,400 snapped points near the blades differ by <= 0.13 mm).

**Models.** pimpleFoam, incompressible, nu 1e-6, standard kEpsilon, MRF; PIMPLE 2 outer / 1 pressure / 1 non-orth corrector
(as rung 3t). Start: the rung 3 L1 steady solution (iteration 3000) for U, k, epsilon, nut, cell by cell; p starts at 0
(the control's p_rgh is not mapped either). Monitors: rung 3t's (forces, tankAverage nut/k/epsilon, discs, flowPattern).

**What changed from rung 3t staircase** (each taken from the gas-off control):
1. velocity scheme: div(phi,U) Gauss limitedLinearV 1 (was linearUpwind grad(U));
2. top boundary: freeSurface U slip, p fixed 0, k/epsilon inletOutlet (was symmetryPlane);
3. maxCo 0.5 (was 1).
Also endTime 2.8 s and the mesh file as above. Built by `scripts/build_twophase_isolation.py`.

Run: `openfoam ./Allrun` (from zsh). Stop: `bash scripts/stop_rung4.sh cases/rung4iA_singlePhaseGasOffNumerics` (repo root).
