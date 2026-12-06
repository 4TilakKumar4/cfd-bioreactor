# Geometry v3 checks: power numbers and mixing vs Miranda et al. (2026)

> Ambr 250 at 250 mL, 441 rpm, water at 37 °C; steady MRF, k-ε. Model results compared with the paper's measured values; nothing was tuned to them. PROVISIONAL.

Generated 2026-12-04 22:58 by `scripts/report_v3_checks.py` from `results/v3_checks.json`.

## 1. Geometry v3

Sources: **paper** = Miranda et al. (2026) Fig. 1c (T = 61 mm) or Fig. 7; **spec** = your instruction of 2026-12-04; **assumed** = my choice; **derived** = computed; **v2** = unchanged from the 2026-11 study (its own source in brackets). All values from `config/geometry_v3.yaml`, `results/blades_v3.json` (`scripts/make_ear_v3.py --check`) and the cases' `case.json`.

| item | value | source |
|---|---|---|
| impeller diameter D | 26.2 mm (D/T 0.43) | paper |
| blades | 3, elephant ear, blade angle α 30° | paper |
| impeller height W (vertical extent incl. thickness) | 11.8 mm (W/D 0.45) | paper |
| blade thickness t | 1.5 mm | spec |
| max chord c = (W − t cos α)/sin α | **21.00 mm** (c/D 0.802) | derived |
| planform 'ellipse' (current ear) | neck 1 mm, then half-ellipse: semi-axes 10.50 mm across × 10.09 mm along r; one-face area 181 mm² | assumed shape (v2 generator) |
| planform 'segment' (broader ear) | neck 1 mm, full chord to r = 9.05 mm, then the outline follows the swept circle; area 199 mm² (+10 %) | assumed shape |
| blade root | r = 2.0 mm (0.5 mm inside the hub), root chord 2.40 mm so the root edge lies inside the hub (max r 2.45 mm, |Δz| 1.25 mm) | assumed / derived |
| swept radius / vertical extent (both planforms) | 13.100 mm / 11.800 mm | derived (check) |
| narrowest gap blade–blade | ellipse 1.60 mm, segment 1.62 mm (near the hub, r ≈ 3 mm) | derived (check) |
| gap blade–shaft | 0.50 mm where the blade leaves the hub's side wall; 1.60 mm above / below the hub; blade points inside the shaft: 0 | derived (check) |
| blade STLs closed | ellipse True, segment True | check |
| impeller centres, baseline | 23.8 / 53.8 mm (C/T 0.39; 30 mm spacing) | paper (C/T); spec (spacing) |
| impeller centres, sensitivity | 17 / 47 mm | spec |
| rotor zones | r 16 mm; z_imp ± 7.4 mm (W/2 + 1.5 mm): 16.4–31.2 / 46.4–61.2 mm (baseline), 9.6–24.4 / 39.6–54.4 mm (17/47) | v2 rule, derived |
| baffles | 4, 6.35 mm wide (v2: 6.25 mm) | paper |
| hub / shaft / boss | Ø5 × 5 mm / Ø4 mm / cone Ø12 × 10 mm | v2 (assumed, photos) |
| sparge tube | v2 route (Ø3 mm, vertical at r 26 mm, azimuth 45°, outlet r 8 mm), top 1.25 mm below the lower zone: outlet centre z 13.65 mm (baseline), 6.85 mm (17/47) | v2 (assumed), derived |
| pH probe (optional) | Ø5 mm, axis r 22 mm, azimuth 135°, from above the surface to the tip at 0.45 H_L (meshed: tip 37.85 mm, H_L 84.74 mm); 3.5 mm radial clearance to the zones | Ø: assumed; r, tip: spec (paper Fig. 7); azimuth: assumed |
| liquid | 250 mL ± 0.1 % (surface set per case: H_L 84.69–85.03 mm, baseline), water at 37 °C (ρ 993.3 kg/m³, ν 6.96 × 10⁻⁷ m²/s) | spec; v2 |
| speed | 441 rpm (Re = N D²/ν = 7,249) | spec |
| tracer feed (mixing) | 3 mm below the surface at r = 0.41 T = 25.0 mm, azimuth 315° | r: paper; azimuth, depth: assumed |

![blades](figures/blades/v3_planforms.png)

## 2. Power numbers (steady MRF, k-ε, 3000 iterations)

N_p = 2π N |M_z| / (ρ N³ D⁵) per impeller, window mean of the last 20 % of iterations (`scripts/check_case_v3.py`). Paper values (Fig. 2, 5; air-bearing torque, water, 250 mL, turbulent plateau): down-pumping **1.58** baffled without internals, **2.12** with pH probe and sparger line; up-pumping **1.34** / **1.90**. Every model case has the sparge tube (the 'line'), so 'no probe' sits between the paper's two configurations: the closest paper value is quoted, the other in brackets.

| case | heights (mm) | pump | planform | pH probe | N_p lower | N_p upper | **N_p total** | paper | error | P_ε/P_shaft | lower discharge (°) | cells | mesh | checks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| segment_noprobe_z23.8_down | 23.8/53.8 | down | segment | no | 0.959 | 0.718 | **1.677** | 1.58 (2.12) | +6.2 % | 0.64 | 60 | 343546 | PASS | OK |
| ellipse_noprobe_z23.8_down | 23.8/53.8 | down | ellipse | no | 0.789 | 0.625 | **1.414** | 1.58 (2.12) | -10.5 % | 0.66 | 58 | 336498 | PASS | OK |
| ellipse_probe_z23.8_down | 23.8/53.8 | down | ellipse | yes | 0.800 | 0.634 | **1.434** | 2.12 (1.58) | -32.3 % | 0.66 | 58 | 367076 | PASS | OK |
| segment_probe_z23.8_down | 23.8/53.8 | down | segment | yes | 0.961 | 0.725 | **1.686** | 2.12 (1.58) | -20.5 % | 0.64 | 60 | 373182 | PASS | OK |
| ellipse_noprobe_z23.8_up | 23.8/53.8 | up | ellipse | no | 0.652 | 0.766 | **1.418** | 1.34 (1.90) | +5.8 % | 0.67 | 3 | 336498 | PASS | FAILED-CHECKS |
| segment_noprobe_z23.8_up | 23.8/53.8 | up | segment | no | 0.745 | 0.938 | **1.682** | 1.34 (1.90) | +25.5 % | 0.64 | 4 | 343546 | PASS | OK |
| ellipse_probe_z23.8_up | 23.8/53.8 | up | ellipse | yes | 0.687 | 0.768 | **1.455** | 1.90 (1.34) | -23.4 % | 0.64 | 5 | 367076 | PASS | FAILED-CHECKS |
| segment_probe_z23.8_up | 23.8/53.8 | up | segment | yes | 0.759 | 0.967 | **1.726** | 1.90 (1.34) | -9.2 % | 0.64 | 12 | 373182 | PASS | FAILED-CHECKS |
| ellipse_noprobe_z17_down | 17/47 | down | ellipse | no | 0.577 | 0.650 | **1.227** | 1.58 (2.12) | -22.3 % | 0.68 | 33 | 341360 | PASS | OK |
| segment_noprobe_z17_down | 17/47 | down | segment | no | 0.703 | 0.745 | **1.448** | 1.58 (2.12) | -8.3 % | 0.65 | 36 | 343062 | WARN | OK-WARN |
| ellipse_probe_z17_down | 17/47 | down | ellipse | yes | 0.580 | 0.660 | **1.240** | 2.12 (1.58) | -41.5 % | 0.68 | 33 | 367613 | PASS | OK |
| segment_probe_z17_down | 17/47 | down | segment | yes | 0.703 | 0.760 | **1.463** | 2.12 (1.58) | -31.0 % | 0.65 | 34 | 374564 | PASS | OK |

Discharge angle: flux-weighted direction from straight down (up for up-pumping) of the flow leaving the lower impeller, W/2 + 1 mm below (above) its centre. For the 17/47 mm cases compare it with the two steady states found on 2026-12-04 in the 2026-11 study (low 30–45°, high 60–73°).

![N_p](figures/v3_np.png)

## 3. Mixing (frozen steady flow, baseline heights, down-pumping)

Passive tracer (C = 1 in a 4 mm sphere 3 mm below the surface at r = 25.0 mm, azimuth 315°) on the frozen flow of each steady case (`scripts/mixing_v3.py`; D = ν/700 + ν_t/Sc_t, Sc_t 0.7 and 0.9; 15 s). **t_m (paper criterion)** = the time after which ≥ 95 % of the liquid volume stays within ±5 % of the final concentration (the paper's pixel criterion applied to cell volumes). Also the whole-volume CoV ≤ 5 % time and the usual probes. N = 7.35 rev/s. Paper (Fig. 5, baffled, down-pumping, 250 mL, surface addition): N t_m **37.8** without internals, **57.6** with pH probe and sparger line.

| case | pH probe | Sc_t | **N t_m (95 % vol.)** | paper | error | N θ₉₅ (CoV) | θ₉₅ floor DO (s) | θ₉₅ between impellers (s) | θ₉₅ surface wall (s) | mass drift |
|---|---|---|---|---|---|---|---|---|---|---|
| segment_noprobe_z23.8_down | no | 0.7 | **41.6** | 37.8 | 10 % | 34.4 | 4.10 | 2.72 | 3.66 | +0.00 % |
| segment_noprobe_z23.8_down | no | 0.9 | **44.5** | 37.8 | 18 % | 36.2 | 4.62 | 2.94 | 4.08 | +0.00 % |
| ellipse_noprobe_z23.8_down | no | 0.7 | **46.0** | 37.8 | 22 % | 38.2 | 4.66 | 3.04 | 3.54 | +0.00 % |
| ellipse_noprobe_z23.8_down | no | 0.9 | **48.8** | 37.8 | 29 % | 40.3 | 5.12 | 3.20 | 3.36 | +0.00 % |
| ellipse_probe_z23.8_down | yes | 0.7 | **48.2** | 57.6 | -16 % | 40.4 | 4.30 | 4.10 | 4.16 | +0.00 % |
| ellipse_probe_z23.8_down | yes | 0.9 | **50.0** | 57.6 | -13 % | 41.7 | 4.66 | 4.30 | 4.68 | +0.00 % |
| segment_probe_z23.8_down | yes | 0.7 | **42.0** | 57.6 | -27 % | 34.5 | 4.08 | 3.36 | 4.22 | +0.00 % |
| segment_probe_z23.8_down | yes | 0.9 | **45.1** | 57.6 | -22 % | 36.8 | 4.46 | 3.46 | 4.38 | +0.00 % |

Frozen steady flow, not time-accurate: in the 2026-11 study the frozen-flow θ₉₅ (3.6 s) was 2.4× shorter than the AMI run's (8.6 s) for the same geometry, so these numbers are expected to be low (a lower bound, not a prediction).

## 4. Maps: local θ₉₅ on the vertical plane through the pH probe (135°) and the feed (315°)

![plane maps](figures/v3_plane_theta95.png)

Local θ₉₅ = the last time the cell's concentration is outside ±5 % of the final value (sampled every 0.05 s). Compare qualitatively with the paper's Figs. 7 and 10 (slow upper region at 200 and 250 mL; slower near the probe and walls with internals).

| case | median local N θ₉₅, upper third | median, lower third | 95th percentile | not mixed at 15 s |
|---|---|---|---|---|
| segment_noprobe_z23.8_down | 32.7 | 28.3 | 39.0 | 0.0 % |
| ellipse_noprobe_z23.8_down | 34.2 | 32.3 | 43.7 | 0.0 % |
| ellipse_probe_z23.8_down | 39.0 | 33.8 | 46.7 | 0.0 % |
| segment_probe_z23.8_down | 30.5 | 29.0 | 39.0 | 0.0 % |

