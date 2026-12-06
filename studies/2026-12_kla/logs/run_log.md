# Run log: studies/2026-12_kla (drivers and ntfy messages append here)
2026-12-04 18:11:54  chain v3: waiting for the injection test (studies/2026-11_geometry_sweep/logs/chain_inject_20261204.pid) and any running solver
2026-12-04 18:26:35  ntfy low: [kla] Test: new notification format | N_p 2.05 vs paper 2.12 (−3 %)
2026-12-04 18:26:35  ntfy urgent: [kla] Runner crashed: TEST | The driver (pid 999999) is gone but the status still says running. Last update 2026-12-04 18:26:35; done 1/3; was running: x.
2026-12-04 18:37:54  chain v3: starting scripts/run_v3_checks.py
2026-12-04 18:37:54  v3 checks: start: 12 steady cases + 4 tracers, 4 jobs at a time
2026-12-04 18:37:54  ntfy default: [kla] Batch started: v3 checks (12 cases + 4 mixing) | 12 steady cases (about 1 h each, 4 at a time), then 4 frozen-flow tracers (about 45 min).
2026-12-04 18:40:15  v3 checks: segment_noprobe_z23.8_down: final H = 84.739 mm, liquid 249.9864 mL (-0.005 %) (rc 0)
2026-12-04 18:40:16  v3 checks: ellipse_noprobe_z23.8_down: final H = 84.686 mm, liquid 249.9875 mL (-0.005 %) (rc 0)
2026-12-04 18:40:24  v3 checks: ellipse_probe_z23.8_down: final H = 84.974 mm, liquid 249.9825 mL (-0.007 %) (rc 0)
2026-12-04 18:40:25  v3 checks: segment_noprobe_z23.8_down: mesh PASS  (343546 cells)
2026-12-04 18:40:25  v3 checks: segment_noprobe_z23.8_down: solving (3000 iterations)
2026-12-04 18:40:25  v3 checks: segment_probe_z23.8_down: final H = 85.027 mm, liquid 249.9809 mL (-0.008 %) (rc 0)
2026-12-04 18:40:26  v3 checks: ellipse_noprobe_z23.8_down: mesh PASS  (336498 cells)
2026-12-04 18:40:26  v3 checks: ellipse_noprobe_z23.8_down: solving (3000 iterations)
2026-12-04 18:40:39  v3 checks: ellipse_probe_z23.8_down: mesh PASS  (367076 cells)
2026-12-04 18:40:39  v3 checks: ellipse_probe_z23.8_down: solving (3000 iterations)
2026-12-04 18:40:40  v3 checks: segment_probe_z23.8_down: mesh PASS  (373182 cells)
2026-12-04 18:40:40  v3 checks: segment_probe_z23.8_down: solving (3000 iterations)
2026-12-04 18:41:25  ntfy low: [kla] Started: segment_noprobe_z23.8_down | run started (simpleFoam)
2026-12-04 18:41:26  ntfy low: [kla] Started: ellipse_noprobe_z23.8_down | run started (simpleFoam)
2026-12-04 18:41:39  ntfy low: [kla] Started: ellipse_probe_z23.8_down | run started (simpleFoam)
2026-12-04 18:41:40  ntfy low: [kla] Started: segment_probe_z23.8_down | run started (simpleFoam)
2026-12-04 18:42:20  night queue: started; waiting for the 4 baseline cases of A for the power gate
2026-12-04 18:49:21  twophase_v3: built ellipse_probe_2p: sparger 49 faces, A 4.509 mm2, U.air in 0.0739 m/s along [-0.5, -0.5, -0.707], start from cases/_buildtest/ellipse_probe/10  
2026-12-04 18:49:51  twophase_v3: built ellipse_probe_2p: sparger 49 faces, A 4.509 mm2, U.air in 0.1045 m/s along [-0.5, -0.5, -0.707], start from cases/_buildtest/ellipse_probe/10  
2026-12-04 19:02:17  twophase_v3: the two 'built ellipse_probe_2p' lines above were build tests on cases/_buildtest (not step F)  
2026-12-04 19:19:50  v3 checks: segment_noprobe_z23.8_down: OK, N_p 1.677 (lower 0.959, upper 0.718), P_eps/P_shaft 0.64, discharge lower 60 deg, 0.70 h
2026-12-04 19:19:50  ntfy low: [kla] Case done (1/16): segment, no probe, 23.8/53.8 mm, down | N_p 1.68 vs paper 1.58 (+6 %)
2026-12-04 19:20:20  v3 checks: ellipse_noprobe_z23.8_down: OK, N_p 1.414 (lower 0.789, upper 0.625), P_eps/P_shaft 0.66, discharge lower 58 deg, 0.71 h
2026-12-04 19:20:20  ntfy low: [kla] Case done (2/16): ellipse, no probe, 23.8/53.8 mm, down | N_p 1.41 vs paper 1.58 (-10 %)
2026-12-04 19:20:46  ntfy low: [kla] Solver finished: ellipse_noprobe_z23.8_down | finished: N_p total 1.414, P_eps/P_shaft 0.66, checks OK
2026-12-04 19:20:46  ntfy low: [kla] Solver finished: segment_noprobe_z23.8_down | finished: N_p total 1.677, P_eps/P_shaft 0.64, checks OK
2026-12-04 19:22:07  v3 checks: ellipse_noprobe_z23.8_up: final H = 84.686 mm, liquid 249.9875 mL (-0.005 %) (rc 0)
2026-12-04 19:22:16  v3 checks: ellipse_noprobe_z23.8_up: mesh PASS  (336498 cells)
2026-12-04 19:22:16  v3 checks: ellipse_noprobe_z23.8_up: solving (3000 iterations)
2026-12-04 19:22:45  v3 checks: ellipse_probe_z23.8_up: final H = 84.974 mm, liquid 249.9825 mL (-0.007 %) (rc 0)
2026-12-04 19:22:57  v3 checks: ellipse_probe_z23.8_up: mesh PASS  (367076 cells)
2026-12-04 19:22:57  v3 checks: ellipse_probe_z23.8_up: solving (3000 iterations)
2026-12-04 19:23:16  ntfy low: [kla] Started: ellipse_noprobe_z23.8_up | run started (simpleFoam)
2026-12-04 19:23:58  ntfy low: [kla] Started: ellipse_probe_z23.8_up | run started (simpleFoam)
2026-12-04 19:24:06  v3 checks: ellipse_probe_z23.8_down: OK, N_p 1.434 (lower 0.800, upper 0.634), P_eps/P_shaft 0.66, discharge lower 58 deg, 0.77 h
2026-12-04 19:24:06  ntfy low: [kla] Case done (3/16): ellipse, probe, 23.8/53.8 mm, down | N_p 1.43 vs paper 2.12 (-32 %)
2026-12-04 19:24:57  ntfy low: [kla] Solver finished: ellipse_probe_z23.8_down | finished: N_p total 1.434, P_eps/P_shaft 0.66, checks OK
2026-12-04 19:24:57  ntfy low: [kla] Solver finished: segment_probe_z23.8_down | finished at t = 3000 s; no results file (expected for this case)
2026-12-04 19:25:02  v3 checks: segment_probe_z23.8_down: OK, N_p 1.686 (lower 0.961, upper 0.725), P_eps/P_shaft 0.64, discharge lower 60 deg, 0.79 h
2026-12-04 19:25:02  ntfy low: [kla] Case done (4/16): segment, probe, 23.8/53.8 mm, down | N_p 1.69 vs paper 2.12 (-20 %)
2026-12-04 19:25:20  ntfy high: [kla] Step B power gate: STOP C, D, F (segment) | ellipse: no probe 1.41 (-10 %), probe 1.43 (-32 %)
2026-12-04 19:25:20  night queue: gate: STOP C, D, F: no outline within 20 % (or no trusted results); only E runs -> segment
2026-12-04 19:25:20  night queue: E started (pid 31340, outline segment)
2026-12-04 19:25:20  night queue: gate stopped C, D, F; only E runs
2026-12-04 19:25:20  ntfy default: [kla] E: started | mesh study (coarse / medium / fine), enlarged zones, k-omega SST; outline segment; one serial job at a time (nice 10), paused if it slows the main jobs by > 15 %. About 8-10 h.
2026-12-04 19:26:27  v3 checks: segment_noprobe_z23.8_up: final H = 84.739 mm, liquid 249.9864 mL (-0.005 %) (rc 0)
2026-12-04 19:26:38  v3 checks: segment_noprobe_z23.8_up: mesh PASS  (343546 cells)
2026-12-04 19:26:38  v3 checks: segment_noprobe_z23.8_up: solving (3000 iterations)
2026-12-04 19:27:13  E uncertainty: mesh_coarse: solving (nice 10, governed)
2026-12-04 19:27:38  ntfy low: [kla] Started: segment_noprobe_z23.8_up | run started (simpleFoam)
2026-12-04 19:27:40  v3 checks: segment_probe_z23.8_up: final H = 85.027 mm, liquid 249.9809 mL (-0.008 %) (rc 0)
2026-12-04 19:27:53  v3 checks: segment_probe_z23.8_up: mesh PASS  (373182 cells)
2026-12-04 19:27:53  v3 checks: segment_probe_z23.8_up: solving (3000 iterations)
2026-12-04 19:28:13  ntfy low: [kla] Started: mesh_coarse | run started (simpleFoam)
2026-12-04 19:28:53  ntfy low: [kla] Started: segment_probe_z23.8_up | run started (simpleFoam)
2026-12-04 19:57:38  ntfy low: [kla] E: mesh_coarse done | N_p 1.779 (lower 1.000, upper 0.780); OK; 209557 cells; 0.5 h (0.1 h paused by the governor)
2026-12-04 19:57:38  E uncertainty: mesh_coarse: OK, N_p 1.7794, 209557 cells, 0.50 h
2026-12-04 19:58:28  ntfy low: [kla] Solver finished: mesh_coarse | finished: N_p total 1.779, P_eps/P_shaft 0.55, checks OK
2026-12-04 20:00:34  E uncertainty: zones: solving (nice 10, governed)
2026-12-04 20:01:34  ntfy low: [kla] Started: zones | run started (simpleFoam)
2026-12-04 20:02:33  ntfy low: [kla] Solver finished: ellipse_noprobe_z23.8_up | finished at t = 3000 s; no results file (expected for this case)
2026-12-04 20:02:36  v3 checks: ellipse_noprobe_z23.8_up: not converged at 3000 (not converged: torque_lower 1.06 %, torque_upper 0.77 %); fix attempt 1: restart to 6000
2026-12-04 20:02:36  ntfy default: [kla] Restart (fix 1): ellipse, no probe, 23.8/53.8 mm, up | Not converged at 3000 iterations: not converged: torque_lower 1.06 %, torque_upper 0.77 %.
2026-12-04 20:07:46  v3 checks: ellipse_probe_z23.8_up: not converged at 3000 (not converged: torque_upper 1.52 %, mean_magU 0.58 %, mean_eps 1.04 %); fix attempt 1: restart to 6000
2026-12-04 20:07:46  ntfy default: [kla] Restart (fix 1): ellipse, probe, 23.8/53.8 mm, up | Not converged at 3000 iterations: not converged: torque_upper 1.52 %, mean_magU 0.58 %, mean_eps 1.04 %.
2026-12-04 20:08:52  v3 checks: segment_noprobe_z23.8_up: not converged at 3000 (not converged: torque_lower 1.27 %, mean_eps 0.59 %); fix attempt 1: restart to 6000
2026-12-04 20:08:52  ntfy default: [kla] Restart (fix 1): segment, no probe, 23.8/53.8 mm, up | Not converged at 3000 iterations: not converged: torque_lower 1.27 %, mean_eps 0.59 %.
2026-12-04 20:08:55  ntfy low: [kla] Solver finished: segment_noprobe_z23.8_up | finished: N_p total 1.680, P_eps/P_shaft 0.64, checks FAILED-CHECKS
2026-12-04 20:14:51  v3 checks: segment_probe_z23.8_up: not converged at 3000 (not converged: torque_lower 1.40 %); fix attempt 1: restart to 6000
2026-12-04 20:14:51  ntfy default: [kla] Restart (fix 1): segment, probe, 23.8/53.8 mm, up | Not converged at 3000 iterations: not converged: torque_lower 1.40 %.
2026-12-04 20:43:43  v3 checks: ellipse_noprobe_z23.8_up: FAILED-CHECKS, N_p 1.418 (lower 0.652, upper 0.766), P_eps/P_shaft 0.67, discharge lower 3 deg, 1.40 h
2026-12-04 20:43:43  ntfy high: [kla] Case FAILED (5/16): ellipse, no probe, 23.8/53.8 mm, up | N_p 1.42 vs paper 1.34 (+6 %)
2026-12-04 20:46:07  v3 checks: ellipse_noprobe_z17_down: final H = 84.701 mm, liquid 249.9872 mL (-0.005 %) (rc 0)
2026-12-04 20:46:17  v3 checks: ellipse_noprobe_z17_down: mesh PASS  (341360 cells)
2026-12-04 20:46:17  v3 checks: ellipse_noprobe_z17_down: solving (3000 iterations)
2026-12-04 20:47:18  ntfy low: [kla] Started: ellipse_noprobe_z17_down | run started (simpleFoam)
2026-12-04 20:49:27  ntfy low: [kla] E: zones done | N_p 1.810 (lower 1.030, upper 0.780); OK; 368302 cells; 0.8 h (0.1 h paused by the governor)
2026-12-04 20:49:28  E uncertainty: zones: OK, N_p 1.8096, 368302 cells, 0.81 h
2026-12-04 20:49:53  ntfy low: [kla] Solver finished: zones | finished: N_p total 1.810, P_eps/P_shaft 0.63, checks OK
2026-12-04 20:51:01  v3 checks: segment_noprobe_z23.8_up: OK, N_p 1.682 (lower 0.745, upper 0.938), P_eps/P_shaft 0.64, discharge lower 4 deg, 1.45 h
2026-12-04 20:51:01  ntfy low: [kla] Case done (6/16): segment, no probe, 23.8/53.8 mm, up | N_p 1.68 vs paper 1.34 (+26 %)
2026-12-04 20:52:22  E uncertainty: mesh_medium: solving (nice 10, governed)
2026-12-04 20:52:59  v3 checks: ellipse_probe_z23.8_up: FAILED-CHECKS, N_p 1.455 (lower 0.687, upper 0.768), P_eps/P_shaft 0.64, discharge lower 5 deg, 1.54 h
2026-12-04 20:52:59  ntfy high: [kla] Case FAILED (7/16): ellipse, probe, 23.8/53.8 mm, up | N_p 1.46 vs paper 1.90 (-23 %)
2026-12-04 20:53:22  ntfy low: [kla] Started: mesh_medium | run started (simpleFoam)
2026-12-04 20:53:24  ntfy low: [kla] Solver finished: ellipse_probe_z23.8_up | finished: N_p total 1.455, P_eps/P_shaft 0.64, checks FAILED-CHECKS
2026-12-04 20:53:48  v3 checks: ellipse_probe_z17_down: final H = 84.989 mm, liquid 249.9821 mL (-0.007 %) (rc 0)
2026-12-04 20:54:02  v3 checks: ellipse_probe_z17_down: mesh PASS  (367613 cells)
2026-12-04 20:54:02  v3 checks: ellipse_probe_z17_down: solving (3000 iterations)
2026-12-04 20:55:02  ntfy low: [kla] Started: ellipse_probe_z17_down | run started (simpleFoam)
2026-12-04 20:55:38  v3 checks: segment_noprobe_z17_down: final H = 84.754 mm, liquid 249.9866 mL (-0.005 %) (rc 0)
2026-12-04 20:55:49  v3 checks: segment_noprobe_z17_down: mesh WARN 24 skewed faces (343062 cells)
2026-12-04 20:55:49  v3 checks: segment_noprobe_z17_down: solving (3000 iterations)
2026-12-04 20:56:49  ntfy low: [kla] Started: segment_noprobe_z17_down | run started (simpleFoam)
2026-12-04 21:01:14  v3 checks: segment_probe_z23.8_up: FAILED-CHECKS, N_p 1.726 (lower 0.759, upper 0.967), P_eps/P_shaft 0.64, discharge lower 12 deg, 1.60 h
2026-12-04 21:01:14  ntfy high: [kla] Case FAILED (8/16): segment, probe, 23.8/53.8 mm, up | N_p 1.73 vs paper 1.90 (-9 %)
2026-12-04 21:01:20  ntfy low: [kla] Solver finished: segment_probe_z23.8_up | finished: N_p total 1.726, P_eps/P_shaft 0.64, checks FAILED-CHECKS
2026-12-04 21:04:10  v3 checks: segment_probe_z17_down: final H = 85.042 mm, liquid 249.9803 mL (-0.008 %) (rc 0)
2026-12-04 21:04:25  v3 checks: segment_probe_z17_down: mesh PASS  (374564 cells)
2026-12-04 21:04:25  v3 checks: segment_probe_z17_down: solving (3000 iterations)
2026-12-04 21:05:25  ntfy low: [kla] Started: segment_probe_z17_down | run started (simpleFoam)
2026-12-04 21:25:35  ntfy low: [kla] Solver finished: ellipse_noprobe_z17_down | finished at t = 3000 s; no results file (expected for this case)
2026-12-04 21:25:38  v3 checks: ellipse_noprobe_z17_down: OK, N_p 1.227 (lower 0.577, upper 0.650), P_eps/P_shaft 0.68, discharge lower 33 deg, 0.70 h
2026-12-04 21:25:38  ntfy low: [kla] Case done (9/16): ellipse, no probe, 17/47 mm, down | N_p 1.23 vs paper 1.58 (-22 %)
2026-12-04 21:25:38  v3 checks: ellipse_noprobe_z23.8_down: frozen-flow tracer (feed r 25 mm, 3 mm below the surface; 15 s)
2026-12-04 21:26:39  ntfy low: [kla] Started: ellipse_noprobe_z23.8_down_tracer | run started (scalarTransportFoam)
2026-12-04 21:37:00  v3 checks: segment_noprobe_z17_down: OK-WARN, N_p 1.448 (lower 0.703, upper 0.745), P_eps/P_shaft 0.65, discharge lower 36 deg, 0.73 h
2026-12-04 21:37:00  ntfy low: [kla] Case done (10/16): segment, no probe, 17/47 mm, down | N_p 1.45 vs paper 1.58 (-8 %)
2026-12-04 21:37:01  v3 checks: ellipse_probe_z23.8_down: frozen-flow tracer (feed r 25 mm, 3 mm below the surface; 15 s)
2026-12-04 21:37:07  ntfy low: [kla] Solver finished: segment_noprobe_z17_down | finished: N_p total 1.448, P_eps/P_shaft 0.65, checks OK-WARN
2026-12-04 21:37:50  v3 checks: ellipse_probe_z17_down: OK, N_p 1.240 (lower 0.580, upper 0.660), P_eps/P_shaft 0.68, discharge lower 33 deg, 0.78 h
2026-12-04 21:37:50  ntfy low: [kla] Case done (11/16): ellipse, probe, 17/47 mm, down | N_p 1.24 vs paper 2.12 (-42 %)
2026-12-04 21:37:51  v3 checks: segment_noprobe_z23.8_down: frozen-flow tracer (feed r 25 mm, 3 mm below the surface; 15 s)
2026-12-04 21:38:01  ntfy low: [kla] Started: ellipse_probe_z23.8_down_tracer | run started (scalarTransportFoam)
2026-12-04 21:38:20  ntfy low: [kla] Solver finished: ellipse_probe_z17_down | finished: N_p total 1.240, P_eps/P_shaft 0.68, checks OK
2026-12-04 21:38:51  ntfy low: [kla] Started: segment_noprobe_z23.8_down_tracer | run started (scalarTransportFoam)
2026-12-04 21:42:04  ntfy low: [kla] E: mesh_medium done | N_p 1.788 (lower 1.031, upper 0.756); OK; 344712 cells; 0.8 h (0.1 h paused by the governor)
2026-12-04 21:42:04  E uncertainty: mesh_medium: OK, N_p 1.7877, 344712 cells, 0.82 h
2026-12-04 21:42:41  ntfy low: [kla] Solver finished: mesh_medium | finished: N_p total 1.788, P_eps/P_shaft 0.63, checks OK
2026-12-04 21:47:11  E uncertainty: mesh_fine: solving (nice 10, governed)
2026-12-04 21:48:12  ntfy low: [kla] Started: mesh_fine | run started (simpleFoam)
2026-12-04 21:50:05  v3 checks: segment_probe_z17_down: OK, N_p 1.463 (lower 0.703, upper 0.760), P_eps/P_shaft 0.65, discharge lower 34 deg, 0.81 h
2026-12-04 21:50:05  ntfy low: [kla] Case done (12/16): segment, probe, 17/47 mm, down | N_p 1.46 vs paper 2.12 (-31 %)
2026-12-04 21:50:06  v3 checks: segment_probe_z23.8_down: frozen-flow tracer (feed r 25 mm, 3 mm below the surface; 15 s)
2026-12-04 21:50:44  ntfy low: [kla] Solver finished: segment_probe_z17_down | finished: N_p total 1.463, P_eps/P_shaft 0.65, checks OK
2026-12-04 21:51:06  ntfy low: [kla] Started: segment_probe_z23.8_down_tracer | run started (scalarTransportFoam)
2026-12-04 22:29:50  v3 checks: ellipse_noprobe_z23.8_down tracer: N t_m (paper criterion) 46.0, N theta95 CoV 38.2 (Sc_t 0.7; paper 37.8)
2026-12-04 22:29:50  ntfy low: [kla] Mixing done: ellipse_noprobe | N·t_m 46.0 vs paper 37.8 (+22 %), frozen flow, Sc_t 0.7
2026-12-04 22:30:00  ntfy low: [kla] Solver finished: ellipse_noprobe_z23.8_down_tracer | finished at t = 15 s; no results file (expected for this case)
2026-12-04 22:42:14  v3 checks: segment_noprobe_z23.8_down tracer: N t_m (paper criterion) 41.6, N theta95 CoV 34.4 (Sc_t 0.7; paper 37.8)
2026-12-04 22:42:14  ntfy low: [kla] Mixing done: segment_noprobe | N·t_m 41.6 vs paper 37.8 (+10 %), frozen flow, Sc_t 0.7
2026-12-04 22:43:12  ntfy low: [kla] Solver finished: segment_noprobe_z23.8_down_tracer | finished at t = 15 s; no results file (expected for this case)
2026-12-04 22:45:55  v3 checks: ellipse_probe_z23.8_down tracer: N t_m (paper criterion) 48.2, N theta95 CoV 40.4 (Sc_t 0.7; paper 57.6)
2026-12-04 22:45:55  ntfy low: [kla] Mixing done: ellipse_probe | N·t_m 48.2 vs paper 57.6 (-16 %), frozen flow, Sc_t 0.7
2026-12-04 22:46:23  ntfy low: [kla] Solver finished: ellipse_probe_z23.8_down_tracer | finished at t = 15 s; no results file (expected for this case)
2026-12-04 22:58:12  v3 checks: segment_probe_z23.8_down tracer: N t_m (paper criterion) 42.0, N theta95 CoV 34.5 (Sc_t 0.7; paper 57.6)
2026-12-04 22:58:12  ntfy low: [kla] Mixing done: segment_probe | N·t_m 42.0 vs paper 57.6 (-27 %), frozen flow, Sc_t 0.7
2026-12-04 22:58:12  v3 checks: all done: ellipse_noprobe_z23.8_down OK; ellipse_probe_z23.8_down OK; segment_noprobe_z23.8_down OK; segment_probe_z23.8_down OK; ellipse_noprobe_z23.8_up FAILED-CHECKS; ellipse_probe_z23.8_up FAILED-CHECKS; segment_noprobe_z23.8_up OK; segment_probe_z23.8_up FAILED-CHECKS; ellipse_noprobe_z17_down OK; ellipse_probe_z17_down OK; segment_noprobe_z17_down OK-WARN; segment_probe_z17_down OK; ellipse_noprobe_z23.8_down_tracer OK; ellipse_probe_z23.8_down_tracer OK; segment_noprobe_z23.8_down_tracer OK; segment_probe_z23.8_down_tracer OK
2026-12-04 22:58:13  ntfy high: [kla] Batch finished: v3 checks (13 ok, 3 failed) | segment_noprobe_down: N_p 1.68, N·t_m 42
2026-12-04 22:58:13  chain v3: run_v3_checks.py ended (rc 0)
2026-12-04 22:58:27  ntfy low: [kla] Solver finished: segment_probe_z23.8_down_tracer | finished at t = 15 s; no results file (expected for this case)
2026-12-04 23:03:30  ntfy low: [kla] E: mesh_fine done | N_p 1.866 (lower 1.063, upper 0.802); OK; 576780 cells; 1.3 h (0.1 h paused by the governor)
2026-12-04 23:03:30  E uncertainty: mesh_fine: OK, N_p 1.8657, 576780 cells, 1.26 h
2026-12-04 23:03:30  E uncertainty: waiting for the medium mesh case cases/uncertainty/mesh_medium
2026-12-04 23:03:30  E uncertainty: sst: solving (nice 10, governed)
2026-12-04 23:03:34  ntfy low: [kla] Solver finished: mesh_fine | finished: N_p total 1.866, P_eps/P_shaft 0.70, checks OK
2026-12-04 23:04:30  ntfy low: [kla] Started: sst | run started (simpleFoam)
2026-12-04 23:41:46  ntfy low: [kla] Solver finished: sst | finished: N_p total 1.861, P_eps/P_shaft 0.36, checks FAILED-CHECKS
2026-12-05 00:20:03  ntfy low: [kla] E: sst done | N_p 1.856 (lower 1.064, upper 0.792); FAILED-CHECKS; 344712 cells; 1.3 h (0.0 h paused by the governor)
2026-12-05 00:20:03  E uncertainty: sst: FAILED-CHECKS, N_p 1.8557, 344712 cells, 1.27 h
2026-12-05 00:20:03  ntfy high: [kla] E: finished | GCI medium 0.1 %, p 12.58; zones +1.2 %, SST +3.8 % vs medium.
2026-12-05 00:20:03  E uncertainty: finished: /Users/saros/research/cfd-bioreactor/studies/2026-12_kla/results/uncertainty_v3.md
2026-12-05 00:20:03  ntfy high: [kla] Night queue: only E ran (gate stop) | see results/power_gate.md and results/uncertainty_v3.md
2026-12-05 08:00:00  ntfy default: [kla] 08:00 status: night queue | A: 12/12 steady, 4/4 mixing done
2026-12-05 12:49:12  E uncertainty: four-mesh study started (scales 0.71 / 1.0 reused / 1.41 / 2.0; 3 serial jobs at once); free disk 24.3 GB
2026-12-05 12:49:12  ntfy default: [kla] Four-mesh study started | segment, probe, 200 mL, 300 rpm; new meshes at scale 0.71, 1.41, 2.0 (1.0 = E's medium)
2026-12-05 12:50:29  E uncertainty: mesh4_s071: solving (nice 10, governed)
2026-12-05 12:51:29  ntfy low: [kla] Started: mesh4_s071 | run started (simpleFoam)
2026-12-05 12:54:52  E uncertainty: mesh4_s141: solving (nice 10, governed)
2026-12-05 12:55:52  ntfy low: [kla] Started: mesh4_s141 | run started (simpleFoam)
2026-12-05 13:04:40  E uncertainty: mesh4_s200: solving (nice 10, governed)
2026-12-05 13:05:41  ntfy low: [kla] Started: mesh4_s200 | run started (simpleFoam)
2026-12-05 13:10:41  ntfy low: [kla] E: mesh4_s071 done | N_p 1.707 (lower 0.990, upper 0.717); OK; 163300 cells; 0.3 h (0.0 h paused by the governor)
2026-12-05 13:10:41  E uncertainty: mesh4_s071: OK, N_p 1.7071, 163300 cells, 0.33 h
2026-12-05 13:10:42  ntfy low: [kla] Solver finished: mesh4_s071 | finished: N_p total 1.707, P_eps/P_shaft 0.52, checks OK
2026-12-05 14:19:03  ntfy low: [kla] E: mesh4_s141 done | N_p 1.879 (lower 1.071, upper 0.807); OK; 800706 cells; 1.4 h (0.0 h paused by the governor)
2026-12-05 14:19:03  E uncertainty: mesh4_s141: OK, N_p 1.8787, 800706 cells, 1.39 h
2026-12-05 14:19:13  ntfy low: [kla] Solver finished: mesh4_s141 | finished: N_p total 1.879, P_eps/P_shaft 0.73, checks OK
2026-12-05 16:13:23  ntfy low: [kla] Solver finished: mesh4_s200 | finished at t = 3000 s; no results file (expected for this case)
2026-12-05 16:13:54  ntfy low: [kla] E: mesh4_s200 done | N_p 1.900 (lower 1.070, upper 0.830); OK; 1921213 cells; 3.1 h (0.0 h paused by the governor)
2026-12-05 16:13:54  E uncertainty: mesh4_s200: OK, N_p 1.9000, 1921213 cells, 3.13 h
2026-12-05 16:13:54  ntfy high: [kla] Four-mesh study finished | mesh4_s071: N_p 1.707 (163300 cells)
2026-12-05 16:13:54  E uncertainty: four-mesh study finished: mesh4_s071: N_p 1.707 (163300 cells); mesh_medium (E): N_p 1.788 (344712 cells); mesh4_s141: N_p 1.879 (800706 cells); mesh4_s200: N_p 1.900 (1921213 cells); mesh4_s071..: divergent; mesh_medium (E)..: monotonic, GCI medium 1.8 %
2026-12-05 20:59:10  queue 12-05: started
2026-12-05 20:59:10  ntfy default: [kla] Queue started: gate on mesh 1.41, then C and D | 4 gate cases (250 mL, 441 rpm, mesh 1.41), ~2 h; then, if the gate passes or flags, C (24 cases, ~10 h) and D (AMI).
2026-12-05 20:59:10  queue 12-05: step gate: free disk 61.2 GB
2026-12-05 20:59:10  v3 checks: start: 4 steady cases + 0 tracers, 4 jobs at a time
2026-12-05 20:59:10  ntfy default: [kla] Batch started: v3 checks (4 cases + 0 mixing) | 4 steady cases (about 1 h each, 4 at a time), then 0 frozen-flow tracers (about 45 min).
2026-12-05 21:00:36  queue 12-05: STOPPED by the user ('wait before starting a run') during meshing of the 4 gate cases; nothing ran
2026-12-05 21:01:10  ntfy urgent: [kla] Runner crashed: v3 power-number + mixing checks | The driver (pid 21488) is gone but the status still says running. Last update 2026-12-05 20:59:11; done 0/4; was running: ellipse_noprobe_z23.8_down, ellipse_probe_z23.8_down, segment_noprobe_z23.8_down, segment_probe_z23.8_down.
