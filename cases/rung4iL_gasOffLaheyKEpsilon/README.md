# Rung 4iL: gas-off check with LaheyKEpsilon for water (test case, PROVISIONAL)

**Purpose.** Checks that LaheyKEpsilon (standard k-epsilon for the liquid plus a bubble-induced source) behaves like standard
k-epsilon (test B, `../rung4iB_gasOffKEpsilon`) when there is no gas, as it should. User request 2026-12-03 (plan item 5).
Compared with test B and rung 3t over 0-1.0 s: torque, nu_t and k against the start, and the merging index M
(`scripts/post/lahey_check.py` -> `results/twophase_lahey_check.md`).

**Geometry.** As test B (rung 3 L1 cells, 169,576; staircase MRF zones; 300 rpm; `constant/polyMesh` copied).

**Models.** As test B (reactingTwoPhaseEulerFoam, sparger closed, no gas, laminar Stokes air, same schemes, solution
settings, maxCo, monitors and start: rung 3 L1 mapped by `scripts/map_rung3_fields.py`), except the water turbulence model.

**What changed from test B.**
- `constant/turbulenceProperties.water`: RASModel LaheyKEpsilon (was kEpsilon), default coefficients
  (alphaInversion 0.3, Cp 0.25, C3 -0.35, Cmub 0.6).
- `system/controlDict`: endTime 1.0 s (test B ran to 2.8 s).
- `Allrun`: `export FOAM_SIGFPE=false`. LaheyKEpsilon divides the gas phase's epsilon by its k; with laminar air k = 0, so
  this is 0/0 and the floating-point trap stops the run at the first step (tested). The term is multiplied by
  max(0.3 - alpha.water, 0) = 0 without gas, and min(NaN, 1/deltaT) returns 1/deltaT, so it evaluates to exactly 0. With
  trapping off the test ran 36 steps with no NaN. Keeping laminar air (as asked) requires this; a RAS air model would
  be a model change.

Run: `openfoam ./Allrun` (from zsh). Test B and every other case are unchanged.
