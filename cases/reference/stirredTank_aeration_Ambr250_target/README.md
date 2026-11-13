# Ambr250 TARGET — the 200 mL Xu 2017 vessel (KLA_PLAN.md Phase 1)

The Ambr250 two-phase case rebuilt to match the vessel and conditions of Xu et al. 2017 (Table 1),
for the kLa calibration in [`../KLA_PLAN.md`](../KLA_PLAN.md). Built 2026-10-19 as a **new case** so
the existing Ambr250 results (338 mL straight cylinder) stay valid as they are.

**Status (2026-10-20):** first solve completed, t = 0–8 s (14.5 h on the laptop). Solver kLa **0.138 /h**
(stable since t ≈ 3 s), 15.7× below Xu's 2.17 /h; post-hoc Higbie 0.897 /h. Gas holdup steady at
1.64×10⁻⁴; ε still rising ~6 % per second (gate G3 fails marginally). Report: `figures_do/do_report.txt`;
gate details in `KLA_PLAN.md` §8.

**Downstream (2026-10-23):** this vessel was the base for the rest of the KLA plan.
- [`../stirredTank_aeration_Ambr250_target_blades`](../stirredTank_aeration_Ambr250_target_blades/README.md)
  adds the meshed 30° blades.
- [`../stirredTank_aeration_Ambr250_target_blades_dbSweep`](../stirredTank_aeration_Ambr250_target_blades_dbSweep/README.md)
  calibrates d_b = 1.5 mm and predicts Xu's other three conditions within ±20 % (G7 PASS, `KLA_PLAN.md`
  §8.1).
- `surface_kla.py` here supplies the headspace term those totals include.

## Build summary (2026-10-19)

The new case `stirredTank_aeration_Ambr250_target/` is built, passes its geometry gate (G1), and its first
run has started.

**What it is**
- **Vessel:** the measured Ambr250 from §5.1, widening from 60 mm at the base, filled to 67.52 mm.
- **Baffles:** 4, each 6.25 mm wide.
- **Impellers:** two bladeless MRF zones centred at 17 and 47 mm, at 300 rpm.
- **Sparger:** the §5.2 baseline tube outlet. It's a 2.14 mm square on the axis at z = 10.16 mm (5 mm below
  the bottom blades), facing up, with 93 % of a 2.5 mm tube's area.
- **Gas flow:** 10 mL/min, set so α·U·A is right: U = 0.0730 m/s at α = 0.5.
- **Physics:** both O₂ fixes are included. The rest is unchanged from the base case: Henry, Frössling, 3 mm
  bubbles, k–ε.

**G1 checks, all passed**
- **Volume:** 199.86 mL meshed (target 200 ± 1 %).
- **Mesh quality:** 72,192 cells, `Mesh OK`, max non-orthogonality 36°, max skewness 0.58. That's much
  cleaner than the old Ambr250 mesh.
- **Sparger:** 4 faces, 4.564×10⁻⁶ m², all facing up.
- **Baffles:** 576 faces.
- **MRF zones:** 7,168 and 6,880 cells.

**Files**
- `make_target_mesh.py` generates the mesh dictionaries and is the single geometry source.
- `Allmesh` and `Allrun` build and run the case.
- `0.orig/` holds the initial conditions.
- This README documents what differs from the base case, the checks and the approximations.

**Three problems fixed during the build**
- **Sparger direction:** it first faced down (gas would have entered the cell below), so the baffle sides
  were swapped and the normals verified.
- **Overwritten initial conditions:** `createBaffles -overwrite` rewrote the copied field files in `0/`. That
  only affected this new case and is why the initial conditions now live in `0.orig/`.
- **Gas inlet shut by MRF (found on the first solve, 2026-10-20):** the sparge outlet (z = 10.16 mm) lies inside
  the lower MRF zone (z = 9–25 mm). MRF treats unlisted boundary faces in its zone as rotating walls and
  zeroes their flux, so no gas entered after the first step. `constant/MRFProperties` now lists
  `nonRotatingPatches (sparger walls)` in both zones. Gate G2 then passed: the `spargerGas` monitor reads
  −1.6667×10⁻⁷ m³/s = 10.000 mL/min.

## What differs from `stirredTank_aeration_Ambr250`

| item | `stirredTank_aeration_Ambr250` | this case | source |
|---|---|---|---|
| vessel | straight cylinder, 68 mm, liquid 93 mm (338 mL) | **tapered**: 60 mm at the base, widening 2.5 mm per 120 mm; liquid **67.52 mm** (**200 mL**; meshed 199.86 mL) | Xu Table 1 = Ambr250 manual Table 2-1 (`KLA_PLAN.md` §5.1) |
| impellers (bladeless MRF zones) | old positions | centred at **17 and 47 mm** (radius 16 mm, ±8 mm) | manual: H_mi = 17 mm, spacing 30 mm |
| baffles | none | **4**, zero-thickness, r ≥ 25 mm (average radius 31.25 − 6.25 mm) | Xu Table 1; manual W_b/D = 0.1 |
| sparger | 29 × 29 mm floor square, 0.4 mm/s | **sparge-tube outlet**: internal 2.14 mm square on the axis at z = 10.16 mm (5 mm below the bottom blades), facing up; area 4.56×10⁻⁶ m² (93 % of a 2.5 mm tube) | `KLA_PLAN.md` §5.2 baseline |
| gas flow | stated 20 mL/min, actually 10 (inlet α = 0.5 halves α·U·A) | **10 mL/min** by α·U·A: U = 0.07304 m/s at α = 0.5 (20 mL/min: 0.14608) | Xu calibration point |
| O₂ fixes | applied 2026-10-19 | inherited | `KLA_PLAN.md` §9.1 (droplet term), §9.2 (free-surface sink) |
| mesh | 35,840 cells | **72,192 cells**, max non-orthogonality 36°, max skewness 0.58, `Mesh OK` | |

Everything else (Henry k = 0.026, Frössling Le = 143, fixed 3 mm bubbles, `mixtureKEpsilon`, 300 rpm
MRF) is unchanged from the base case.

## Files

- `make_target_mesh.py` — **the geometry source.** Generates `system/blockMeshDict` and `system/topoSetDict`
  (taper, liquid height for 200 mL, sparge outlet, baffles, MRF zones) and prints the derived numbers.
  Edit the script, not the generated dictionaries.
- `Allmesh` — generator → `blockMesh` → `topoSet` → `createBaffles` → `checkMesh` → copy `0.orig` to `0`.
- `Allrun` — `Allmesh` if no mesh, then `reactingTwoPhaseEulerFoam`.
- `0.orig/` — **initial conditions (source).** `0/` is regenerated by `Allmesh`, because
  `createBaffles -overwrite` rewrites any field files present in `0/`.
- `orig.md` — every value in `0.orig/` explained (units, boundary conditions, provenance, kLa relevance).
- `render_target_vessel.py` — to-scale 3-D render from the same numbers as the mesh generator →
  `figures/target_vessel_3d.png`, `figures/target_vessel_3d_cutaway.png`, `figures/target_vessel_3d_clean.png`
  (unlabelled). `figures/target_vessel_gamma_illustration.jpg` is an AI illustration (Gamma) for presentation
  only: it is **not to scale** (fill too high, bubbles rise beside the tube rather than from the axis outlet).
  `figures/target_vessel_biorender.jpg` is a BioRender figure with the §5.1 dimension callouts
  ([editor link](https://app.biorender.com/illustrations/3be66d4e2260d1cd2c4c8f42?slideId=f31199b0-81b3-3b76-47dd-44c38bb87a97));
  its labels are right but the drawing is **not to scale** (liquid fill drawn at ~70 % of the height instead
  of 56 %, the "Ø 2.5 mm" arrow points at the wall, bubbles start above the outlet).
- `render_target_mesh.py` — renders the **actual computational mesh** (patches split into side wall / floor /
  baffles / tube end, the two MRF zones, and the cells on the y = 0 plane) → `figures/target_mesh_3d.png`,
  `figures/target_mesh_closeup.png`; `--json` exports the data for the interactive viewer
  `figures/target_mesh_viewer.html` (+ `target_mesh_viewer.json`), published privately at
  https://claude.ai/artifact/WoABNzV72vMsz6jao24DVK.
- `system/createBafflesDict` — the baffles (both sides `walls`) and the sparge outlet (owner side, the cell
  below = `walls` as the tube end; neighbour side, the cell above = `sparger`, outward normal −z).

Run from the space-free symlink: `cd ~/cfd/stirredTank_aeration_Ambr250_target && openfoam ./Allrun`.

## Checks done (gate G1)

- meshed liquid volume 199.86 mL (target 200 ± 1 %) ✓
- `checkMesh -allGeometry`: Mesh OK ✓
- sparger: 4 faces, area 4.564×10⁻⁶ m², all outward normals −z (gas enters upward) ✓
- baffles: 576 faces (144 per baffle); MRF zones 7,168 and 6,880 cells ✓

Gate G2 (gas flux) is checked from the `spargerGas` monitor once the run starts: the summed `alphaPhi.air`
on `sparger` should be −1.667×10⁻⁷ m³/s (inflow) for 10 mL/min.

## Known approximations

- **Bladeless MRF.** No blades are meshed yet (Phase 5 adds them by snappyHexMesh on this background). The
  bladeless MRF ε in the old Ambr250 case diverged after ~10 s, so gate G3 may fail here too; Phase 2 uses
  this case to rank levers, not to produce the final kLa.
- **Flat bottom** and straight taper; the manual gives only base width, height and average width.
- **The tube itself is not meshed**, only its outlet face; its wall is the 2 mm-scale downward face.
- Cells near the outlet (~1.07 mm) are smaller than the 3 mm bubbles, the usual Euler–Euler compromise.
- No O₂ exchange through the free surface (`zeroGradient`); surface aeration is added in Phase 4.
