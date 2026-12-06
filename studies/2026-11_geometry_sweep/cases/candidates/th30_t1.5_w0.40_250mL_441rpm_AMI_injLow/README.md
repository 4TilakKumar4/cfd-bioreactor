# th30_t1.5_w0.40_250mL_441rpm_AMI_injLow

- **Purpose:** injection-position test (user plan of 2026-12-03, item 3; started 2026-12-04 on the user's word): does a tracer
  injected low, near the lower impeller, mix faster or slower than the surface injection of the same AMI run, and how do both
  compare with 4.4 s?
- **Geometry, models, mesh:** identical to `th30_t1.5_w0.40_250mL_441rpm_AMI` (copied; that case is not changed): elephant-ear
  blades θ 30°, t 1.5 mm, w/D 0.40; impellers 24/54 mm; 250 mL; 441 rpm; pimpleFoam with a rotating mesh (AMI); k-ε; 37 °C water.
- **Start:** the settled flow at t = 16.5865 s of the original run (the same instant the surface tracer was injected). Only that
  time folder was copied; the old tracer monitors were left out.
- **Changed from the original:** only the tracer slug's position. Same slug (C = 1 in a 4 mm sphere), now centred at
  r = 8 mm, azimuth 225° (opposite the sparge tube at 45°), z = 16.873 mm = 2 mm below the lower impeller's lowest blade point
  (18.873 mm). Same probes, Sc_t 0.7 and 0.9, same stop rule (all probes and the volume CoV within 5 % for 2 s, at least 6 s);
  cap 12 s after the injection (the surface run's was 10 s).
- **Run:** `scripts/chain_inject_20261204.sh` (`ami_v2.py inject CASE --tracer-cap 12 --inj-origin -0.0056569 -0.0056569 0.016873`,
  then `ami_v2.py analyse`, then `scripts/inject_report_20261204.py` -> `results/injection_position_20261204.md`).
