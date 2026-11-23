# th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI

- **Purpose:** time-dependent test of the steady result for the best candidate (user 2026-11-21): time-accurate N_p, and
  the mixing time from a tracer injected into the settled transient flow. Compared with the steady (MRF) N_p, the
  frozen-flow θ₉₅, 1.34 and 4.4 s.
- **Geometry:** identical to `th30_t1.5_w0.40_250mL_441rpm_z17_47` (same mesh and cells): elephant-ear blades θ 30.0°, t 1.5 mm,
  w/D 0.4; corrected hardware (shaft, hubs, boss, sparge tube); free surface H 84.441 mm for 250 mL.
- **Models:** pimpleFoam with a rotating mesh (AMI on the snapped cylindrical rotor interfaces, r 16 mm, as rung 3f); standard
  k–ε, wall functions; 37 °C water; 441 rpm; fixed dt 0.0003779 s (1° per step).
- **Changed from the steady case:** MRF → rotating mesh (cyclicAMI); simpleFoam → pimpleFoam; blades and hubs
  movingWallVelocity; initial flow = the steady case's iteration 3000.
- **Run:** `openfoam ./Allrun.pre`, then `python3 scripts/ami_v2.py` phases (test / settle / inject / analyse).
