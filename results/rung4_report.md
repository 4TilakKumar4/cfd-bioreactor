# Rung 4 report: cases/rung4_ambrBlades2p (two-phase, meshed PBTs)

> [!warning] PROVISIONAL, and the overnight run was NOT launched
> Everything here is provisional until the MRF boundary is fixed (rung 2: 9.6 mW dissipated with no blades; rung 2b, omega = 0: zero). The overnight run was not started: the reference top boundary draws air into the tank once the meshed impellers drive the flow (Phase 2). Once a run exists, `python3 scripts/post/rung4_morning.py --csv` regenerates this file, with these notes as an appendix.

**No rung 4 ladder rows yet.** Nothing has reached quasi-steady state. The rung 3 rows were recomputed with the total-N_p convention: L2 total 1.623 = +21.1 % vs 1.34.

## Rung 4 setup and pre-launch checks (2026-11-14, 02:50-04:30)

All numbers from `cases/rung4_ambrBlades2p/` and its sub-folders unless stated otherwise. Everything here is
**provisional**: no conforming-MRF mesh (rung 2e/3e) exists, so the rung 3 L2 mesh with its staircase MRF
zones is used, and the MRF energy artifact (rung 2: 9.6 mW with no blades) is still present.

### Earlier trial run (moved to `cases/rung4_ambrBlades2p_trial1/`)

The earlier rung 4 run was not running at 02:51 (no solver process; its log ends with `End` and
`reconstructPar` ran at 13:55 on 2026-11-13). It was moved, not deleted. On the same mesh as now (rung 3 L2
blades cut into the reference background with its open top and sparger patch; 201,038 cells), it ran
`reactingTwoPhaseEulerFoam` with the same basic two-phase physics (3 mm isothermal bubbles,
Schiller-Naumann drag, virtual mass 0.5, Burns dispersion, mixtureKEpsilon) **from rest**, gas on, 0 to 0.05 s
on 3 ranks: 1,797 steps, 2,502 s wall (shared the CPU with the rung 3 rpm400/rpm500 runs), so about 50,000 s
per simulated second. Delta t settled at 3.7e-5 s, limited by the relative-velocity (Ur) Courant number
(0.507), not the flow Courant number (max 0.155). Its impeller `forces` objects were **disabled** (the stock
object stops in this solver; see below), so it produced no torque or F_z. Its monitors read: sparger gas
-1.66673e-7 m^3/s (10.000 mL/min), top gas outflow ~1e-18 (gas had not reached the top), holdup 4.18e-5 at
0.05 s. Its flow was still spinning up (0.25 revolutions), which is why it never showed the top-boundary
problem below.

### Phase 1: case setup: PASSED

- Mesh: rung 3 L2, identical cell numbering (owner/neighbour lists equal for all 606,886 internal faces),
  so the rung 3 converged solution (U, k, epsilon, nut at iteration 3000) is copied cell by cell
  (`scripts/map_rung3_fields.py`). MRFProperties = rung 3 + `sparger` in `nonRotatingPatches`; omega
  +31.416 rad/s about +z (same as rung 3).
- Sparger patch survived snappy: 16 faces, 4.601 mm^2 (reference 4.564 mm^2), z = 10.128 mm, faces up.
  U.air 0.07245 m/s x alpha 0.5 x 4.6011e-6 m^2 = 10.000 mL/min.
- phaseProperties vs reference: only the intended changes (basicTwoPhaseSystem, purePhaseModel, no species
  or mass transfer, Burns added). Burns keywords checked in the v2606 source: only `sigma` is read;
  `residualAlpha` defaults to the dispersed phase's 1e-6; `Ctd` (in the wallBoiling tutorial) is not read.
- Top patch: the reference set (prghPressure, pressureInletOutletVelocity, alpha.air inletOutlet 1).
- **Forces:** the stock `forces` object cannot run in this solver. Its viscous term looks up
  `turbulenceProperties`/`thermophysicalProperties`/`transportProperties`, which this solver registers per
  phase, so it stops with a FatalError. Replaced by a coded function object
  (`cases/common/functions.twoPhase`, `impellerForces2p`) using p_rgh (no buoyancy on the hubs) and the
  water-phase viscous stress alpha_w (mu + rho nut_w) devTwoSymm(grad U.water). It writes forces-format
  files. In rung 3 the viscous part is ~5 % of M_z, so it cannot be dropped.
- **Write timing:** with `writeControl adjustable` the solver writes nothing at endTime unless endTime
  is a multiple of writeInterval (0.5 s). Phase 2 (endTime 0.015 s) therefore left no field folder; its
  monitors are complete. Any endTime set for the real run must be a multiple of 0.5 s.

### Phase 2: down-pumping check (sparger closed, 0.015 s from the rung 3 flow): CHECKS PASS, PREMISE FAILED

Sub-case `singlePhaseCheck/` (4 ranks, 652 steps, 12.2 min wall).

| check | lower impeller | upper impeller | rung 3 L2 | pass |
|---|---|---|---|---|
| F_z > 0 (min after the first 0.5 ms) | +3.93e-3 N (end +3.94e-3) | +2.74e-3 N (end +2.94e-3) | +3.87e-3 / +2.86e-3 | yes |
| U_z < 0, MRF-zone disc below (whole record) | -0.074 to -0.077 m/s | -0.072 to -0.076 m/s | | yes |
| M_z sign as rung 3 (< 0) | -4.24e-5 N m | -3.96e-5 N m | -3.99e-5 / -3.68e-5 | yes |

Probe rings (mean U_z over 8 angles, last 2.5 ms): z = 12 mm: r = 4 / 8 / 12 mm = **+0.009** / -0.092 /
-0.111 m/s; z = 42 mm: -0.115 / -0.130 / -0.063 m/s. The innermost ring below the lower impeller sits in a
weak upflow cone directly under the lower hub (visible on the y = 0 slice of `diag_degassingTop`). The
pumping direction is down everywhere else, including the disc average. Nothing in the omega sign, axis or
blade pitch needed changing.

M_z at the end is still 6-8 % above rung 3 and decaying (start-up transient: 5x at t = 0.5 ms). It is not a
gassed-power result.

**The premise failed:** with the sparger closed, the tank filled with air through the top patch. Holdup
reached 2.8e-3 at 0.015 s (17x the reference case's 1.64e-4 after 8 s) and was still rising. The top drew in
air at up to 7.5e-5 m^3/s (~4.5 L/min, about 450x the sparge rate) while water left at ~3.9 L/min. Cause:
the rung 3 circulation crosses the open top, and every face where liquid re-enters is given pure air by
`alpha.air inletOutlet inletValue 1`. The reference case never had net air inflow at the top (its top
flux of air stayed > 0 for all 933 samples; 1.675e-7 vs 1.667e-7 m^3/s in at 8 s), because its bladeless
flow is weak (3 % of tip speed). With meshed blades, the same BCs are not usable. The trial run from rest
would have hit the same problem once the flow developed.

### Diagnostic: degassing top (`diag_degassingTop/`, sparger closed, 0.006 s)

As Phase 2 but at the top: U.water `slip` (no liquid through the surface), alpha.air `inletOutlet` with
inletValue 0 (air can leave, cannot enter); U.air and p_rgh unchanged. Result: holdup stays at 1e-15, top
fluxes zero, forces and disc U_z identical to Phase 2 at the same times (M_z -2.03e-4 vs -2.0e-4 N m at
0.8 ms; disc U_z -0.077 / -0.075 m/s). **Not yet shown:** that sparged gas leaves through this top at the
right rate. Bubbles need ~0.2 s to reach the top (about 2.5 h wall), so a short test cannot show it.

### Phase 3: NOT RUN

Stopped after Phase 2, per the rule "if anything in phases 1 to 3 fails or is ambiguous, stop and report".
With the reference top the gas balance would be dominated by air drawn in at the top. Choosing a different
top BC is a modelling decision for you.

### Cost (measured, 4 ranks = 5 performance cores - 1)

| run | simulated | wall | s wall per s simulated |
|---|---|---|---|
| singlePhaseCheck, whole run | 0.015 s | 730 s | 48,700 |
| singlePhaseCheck, t = 0.0048 to 0.015 s | 0.0102 s | 519 s | 50,900 |
| diag_degassingTop | 0.006 s | 279 s | 46,500 |
| trial 1 (3 ranks, shared CPU) | 0.05 s | 2,502 s | 50,000 |

So 9 h of wall time covers about **0.65 s simulated (3.3 revolutions)**. 12 s (60 revolutions) would take
about **165 h (7 days)**, and even the 2 s statistics window needs about 28 h. Delta t is 2.2-2.5e-5 s,
pinned by the Ur Courant number in ~80 cells at the blades where nearly empty cells (alpha.air < 1e-5) carry
gas at ~2 m/s against water at 0.1-0.3 m/s (trial 1 fields at 0.05 s). The flow Courant number is only 0.08-0.16.
