# Rung 2b: bladeless tank, MRF zones at ω = 0 (null test), single phase

Written 2026-11-20 from the saved fields of `cases/rung2b_omega0`, iteration 6000, using `scripts/post/energy_split.py` and `scripts/post/foamio.py`. Nothing here is validated.

## Purpose

Rung 2 (bladeless, MRF zones at 300 rpm) dissipates P_ε = 9.6 mW with no blades, energy that can only come from the zones. Rung 2b is the same case with the zones switched to ω = 0. It checks that the tank, mesh, wall treatment and solver set-up produce no flow and no dissipation of their own. Any energy in rung 2 is then due to the rotating zones.

## Set-up

What differs from `cases/rung2_ambrBladeless1p`:
- `constant/MRFProperties`: ω = 0 in both zones. They stay `active yes`, with the same cellZones (`rotatingZoneLower`, `rotatingZoneUpper`, staircase `cylinderToCell`) and `nonRotatingPatches (walls)`.
- It ran in parallel on 5 ranks (`Allrun.parallel`, `system/decomposeParDict`); rung 2 ran serially.

Everything else is identical: the same 72,192-cell mesh (with the closed sparge-outlet plate), schemes, solvers, `0.orig` (U = 0, k = 6e-4 m²/s², ε = 1.3e-3 m²/s³, ν_t = 0) and 6000 iterations of steady `simpleFoam` with standard k–ε. Wall time was 2.0 min (`log.simpleFoam`).

## Results at iteration 6000

| quantity | rung 2b (ω = 0) | rung 2 (300 rpm) | source |
|---|---|---|---|
| tank volume | 199.86 mL | 199.86 mL | `6000/V` |
| mean \|U\|, max \|U\| | 0, 0 (exactly) | 0.0136, 0.229 m/s | `energy_split.py` |
| volume-mean k | 3.3e-12 m²/s² (initial value 6e-4) | | `6000/k` |
| volume-mean ε | 3.0e-15 m²/s³ (initial value 1.3e-3) | 0.0480 m²/s³ | `6000/epsilon` |
| volume-mean ν_t | 3.3e-10 m²/s (3.3e-4 ν) | | `6000/nut` |
| **P_ε = ρ Σ ε V** | **6.0e-13 mW** | **9.59 mW** | `energy_split.py` |
| P_ε share in the MRF zones (volume share 12.8 %) | 13.0 % | 27.4 % | `energy_split.py` |

At the last iteration the U and p residuals are exactly 0 (no flow to solve for). k and ε are still decaying: their initial residuals are 0.022 and 0.0063 (`log.simpleFoam`).

## Reading

- **With ω = 0 the liquid stays exactly at rest.** The initial turbulence decays by 8 orders of magnitude in k, and P_ε falls to 6e-13 mW. The tank, the walls, the closed sparge plate and the solver set-up create no flow or dissipation of their own.
- **So rung 2's 9.6 mW comes from the rotating zones.** Rung 3e then showed it comes from the zones' staircase boundary: snapped cylindrical zones at 300 rpm give 8.0e-5 mW (`results/rung3e_report.md`). The rung 2s control (rung 2 without the sparge plate, run tonight) checks the plate separately (`results/controls_20261120.md`).
- With nothing rotating, P_ε shares just follow the volume shares (zones 13.0 % against 12.8 %, wall cells 13.6 % against 13.6 %). This is a check of the split, not a result.
