# rung3e_plate status

## Log
- 2026-11-20 14:42 case built and meshed (see README.md); solve queued after the rung 3f extension (driver scripts/night_rung3_20261120c.sh).
- 2026-11-20 16:10 not run: the night sequence was stopped by the user before it reached this case (mesh is ready).
- 2026-11-20 16:20 run started (prerequisite of the geometry sweep, studies/2026-11_geometry_sweep/scripts/run_plate_controls.sh)
- 2026-11-20 16:39 run finished (Time = 3000)
- 2026-11-20 16:42 result: N_p lower 0.7705 / upper 0.7907 / total 1.5611 vs rung 3e 0.7702 / 0.7907 / 1.5609; P_eps/P_shaft 0.759 (same): the plate is none of the lower impeller's -8.8 % (all zone-boundary shape). Caveat: plate 0.25 mm higher than rung 3's. Ladder rows added.
