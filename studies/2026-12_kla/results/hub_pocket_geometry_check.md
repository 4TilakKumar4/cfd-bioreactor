# Geometry check on F 300's trapped gas (hub pocket)

Generated 2026-12-08T11:14 by `scripts/hub_pocket_check.py` (`results/hub_pocket_geometry_check.json`). Two-phase F 300 (`cases/twophase/segment_m071_300rpm_tube20_2p`, moved outlet, no blending), settled fields 0.8, 0.9, 1, 1.1, 1.2, 1.282653 s. Pocket = cells with time-mean α > 0.3 over those fields, not the inlet's own face cells (as `scripts/oneway_check.py`). Model results only. Mesh-quality fields and pressure gradients from a scratch copy of the mesh and fields (checkMesh -writeFields, postProcess grad(p), grad(p_rgh)); nothing in the case was changed.

## Summary

- **Trapped cells split in two:** 194 cells (9.1 % of the gas, time mean) = a cluster at the sparge-tube outlet (18 cells next to the inlet cells, 1.2 %) + the **pocket at the upper impeller** (176 cells, 7.9 %). Everything below is the pocket.
- **Where:** centroid r 4.6 mm, z 53.5 mm; on the blade surfaces at the root (r 3.0 / 4.7 / 6.9 mm, 5/50/95 %), within 0.12 mm of the wall (nearest wall: impellerUpper_blades 174, impellerUpper_hub 2), beside the hub (170 cells within its height, 6 below, 0 above). Gas under the blades (downward-facing surface) 99 %, on top 0 %; leading face 99 %, trailing 0 %; per blade 40 %, 59 %, 0 %.
- **Mesh:** the pocket does not coincide with the worst cells; no snapping kink beyond the same region of the other impeller (sections 2, 2b).
- **One-way:** mean α in the pocket cells 2.35e-03 (11.5× its tank mean) vs F 0.48 (section 3).
- **Force balance (section 4):** in the pocket the liquid flows down at -0.083 m/s and the bubbles' buoyant rise relative to it is +0.082 m/s, so their net vertical velocity is -0.001 m/s; the radial pressure gradient (+2884 Pa/m in the liquid around it, about 0.30 g, the swirl's centripetal gradient) drives bubbles inward, toward the hub. Under a 30° blade the underside is a roof: gas that rises into the blade-root corner meets the blade above, the hub on the inside and downflow below.
- **Reading (hypothesis, not tested):** the pocket is a geometric trap under the blade roots, not a mesh defect. The uneven share between the three identical blades points to the frozen-rotor (MRF) set-up: the blades stay at fixed positions relative to the static sparge plume, so the same blades always receive the gas. On a rotating impeller every blade would pass through the plume.

## 1. Location

Percentiles 5 / 50 / 95: r 2.92 / 4.66 / 6.92 mm; z 51.77 / 53.53 / 54.54 mm; z − z_impeller -2.03 / -0.27 / +0.74 mm; distance to the nearest wall 0.10 / 0.12 / 0.31 mm. Hub r 2.5 mm, h 5 mm (faces at z_imp ± 2.5 mm); shaft r 2 mm; blade roots inside the hub side wall (r_root 2 mm), blades extend z_imp ± 5.9 mm.

- cells by impeller (nearest z): {'23.8': 0, '53.8': 176}; by MRF zone: {'rotorUpper': 176}; within 1 mm radially of the hub/shaft surface: 32
- azimuth from the nearest blade face at the same height (5 / 50 / 95 %): -0 / +0 / +0° (signed in the direction of rotation: negative = behind the nearest blade face at that height)
- α max 0.75; pocket volume 7.42 mm³

## 2. Mesh quality in the pocket

Percentiles 5 / 50 / 95. 'Same impeller, rest' = cells whose nearest wall is the same impeller's hub or blades, at r < 9 mm (blade-root region), at most as far from the wall as 95 % of the pocket, outside the trapped cells; 'other impeller' = the same band at the other impeller (same geometry and refinement).

| quantity | pocket | same impeller, rest | other impeller | whole mesh | mesh worst | pocket cells in the mesh's worst 5 % | of the 20 worst cells in the pocket |
|---|---|---|---|---|---|---|---|
| nonOrthoAngle | 12.9 / 20.4 / 30.7 | 10.8 / 17.7 / 30.9 | 10.9 / 17.8 / 30.9 | 1.03 / 17.6 / 37.5 | 64.8 | 1 % | 0 |
| skewness | 0.213 / 0.276 / 0.693 | 0.157 / 0.448 / 0.717 | 0.154 / 0.452 / 0.723 | 0.00411 / 0.279 / 0.522 | 3.96 | 20 % | 0 |
| cellVolume | 1.84e-11 / 3.68e-11 / 7.72e-11 | 1.82e-11 / 5.47e-11 / 7.44e-11 | 1.74e-11 / 5.17e-11 / 7.11e-11 | 4.62e-11 / 1.39e-10 / 9.28e-09 | 7.12e-12 | 67 % | 1 |
| cellDeterminant | 0.0939 / 0.336 / 0.638 | 0.0944 / 0.361 / 0.629 | 0.0949 / 0.357 / 0.627 | 0.304 / 0.922 / 6.65 | 0.00694 | 24 % | 1 |
| faceWeight | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 0.315 / 0.466 / 1 | 0.113 | 1 % | 0 |
| minPyrVolume | 4.32e-12 / 6.08e-12 / 1.16e-11 | 4.23e-12 / 7.47e-12 / 1.11e-11 | 4.01e-12 / 7.05e-12 / 1.06e-11 | 6.46e-12 / 2.14e-11 / 1.44e-09 | 1.02e-13 | 62 % | 0 |

Flag rule (set here): the pocket coincides with the worst cells if ≥ 50 % of its cells are in the mesh's worst 5 % or ≥ 5 of the 20 worst cells lie in it (non-orthogonality or skewness). checkMesh itself: mesh OK, max non-orthogonality 64.8°, max skewness 3.96 (thresholds 70 and 4).

### 2b. Snapping kinks

Largest angle between a wall face's normal and those of the faces sharing an edge with it on the same patch (percentiles 5 / 50 / 95, degrees). The geometry's own edges (blade edges and thickness, hub ends, hub to shaft) give large values wherever they are; a kink is a value at the pocket clearly above the same region of the other impeller.

| wall faces (hub + blades, r < 9 mm) | angle (°) | faces > 30° | face size (mm) |
|---|---|---|---|
| within 1 mm of the pocket (540: impellerUpper_blades 492, impellerUpper_hub 48) | 0.0 / 0.0 / 89.8 | 13 % | 0.31 / 0.38 / 0.50 |
| same impeller, rest | 0.0 / 0.0 / 90.0 | 16 % | 0.30 / 0.38 / 0.51 |
| other impeller | 0.0 / 0.0 / 90.0 | 15 % | 0.30 / 0.37 / 0.50 |
| shaft | 8.1 / 22.4 / 30.5 | | |

Flag rule: 95th percentile at the pocket > 1.5× the other impeller's and > 20°: **no flag**.

## 3. One-way field at 300 rpm in the same region

One-way (`cases/bubble_oneway/segment_m071_300rpm_tube20_1way`, fields 5, 5.25, 5.5, 5.75, 6 s, fixed slip, no momentum coupling): mean α in the pocket cells 2.35e-03 (max 1.24e-01), 0.04 % of its gas; tank mean 2.04e-04. F: 0.478 in the same cells, tank mean 2.25e-04.

| region | cells | one-way α | one-way max | one-way / tank mean | F α | F max | F / tank mean |
|---|---|---|---|---|---|---|---|
| lower hub shell (r < 4 mm, |z - z_imp| < 4 mm) | 2836 | 1.71e-14 | 3.37e-12 | 0.0 | 2.86e-15 | 0.00 | 0.0 |
| lower below hub (r < 6 mm, 0-3 mm under the hub) | 1865 | 1.73e-15 | 5.90e-13 | 0.0 | 1.87e-15 | 0.00 | 0.0 |
| upper hub shell (r < 4 mm, |z - z_imp| < 4 mm) | 2775 | 4.69e-05 | 3.78e-02 | 0.2 | 1.36e-02 | 0.73 | 60.8 |
| upper below hub (r < 6 mm, 0-3 mm under the hub) | 1590 | 3.98e-05 | 7.85e-02 | 0.2 | 1.20e-03 | 0.27 | 5.3 |

## 4. What holds the gas: force balance

Time means over the settled fields. Liquid velocity in the rotating frame (U − ω×r inside the MRF zones, ω 31.42 rad/s). Bubble velocity relative to the liquid from the local pressure gradient: |u_rel| = u_slip √(|∇p| / (ρ_w g)), direction −∇p (u_slip 0.2985 m/s for 3 mm at |∇p| = ρ_w g; quadratic drag). Bubble velocity = liquid (rotating frame) + u_rel. Positive r = outward, positive z = up.

| quantity | pocket | liquid shell (1 mm) |
|---|---|---|
| cells | 176 | 681 |
| u_z liquid, absolute (m/s) | -0.083 | -0.059 |
| u_z liquid, rotating frame | -0.083 | -0.059 |
| u_r liquid, rotating frame | +0.010 | -0.009 |
| u_θ liquid, rotating frame | -0.029 | -0.077 |
| u_θ liquid, absolute | +0.117 | +0.095 |
| ∂p/∂r (Pa/m) | +1697 | +2884 |
| ρ u_θ²/r, absolute u_θ (Pa/m) | +3089 | +1862 |
| ∂p/∂z (Pa/m; hydrostatic −9744) | -4439 | -10514 |
| ∂p_rgh/∂r (Pa/m) | +81596 | +14195 |
| ∂p_rgh/∂z (Pa/m) | -308504 | -55870 |
| u_r bubble relative to liquid (m/s) | -0.047 | -0.073 |
| u_z bubble relative to liquid | +0.082 | +0.261 |
| **u_r bubble, rotating frame** | -0.037 | -0.083 |
| **u_z bubble, rotating frame** | -0.001 | +0.202 |
| u_θ bubble, rotating frame | -0.073 | -0.133 |

Reading: a bubble at the pocket edge stays if its velocity in the rotating frame points into the pocket or is near zero. In the liquid shell the bubble moves at u_r -0.083 and u_z +0.202 m/s, against a slip velocity of 0.2985 m/s. The pressure-gradient term (∂p/∂r +2884 Pa/m, i.e. 0.30 g) pushes bubbles inward toward the hub and shaft; the liquid's axial velocity (-0.059 m/s in the rotating frame) opposes the rise.

## 5. Trapped-gas share by speed

The predictions are affected only if the share changes with speed (a common offset is absorbed by the 300 rpm calibration).

| rpm | settled | t end (s) | share at end (excl. inlet) | range after 0.8 s | a without / a whole | holdup without / whole | a without / whole (m²/m³) | flag (10 %) |
|---|---|---|---|---|---|---|---|---|
| 300 | yes | 1.28 | 11 % | 10.4–11.1 % | 0.884 | 2.01e-04 / 2.28e-04 | 0.402 / 0.456 | on |
| 500 | no (running) | 1.92 | 11 % | 7.0–11.3 % | 0.894 | 2.17e-04 / 2.46e-04 | 0.434 / 0.492 | off |

## 6. Rounded-hub test (prepared after F 500; not run)

**Status:** not prepared yet (after F 500, as asked). **Note for the decision:** sections 1 and 4 put the pocket beside the hub, under the blade roots (170 of 176 cells within the hub's height, 99 % of the gas under the downward-facing blade surface), not at the hub's ends (6 cells below the hub, none above). Hemispherical hub ends (Ø5 mm) would change the hub's end faces, which the pocket hardly touches, so the test may show little change in the trapped-gas share. A test that addresses the trap directly would be either a fillet at the blade root under the blade, or a check of the frozen-rotor effect: the uneven share between the three blades, compared with a rotating impeller (AMI). Either needs your decision; the rounded-hub test stays as queued unless you change it.

**Wall-time estimate (rounded hub, as asked):**
- mesh with the rounded hub: snappyHexMesh at mesh 0.71, about 15–25 min serial on the fifth core (the mesh-0.71 builds of 2026-12-06), or about 10 min on 4 ranks after F 500;
- map F 300's 1.282653 s fields with mapFields: about 2 min;
- 0.3 s from the mapped state on 4 ranks at F 300's rate (21,700 wall s per simulated second, `log.reactingTwoPhaseEulerFoam` over 0.4–1.28 s): about 1.8 h;
- trapped-gas analysis: a few minutes.
- **Total about 2.3 h**, once F 500 frees the 4 ranks.

