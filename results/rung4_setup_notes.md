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

## Two-way coupled run (RUNG4_TWOWAY.md, 2026-11-19)

Decisions given: degassing top (as tested in `diag_degassingTop/`), full two-way coupling, cost target
< 15,000 s wall per simulated second.

### Phase A: cost (4 ranks, 0.01 s tests, no other heavy jobs on the Mac)

| mesh | cells | cells next to blades: h = V^(1/3) min / median | median h / d_b | Delta t (median) | cost, s wall per s simulated | test |
|---|---|---|---|---|---|---|
| rung 3 L2 (blade level 2) | 201,038 | 0.154 / 0.273 mm | 0.09 | 2.2-2.5e-5 s | 46,500-50,900 | `diag_degassingTop` (sparger closed), `singlePhaseCheck` |
| **rung 3 L1 (blade level 1)** | **169,576** | **0.274 / 0.555 mm** | **0.19** | **7.0e-5 s** | **13,000-13,200** (15,400 incl. start-up) | `meshL1/` (gas on, degassing top) |

L1 was below the 15,000 target, so L0 (blade and MRF-region level 0) was not built and the Ur-Courant
investigation (Phase A step 3) was not needed. The time step is still limited by the Ur Courant number (0.51;
flow Courant 0.13), now 3x larger because the blade cells are 2x larger. Cells next to the blades are still
smaller than the bubbles (h/d_b = 0.19).
Source: `scripts/mesh_metrics.py`, `meshL1/log.reactingTwoPhaseEulerFoam` (cost from t = 0.002 to 0.01 s).

Ungassed reference on the same mesh: rung 3 `meshStudy/L1` (already run; total N_p 1.543; M_z -3.786e-5 /
-3.509e-5 N m). Its cell numbering is identical to the rung 4 L1 mesh (510,027 internal faces), so its
solution is copied cell by cell. No new single-phase run was needed.

The 0.01 s L1 test was sane: sparger 10.000 mL/min, top air influx and water flux 0, F_z > 0 and disc U_z
< 0 on both impellers (after the first step), holdup 8.1e-6 at 0.01 s (10 mL/min x 0.01 s / 200 mL =
8.3e-6).

### Changes from the reference physics and numerics, with reasons

| # | change | reason |
|---|---|---|
| 1 | Top: U.water `slip`, alpha.air `inletOutlet` inletValue **0** (reference: pressureInletOutletVelocity, inletValue 1). U.air, p_rgh unchanged | Your decision 1. With meshed blades the reference top drew air in at ~450x the sparge rate (Phase 2) |
| 2 | Meshed PBT impellers, rung 3 **L1** refinement (blade level 1) | Rung 3 geometry; L1 instead of L2 for cost (Phase A), and closer to Euler-Euler's cells > bubbles |
| 3 | Sparger U.air 0.07112 m/s (reference 0.07304) | Same 10 mL/min on the snapped L1 outlet area 4.6871 mm^2 (reference 4.564 mm^2) |
| 4 | Laplacian/snGrad `limited corrected 0.5`, 1 non-orthogonal corrector (reference: uncorrected, 0) | Snapped cells near the blades (as rung 3) |
| 5 | Initial field: rung 3 L1 converged U, k, epsilon, nut (U.air = U.water), gas on from t = 0 | Phase B.1; skips the single-phase spin-up |
| 6 | No species or mass transfer, basicTwoPhaseSystem, Burns turbulent dispersion added | Rung 4 definition (PLAN.md) |
| 7 | writeInterval 0.1 s, purgeWrite 5, endTime 2.5 s (a multiple of 0.1) | Phase B.2 |

Unchanged: maxCo 0.5, drag, virtual mass, bubble size, mixtureKEpsilon, residualAlpha.

Monitoring additions (do not change the solution): `topGasMag` (sumMag of alphaPhi on the top, so
influx = (sumMag - sum)/2); `0/V` written by Allrun for the kLa estimate; the whole-run gates (G-top,
G-pump) skip the first 2 ms, because step 1 initialises the pressure from a uniform field against the mapped
flow (F_z about -5.6 N for one step, seen in every run). The watchdog (`scripts/post/rung4_watchdog.py`)
checks G-top and G-pump every 10 min on 0.01 s running means and sets `stopAt writeNow` if either fails.

### G-pump stop at t = 0.327 s: diagnosis (2026-11-20)

The watchdog stopped the run at 00:35 (upper-impeller F_z, 0.01 s mean, -6.5e-4 N). Post-processing of the
saved times 0.1, 0.2, 0.3, 0.327 s (0.05 s was never written), serial
(`system/postImpellerSplit`, `scripts/post/rung4_fz_split.py`, full table in `results/rung4_fz_split.md`;
the p_rgh sums match the run's monitor to < 0.6 %):

- **p_rgh uses the mixture density:** `pU/pEqn.H`: `rho = fluid.rho()`, `p_rgh = p - rho*gh`, with gh = g.x
  (no hRef, so the reference is z = 0). Where gas lowers rho_m, p_rgh differs from p - rho_w g.x by
  (rho_w - rho_m)|g| z. That is larger at the upper hub (z = 44 mm) than at the lower (z = 14 mm).
- **Upper impeller, t = 0.1 -> 0.327 s, F_z (N):** hub bottom end with p_rgh +1.293e-2 -> +1.010e-2
  (-2.8e-3, as alpha.air under it went 0 -> 0.38); with the water reference +1.293e-2 -> +1.299e-2.
  Blades (both faces): p_rgh +3.31e-3 -> +2.48e-3; water reference +3.31e-3 -> +3.42e-3. Total: p_rgh
  +2.80e-3 -> -8.3e-4; water reference +2.80e-3 -> +2.98e-3.
- **Lower impeller, same period:** total p_rgh +2.57e-3 -> +1.79e-3; water reference +3.91e-3 -> +3.99e-3.
  Its blades stay +3.4e-3 / +2.8e-3 (water / p_rgh). The sparger plume hits its hub bottom from the start
  (alpha up to 0.40-0.43 within 1 mm below; 6.2-6.7e-9 m^3 of gas in the 2 mm under it).
- Viscous parts are steady (upper total about -2.4e-4 N), and the hub top ends are unaffected.

By the interpretation rule you gave, this is a **hub and measurement effect, not a pumping failure**: the
drop is mostly on the hub bottom end, it disappears with the pure-water reference, and the blades' own F_z
stays positive with both references. Slice: `results/figures/rung4_ambrBlades2p/alpha_impellers_y0_t0.327.png`.
The run and the watchdog are unchanged (controlDict still `stopAt writeNow`, endTime 2.5).

### Restart with the pure-water force reference (2026-11-20, 01:01)

Your decision: the 00:35 stop was a hub and measurement effect, so restart. Changes (monitoring and gates
only; physics and numerics unchanged):

| change | why |
|---|---|
| `impellerForces2p` (cases/common/functions.twoPhase) reports forces and torque with **p - rho_w (g.x) - 1e5**, rho_w = volume mean of thermo:rho.water each step (1027.11 kg/m^3; not 997: the case's water is rho0 1027 + p/(R T)) | p_rgh = p - rho_mixture gh is biased where gas lowers rho_mixture (hub gas pockets) |
| p_rgh version still written as `impeller*Forces_prgh/` (comparison only). The old 0-0.327 s monitor files, which were p_rgh-based, were **moved** there (`.../_prgh/0/`), so `impeller*Forces/` holds only pure-water-reference data, from 0.326947 s | no mixed references in one record |
| new `impeller*Split/split.dat`: F_z per surface (hub bottom end, hub top end + side, blades; pressure and viscous), blades and hub M_z | G-pump on the blades only; hub forces logged |
| new `hubGas/hubGas.dat` (every 10 steps): max alpha.air 0-1 mm and gas volume 0-2 mm below each hub (r <= 2.5 mm) | follow the gas pockets over the run |
| **G-pump revised** (watchdog and morning report): blades-only F_z > 0 (pure-water reference) and disc U_z < 0, both impellers. Hub forces do not gate | hubs carry the gas-pocket effect, not the pumping |
| **torque check, warning only**: per-impeller N_p outside +-25 % of ungassed rung 3 L1 is appended to STATUS.md | flag a gassed-power change without stopping |
| start-up skip: first 2 ms after **every** start or restart (start-time folders of each monitor) | each restart re-initialises the pressure |
| endTime 20.0, stopAt endTime; `scripts/stop_rung4.sh` to stop | run "until I stop it" |

Unchanged: G-top, running means over 0.01 s, check every 10 min.

Recomputed record with the pure-water reference (saved times; `results/rung4_fz_split.md`):
gassed / ungassed N_p vs rung 3 L1 = 1.023 / 1.052 (lower / upper) at 0.1 s, rising to 1.043 / 1.076 at
0.327 s (total 1.037 -> 1.059). The p_rgh reference had understated M_z by up to 12 %.

Check after the restart: the run continued from 0.326947 s (Delta t 6.1e-5 s, 13,300 s/s). All new
outputs were written and match the saved-field recompute (upper hub gas 0.388 / 4.81e-9 m^3 vs 0.384 /
4.77e-9). Watchdog first check (01:03:35, t = 0.3347 s) passed: no top influx or water flux; blades F_z
+3.85e-3 / +3.32e-3 N; disc U_z -0.070 / -0.075 m/s; torque 1.017x / 1.039x.
Before launch, the new force object was compiled and checked serially on a scratch copy of the L1 test at
t = 0.01 s: p_rgh version 3.417e-3 N vs the original monitor 3.412e-3 N; split sums equal the total.

### Torque rise: pressure or viscous, and turbulence growth (2026-11-20, gassed record 0-2.767 s)

The gassed run was stopped cleanly at t = 2.76681 s (10:04, `stopAt` back at `endTime`). Light serial
post-processing with `scripts/post/rung4_torque_turb.py` -> `results/rung4_torque_turb.md`. Sources: torque from
`impeller*Forces/0.326947/moment.dat` (pure-water reference, pressure_z / viscous_z) and, before 0.327 s,
`impeller*Forces_prgh/0` (same viscous part, p_rgh pressure part); rung 3 L1 from its `impeller*Forces/0/moment.dat`
(iteration 3000); fields from the saved times, volume-weighted with `0/V`.

**The rise comes from the pressure part.** N_p, 0.1 s means (each case with its own density):

| | rung 3 L1 | gassed 0.4-0.5 s | gassed 2.7-2.8 s | rise vs rung 3: pressure / viscous share | rise 0.4 -> 2.8 s: pressure / viscous share |
|---|---|---|---|---|---|
| lower: pressure | 0.7714 | 0.8101 | 0.9739 | | |
| lower: viscous | 0.0294 | 0.0427 | 0.0452 | | |
| lower: total | 0.8008 | 0.8528 (1.065x) | 1.0192 (1.273x) | 93 % / 7 % | 98 % / 2 % |
| upper: pressure | 0.7120 | 0.7602 | 1.0058 | | |
| upper: viscous | 0.0302 | 0.0446 | 0.0471 | | |
| upper: total | 0.7422 | 0.8047 (1.084x) | 1.0529 (1.419x) | 95 % / 5 % | 99 % / 1 % |

The viscous part is ~1.5x rung 3 from the **first time step** (t = 1.2e-5 s, fields still the rung 3 L1 solution:
viscous N_p 0.047 vs 0.029) and grows only 1.44x -> 1.54x afterwards. So the viscous offset is not nut growth; it is
a difference between how the two runs give the wall shear at step 1 (same patches, same `Gauss linear` gradient,
same impeller wall velocities, wall nut << nu in both: rung 3 2-3e-8, gassed 2.767 s 1.3-4.4e-7 m^2/s vs nu 1e-6).
Not resolved; it is ~0.016 N_p (7 % of the rise vs rung 3) and cancels in gassed / control, which uses the same
force object.

**Turbulence grows strongly** (volume means; rung 3 L1: nut 3.910e-5 m^2/s, k 2.952e-3 m^2/s^2, epsilon 2.875e-2
m^2/s^3):

| t (s) | nut.water / rung 3 | k.water / rung 3 | epsilon.water / rung 3 |
|---|---|---|---|
| 0.1 | 1.108 | 0.985 | 0.831 |
| 0.327 | 1.485 | 1.153 | 0.914 |
| 2.427 | 3.294 | 1.811 | 1.260 |
| 2.767 | 3.368 | 1.836 | 1.270 |

No fields were kept for 0.33-2.4 s (purgeWrite 5). Mean nut is 3.4x rung 3 and still rising slowly. Neither the
growth nor the torque rise is attributed to the gas yet. The same start from the rung 3 solution under the
two-phase solver and mixtureKEpsilon may do it without gas, which is what the control (below) tests.

**Morning report**: the down-pumping table now has total F_z labelled "incl. hub" (not judged), blades-only F_z mean
and the min blades-only F_z after the first 10 % (from `impeller*Split`), which carries the "> 0 OK / REVERSED" flag.
`dat()` now aligns monitor folders by column name, so a monitor that gains fields between segments still reads.

### Gas-off control, `cases/rung4c_gasOff/` (2026-11-20, launched 10:29)

An exact copy of `rung4_ambrBlades2p` (diff-checked: `constant/`, `system/`, `0.orig/`, Allrun, Allclean). Same
L1 mesh, solver, mixtureKEpsilon, schemes, degassing top, monitors and watchdog. Allrun maps rung 3 L1 at t = 0.
Changes:

| change | why |
|---|---|
| `0.orig/U.air` sparger (0 0 0.07112) -> (0 0 0); `0.orig/alpha.air` sparger 0.5 -> 0 | sparger closed, zero gas inflow (spargerGas: -7e-28 m^3/s) |
| `system/controlDict` endTime 20.0 -> 2.8 | same span as the gassed run (0 -> 2.767 s) |
| `cases/common/functions.twoPhase` tankAverage: + nut.water, k.water (both cases) | monitor only, needed for nut and k over time |
| `scripts/stop_rung4.sh` takes an optional case path | stop the control the same way |

Not identical to the gassed history: the gassed run used the p_rgh force object until 0.327 s and restarted
there; the control runs straight through with the pure-water reference. With alpha ~ 0 both references agree. In the
first 12 ms the control's torque equals the gassed run's to 3 digits: the same start-up pressure transient, from
~6x rung 3 at step 1 down to 1.08x / 1.11x at 12 ms. The 2 ms start-up skip does not cover this, so both runs'
first watchdog torque warnings come from it.

**Cost** (log, t = 0.002 -> 0.012 s, no other heavy job): 12,900 s wall per simulated second, the same as the
gassed run (12,500-13,300). Delta t 6.7-7.1e-5 s, still Ur-Courant limited (the residual air phase keeps its slip
velocity). Projected 2.8 s: ~10 h, finishing ~20:35 on 2026-11-20.

Report when it ends: `python3 scripts/post/rung4_torque_turb.py --control cases/rung4c_gasOff --md
results/rung4c_control.md` (torque split and N_p per impeller vs rung 3 L1 and vs gassed in 0.1 s bins;
gassed / control at matching times; nut, k, epsilon over time).
