# Corrected Ambr 250 geometry and single-phase blade sweep (PROVISIONAL)

Study `studies/2026-11_geometry_sweep` (GEOMETRY_SWEEP.md). Assembled 2026-11-21 19:42 by `scripts/final_report.py`. Nothing here is validated: 1.34, 1.47, 4.4 s and 0.75 are reference values, not measured data for this set-up.

## Sweep baseline (tube rule): which sparge-tube position, and why (decided 2026-11-20 23:42 by `scripts/tube_rule.py`)

Lower-impeller N_p, B1 0.7569 -> B2 1.0235: change **+0.2666** (+35.2 %). Steps (`cases/bridge/*/checks.json`; the B2 step is the run now kept as `cases/bridge/B2_clear1.00`, same tube height as the splits):

| step | ΔN_p lower | share of the change |
|---|---|---|
| heights (B1 -> B2b) | +0.2651 | +99 % |
| shaft and boss (B2b -> B2a) | -0.0118 | -4 % |
| tube, outlet r = 15 mm (B2a -> B2c) | +0.0144 | +5 % |
| tube outlet r = 15 -> 8 mm (B2c -> B2) | -0.0011 | -0 % |

Geometry steps (heights + shaft/boss): **95 %** of the change; tube steps by size (|tube in| + |tube length|): **6 %** of |change|.

**Rule applied: geometry effect.** At least two-thirds of the change comes from the heights and the shaft/boss, and the tube steps carry at most one-third. So the change isn't tied to the assumed tube position, and the sweep runs on the **B2 hardware as specified** (sparge outlet at r = 8 mm, under the blades).


## Parameter table

| input | value | kind | source |
|---|---|---|---|
| density ρ | 993.3 kg/m³ | spec | table value at 37 C (spec); verify against NIST |
| kinematic viscosity ν | 6.96e-07 m²/s | spec | mu/rho (spec) |
| vessel shape | tapered: Ø60 mm at the floor, +2.5 mm radius per 120 mm | spec (professor's case) | professor's case (60 mm floor width) |
| baffles | 4, 6.25 mm wide, cardinal planes | spec (professor's case) | professor's case; spec |
| fill (sweep) | 200 mL | spec | Xu |
| free-surface height | set per case for 200 mL of liquid ± 0.1 % (spec: 67.52 mm without internals) | assumed (rule) | user 2026-11-20 |
| impeller diameter | 26 mm, 3 blades, pumping down | spec | spec; Xu |
| impeller heights | 24 / 54 mm | spec (to be confirmed by the professor) | spec drawing; to be confirmed by the professor |
| speed (sweep) | 300 rpm | spec | Xu |
| shaft | Ø4 mm, floor to free surface, rotating wall | assumed (from photos) | assumed (photos): Ø4 mm, floor to free surface |
| hubs | Ø5 × 5 mm collars | assumed (from photos) | assumed (photos): Ø5 x 5 mm |
| bearing boss | cone Ø12 × 10 mm, stationary | assumed (from photos) | assumed (photos) |
| sparge tube | OD/ID 3/2 mm; vertical at r = 26 mm, 45° between baffles; one bend at z = 14.62 mm; horizontal run to r = 8 mm; 45° down-inward closed end (patch sparger) | assumed | spec defaults; route and height: user 2026-11-20/21 |
| tube clearance to the rotor zone | design 1.25 mm; rule ≥ 1 mm, checked on the mesh | rule: spec; margin: assumed | spec; user 2026-11-21 |
| rotor zones | r = 16 mm; z = 17.37–30.63 and 47.37–60.63 mm (fixed for all cases: the worst-case blade + 1.5 mm) | assumed (rule) | user 2026-11-20 |
| blade pitch θ | [30, 35, 40, 45] ° | sweep variable | spec sweep |
| blade thickness t | [1.0, 1.2, 1.5] mm | sweep variable | spec sweep |
| blade width w/D | [0.3, 0.4, 0.5] | sweep variable (levels: photo estimate) | photo estimate (spec) |
| planform | elephant ear: sine widening from 0.4 × max chord at the root, semicircular tip; swept radius 13 mm | assumed | generator documented in scripts/make_elephant_ear_stl.py |
| turbulence model | standard k–ε, wall functions | as rung 3e | rung 3e |

## Derived geometry (scripts/geometry_v2.py, from config/geometry_v2.yaml); all 'assumed' unless stated

| quantity | value | source |
|---|---|---|
| free-surface height H | 67.52 mm | spec; frustum volume 200.00 mL (without internals) |
| worst-case blade half extent (θ 45°, w 0.50, t 1.5 mm) | 5.127 mm | derived |
| lowest blade point (any variant) | z = 18.87 mm | derived (assumed geometry) |
| highest blade point (any variant) | z = 59.13 mm | derived |
| lower rotor zone | z = 17.37–30.63 mm, r = 16 mm | assumed (user rule) |
| upper rotor zone | z = 47.37–60.63 mm, r = 16 mm | assumed (user rule) |
| gap between the zones | 16.75 mm | derived |
| upper zone top to free surface | 6.89 mm | derived |
| sparge outlet centre = z_bend (horizontal run axis) | z = 14.62 mm | assumed (user rule) |
| tube top (= 45° rim top) | z = 16.12 mm, 1.25 mm below the zone | assumed |

## Bridge runs: B1 and B2 against rung 3e

| | rung 3e | B1: + 37 °C water | B2: + v2 hardware (old blades) |
|---|---|---|---|
| Re = ND²/ν | 3,380 | 4,856 | 4,856 |
| cells | 249709 | 249709 | 230825 |
| N_p lower | 0.7702 | 0.7569 (-1.7 %) | 1.0148 (+31.8 %) |
| N_p upper | 0.7907 | 0.8019 (+1.4 %) | 0.7419 (-6.2 %) |
| **N_p total** | 1.5609 | 1.5588 (-0.1 %) | 1.7567 (+12.5 %) |
| total vs 1.34 | +16.5 % | +16.3 % | +31.1 % |
| P_shaft (W) | 2.3182e-03 | 2.2995e-03 (-0.8 %) | 2.5915e-03 (+11.8 %) |
| P_ε (W) | 1.7605e-03 | 1.7602e-03 (-0.0 %) | 1.8214e-03 (+3.5 %) |
| **P_ε / P_shaft** | 0.759 | 0.765 | 0.703 |
| stream-function M | 0.982 | 0.982 | 0.988 |
| discharge angle lower (° from down) | 31 | 30 | 64 |
| discharge angle upper (° from down) | -3 | -3 | 0 |
| N_p of the shaft (not in the total) | – | – | 0.0026 |
| mesh flag | – | WARN | WARN |
| checks | – | OK-WARN | OK-WARN |


Full bridge report: `results/bridge_report.md`. Decomposition of B2 (`results/bridge_splits_report.md`):

| case | element added | N_p lower | Δ | N_p upper | Δ | **N_p total** | Δ | P_ε / P_shaft | discharge lower (° from down) | discharge upper | checks |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rung 3e | start | 0.7702 |  | 0.7907 |  | **1.5609** |  | 0.759 | 31 | -3 | – |
| B1 | 37 °C water | 0.7569 | -1.7 % | 0.8019 | +1.4 % | **1.5588** | -0.1 % | 0.765 | 30 | -3 | OK-WARN |
| B2b | heights 24/54 (+ v2 zones, hub collars) | 1.0220 | +35.0 % | 0.7606 | -5.1 % | **1.7826** | +14.4 % | 0.724 | 63 | -3 | OK |
| B2a | + shaft and boss | 1.0102 | -1.2 % | 0.7463 | -1.9 % | **1.7565** | -1.5 % | 0.707 | 63 | 0 | OK |
| B2c | + sparge tube, outlet r = 15 mm | 1.0245 | +1.4 % | 0.7624 | +2.1 % | **1.7869** | +1.7 % | 0.701 | 64 | -0 | OK |
| B2_clear1.00 | tube outlet moved to r = 8 mm (under the blades) | 1.0235 | -0.1 % | 0.7653 | +0.4 % | **1.7888** | +0.1 % | 0.702 | 64 | -0 | OK |
| B2_fixedSurface | B2_clear1.00 at the spec surface (−0.90 % liquid) | 1.0148 | -0.8 % | 0.7419 | -3.1 % | **1.7567** | -1.8 % | 0.703 | 64 | 0 | OK-WARN |

## Rerun B2 (the sweep baseline) against B2_clear1.00

After the sweep's first start failed the 1 mm tube-zone clearance (logs/error_log.md), B2 was rerun with the tube 0.25 mm lower (design clearance 1.25 mm; outlet / bend z 14.62 mm instead of 14.87 mm) and the tube surface refined to level 2 (was 1). Everything else is identical. This B2 is the hardware the sweep runs on.

| | B2_clear1.00 | rerun B2 | change |
|---|---|---|---|
| N_p lower | 1.0235 | 1.0224 | -0.11 % |
| N_p upper | 0.7653 | 0.7659 | +0.07 % |
| **N_p total** | 1.7888 | 1.7883 | -0.03 % |
| P_ε / P_shaft | 0.702 | 0.704 | +0.23 % |
| stream-function M | 0.997 | 0.996 | -0.03 % |
| discharge lower (° from down) | 64 | 64 | -0.1° |
| cells | 225864 | 242961 | |
| free surface H (mm) | 68.116 | 68.108 | |
| tube-zone clearance, meshed (mm) | 1.0099 | 1.2524 | |
| checks | OK | OK | |

(The disc-monitor merging index for both is in `cases/bridge/*/checks.json` (M_disc_v2); it is not mixed into this table.)

## Bridge control B2b_zones: heights or zone extents and collars?

User 2026-11-21. **B2b_zones** = B2b (impellers at 24 / 54 mm, old rectangular blades, no shaft, boss or tube) with rung 3e-size rotor zones (impeller centre ± 8 mm, r 16 mm: z 16–32 and 46–62 mm, against B2b's fixed 17.37–30.63 and 47.37–60.63 mm) and rung 3e's hubs (`scripts/make_pbt_stl.py`: r 2.5 mm × 5.2 mm, against the 5 mm collars). Everything else is as B2b: mesh pipeline, surface set for 200 mL, schemes, 3,000 iterations (`scripts/build_case_v2.py --zone-half 0.008 --pbt-hubs`, `scripts/run_b2b_zones.sh`). B1 is rung 3e's mesh (impellers at 17 / 47 mm) with 37 °C water. Sources: `cases/bridge/*/checks.json`.

| | B1 (17 / 47 mm, rung 3e zones and hubs) | B2b (24 / 54 mm, v2 zones, collars) | **B2b_zones** (24 / 54 mm, rung 3e-size zones and hubs) | B2b_zones vs B2b | B2b_zones vs B1 |
|---|---|---|---|---|---|
| N_p lower | 0.7569 | 1.0220 | 1.0342 | +1.2 % | +36.6 % |
| N_p upper | 0.8019 | 0.7606 | 0.7698 | +1.2 % | -4.0 % |
| **N_p total** | 1.5588 | 1.7826 | 1.8040 | +1.2 % | +15.7 % |
| discharge angle, lower (° from straight down) | 30.0 | 63.3 | 64.6 | +1.3° | +34.6° |
| discharge angle, upper (°) | -3.5 | -3.1 | -4.1 | -1.0° | -0.7° |
| stream-function M | 0.982 | 0.989 | 0.991 | +0.002 | +0.009 |
| downward flow number 6 mm below the lower impeller (disc monitor) | 0.435 (z 11 mm) | 0.038 (z 18 mm) | 0.026 (z 18 mm) | -0.012 | -0.409 |
| P_ε / P_shaft | 0.765 | 0.724 | 0.720 | | |
| cells / mesh flag / checks | 249709 / WARN / OK-WARN | 222895 / PASS / OK | 239385 / PASS / OK | | |

(The disc-monitor merging index M_disc is kept out of this table: B1 0.948, B2b 0.998, B2b_zones 0.995; B1's discs sit at the rung 3 heights.)

**Result:** going back to rung 3e-size zones and hubs at the new heights changes the lower-impeller N_p by +1.2 % and the lower discharge angle by +1.3°. That is 5 % of the B1 → B2b change in N_p lower (+35 %). The near-radial discharge (65° against B1's 30°) and the almost-zero downward flow below the lower impeller remain. **The heights themselves cause the +35 % and the 63° discharge; the zone extents and the collars do not.** The remaining zone/collar effect of about 1 % is larger than the run-to-run differences seen between the two B2 runs (0.1 %), so it is small but real.


## Blade sweep: elephant-ear blades on the B2 hardware (200 mL, 300 rpm, 37 °C water)

Generated by `scripts/sweep_report.py` from `results/blade_sweep.csv` (one row per case; the checks are those of `scripts/check_case_v2.py`, rerun on every case for the sanity pass). 36 cases in the CSV, 36 completed with all checks passed. N_p = total of both impellers. Nothing here is validated.

### Sweep table

| θ (°) | t (mm) | w/D | H (mm) | cells | mesh | N_p lower | N_p upper | **N_p total** | vs 1.34 | P_ε/P_shaft | stream-function M | discharge lower / upper (°) | converged | checks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 30 | 1.0 | 0.3 | 68.236 | 250706 | PASS | 0.60557 | 0.51173 | **1.11730** | -16.6 % | 0.6275 | 0.912 | 62.7 / -2.7 | yes | OK |
| 35 | 1.0 | 0.3 | 68.236 | 250642 | PASS | 0.78838 | 0.63957 | **1.42795** | +6.6 % | 0.6633 | 0.9248 | 61.7 / -2.4 | yes | OK |
| 40 | 1.0 | 0.3 | 68.235 | 250472 | PASS | 1.00584 | 0.77122 | **1.77705** | +32.6 % | 0.6978 | 0.9629 | 63.1 / -1.8 | yes | OK |
| 45 | 1.0 | 0.3 | 68.235 | 250206 | PASS | 1.24398 | 0.91192 | **2.15590** | +60.9 % | 0.7235 | 0.9613 | 64.9 / -0.5 | yes | OK |
| 30 | 1.0 | 0.4 | 68.279 | 258715 | PASS | 0.65651 | 0.55498 | **1.21149** | -9.6 % | 0.6493 | 0.9074 | 59.9 / -4.0 | yes | OK |
| 35 | 1.0 | 0.4 | 68.279 | 258593 | PASS | 0.86572 | 0.70410 | **1.56982** | +17.2 % | 0.6907 | 0.9483 | 59.8 / -3.7 | yes | OK |
| 40 | 1.0 | 0.4 | 68.279 | 257753 | PASS | 1.13018 | 0.87109 | **2.00127** | +49.3 % | 0.7265 | 0.9718 | 60.6 / -2.5 | yes | OK |
| 45 | 1.0 | 0.4 | 68.279 | 257522 | PASS | 1.42201 | 1.04372 | **2.46573** | +84.0 % | 0.7497 | 0.9881 | 61.0 / -1.7 | yes | OK |
| 30 | 1.0 | 0.5 | 68.323 | 266929 | PASS | 0.69969 | 0.57996 | **1.27965** | -4.5 % | 0.6651 | 0.9157 | 56.3 / -3.4 | yes | OK |
| 35 | 1.0 | 0.5 | 68.323 | 267264 | PASS | 0.92706 | 0.75355 | **1.68061** | +25.4 % | 0.7095 | 0.9576 | 55.8 / -2.6 | yes | OK |
| 40 | 1.0 | 0.5 | 68.322 | 266053 | PASS | 1.23535 | 0.92262 | **2.15797** | +61.0 % | 0.7448 | 0.9702 | 55.9 / -1.4 | yes | OK |
| 45 | 1.0 | 0.5 | 68.322 | 265625 | PASS | 1.57497 | 1.12319 | **2.69816** | +101.4 % | 0.7670 | 1.0 | 54.4 / -1.0 | yes | OK |
| 30 | 1.2 | 0.3 | 68.261 | 250959 | PASS | 0.65970 | 0.52380 | **1.18349** | -11.7 % | 0.6273 | 0.9101 | 63.7 / -1.2 | yes | OK |
| 35 | 1.2 | 0.3 | 68.261 | 250636 | PASS | 0.82997 | 0.65631 | **1.48628** | +10.9 % | 0.6604 | 0.9197 | 64.0 / -2.8 | yes | OK |
| 40 | 1.2 | 0.3 | 68.261 | 250366 | PASS | 1.04945 | 0.78765 | **1.83711** | +37.1 % | 0.6930 | 0.9653 | 65.3 / -1.6 | yes | OK |
| 45 | 1.2 | 0.3 | 68.261 | 249886 | PASS | 1.28139 | 0.92860 | **2.21000** | +64.9 % | 0.7203 | 0.957 | 67.0 / -0.4 | yes | OK |
| 30 | 1.2 | 0.4 | 68.313 | 258634 | PASS | 0.69885 | 0.57035 | **1.26920** | -5.3 % | 0.6481 | 0.8942 | 61.3 / -3.0 | yes | OK |
| 35 | 1.2 | 0.4 | 68.313 | 258485 | PASS | 0.90359 | 0.71930 | **1.62289** | +21.1 % | 0.6874 | 0.9342 | 61.8 / -3.6 | yes | OK |
| 40 | 1.2 | 0.4 | 68.313 | 258245 | PASS | 1.15742 | 0.87640 | **2.03382** | +51.8 % | 0.7231 | 0.948 | 62.7 / -2.6 | yes | OK |
| 45 | 1.2 | 0.4 | 68.313 | 257724 | PASS | 1.43702 | 1.05320 | **2.49022** | +85.8 % | 0.7472 | 0.9827 | 62.8 / -1.7 | yes | OK |
| 30 | 1.2 | 0.5 | 68.366 | 267515 | PASS | 0.73083 | 0.59394 | **1.32477** | -1.1 % | 0.6610 | 0.8949 | 58.5 / -3.1 | yes | OK |
| 35 | 1.2 | 0.5 | 68.366 | 267105 | PASS | 0.96461 | 0.75905 | **1.72366** | +28.6 % | 0.7049 | 0.9329 | 57.1 / -2.3 | yes | OK |
| 40 | 1.2 | 0.5 | 68.365 | 266472 | PASS | 1.25721 | 0.92566 | **2.18287** | +62.9 % | 0.7430 | 0.9689 | 57.2 / -1.4 | yes | OK |
| 45 | 1.2 | 0.5 | 68.365 | 265971 | PASS | 1.59204 | 1.13800 | **2.73004** | +103.7 % | 0.7642 | 1.0 | 55.7 / -1.2 | yes | OK |
| 30 | 1.5 | 0.3 | 68.3 | 251781 | PASS | 0.73634 | 0.56972 | **1.30606** | -2.5 % | 0.6249 | 0.8734 | 67.2 / 0.8 | yes | OK |
| 35 | 1.5 | 0.3 | 68.299 | 251229 | PASS | 0.91214 | 0.68460 | **1.59674** | +19.2 % | 0.6597 | 0.8824 | 67.7 / -1.2 | yes | OK |
| 40 | 1.5 | 0.3 | 68.299 | 251136 | PASS | 1.10216 | 0.82186 | **1.92402** | +43.6 % | 0.6938 | 0.9428 | 69.6 / -0.9 | yes | OK |
| 45 | 1.5 | 0.3 | 68.299 | 250537 | PASS | 1.35259 | 0.95753 | **2.31012** | +72.4 % | 0.7248 | 0.9452 | 70.7 / 0.7 | yes | OK |
| 30 | 1.5 | 0.4 | 68.365 | 259511 | PASS | 0.76564 | 0.59172 | **1.35736** | +1.3 % | 0.6422 | 0.8588 | 65.2 / -1.2 | yes | OK |
| 35 | 1.5 | 0.4 | 68.364 | 258832 | PASS | 0.97598 | 0.73115 | **1.70713** | +27.4 % | 0.6822 | 0.8933 | 64.8 / -3.0 | yes | OK |
| 40 | 1.5 | 0.4 | 68.364 | 258646 | PASS | 1.22924 | 0.88916 | **2.11840** | +58.1 % | 0.7213 | 0.9521 | 65.2 / -2.3 | yes | OK |
| 45 | 1.5 | 0.4 | 68.364 | 258131 | PASS | 1.49014 | 1.06606 | **2.55620** | +90.8 % | 0.7446 | 0.9627 | 65.6 / -1.5 | yes | OK |
| 30 | 1.5 | 0.5 | 68.43 | 268170 | PASS | 0.78492 | 0.61720 | **1.40212** | +4.6 % | 0.6528 | 0.8713 | 61.8 / -2.1 | yes | OK |
| 35 | 1.5 | 0.5 | 68.43 | 267372 | PASS | 1.01420 | 0.76983 | **1.78403** | +33.1 % | 0.6977 | 0.9125 | 60.5 / -1.7 | yes | OK |
| 40 | 1.5 | 0.5 | 68.43 | 266864 | PASS | 1.29242 | 0.93091 | **2.22333** | +65.9 % | 0.7390 | 0.9582 | 60.1 / -1.0 | yes | OK |
| 45 | 1.5 | 0.5 | 68.429 | 266098 | PASS | 1.60988 | 1.14447 | **2.75434** | +105.5 % | 0.7610 | 0.9931 | 58.4 / -1.2 | yes | OK |

**Disc-monitor merging index M_disc** (v2 discs, Q_down(39 mm) / Q_down(48 mm), from the final fields; not interchangeable with the stream-function M above):

| θ (°) | t (mm) | w/D | M_disc |
|---|---|---|---|
| 30 | 1.0 | 0.3 | 0.9863 |
| 35 | 1.0 | 0.3 | 0.9754 |
| 40 | 1.0 | 0.3 | 0.9224 |
| 45 | 1.0 | 0.3 | 0.8798 |
| 30 | 1.0 | 0.4 | 1.0206 |
| 35 | 1.0 | 0.4 | 0.9939 |
| 40 | 1.0 | 0.4 | 0.953 |
| 45 | 1.0 | 0.4 | 0.9342 |
| 30 | 1.0 | 0.5 | 0.9926 |
| 35 | 1.0 | 0.5 | 0.9602 |
| 40 | 1.0 | 0.5 | 0.938 |
| 45 | 1.0 | 0.5 | 0.9388 |
| 30 | 1.2 | 0.3 | 0.9476 |
| 35 | 1.2 | 0.3 | 0.9482 |
| 40 | 1.2 | 0.3 | 0.8957 |
| 45 | 1.2 | 0.3 | 0.8557 |
| 30 | 1.2 | 0.4 | 0.9956 |
| 35 | 1.2 | 0.4 | 0.9792 |
| 40 | 1.2 | 0.4 | 0.94 |
| 45 | 1.2 | 0.4 | 0.9206 |
| 30 | 1.2 | 0.5 | 0.997 |
| 35 | 1.2 | 0.5 | 0.9525 |
| 40 | 1.2 | 0.5 | 0.929 |
| 45 | 1.2 | 0.5 | 0.9328 |
| 30 | 1.5 | 0.3 | 0.8604 |
| 35 | 1.5 | 0.3 | 0.8686 |
| 40 | 1.5 | 0.3 | 0.8254 |
| 45 | 1.5 | 0.3 | 0.7532 |
| 30 | 1.5 | 0.4 | 0.9678 |
| 35 | 1.5 | 0.4 | 0.9577 |
| 40 | 1.5 | 0.4 | 0.9134 |
| 45 | 1.5 | 0.4 | 0.8906 |
| 30 | 1.5 | 0.5 | 0.9937 |
| 35 | 1.5 | 0.5 | 0.9453 |
| 40 | 1.5 | 0.5 | 0.9183 |
| 45 | 1.5 | 0.5 | 0.9205 |

### Main effects and interactions

- θ (°): 30: 1.272, 35: 1.622, 40: 2.028, 45: 2.486
- t (mm): 1: 1.795, 1.2: 1.841, 1.5: 1.920
- w/D: 0.3: 1.694, 0.4: 1.867, 0.5: 1.995

![main effects](figures/sweep/main_effects.png)

![θ × w at each t](figures/sweep/interactions_theta_w.png)

### Response surfaces (coded variables)

- Quadratic, 10 terms: R² = 0.9996; leave-one-out RMSE 0.0135 (max 0.0312) in N_p.
- Gaussian process (SE-ARD): length scales (coded; θ, t, w) [4.538, 20.086, 6.279]; noise sd 0.0063; leave-one-out RMSE 0.0084 (max 0.0222).
- Quadratic coefficients (coded): 1 +1.8347, θ +0.6060, t +0.0624, w +0.1491, θ² +0.0605, t² +0.0041, w² -0.0222, θt -0.0137, θw +0.0917, tw -0.0197

### Geometries matching the reference power numbers

**Within ±5 % of 1.34** (5 cases):

| θ | t (mm) | w/D | N_p total | deviation | mesh | P_ε/P_shaft |
|---|---|---|---|---|---|---|
| 30 | 1.5 | 0.3 | 1.3061 | -2.5 % | PASS | 0.6249 |
| 30 | 1.5 | 0.4 | 1.3574 | +1.3 % | PASS | 0.6422 |
| 30 | 1.0 | 0.5 | 1.2796 | -4.5 % | PASS | 0.6651 |
| 30 | 1.2 | 0.5 | 1.3248 | -1.1 % | PASS | 0.6610 |
| 30 | 1.5 | 0.5 | 1.4021 | +4.6 % | PASS | 0.6528 |

- quadratic fit: 11 % of the (θ, t, w) box lies within ±5 % of 1.34; θ range in that band 30.0–34.5°, w range 0.30–0.50.

- GP fit: 11 % of the (θ, t, w) box lies within ±5 % of 1.34; θ range in that band 30.0–34.5°, w range 0.30–0.50.

**Within ±5 % of 1.47** (3 cases):

| θ | t (mm) | w/D | N_p total | deviation | mesh | P_ε/P_shaft |
|---|---|---|---|---|---|---|
| 30 | 1.5 | 0.5 | 1.4021 | -4.6 % | PASS | 0.6528 |
| 35 | 1.0 | 0.3 | 1.4280 | -2.9 % | PASS | 0.6633 |
| 35 | 1.2 | 0.3 | 1.4863 | +1.1 % | PASS | 0.6604 |

- quadratic fit: 13 % of the (θ, t, w) box lies within ±5 % of 1.47; θ range in that band 30.5–36.5°, w range 0.30–0.50.

- GP fit: 13 % of the (θ, t, w) box lies within ±5 % of 1.47; θ range in that band 30.0–36.5°, w range 0.30–0.50.

![iso-curves](figures/sweep/iso_Np.png)

**N_p alone does not identify a unique geometry.** Along each iso-curve, a steeper pitch with a narrower blade gives the same N_p as a shallower pitch with a wider blade. The matching set is a band across (θ, w) at every thickness, not a point (the widths are given above). An independent target such as mixing time (section 3.4) is needed to choose within it.

### Outlier check (neighbours at adjacent θ, same t and w; flag > 5 %; investigated against the response surface)

| case | N_p | neighbour prediction | deviation | leave-one-out residual vs the quadratic surface | mesh flag / non-orth max / skewed faces | convergence (max change) | finding |
|---|---|---|---|---|---|---|---|
| th30_t1_w0.40 | 1.2115 | 1.1384 | +6.4 % | -0.7 % | PASS / 65.451299 / 5 | 0.001 % | consistent with the surface: flagged through a neighbour or the trend's curvature, not itself an outlier |
| th30_t1_w0.50 | 1.2796 | 1.2032 | +6.3 % | +1.0 % | PASS / 65.430313 / 0 | 0.001 % | consistent with the surface: flagged through a neighbour or the trend's curvature, not itself an outlier |

### Sanity pass

All 36 completed cases were rechecked. 36 pass all checks (mesh not FAIL, convergence < 0.5 %, P_ε/P_shaft ≤ 1, F_z > 0, no nan / FATAL, volume within ±1 %).

Mesh quality of every case: `results/mesh_quality_report.md` (with N_p against max non-orthogonality and against the skewed-face count).

### Candidate selection for section 3.4

5 cases are within ±5 % of 1.34 with mesh PASS, converged and P_ε/P_shaft ≤ 1. The candidates are the smallest and largest matching θ, plus up to two more with a different w (closest to 1.34 first). The matching set does not offer enough distinct θ / w, so the remaining slots go to the next closest matching cases (th30_t1_w0.50).

| candidate | θ | t (mm) | w/D | N_p total (200 mL, 300 rpm) | deviation from 1.34 |
|---|---|---|---|---|---|
| th30_t1.2_w0.50 | 30 | 1.2 | 0.50 | 1.3248 | -1.1 % |
| th30_t1.5_w0.40 | 30 | 1.5 | 0.40 | 1.3574 | +1.3 % |
| th30_t1.5_w0.30 | 30 | 1.5 | 0.30 | 1.3061 | -2.5 % |
| th30_t1_w0.50 | 30 | 1 | 0.50 | 1.2796 | -4.5 % |

## Collapse of N_p on the projected blade height and the projected blade area (no new runs)

Generated by `scripts/collapse_report.py` (data: `results/collapse.csv`). Points: the 36 sweep cases and B2 (old rectangular blades: w/D 0.20, θ 45°, zero thickness; `cases/bridge/B2/checks.json`), all at 200 mL and 300 rpm. Definitions:

- **projected blade height** h/D = (w/D) sin θ, with w the width along the chord;
- **projected blade area per impeller** A_p, from the lower impeller's STL: the area the three blades present to the rotation, Σ |n·e_θ| dA over the facets with e_θ the local tangential direction. For the closed elephant-ear solids the sum is halved, since both faces project; for B2's zero-thickness sheets it is not.

Each quantity is fitted with one power law N_p = a·x^b through all 37 points (least squares in log–log). R² is in N_p (linear); "rms" is the rms relative residual about the fitted curve. For comparison, the GP on (θ, t, w) reproduces left-out total N_p to an rms of 0.008.

| quantity | against | a | b | R² | rms scatter | max scatter |
|---|---|---|---|---|---|---|
| N_p total | h/D | 4.807 | 0.676 | 0.4855 | 19.0 % | 39.5 % |
| N_p lower | h/D | 2.881 | 0.714 | 0.4704 | 20.8 % | 43.4 % |
| N_p upper | h/D | 1.934 | 0.626 | 0.5074 | 16.7 % | 34.6 % |
| N_p total | A_p/D² | 5.515 | 0.863 | 0.4944 | 19.2 % | 46.5 % |
| N_p lower | A_p/D² | 3.358 | 0.917 | 0.4850 | 21.0 % | 51.5 % |
| N_p upper | A_p/D² | 2.174 | 0.791 | 0.5073 | 17.0 % | 40.4 % |

![collapse](figures/sweep/collapse.png)

| case | θ | t (mm) | w/D | h/D | A_p (mm²) | A_p/D² | N_p total |
|---|---|---|---|---|---|---|---|
| th45_t1.2_w0.15 (added, not in the fit) | 45 | 1.2 | 0.15 | 0.1061 | 99.07 | 0.1465 | 1.4897 |
| B2 (old rectangular) | 45 | 0 | 0.20 | 0.1414 | 117.63 | 0.1740 | 1.7883 |
| th45_t1.2_w0.20 (added, not in the fit) | 45 | 1.2 | 0.20 | 0.1414 | 122.62 | 0.1814 | 1.7194 |
| th30_t1_w0.30 | 30 | 1 | 0.30 | 0.1500 | 127.26 | 0.1883 | 1.1173 |
| th30_t1.2_w0.30 | 30 | 1.2 | 0.30 | 0.1500 | 133.08 | 0.1969 | 1.1835 |
| th35_t1_w0.30 | 35 | 1 | 0.30 | 0.1721 | 140.59 | 0.2080 | 1.4280 |
| th30_t1.5_w0.30 | 30 | 1.5 | 0.30 | 0.1500 | 141.78 | 0.2097 | 1.3061 |
| th45_t1.2_w0.25 (added, not in the fit) | 45 | 1.2 | 0.25 | 0.1768 | 145.96 | 0.2159 | 1.9908 |
| th35_t1.2_w0.30 | 35 | 1.2 | 0.30 | 0.1721 | 146.12 | 0.2162 | 1.4863 |
| th40_t1_w0.30 | 40 | 1 | 0.30 | 0.1928 | 152.95 | 0.2263 | 1.7771 |
| th35_t1.5_w0.30 | 35 | 1.5 | 0.30 | 0.1721 | 154.37 | 0.2284 | 1.5967 |
| th30_t1_w0.40 | 30 | 1 | 0.40 | 0.2000 | 157.45 | 0.2329 | 1.2115 |
| th40_t1.2_w0.30 | 40 | 1.2 | 0.30 | 0.1928 | 158.13 | 0.2339 | 1.8371 |
| th30_t1.2_w0.40 | 30 | 1.2 | 0.40 | 0.2000 | 163.36 | 0.2417 | 1.2692 |
| th45_t1_w0.30 | 45 | 1 | 0.30 | 0.2121 | 164.20 | 0.2429 | 2.1559 |
| th40_t1.5_w0.30 | 40 | 1.5 | 0.30 | 0.1928 | 165.86 | 0.2454 | 1.9240 |
| th45_t1.2_w0.30 | 45 | 1.2 | 0.30 | 0.2121 | 168.99 | 0.2500 | 2.2100 |
| th30_t1.5_w0.40 | 30 | 1.5 | 0.40 | 0.2000 | 172.21 | 0.2548 | 1.3574 |
| th35_t1_w0.40 | 35 | 1 | 0.40 | 0.2294 | 175.69 | 0.2599 | 1.5698 |
| th45_t1.5_w0.30 | 45 | 1.5 | 0.30 | 0.2121 | 176.13 | 0.2605 | 2.3101 |
| th35_t1.2_w0.40 | 35 | 1.2 | 0.40 | 0.2294 | 181.34 | 0.2683 | 1.6229 |
| th30_t1_w0.50 | 30 | 1 | 0.50 | 0.2500 | 185.15 | 0.2739 | 1.2796 |
| th35_t1.5_w0.40 | 35 | 1.5 | 0.40 | 0.2294 | 189.77 | 0.2807 | 1.7071 |
| th30_t1.2_w0.50 | 30 | 1.2 | 0.50 | 0.2500 | 191.17 | 0.2828 | 1.3248 |
| th40_t1_w0.40 | 40 | 1 | 0.40 | 0.2571 | 192.84 | 0.2853 | 2.0013 |
| th40_t1.2_w0.40 | 40 | 1.2 | 0.40 | 0.2571 | 198.16 | 0.2931 | 2.0338 |
| th30_t1.5_w0.50 | 30 | 1.5 | 0.50 | 0.2500 | 200.17 | 0.2961 | 1.4021 |
| th40_t1.5_w0.40 | 40 | 1.5 | 0.40 | 0.2571 | 206.11 | 0.3049 | 2.1184 |
| th35_t1_w0.50 | 35 | 1 | 0.50 | 0.2868 | 208.12 | 0.3079 | 1.6806 |
| th45_t1_w0.40 | 45 | 1 | 0.40 | 0.2828 | 208.71 | 0.3087 | 2.4657 |
| th45_t1.2_w0.40 | 45 | 1.2 | 0.40 | 0.2828 | 213.67 | 0.3161 | 2.4902 |
| th35_t1.2_w0.50 | 35 | 1.2 | 0.50 | 0.2868 | 213.91 | 0.3164 | 1.7237 |
| th45_t1.5_w0.40 | 45 | 1.5 | 0.40 | 0.2828 | 221.04 | 0.3270 | 2.5562 |
| th35_t1.5_w0.50 | 35 | 1.5 | 0.50 | 0.2868 | 222.55 | 0.3292 | 1.7840 |
| th40_t1_w0.50 | 40 | 1 | 0.50 | 0.3214 | 229.99 | 0.3402 | 2.1580 |
| th40_t1.2_w0.50 | 40 | 1.2 | 0.50 | 0.3214 | 235.49 | 0.3484 | 2.1829 |
| th40_t1.5_w0.50 | 40 | 1.5 | 0.50 | 0.3214 | 243.69 | 0.3605 | 2.2233 |
| th45_t1_w0.50 | 45 | 1 | 0.50 | 0.3536 | 250.55 | 0.3706 | 2.6982 |
| th45_t1.2_w0.50 | 45 | 1.2 | 0.50 | 0.3536 | 255.71 | 0.3783 | 2.7300 |
| th45_t1.5_w0.50 | 45 | 1.5 | 0.50 | 0.3536 | 263.39 | 0.3896 | 2.7543 |

- Total N_p against h/D: mean residual by θ 30° -20.0 %, 35° -7.2 %, 40° +7.2 %, 45° +23.0 %; by t 1 mm -2.6 %, 1.2 mm +0.1 %, 1.5 mm +4.7 %; B2 +39.5 %.
- Total N_p against A_p/D²: mean residual by θ 30° -20.6 %, 35° -7.5 %, 40° +7.2 %, 45° +23.1 %; by t 1 mm +0.2 %, 1.2 mm +0.3 %, 1.5 mm +1.1 %; B2 +46.5 %.
- With a separate power law for each θ (sweep cases only), total N_p against h/D scatters by 3.5 % rms (max 8.8 %).
- With a separate power law for each θ (sweep cases only), total N_p against A_p/D² scatters by 2.4 % rms (max 7.9 %).

**Finding:** neither the projected height nor the projected area collapses N_p onto one curve (R² 0.47–0.51, rms scatter 17–21 %). The residuals are ordered by θ: at the same projected size, a steeper blade draws more power. Within one θ, both variables order the data well. B2's rectangular blades sit 40–47 % above the curve. N_p therefore depends on pitch separately, beyond the blade's projected size, so neither variable can stand in for (θ, w).


## Iso-lines of N_p across the full width range, with three added 45° cases (a mapping, not a geometry estimate)

**This is a mapping of the model's total N_p over the blade parameters (200 mL, 300 rpm). It is not an estimate of the real blade geometry:** N_p alone cannot pick one geometry (see above), and the reference values are not measurements for this set-up.

Generated by `scripts/iso_map.py`. Added cases (user 2026-11-21; same set-up and checks as the sweep; `scripts/sweep_blades.py --extra`): th45_t1.2_w0.15, th45_t1.2_w0.20, th45_t1.2_w0.25.

| added case | θ | t (mm) | w/D | N_p total | N_p lower / upper | P_ε/P_shaft | mesh | checks | GP of the 36 sweep cases (extrapolation) ± sd |
|---|---|---|---|---|---|---|---|---|---|
| th45_t1.2_w0.15 | 45.0 | 1.2 | 0.15 | **1.4897** | 0.8672 / 0.6225 | 0.6454 | PASS | OK | 1.717 ± 0.046 |
| th45_t1.2_w0.20 | 45.0 | 1.2 | 0.20 | **1.7194** | 0.9985 / 0.7209 | 0.6805 | PASS | OK | 1.887 ± 0.023 |
| th45_t1.2_w0.25 | 45.0 | 1.2 | 0.25 | **1.9908** | 1.1518 / 0.8390 | 0.7073 | PASS | OK | 2.054 ± 0.009 |

GP refit on all 39 cases: length scales (coded; θ, t, w) [5.187, 20.086, 2.533]; noise sd 0.0064; leave-one-out RMSE 0.0147 (max 0.0731). 36-case fit: leave-one-out RMSE 0.0084.

### Width at which 45° blades give 1.34 and 1.47

| t (mm) | method | w/D for 1.34 | w/D for 1.47 | GP sd of N_p there | simulated 45° cases used |
|---|---|---|---|---|---|
| 1.2 | simulated cases, monotone cubic interpolation (no model) | outside the simulated range | outside the simulated range | – | 0.15: 1.490, 0.20: 1.719, 0.25: 1.991, 0.30: 2.210, 0.40: 2.490, 0.50: 2.730 |
| 1.2 | simulated cases, linear extrapolation below w/D 0.15 from the two narrowest cases (slope 4.59 per unit w/D; no model) | 0.117 | 0.146 | – | 0.15, 0.20 |
| 1 | GP (39 cases): extrapolated below w/D 0.30 (no 45° case there) | 0.129 | 0.162 | 0.026, 0.018 | 0.30, 0.40, 0.50 |
| 1.2 | GP (39 cases) | 0.104 | 0.146 | 0.027, 0.007 | 0.15, 0.20, 0.25, 0.30, 0.40, 0.50 |
| 1.5 | GP (39 cases): extrapolated below w/D 0.30 (no 45° case there) | not in 0.10–0.50 | 0.113 | 0.044 | 0.30, 0.40, 0.50 |

**Reading:** even the narrowest simulated 45° blade (w/D 0.15) gives N_p 1.490, above both references. On the model, a 45° blade matches 1.47 at w/D ≈ 0.145 (just below the data) and 1.34 at w/D ≈ 0.10–0.12, an extrapolation of 0.03–0.05 below the narrowest case. Such a blade would have a chord of 2.7–3.1 mm with a thickness of 1.2 mm. The 36-case GP over-predicted the three added cases by 3–15 %, so extrapolating the GP below its data is not reliable; the added cases are now in the fit.


At 45°, the GP needs data below w/D 0.30 to place these widths; there is data only at t = 1.2 mm. For t = 1.0 and 1.5 mm the widths are GP extrapolations along w (the GP sd is given).

### Iso-lines in (θ, w) at each thickness

w/D on each iso-line at four pitches, from the GP over all cases (GP sd of N_p at that point in brackets). An sd above about 0.03 means no case is close: the line there is a GP interpolation across unsampled ground.

| t (mm) | N_p | θ 30° | θ 35° | θ 40° | θ 45° |
|---|---|---|---|---|---|
| 1 | 1.34 | 0.527 (sd 0.018) | 0.271 (sd 0.011) | 0.197 (sd 0.033) | 0.129 (sd 0.026) |
| 1 | 1.47 | none in 0.10–0.55 | 0.319 (sd 0.005) | 0.226 (sd 0.021) | 0.162 (sd 0.018) |
| 1.2 | 1.34 | 0.508 (sd 0.005) | 0.251 (sd 0.020) | 0.181 (sd 0.039) | 0.104 (sd 0.027) |
| 1.2 | 1.47 | none in 0.10–0.55 | 0.292 (sd 0.004) | 0.210 (sd 0.026) | 0.146 (sd 0.007) |
| 1.5 | 1.34 | 0.329 (sd 0.008) | 0.219 (sd 0.043) | 0.152 (sd 0.061) | none in 0.10–0.55 |
| 1.5 | 1.47 | 0.533 (sd 0.023) | 0.256 (sd 0.019) | 0.185 (sd 0.042) | 0.113 (sd 0.044) |

![iso-lines over the full range](figures/sweep/iso_map_full.png)


## Candidate checks (section 3.4)

**Selection:** 5 cases are within ±5 % of 1.34 with mesh PASS, converged and P_ε/P_shaft ≤ 1. The candidates are the smallest and largest matching θ, plus up to two more with a different w (closest to 1.34 first). The matching set does not offer enough distinct θ / w, so the remaining slots go to the next closest matching cases (th30_t1_w0.50).

### 250 mL, 441 rpm: power number and mixing time

Target mixing time θ₉₅ = 4.4 s (N·θ ≈ 30 at 441 rpm). Tracer: frozen steady flow, slug at the surface on the axis, Sc = 700, two turbulent Schmidt numbers (Sc_t 0.7 / 0.9). θ₉₅ = the last time the probe value is outside ±5 % of the final mean; volume = the last time the whole-volume coefficient of variation is above 5 %. Probe positions are assumed (`scripts/mixing_v2.py`).

| candidate | mesh | N_p lower / upper / total | P_ε/P_shaft | checks | θ₉₅ volume (s), Sc_t 0.7 / 0.9 | floor DO | between impellers | surface by the wall | N·θ₉₅ (volume, 0.7) |
|---|---|---|---|---|---|---|---|---|---|
| th30_t1.2_w0.50 | PASS | 0.693 / 0.587 / **1.280** | 0.667 | OK | 3.36 / 3.58 | 2.42 / 2.36 | 2.68 / 2.58 | 3.86 / 3.86 | 25 |
| th30_t1.5_w0.40 | PASS | 0.743 / 0.594 / **1.337** | 0.644 | OK | 3.60 / 3.80 | 3.86 / 3.92 | 2.80 / 2.62 | 4.18 / 4.18 | 26 |
| th30_t1.5_w0.30 | PASS | 0.728 / 0.572 / **1.300** | 0.632 | OK | 3.70 / 4.12 | 3.20 / 2.82 | 2.74 / 2.64 | 3.14 / 3.76 | 27 |
| th30_t1_w0.50 | PASS | 0.665 / 0.574 / **1.239** | 0.673 | OK | 3.30 / 3.56 | 2.30 / 2.24 | 2.56 / 2.50 | 3.60 / 3.70 | 24 |

### 117.5 mL, 441 rpm: single impeller (the upper one out of the liquid)

Target N_p of the lower impeller alone about 0.75 (Sartorius-derived).

| candidate | mesh | N_p lower | vs 0.75 | P_ε/P_shaft | checks |
|---|---|---|---|---|---|
| th30_t1.2_w0.50 | PASS | 0.646 | -13.8 % | 0.603 | OK-WARN |
| th30_t1.5_w0.40 | PASS | 0.672 | -10.4 % | 0.601 | OK-WARN |
| th30_t1.5_w0.30 | PASS | 0.634 | -15.4 % | 0.586 | OK-WARN |
| th30_t1_w0.50 | PASS | 0.625 | -16.7 % | 0.604 | OK-WARN |

checks: OK-WARN here carries only the mark 'single impeller: no merging index' (the stream-function analysis needs two impellers); the mesh, convergence, energy, F_z, log and volume checks all pass.

### Which candidate best satisfies both targets

Ranked by |N_p/1.34 − 1| + |θ₉₅/4.4 s − 1| (volume θ₉₅, Sc_t 0.7; N_p at 250 mL and 441 rpm): th30_t1.5_w0.40 (N_p 1.337, θ₉₅ 3.60 s); th30_t1.5_w0.30 (N_p 1.300, θ₉₅ 3.70 s); th30_t1.2_w0.50 (N_p 1.280, θ₉₅ 3.36 s); th30_t1_w0.50 (N_p 1.239, θ₉₅ 3.30 s).

**Best overall: th30_t1.5_w0.40.** Its single-impeller N_p at 117.5 mL is 0.672 (target about 0.75).

Caveats:
- The mixing time comes from a frozen MRF flow; with Sc_t 0.9 it is longer than with 0.7.
- N_p was matched at 200 mL and 300 rpm; the 250 mL / 441 rpm values above are a second condition.
- The geometry should be confirmed by measurement (blade width, shape and pitch; impeller heights; tube route). Nothing here is validated.

## Sensitivities, N_p at 45°, and probe mixing times (from the existing results; no new runs)

Generated by `scripts/sensitivity_report.py` from `results/blade_sweep.csv` (36 cases, 200 mL, 300 rpm) and the candidates' `tracer.json`. Gaussian process: the same fit as above (SE-ARD, coded variables; length scales [4.538, 20.086, 6.279]; leave-one-out RMSE 0.0084, max 0.0222 in N_p). Derivatives are of the GP mean (central differences, step 1e-4 of each range); the quadratic surface's derivative (leave-one-out RMSE 0.0135) is the cross-check. All values are model outputs; nothing here is validated.

### 1. Sensitivities of the total N_p (GP; quadratic in brackets; simulated grid in square brackets)

At the sweep condition (200 mL, 300 rpm), also for the candidates (their 250 mL / 441 rpm runs are not part of the fit). θ = 45° is the edge of the sweep: there the θ-derivative rests on data from one side only. The grid value is the slope between the neighbouring simulated levels (c = central, e = one-sided at the edge of the box: the secant over one level step, not a point derivative).

| point | θ (°) | t (mm) | w/D | N_p GP | ∂N_p/∂θ (per °) | ∂N_p/∂t (per mm) | ∂N_p/∂w (per unit w/D) | relative: % per 1° / per 0.1 mm / per 0.1 w/D |
|---|---|---|---|---|---|---|---|---|
| th30_t1.2_w0.50 | 30 | 1.2 | 0.50 | 1.3252 | +0.0705 (+0.0773) [+0.0798 e] | +0.2347 (+0.2190) [+0.2449 c] | +0.436 (+0.168) [+0.556 e] | +5.3 / +1.8 / +3.3 % |
| th30_t1.5_w0.40 | 30 | 1.5 | 0.40 | 1.3634 | +0.0624 (+0.0628) [+0.0700 e] | +0.3334 (+0.3373) [+0.2939 e] | +0.500 (+0.376) [+0.480 c] | +4.6 / +2.4 / +3.7 % |
| th30_t1.5_w0.30 | 30 | 1.5 | 0.30 | 1.3015 | +0.0544 (+0.0506) [+0.0581 e] | +0.3982 (+0.4162) [+0.4086 e] | +0.726 (+0.821) [+0.513 e] | +4.2 / +3.1 / +5.6 % |
| th30_t1_w0.50 | 30 | 1 | 0.50 | 1.2804 | +0.0723 (+0.0787) [+0.0802 e] | +0.2127 (+0.1927) [+0.2256 e] | +0.565 (+0.326) [+0.682 e] | +5.6 / +1.7 / +4.4 % |
| θ 45°, t 1, w 0.30 | 45 | 1 | 0.30 | 2.1590 | +0.0794 (+0.0865) [+0.0758 e] | +0.2650 (+0.2405) [+0.2705 e] | +3.272 (+3.050) [+3.098 e] | +3.7 / +1.2 / +15.2 % |
| θ 45°, t 1.2, w 0.30 | 45 | 1.2 | 0.30 | 2.2138 | +0.0785 (+0.0851) [+0.0746 e] | +0.2822 (+0.2668) [+0.3084 c] | +3.101 (+2.892) [+2.802 e] | +3.5 / +1.3 / +14.0 % |
| θ 45°, t 1.5, w 0.30 | 45 | 1.5 | 0.30 | 2.3020 | +0.0768 (+0.0829) [+0.0772 e] | +0.3055 (+0.3062) [+0.3337 e] | +2.834 (+2.656) [+2.461 e] | +3.3 / +1.3 / +12.3 % |
| θ 45°, t 1, w 0.40 | 45 | 1 | 0.40 | 2.4616 | +0.0972 (+0.0988) [+0.0929 e] | +0.1791 (+0.1617) [+0.1224 e] | +2.739 (+2.605) [+2.711 c] | +4.0 / +0.7 / +11.1 % |
| θ 45°, t 1.2, w 0.40 | 45 | 1.2 | 0.40 | 2.4988 | +0.0961 (+0.0973) [+0.0913 e] | +0.1930 (+0.1880) [+0.1809 c] | +2.562 (+2.448) [+2.600 c] | +3.8 / +0.8 / +10.3 % |
| θ 45°, t 1.5, w 0.40 | 45 | 1.5 | 0.40 | 2.5597 | +0.0940 (+0.0951) [+0.0876 e] | +0.2123 (+0.2274) [+0.2199 e] | +2.284 (+2.211) [+2.221 c] | +3.7 / +0.8 / +8.9 % |
| θ 45°, t 1, w 0.50 | 45 | 1 | 0.50 | 2.7001 | +0.1125 (+0.1110) [+0.1080 e] | +0.0929 (+0.0828) [+0.1594 e] | +2.003 (+2.161) [+2.324 e] | +4.2 / +0.3 / +7.4 % |
| θ 45°, t 1.2, w 0.50 | 45 | 1.2 | 0.50 | 2.7197 | +0.1112 (+0.1095) [+0.1094 e] | +0.1037 (+0.1091) [+0.1124 c] | +1.831 (+2.003) [+2.398 e] | +4.1 / +0.4 / +6.7 % |
| θ 45°, t 1.5, w 0.50 | 45 | 1.5 | 0.50 | 2.7532 | +0.1087 (+0.1073) [+0.1062 e] | +0.1190 (+0.1486) [+0.0810 e] | +1.564 (+1.766) [+1.981 e] | +3.9 / +0.4 / +5.7 % |

- ∂N_p/∂θ: GP and quadratic agree within about 10 % everywhere: +0.054 to +0.072 per ° at the candidates (4–6 % of N_p per °), and +0.077 to +0.113 per ° at 45°. θ is the dominant variable.
- ∂N_p/∂w at the candidates (θ 30°): the two surfaces disagree by up to a factor 2.6 (w/D 0.50: GP 0.44–0.57 against quadratic 0.17–0.33). The simulated grid slopes side with the GP. At θ 30° N_p is strongly concave in w (t 1.2 mm: slope 0.86 between w/D 0.3 and 0.4, then 0.56 between 0.4 and 0.5), and the quadratic's single global w² term cannot follow it. Use the GP value there. At 45° the two agree within about 13 %.
- ∂N_p/∂t is the weakest effect: 0.3–3 % of N_p per 0.1 mm at the points above.

### 2. Total N_p at θ = 45° for each width, and the implied model error if the real blade were 45°

Implied model error = (N_p,CFD − reference) / reference, at 200 mL and 300 rpm. Negative would mean CFD under-predicts. 1.34 and 1.47 are reference values, not measurements for this set-up.

| w/D | t (mm) | N_p simulated | N_p GP | GP − simulated | error vs 1.34 | error vs 1.47 |
|---|---|---|---|---|---|---|
| 0.30 | 1 | 2.1559 | 2.1590 | +0.0031 | +61.1 % | +46.9 % |
| 0.30 | 1.2 | 2.2100 | 2.2138 | +0.0038 | +65.2 % | +50.6 % |
| 0.30 | 1.5 | 2.3101 | 2.3020 | -0.0081 | +71.8 % | +56.6 % |
| 0.40 | 1 | 2.4657 | 2.4616 | -0.0041 | +83.7 % | +67.5 % |
| 0.40 | 1.2 | 2.4902 | 2.4988 | +0.0086 | +86.5 % | +70.0 % |
| 0.40 | 1.5 | 2.5562 | 2.5597 | +0.0035 | +91.0 % | +74.1 % |
| 0.50 | 1 | 2.6982 | 2.7001 | +0.0019 | +101.5 % | +83.7 % |
| 0.50 | 1.2 | 2.7300 | 2.7197 | -0.0103 | +103.0 % | +85.0 % |
| 0.50 | 1.5 | 2.7543 | 2.7532 | -0.0012 | +105.5 % | +87.3 % |

- w/D 0.30: N_p 2.159–2.302 over t 1.0–1.5 mm; implied error +61 to +72 % against 1.34, +47 to +57 % against 1.47.

- w/D 0.40: N_p 2.462–2.560 over t 1.0–1.5 mm; implied error +84 to +91 % against 1.34, +67 to +74 % against 1.47.

- w/D 0.50: N_p 2.700–2.753 over t 1.0–1.5 mm; implied error +101 to +105 % against 1.34, +84 to +87 % against 1.47.

θ = 45° lies on the sweep's grid, so the GP values are the simulated values smoothed by the GP (within ±0.011). They are not extrapolations. If the real blade were 45°, the CFD in this set-up would over-predict the total N_p by +61 to +105 % against 1.34 and +47 to +87 % against 1.47, depending on width and thickness. For comparison, the entire geometry correction from rung 3e to B2 changed the total N_p by +14.6 % (bridge table above).

### 3. Mixing time θ₉₅ of the candidates at each probe, next to the whole-volume value (250 mL, 441 rpm)

Frozen steady flow, slug at the surface on the axis (`scripts/mixing_v2.py`). Probe θ₉₅ = the last time the probe is outside ±5 % of the final mean; volume θ₉₅ = the last time the whole-volume coefficient of variation is above 5 %. Probes and the volume monitor are sampled every 0.02 s. The probe positions are assumed. Target 4.4 s.

| candidate | Sc_t | whole volume (s) | **floor DO spot** (s) | floor DO − volume | between the impellers (s) | near the surface by the wall (s) | slowest probe |
|---|---|---|---|---|---|---|---|
| th30_t1.2_w0.50 | 0.7 | 3.36 | **2.42** | -0.94 | 2.68 | 3.86 | surface by the wall (3.86) |
| th30_t1.2_w0.50 | 0.9 | 3.58 | **2.36** | -1.22 | 2.58 | 3.86 | surface by the wall (3.86) |
| th30_t1.5_w0.40 | 0.7 | 3.60 | **3.86** | +0.26 | 2.80 | 4.18 | surface by the wall (4.18) |
| th30_t1.5_w0.40 | 0.9 | 3.80 | **3.92** | +0.12 | 2.62 | 4.18 | surface by the wall (4.18) |
| th30_t1.5_w0.30 | 0.7 | 3.70 | **3.20** | -0.50 | 2.74 | 3.14 | floor DO (3.20) |
| th30_t1.5_w0.30 | 0.9 | 4.12 | **2.82** | -1.30 | 2.64 | 3.76 | surface by the wall (3.76) |
| th30_t1_w0.50 | 0.7 | 3.30 | **2.30** | -1.00 | 2.56 | 3.60 | surface by the wall (3.60) |
| th30_t1_w0.50 | 0.9 | 3.56 | **2.24** | -1.32 | 2.50 | 3.70 | surface by the wall (3.70) |

- The floor DO spot is mixed later than the whole-volume measure in 2 of 8 candidate × Sc_t combinations: th30_t1.5_w0.40 (Sc_t 0.7, 3.86 against 3.60 s), th30_t1.5_w0.40 (Sc_t 0.9, 3.92 against 3.80 s). In the other combinations it mixes earlier, by 0.5–1.3 s.
- Over all candidates, probes and both Sc_t, θ₉₅ is 2.24–4.18 s. Every value is below the 4.4 s target.
- The slowest probe is near the surface by the wall in 7 of 8 combinations (the exception: th30_t1.5_w0.30, Sc_t 0.7, floor DO 3.20 s against 3.14 s). The probe-based θ₉₅ (slowest probe) is above the whole-volume value in 6 of 8 combinations.


## What ran overnight, and what was skipped

- 2026-11-21 04:29 sweep finished; post-sweep chain started
- 2026-11-21 04:30 sweep report and mesh-quality report written
- 2026-11-21 04:30 candidates at 250 mL / 441 rpm started: th30_t1.2_w0.50, th30_t1.5_w0.40, th30_t1.5_w0.30, th30_t1_w0.50
- 2026-11-21 05:49 candidates at 250 mL / 441 rpm finished
- 2026-11-21 05:49 candidates at 117.5 mL started
- 2026-11-21 06:03 candidates at 117.5 mL finished

Mesh quality of every case: `results/mesh_quality_report.md`. Errors and fixes: `logs/error_log.md`.

