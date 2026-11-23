# Rung 4iB: gas-off control with standard k-epsilon for water (isolation test, PROVISIONAL)

**Purpose.** Tests whether mixtureKEpsilon causes the torque rise and nu_t growth of the gas-off control (`../rung4c_gasOff`)
and of rung 4. If this run tracks rung 3t staircase, mixtureKEpsilon is the cause; if it still rises, the cause is in
the two-phase solver's treatment of the liquid (or settings shared with the control). Report: `results/twophase_isolation.md`.

**Geometry.** As the gas-off control (rung 3 L1 cells, 169,576; staircase MRF zones, 300 rpm; `constant/polyMesh` copied).

**Models.** As the gas-off control (reactingTwoPhaseEulerFoam, basicTwoPhaseSystem, sparger closed, no gas, degassing top,
same schemes, solution settings, maxCo 0.5, monitors and start: rung 3 L1 mapped by `scripts/map_rung3_fields.py`), except
the turbulence model.

**What changed from the gas-off control (`rung4c_gasOff`).**
- `constant/turbulenceProperties.water`: RAS kEpsilon (was mixtureKEpsilon).
- `constant/turbulenceProperties.air`: laminar, Stokes (was RAS mixtureKEpsilon). The pairing (liquid kEpsilon, gas laminar)
  is the one in the v2606 tutorial `multiphase/reactingTwoPhaseEulerFoam/RAS/wallBoiling1D`; v2606's phase-compressible
  models are kEpsilon, kOmegaSST, LaheyKEpsilon, continuousGasKEpsilon, mixtureKEpsilon, phasePressure.
- endTime 1.0 s (was 2.8 s). Continue to 2.8 s only on the user's word.
Built by `scripts/build_twophase_isolation.py`.

Run: `openfoam ./Allrun` (from zsh). Stop: `bash scripts/stop_rung4.sh cases/rung4iB_gasOffKEpsilon` (repo root).
