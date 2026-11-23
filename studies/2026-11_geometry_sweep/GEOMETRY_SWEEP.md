# Task: corrected geometry + single-phase blade sweep (rung G, replaces GEOMETRY_V2.md)

Read `PLAN.md`, `CLAUDE.md`, `results/rung3e_report.md` and `results/flowpattern_report.md` first. **This file replaces `GEOMETRY_V2.md`.**

## Goal

Build the Ambr 250 geometry as close to the real vessel as the available information allows, switch to **water at 37 °C**, model the **sparge tube**, and run a **single-phase parameter sweep of the impeller blades** to find which blade geometries give a power number closest to the reference **N_p = 1.34 (both impellers)**, then check the best candidates against an independent target (mixing time).

## 1. Fixed inputs (all cases)

### 1.1 Fluid: water at 37 °C

| Property | Value | Note |
|---|---|---|
| Density ρ | **993.3 kg/m³** | typical table value at 37 °C; verify against NIST |
| Dynamic viscosity μ | **0.691 × 10⁻³ Pa·s** | as above |
| Kinematic viscosity ν | **6.96 × 10⁻⁷ m²/s** | single-phase cases (`transportProperties`) |
| Surface tension σ | 0.070 N/m | for later two-phase work |
| Re = ND²/ν at 300 rpm | **about 4,860** | was 3,380 with ν = 10⁻⁶ |

Single phase uses only ν. Set the force objects' `rhoInf` to 993.3 so torques are in real N·m for 37 °C water (N_p is unaffected).

### 1.2 Vessel and fixed hardware

| Item | Value | Source |
|---|---|---|
| Vessel | Professor's tapered vessel (Ø60 mm at the floor, widening 2.5 mm per 120 mm; Ø61 mm at z ≈ 24 mm) | his case; consistent with the spec's Ø61 mm |
| Fill | **200 mL**, flat free surface at z = 67.52 mm (degassing/symmetry top as in rung 3e) | Xu |
| Baffles | 4, as in his case | his case; spec |
| Impeller diameter | **26 mm**, 3 blades, pumping **down** | spec; Xu |
| **Impeller heights** | **24 and 54 mm** (lower impeller 24 mm above the floor, 30 mm spacing), measured to the impeller centre | spec drawing; **to be confirmed by the professor** |
| **Shaft** | on the axis, floor to free surface, **Ø4 mm** (assumed) | spec photos |
| Hubs | Ø5 mm collars, 5 mm tall, on the shaft (assumed) | photos |
| Floor bearing boss | cone, base Ø12 mm, height 10 mm, on the axis (assumed) | spec photos |
| Speed | 300 rpm (ω = 31.416 rad/s) | Xu |

Outside the rotor zones the shaft is a rotating wall (`rotatingWallVelocity`, same ω and axis). The bearing boss is stationary.

### 1.3 Sparge tube (modelled as a solid stationary wall in single phase)

From the spec drawing and photos: the tube comes down from the top beside the wall, bends at the bottom, and its open end sits **just below the lower impeller, slightly offset from the axis**. Parameters (all assumed until measured):

| Parameter | Default |
|---|---|
| Tube outer / inner diameter | 3.0 / 2.0 mm |
| Vertical run | at r = 26 mm, at 45° between two baffles, from the free surface down to z_bend |
| Bend height z_bend | 8 mm |
| Horizontal run | inward, toward the axis, at z = z_bend |
| Outlet | open end at **r_out = 8 mm** (under the blade sweep, offset from the axis), facing down-inward at 45°; outlet centre about **3 mm below the lowest point of the lower blades** |

Single phase: the outlet is a closed wall (no flow), kept as a separate patch named `sparger` for later two-phase runs. **The tube must not enter the rotor zones or the blade sweep.** Size each lower rotor zone so it encloses the blades with at least 1.5 mm margin above and below, and stays at least 1 mm clear of the tube. If a blade variant makes that impossible, report it and skip the variant rather than letting the tube enter the zone.

### 1.4 Mesh and solver

As rung 3e: background O-grid from `make_target_mesh_v2.py` (copy of the original), snapped cylindrical rotor zones with rim feature edges, the same blade surface refinement level as rung 3 L2, `simpleFoam`, standard k-ε, same schemes and wall functions, `cases/common/functions` (forces per impeller, tank averages, y⁺, slices, flow-pattern monitors). Convergence: torque, mean |U| and mean ε change < 0.5 % over the last 20 % of iterations.

## 2. The blades: parametric elephant-ear generator

Write `scripts/make_elephant_ear_stl.py`, generating 3 pitched blades per impeller with:

| Parameter | Meaning | Sweep |
|---|---|---|
| **θ** | pitch angle from the horizontal plane | **30, 35, 40, 45°** |
| **t** | blade thickness (finite-thickness solid) | **1.0, 1.2, 1.5 mm** |
| **w** | blade width (chord) at its widest, as a fraction of D | **0.30, 0.40, 0.50** (estimated from photos; see note) |
| Span | from the hub surface to the tip radius 13 mm | fixed by D = 26 mm |
| Planform | elephant-ear shape: narrow at the hub, widening to a rounded tip (half-ellipse or circular-segment outline); document the exact curve | fixed |

**Note on "blade length".** With the diameter fixed at 26 mm, the blade's radial length (span) is set by D minus the hub. The free size parameter is the **width** (and with it the blade area), so the sweep varies w. If the professor or a physical vessel gives the real width or shape, replace the w levels.

**Check the generator** before the sweep: render one impeller per (θ, w) and confirm the blade edges, thickness and pitch visually (`results/figures/blades/`). Report each variant's projected blade height (w·sin θ) and blade area.

## 3. Runs

### 3.1 Bridge runs first (so the changes stay attributable)

| Run | What changes | Purpose |
|---|---|---|
| B1 | Rung 3e exactly, but **37 °C water** | Effect of the fluid properties alone |
| B2 | B1 + **heights 24/54**, shaft, hubs, boss, sparge tube; old rectangular blades (0.2D, zero thickness) | Effect of the hardware geometry alone |

Report N_p (per impeller, total), P_ε / P_shaft and the stream-function merging index M for B1 and B2 against rung 3e. **Stop and report** if B2 fails mesh checks or the energy balance exceeds 1.

### 3.2 The sweep: 4 × 3 × 3 = 36 steady runs

All on the B2 hardware with elephant-ear blades, 200 mL, 300 rpm, 37 °C water.

- **Run four cases at a time as serial jobs** (one core each), so the sweep takes about **4 hours** (about 25 min per case). Measure the first batch and report the real time before continuing.
- Automate: `scripts/sweep_blades.py` builds each case from `scripts/geometry_v2.yaml`, meshes it, runs it, post-processes it, and appends a row to `results/blade_sweep.csv` (θ, t, w, cells, N_p lower/upper/total, P_shaft, P_ε, P_ε/P_shaft, M, discharge angles, wall time, converged yes/no).
- Skip and log any variant whose mesh fails or whose tube/zone clearance can't be met.

### 3.3 Analysis

1. **Main-effect and interaction plots** of total N_p vs θ, t and w.
2. **A response surface:** fit a quadratic (and a Gaussian process, for comparison) of N_p over (θ, t, w); report fit quality (leave-one-out error).
3. **The set of geometries within ±5 % of 1.34** (and, separately, within ±5 % of **1.47**, the Sartorius-derived hydrodynamic value; see `results/` notes): list them, and show the iso-surface N_p = 1.34 in (θ, w) at each t.
4. **State clearly that N_p alone does not identify a unique geometry**: different combinations of angle and width can give the same N_p. Report how wide the matching set is.

### 3.4 Discriminate the candidates with an independent target

For **up to four geometries** from the matching set (spread across it, e.g. the steepest and shallowest angles that match):

- **250 mL fill, 441 rpm** (Sartorius's characterisation conditions; liquid height about 83.5 mm, compute it from the vessel shape): N_p, and **mixing time** from a passive tracer on the frozen flow (`scalarTransport`, ν_t/Sc_t with Sc_t = 0.7 and 0.9), injected as a small slug at the surface on the axis. Report θ₉₅ at the floor DO spot, between the impellers, near the surface by the wall, and from the whole-volume coefficient of variation. **Target: 4.4 s** (N·θ ≈ 30 at 441, 881, 1322 rpm).
- Also, if feasible, **117.5 mL** at 441 rpm (upper impeller out of the liquid): N_p of the lower impeller alone (Sartorius-derived target about 0.75).

## 4. Report: `results/geometry_sweep_report.md`

- Parameter table: every input, its value, and whether it is **spec**, **photo estimate** or **assumed**.
- B1 and B2 against rung 3e (effects of properties and of hardware).
- Sweep table (all 36), main-effect plots, response surface, the matching sets for 1.34 and 1.47.
- Candidate checks: N_p and mixing time at 250 mL / 441 rpm, and the single-impeller N_p at 117.5 mL.
- Which candidate(s) best satisfy **both** N_p and mixing time, with the caveat that geometry should be confirmed by measurement.

## Rules

- **Scheduling:** don't start until tonight's queue has finished the sparge-plate controls. Run the bridge runs, then the sweep, then the candidate checks. **The gas-off control is postponed** until after this task (it runs on the old geometry, so it is less useful now). Tell me if you think it should run first.
- New folders only (`cases/rungG_*`, `cases/bladeSweep/`); don't modify existing cases or scripts (copy to `_v2`).
- Keep all saved times for the candidate runs; for the 36 sweep cases keep only the final iteration's fields plus monitors, to save disk.
- Append ladder rows; update `PLAN.md` and each `STATUS.md`. No AMI or two-phase runs in this task.
