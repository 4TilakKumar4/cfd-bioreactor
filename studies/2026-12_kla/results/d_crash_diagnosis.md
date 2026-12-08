# D (AMI, 200 mL, 300 rpm, mesh 1.41): crash diagnosis and proposed fix

Written 2026-12-06 by Claude from the case's logs (user request: diagnose, propose, do not use a fix attempt until F is done).
Case `cases/ami/segment_probe_z23.8_300rpm_AMI` (segment, probe, heights 23.8/53.8 mm, from the steady case
`cases/sweep200/segment_probe_z23.8_300rpm`). **No fix attempt used (0 of 2).**

## What happened

| item | value | source |
|---|---|---|
| start / crash | 04:14:33 / ~04:19, rank 0 exited with signal 4 (floating-point trap, `sigFpe`) inside the GAMG pressure solve | `log.pimpleFoam` |
| time step | **fixed** dt = 5.556e-4 s (1° of rotation per step at 300 rpm), `adjustTimeStep no` | `system/controlDict` (set by `scripts/build_ami_v3.py`) |
| solver controls | PIMPLE, 2 outer correctors, 1 pressure corrector, 1 non-orthogonal corrector, correctPhi; Euler; div(phi,U) linearUpwind | `system/fvSolution`, `fvSchemes` |
| max Courant number | **4.5–4.6 from step 2 onward** (mean 0.108) | `log.pimpleFoam` |
| blow-up | stable-looking for ~16 steps, then the U initial residual grows each step (0.00065 at t = 0.005 s, 0.0030 at 0.010 s, 0.031 at 0.0133 s, 0.53 at 0.0144 s); max Co 10.9 -> 39 -> 654 -> 18 000 -> 1e41 in steps 24–29; crash at t = 0.0167 s (step 30) | `log.pimpleFoam` |
| k, ε | 'bounding k / epsilon, min 0' already at the start (cells with k = 0 or ε = 0 in the mapped initial fields); ε goes negative at the blow-up | `log.pimpleFoam` (12 bounding lines) |
| mesh | 800 706 cells, max non-orthogonality 61.5, max skewness 3.85, max aspect ratio 8.2 (all OK) | `log.checkMesh` |
| AMI weights | sum of weights 1.000 on average, max 1.042 (lower) and 1.027 (upper); no AMI warnings | `log.pimpleFoam` |

## Where the Courant number is highest

The crash time was not written (`writeInterval 2 s`), so the cells that blew up cannot be read directly. Instead I
estimated the per-cell Courant number from the initial fields: Co ≈ |U − ω × r| dt / V^⅓, using the relative velocity in
the rotor zones. This is a light post-processing step on a scratch copy, not a run of D. The estimate is lower than the
solver's face-flux Courant number (max 1.95 vs 4.5), but it shows where the high values are:

- **All 3 045 cells with estimated Co > 1 are inside the two rotor zones; none are in the stator.**
- **None of the 500 highest are near the probe** (none within 5 mm of its axis).
- **They sit at the blade tips:** r = 11–13 mm, z = 28.7–29.2 mm (lower blades) and 58.5–59.8 mm (upper blades). These are
  the finest cells in the mesh (0.13–0.17 mm; the finest rotor cell is 0.105 mm).
- **The AMI interfaces are close but not the cause:** 197 of the 500 highest are within 1.5 mm of an interface, because the
  blade tips sit 1.2–2.5 mm below the top faces of the rotor zones (z 31.0 and 61.0 mm). The AMI weights are clean.

Comparison: the earlier AMI runs that ran stably at a fixed 1° per step had a max Co of about 2.4.
- `cases/rung3f_ambrBladesAMI`: Co max 2.35.
- The 2026-11 AMI candidate case: Co max 2.46 (dt 3.78e-4 s, also 1° per step at 441 rpm).

Mesh 1.41 is finer at the blade edges (background scale 1.41: cells about 1/1.41 the size of mesh 1.0), and the same 1° per step gives about twice the Courant number of those runs.

## Diagnosis

The time step is too large for mesh 1.41. A fixed 1° per step gives a max Courant number of 4.5 at the blade tips, and
PIMPLE with 2 outer correctors does not stay stable there. Errors grow at the blade tips over about 20 steps until the
pressure solve fails. The probe is not involved. The AMI interfaces are not the cause: their weights are clean, and they
are only near the high-Co cells because the blade tips are close to the rotor-zone faces. The zero k/ε cells in the initial
fields are a secondary weakness: they don't cause the blow-up, but they are where ε first goes negative.

## Proposed fix (attempt 1, after F)

1. **Halve the fixed time step to 0.5° per step** (dt = 2.778e-4 s, 720 steps per revolution) in `build_ami_v3.py`, made a
   parameter (`--deg-per-step 0.5`). Expected max Co is about 2.3, the level of the two stable AMI runs above. The fixed
   step stays (the torque windows are counted in revolutions). Numerical-robustness change only: no model, fluid or
   threshold change.
2. In the same rebuild, **floor the mapped k and ε** at small positive values (k ≥ 1e-8 m²/s², ε ≥ 1e-8 m²/s³) so there are
   no zero cells at the start. It is part of the same robustness fix and doesn't affect converged results.

**Cost:** twice as many steps per simulated second. The plan's estimate for D at 1° per step was 5–10 h to settle (cap
12 s). At 0.5° per step that becomes about 10–20 h on 4 ranks, so it needs a short timing run first (about 0.05 s, roughly
15 min) and your go-ahead (> 30 min rule). It cannot run alongside F (both use 4 ranks).

Alternative if that is too slow: adjustable dt with maxCo 2 (the solver chooses the step). It is about as expensive, and
the torque windows would then need resampling by angle.

## Driver bugs found along the way (script fixes, no attempt counted)

- `ami_v3.py settle` reported "pimpleFoam rc 132; settled False" but exited normally. The analysis then crashed
  (`KeyError: 'window'`, `ami_v3.py:344`) and the status snapshot stayed "running". That is why the watchdog sent "Runner
  silent: D" at 04:45 (three times: the duplicate-watchdog bug, now fixed). To fix before D runs again: a solver rc ≠ 0
  marks the case FAILED, sets the status snapshot to "failed" and skips the analysis.
