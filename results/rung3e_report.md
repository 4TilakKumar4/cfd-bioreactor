# Rung 3e (conforming MRF) and the rung 3f AMI set-up: single phase, 300 rpm

RUNG3F_AMI.md Phases 1–3, done 2026-11-20 on this Mac. The rung4c gas-off control was paused for this, at
t = 0.0506 s. All numbers come from the cases named, at the iteration or time given. Nothing here is validated:
the 1.34 reference is a literature value for both impellers, not measured data for this set-up.

| | case | result |
|---|---|---|
| Phase 1 | `cases/rung3f_ambrBladesAMI/mesh/` | 249,709 cells; snapped cylindrical rotor interfaces; blade cells identical to rung 3 L2 |
| Phase 2 bladeless | `cases/rung3e_conformingMRF/bladeless/` | P_ε = 8.0e-5 mW vs rung 2's 9.6 mW → **PASS** (gate < 0.96 mW) |
| Phase 2 bladed | `cases/rung3e_conformingMRF/` | P_ε / P_shaft = **0.76** vs rung 3's 2.51 → **PASS** (gate ≤ 1); total N_p **1.561** |
| Phase 3 | `cases/rung3f_ambrBladesAMI/` | 0.05 s test runs; AMI weights average 1.000–1.001; torque sign as rung 3; 6 s on 6 ranks ≈ 1.5–2 h; package 46 MB |

**The staircase MRF boundary is what injected the energy.** With true cylindrical zone boundaries:
- bladeless MRF dissipates almost nothing (rung 2: 9.6 mW);
- with blades, dissipation drops from 2.5× to 0.76× the shaft power, inside the 0.5–0.9 range typical for k–ε.

N_p changes much less (−3.8 % total) than the energy balance does.

## Phase 1: the mesh

The rung 3 L2 pipeline, with the MRF-zone cylinders (r = 16 mm, z = 9–25 and 39–55 mm) as snappy refinement
surfaces at level 1. Each is a `faceZone` with a `cellZone` inside (`rotorLower`, `rotorUpper`; `cellZoneInside
inside`, as the v2606 AMI mixer tutorials). Rim feature edges come from a 720-segment cylinder STL used only for
`surfaceFeatureExtract`. The sparge-outlet plate was removed (ordinary fluid). Details:
`cases/rung3f_ambrBladesAMI/mesh/README.md`. Meshing takes ~30 s.

| | new mesh | rung 3 L2 | source |
|---|---|---|---|
| cells | **249,709** (+24 %) | 201,038 | `log.checkMesh` |
| liquid volume | 199.655 mL (−0.17 % vs 200) | 199.655 mL | checkMesh total volume |
| rotor zone volume | 12.752 mL each (cylinder 12.868 minus the hub) | — | checkMesh cellZones |
| max non-orthogonality | **65.2°** (avg 9.4°) | 52.2° (avg 8.3°) | checkMesh |
| max skewness | 7.36, 1 face | 7.25, 1 face | checkMesh |
| checkMesh (standard) | fails 1 check: that skewed face | same face, same failure | `log.checkMesh.standard` |
| `-allGeometry` extra flags | 36 small-determinant cells, 10,238 concave cells | 36, 9,043 | checkMesh `-allGeometry` |
| blade/hub-adjacent cells | 8,930; h = V^⅓ min 0.154, median 0.273, p95 0.307 mm | **identical** | V from `writeCellVolumes` |

- **Not "Mesh OK".** The one failing check is a highly skewed face at the upper blade tip (r = 12.87 mm,
  z = 47.63 mm). It comes from the blade snapping, which this task didn't change; rung 3 L2 has the same face.
  The interfaces don't add any failing check.
- **Where the extra cells are.** The 24 % extra cells sit around the interfaces: surface level 1 plus
  `nCellsBetweenLevels 3` refines a band outside each cylinder too.
- **Where the non-orthogonality is.** The worst faces (65–67°, 177 faces > 60°) are on the snapped interfaces,
  where the cylinder cuts the O-grid ring. Inside the rotors the max is 53.5°, and elsewhere 54.7°.

**Interfaces are cylinders** (`scripts/mesh_interface_check.py`; θ̂ = tangential direction at the face centre):

| interface | faces | max \|n·θ̂\| | area-weighted mean | faces > 0.05 | side-face radius (mm) | "stair" area |
|---|---|---|---|---|---|---|
| new, rotorLower | 10,328 | 0.355 | **0.0042** | 282 (**2.7 %**) | 15.97–16.04 | 0.0 % |
| new, rotorUpper | 10,016 | 0.329 | **0.0031** | 233 (**2.3 %**) | 15.97–16.06 | 0.1 % |
| rung 3 L2, lower (staircase) | 10,044 | 1.000 | 0.279 | 4,532 (45 %) | 15.08–16.43 | 36.5 % |
| rung 3 L2, upper (staircase) | 9,696 | 0.999 | 0.275 | 4,400 (45 %) | 15.08–16.06 | 35.6 % |

("Stair" faces have a normal that is neither radial nor axial.)

- **Without rim feature edges** the rims were rounded and twisted: max 0.69, 5–6 % of faces > 0.05.
- **The remaining faces > 0.05** sit at the O-grid's 45° block corners, a 90°-periodic pattern from the background
  mesh.
- **The bladeless mesh's interfaces are the same:** mean 0.004 / 0.003, and 2.8 % / 2.2 % of faces > 0.05.

## Phase 2: rung 3e, conforming MRF

Everything as rung 3 L2: `simpleFoam`, k–ε, schemes, `0.orig` and `cases/common/functions`. The MRF zones are
`rotorLower` and `rotorUpper` at +31.416 rad/s. Both runs were serial and ran at the same time.

### Convergence

| case | iterations | wall time | monitors over the last 20 % | final residuals |
|---|---|---|---|---|
| bladed | 3000 | 19.6 min | M_z, F_z, mean and max \|U\|, mean and max ε: ≤ 0.02 % (only the off-axis M_x, M_y, F_x, F_y flagged, 0.6–2.6 %, as in rung 3) | U ~2e-4, p ~1e-4, k 3e-4, ε 2e-4 |
| bladeless | 6000 | 28.5 min | max \|U\| −0.06 %; mean \|U\| +10.6 %, mean ε −48 %, max ε −45 % (**still decaying**) | U 1e-4, p 3e-5, k 8e-4, ε 6e-4 |

Source: `scripts/post/plot_convergence.py` (figures in `figures/rung3e_conformingMRF/convergence/` and
`figures/rung3e_conformingMRF_bladeless/convergence/`).

The bladeless monitors fail the relative 0.5 % test because they decay towards zero. Their values are already
5 orders of magnitude under the pass line, and falling, so the verdict doesn't depend on running longer.

### Bladeless null test: **PASS**

| | rung 2 (staircase, 300 rpm) | rung 2b (staircase, ω = 0) | **rung 3e bladeless (conforming, 300 rpm)** |
|---|---|---|---|
| cells | 72,192 | 72,192 | 219,199 |
| mean \|U\| / tip speed | 3.34 % | 0 | **0.064 %** (2.63e-4 m/s) |
| max \|U\| (single cell) | 0.229 m/s | 0 | 0.0346 m/s |
| mean ε (m²/s³) | 0.0480 | 3.0e-15 | 4.0e-7 |
| **P_ε** | 9.59 mW | 6e-13 mW | **8.0e-5 mW** |
| source | `rung2_ambrBladeless1p`, it. 6000 | `rung2b_omega0`, it. 6000 | `rung3e_conformingMRF/bladeless`, it. 6000 |

- **Pass criterion:** P_ε < 10 % of 9.6 mW = 0.96 mW. Result: 8.0e-5 mW, 0.0008 % of rung 2.
- **The same zones and speed now leave the liquid almost still.** The rung 2 artefact came from the zone
  boundary's stair-steps, not from MRF as such.
- **Rung 2b numbers** are computed from its saved fields (`scripts/post/energy_split.py`); its report is
  `results/rung2b_omega0_report.md` (written 2026-11-20).
- **Differences from rung 2 besides the boundary shape:** the mesh is finer around and inside the zones, and the
  schemes are rung 3's (`limited corrected 0.5`, 1 non-orthogonal corrector), which the snapped faces need.

### Bladed: **PASS** on the energy balance

| | rung 3 L2 (staircase) | **rung 3e (conforming)** | change |
|---|---|---|---|
| N_p lower | 0.8444 | **0.7702** | −8.8 % |
| N_p upper | 0.7787 | **0.7907** | +1.5 % |
| **N_p total** | 1.6232 (+21.1 % vs 1.34) | **1.5609 (+16.5 % vs 1.34)** | −3.8 % |
| pressure share of M_z | 94–96 % | 94.6 / 94.5 % | |
| F_z (pumps down if > 0) | +3.9 mN lower | +3.59 / +2.86 mN | |
| P_shaft = 2πN Σ\|M_z\| | 2.411 mW | 2.318 mW | −3.8 % |
| P_ε = ρ∫ε dV | 6.053 mW | **1.761 mW** | −71 % |
| **P_ε / P_shaft** | 2.51 | **0.759** | |
| mean \|U\| / tip speed | 14.86 % | 14.79 % | −0.5 % |
| mean ε | 0.0303 | 0.0088 m²/s³ | |
| dissipation in rotor zones (volume share) | 36.9 % (12.3 %) = 2.23 mW | 46.8 % (12.8 %) = 0.82 mW | |
| dissipation in wall cells (volume share) | 5.8 % (13.7 %) | 14.6 % (13.8 %) | |
| dissipation in bulk | 59.4 % = 3.60 mW | 44.2 % = 0.78 mW | |

Sources: `np_from_torque.py` (M_z mean over iterations 2401–3000), `energy_balance.py`, `flow_stats.py` and
`energy_split.py` on iteration 3000 of each case.

- **Pass criterion:** P_ε / P_shaft ≤ 1. Result: 0.759.
- **The bulk speed barely changes (−0.5 %), but bulk dissipation falls by a factor of 4.6.** In rung 3 most of
  the excess ε was made at the staircase and carried into the bulk.
- **The larger share of dissipation in the zones** is now the blade stream, not the zone edge (see the slices).
- **The two impellers now draw about the same power** (upper 2.7 % more). In rung 3 the upper drew 8 % less. Only
  the lower impeller's torque fell (−8.8 %), so the staircase biased the lower zone more. A likely reason is the
  sparge plate inside the lower staircase zone in rung 3, which 3e removed. The two effects aren't separated.
- **Vs the 1.34 reference** (both impellers together): +16.5 %, still outside a ±15 % gate, but closer than
  rung 3 L2 (+21.1 %). This is L2 blade refinement; rung 3's mesh study put the L2 → L3 change at +1.4 %.

### Slices (y = 0, fixed colour ranges as rungs 2 and 3)

![rung 3e slice](figures/rung3e_conformingMRF/slice_y0.png)

In rung 3 (`figures/rung3_ambrBlades1p/slice_y0.png`), ε shows high lobes at the staircase zone edges
(r ≈ 16 mm) beside both impellers. In 3e they're gone: ε is highest in the blade discharge streams, and the max on
the plane is 1.05 m²/s³ against 2.3. The flow pattern (down-pumping streams turning at the floor) is unchanged.
The tip-normalised version is `figures/rung3e_conformingMRF/slice_y0_tipnorm.png`. The bladeless slice is
`figures/rung3e_conformingMRF_bladeless/slice_y0.png` (max 0.008 m/s on the plane, uniformly dark).

## Phase 3: rung 3f, AMI case and the Mac test

Case: `cases/rung3f_ambrBladesAMI/` (README.md there). The Phase 1 mesh's faceZones became cyclicAMI pairs
(`createBaffles`, then `mergeOrSplitBaffles -split`, as `interFoam/RAS/mixerVesselAMI`).
- **Motion:** `solidBody` / `rotatingMotion` on `cellZone "rotor(Lower|Upper)"`. v2606 reads `cellZone` as a
  regular expression (`zoneMotion.C`), and the log confirms "Applying motion to cellZone: "rotor(Lower|Upper)"".
- **Solver:** `pimpleFoam`, fixed Δt = 5.6e-4 s, 2 outer correctors, 1 corrector, correctPhi.
- **Initial fields:** the rung 3e solution at iteration 3000, copied cell by cell (249,709 values; same cell order).

**AMI weights.** v2606 `checkMesh` doesn't build the AMI interpolation, so it reports no weights; they come from
`moveDynamicMesh -checkAMI` (20 steps) and the solver log. Sum of weights per face:

| interface | average | min / max (single faces) | faces with \|w − 1\| > 0.05 |
|---|---|---|---|
| lower (both sides) | 1.0004 | 0.95 / 1.07 | ≤ 0.03 % |
| upper (both sides) | 1.0006–1.0008 | 0.76 / 1.41 | 0.2–0.4 % (20–40 faces) |

Over all 364 evaluations in the 0.05 s test, the average stays at 1.0001–1.0010. The upper-interface outliers are
the faces that deviate from the cylinder (O-grid corners and rims).

**0.05 s test** (90 steps, 4 ranks, `macTest_0.05s/`):

| check | result |
|---|---|
| runs | yes, ends normally; continuity errors ~8e-8 |
| AMI weights stay near 1 | yes (above) |
| torque sign as rung 3 (M_z < 0) | yes: lower −3.6385e-5, upper −3.7468e-5 N m at t = 0.0504 s, within 0.1 / 0.2 % of rung 3e. F_z > 0 (pumps down) |
| max Courant number | **2.27** (mean 0.083), at the smallest blade cells (0.15 mm) |
| cost | 0.709 s per step after start-up = **1,266 s wall per simulated second** on 4 ranks |

- **Courant number:** Δt = 5.6e-4 s was kept as specified. The implicit Euler/PIMPLE run is stable at Co 2.3, but
  the blade-tip cells are under-resolved in time. If that matters, halving Δt doubles the cost.
- **Torque over the test:** the mean over 0.025–0.05 s is 3.0 % (lower) and 1.8 % (upper) above rung 3e. That is
  start-up and blade-passage oscillation; the analysis averages whole revolutions 21–30.
- **Reference values:** the test's torque at 0.0504 s is saved in
  `cases/rung3f_ambrBladesAMI/MAC_REFERENCE_0.05s.md` for the Windows reproducibility check.

**Run-time estimate for 6 s (30 revolutions).** On this Mac with 4 ranks it would be 1,266 × 6 = 7,600 s
≈ **2.1 h**. On 6 ranks of similar cores, 80–100 % parallel efficiency gives **1.4–1.8 h**. The PC's per-core
speed is unknown, so the Windows log should be checked after ~100 steps (`RUN_ON_WINDOWS.md`, section 2). The
serial fallback would take roughly 6–10 h.

**Package.** `cases/rung3f_ambrBladesAMI/rung3f_for_windows.tgz`, **46.2 MB** (182 entries).
- **Contents:** the case with the AMI mesh, `0/`, `0.orig/`, `system/` (controlDict, fvSchemes, fvSolution,
  decomposeParDict for 6 ranks hierarchical, createBafflesDict.AMI), `constant/` (polyMesh, dynamicMeshDict,
  transport, turbulence), `processor0`–`processor5` at time 0, `RUN_ON_WINDOWS.md`, `MAC_REFERENCE_0.05s.md`,
  `README.md`.
- **Left out:** time folders other than 0, logs, mesh sets, macOS metadata, `mesh/` and the Mac test.
- **Checked:** unpacked into a scratch folder, it passes checkMesh and runs 5 steps on 6 ranks straight from the
  shipped processor folders. Torque after 5 steps is −3.70843e-5 N m, vs −3.70759e-5 on 4 ranks (0.02 %).

## Phase 4: analysis script (ready, waiting for results)

`scripts/post/rung3f_ami.py` produces `results/rung3f_report.md`:
- torque per impeller; the first 20 revolutions are discarded, and M_z is averaged over the last 10 whole
  revolutions;
- revolution-to-revolution change, and the change between the two window halves;
- N_p per impeller and total vs rung 3, rung 3e and 1.34;
- P_shaft; P_ε from `tankAverage` over the window, cross-checked with the saved fields; P_ε / P_shaft; the
  dissipation share in the rotor zones;
- the y = 0 slice; the three-way table (rung 3 / 3e / 3f);
- ladder rows (`--csv`).

It ran end to end on a synthetic 30-revolution record in the scratchpad, as a code test only; no results came from
that. Shared helper: `scripts/post/energy_split.py` (P_ε, its split by region, P_shaft), checked against rung 3's
published numbers (6.053 mW, 2.411 mW, 2.511, 36.9 %, 5.8 %: all reproduced) and rung 2's (9.595 mW).

## Files

- **Cases:** `cases/rung3f_ambrBladesAMI/mesh/` (Phase 1), `cases/rung3e_conformingMRF/` and `bladeless/`
  (Phase 2), `cases/rung3f_ambrBladesAMI/` (Phase 3; `Allrun.pre` rebuilds the AMI case from `mesh/` and rung 3e).
- **Scripts:**
  - `scripts/mesh_interface_check.py`
  - `scripts/copy_internal_fields.py`
  - `scripts/post/energy_split.py`
  - `scripts/post/rung3f_ami.py`
- **Ladder** (`results/ladder.csv`): 11 rows for `rung3e_conformingMRF` (N_p per impeller and total, flow stats,
  P_ε, P_shaft, P_ε/P_shaft) and 6 for `rung3e_conformingMRF_bladeless` (flow stats, P_ε).
