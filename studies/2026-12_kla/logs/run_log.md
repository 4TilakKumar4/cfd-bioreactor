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
2026-12-05 21:12:39  queue 12-05: started
2026-12-05 21:12:39  ntfy default: [kla] Queue started: gate on mesh 1.41, then C and D | 4 gate cases (250 mL, 441 rpm, mesh 1.41), ~2 h; then, if the gate passes or flags, C (24 cases, ~10 h) and D (AMI).
2026-12-05 21:12:39  queue 12-05: step gate: free disk 57.0 GB
2026-12-05 21:12:39  v3 checks: start: 4 steady cases + 0 tracers, 4 jobs at a time
2026-12-05 21:12:39  ntfy default: [kla] Batch started: v3 checks (4 cases + 0 mixing) | 4 steady cases (about 1 h each, 4 at a time), then 0 frozen-flow tracers (about 45 min).
2026-12-05 21:17:41  v3 checks: ellipse_noprobe_z23.8_down: final H = 84.659 mm, liquid 249.9896 mL (-0.004 %) (rc 0)
2026-12-05 21:17:44  v3 checks: segment_noprobe_z23.8_down: final H = 84.711 mm, liquid 249.9884 mL (-0.005 %) (rc 0)
2026-12-05 21:18:09  v3 checks: ellipse_noprobe_z23.8_down: mesh PASS  (798710 cells)
2026-12-05 21:18:09  v3 checks: ellipse_noprobe_z23.8_down: solving (3000 iterations)
2026-12-05 21:18:10  v3 checks: segment_noprobe_z23.8_down: mesh PASS  (802160 cells)
2026-12-05 21:18:10  v3 checks: segment_noprobe_z23.8_down: solving (3000 iterations)
2026-12-05 21:18:22  v3 checks: ellipse_probe_z23.8_down: final H = 84.947 mm, liquid 249.9837 mL (-0.007 %) (rc 0)
2026-12-05 21:18:24  v3 checks: segment_probe_z23.8_down: final H = 85.000 mm, liquid 249.9821 mL (-0.007 %) (rc 0)
2026-12-05 21:19:01  v3 checks: ellipse_probe_z23.8_down: mesh PASS  (858053 cells)
2026-12-05 21:19:01  v3 checks: ellipse_probe_z23.8_down: solving (3000 iterations)
2026-12-05 21:19:04  v3 checks: segment_probe_z23.8_down: mesh PASS  (871482 cells)
2026-12-05 21:19:04  v3 checks: segment_probe_z23.8_down: solving (3000 iterations)
2026-12-05 21:19:09  ntfy low: [kla] Started: ellipse_noprobe_z23.8_down | run started (simpleFoam)
2026-12-05 21:19:11  ntfy low: [kla] Started: segment_noprobe_z23.8_down | run started (simpleFoam)
2026-12-05 21:20:02  ntfy low: [kla] Started: ellipse_probe_z23.8_down | run started (simpleFoam)
2026-12-05 21:20:04  ntfy low: [kla] Started: segment_probe_z23.8_down | run started (simpleFoam)
2026-12-05 21:29:02  queue 12-06: started (replaces queue_20261205.py; no deadline)
2026-12-05 21:29:13  ntfy default: [kla] Queue extended: runs continuously | No 12:00 cutoff. Gate (running) -> C 12 cases -> D to settle -> timing test -> F 300/500/400 rpm (mesh 0.71).
2026-12-05 21:33:47  bubble_oneway: set up bubble_smoke: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 494257 internal faces, sparger 4.560 mm2
2026-12-05 21:34:05  bubble_oneway: set up bubble_smoke: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 494257 internal faces, sparger 4.560 mm2
2026-12-05 21:38:24  bubble_oneway: set up bubble_smoke: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 494257 internal faces, sparger 4.560 mm2
2026-12-05 21:41:51  bubble_oneway: set up bubble_smoke: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 494257 internal faces, sparger 4.560 mm2
2026-12-05 21:42:12  bubble_oneway: set up bubble_smoke: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 494257 internal faces, sparger 4.560 mm2
2026-12-05 21:43:52  bubble_oneway: set up bubble_smoke: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 494257 internal faces, sparger 4.560 mm2
2026-12-05 21:45:05  bubble_oneway: set up bubble_smoke: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 494257 internal faces, sparger 4.560 mm2
2026-12-05 22:07:23  s1_after_C: waiting for C to end
2026-12-05 22:52:09  v3 checks: ellipse_noprobe_z23.8_down: OK, N_p 1.485 (lower 0.814, upper 0.672), P_eps/P_shaft 0.75, discharge lower 59 deg, 1.66 h
2026-12-05 22:52:09  ntfy low: [kla] Case done (1/4): ellipse, no probe, 23.8/53.8 mm, down | N_p 1.49 vs paper 1.58 (-6 %)
2026-12-05 22:52:47  ntfy low: [kla] Solver finished: ellipse_noprobe_z23.8_down | finished: N_p total 1.485, P_eps/P_shaft 0.75, checks OK
2026-12-05 22:53:26  v3 checks: segment_noprobe_z23.8_down: OK, N_p 1.781 (lower 1.010, upper 0.771), P_eps/P_shaft 0.73, discharge lower 59 deg, 1.68 h
2026-12-05 22:53:26  ntfy low: [kla] Case done (2/4): segment, no probe, 23.8/53.8 mm, down | N_p 1.78 vs paper 1.58 (+13 %)
2026-12-05 22:53:48  ntfy low: [kla] Solver finished: segment_noprobe_z23.8_down | finished: N_p total 1.781, P_eps/P_shaft 0.73, checks OK
2026-12-05 22:59:20  v3 checks: ellipse_probe_z23.8_down: OK, N_p 1.505 (lower 0.820, upper 0.685), P_eps/P_shaft 0.75, discharge lower 57 deg, 1.78 h
2026-12-05 22:59:20  ntfy low: [kla] Case done (3/4): ellipse, probe, 23.8/53.8 mm, down | N_p 1.51 vs paper 2.12 (-29 %)
2026-12-05 22:59:49  ntfy low: [kla] Solver finished: ellipse_probe_z23.8_down | finished: N_p total 1.505, P_eps/P_shaft 0.75, checks OK
2026-12-05 23:00:49  ntfy low: [kla] Solver finished: segment_probe_z23.8_down | finished at t = 3000 s; no results file (expected for this case)
2026-12-05 23:01:05  v3 checks: segment_probe_z23.8_down: OK, N_p 1.793 (lower 1.023, upper 0.771), P_eps/P_shaft 0.73, discharge lower 60 deg, 1.81 h
2026-12-05 23:01:05  ntfy low: [kla] Case done (4/4): segment, probe, 23.8/53.8 mm, down | N_p 1.79 vs paper 2.12 (-15 %)
2026-12-05 23:01:05  v3 checks: all done: ellipse_noprobe_z23.8_down OK; ellipse_probe_z23.8_down OK; segment_noprobe_z23.8_down OK; segment_probe_z23.8_down OK
2026-12-05 23:01:05  ntfy high: [kla] Batch finished: v3 checks (4 ok, 0 failed) | ellipse_noprobe_down: N_p 1.49
2026-12-05 23:02:03  ntfy high: [kla] Gate (mesh 1.41): CONTINUE, FLAGGED -> segment | ellipse: no probe 1.49 (-6 %), probe 1.51 (-29 %), probe effect +1 % (paper +34 %)
2026-12-05 23:02:03  queue 12-06: fifth core segment_m071_500rpm: free disk 50.0 GB
2026-12-05 23:02:03  queue 12-06: C: free disk 50.0 GB
2026-12-05 23:02:03  v3 checks: start: 12 steady cases + 0 tracers, 4 jobs at a time
2026-12-05 23:02:03  ntfy default: [kla] Step C started: speed sweep 200 mL (12 cases) | 12 steady cases (150-650 rpm x 2 heights x 2 outlines, probe on), 4 at a time.
2026-12-05 23:03:26  E uncertainty: segment_m071_500rpm: solving (nice 10, governed)
2026-12-05 23:04:26  ntfy low: [kla] Started: segment_m071_500rpm | run started (simpleFoam)
2026-12-05 23:07:19  v3 checks: segment_probe_z23.8_400rpm: final H = 68.905 mm, liquid 199.9862 mL (-0.007 %) (rc 0)
2026-12-05 23:07:20  v3 checks: segment_probe_z23.8_200rpm: final H = 68.905 mm, liquid 199.9862 mL (-0.007 %) (rc 0)
2026-12-05 23:07:20  v3 checks: segment_probe_z23.8_300rpm: final H = 68.905 mm, liquid 199.9862 mL (-0.007 %) (rc 0)
2026-12-05 23:07:21  v3 checks: segment_probe_z23.8_150rpm: final H = 68.905 mm, liquid 199.9862 mL (-0.007 %) (rc 0)
2026-12-05 23:07:53  v3 checks: segment_probe_z23.8_400rpm: mesh PASS  (800706 cells)
2026-12-05 23:07:53  v3 checks: segment_probe_z23.8_400rpm: solving (3000 iterations)
2026-12-05 23:07:53  v3 checks: segment_probe_z23.8_300rpm: mesh PASS  (800706 cells)
2026-12-05 23:07:53  v3 checks: segment_probe_z23.8_300rpm: solving (3000 iterations)
2026-12-05 23:07:53  v3 checks: segment_probe_z23.8_200rpm: mesh PASS  (800706 cells)
2026-12-05 23:07:53  v3 checks: segment_probe_z23.8_200rpm: solving (3000 iterations)
2026-12-05 23:07:53  v3 checks: segment_probe_z23.8_150rpm: mesh PASS  (800706 cells)
2026-12-05 23:07:53  v3 checks: segment_probe_z23.8_150rpm: solving (3000 iterations)
2026-12-05 23:08:53  ntfy low: [kla] Started: segment_probe_z23.8_400rpm | run started (simpleFoam)
2026-12-05 23:08:53  ntfy low: [kla] Started: segment_probe_z23.8_300rpm | run started (simpleFoam)
2026-12-05 23:08:54  ntfy low: [kla] Started: segment_probe_z23.8_200rpm | run started (simpleFoam)
2026-12-05 23:08:54  ntfy low: [kla] Started: segment_probe_z23.8_150rpm | run started (simpleFoam)
2026-12-05 23:23:38  ntfy low: [kla] E: segment_m071_500rpm done | N_p 1.618 (lower 0.934, upper 0.683); OK; 163300 cells; 0.3 h (0.0 h paused by the governor)
2026-12-05 23:23:38  E uncertainty: segment_m071_500rpm: OK, N_p 1.6176, 163300 cells, 0.33 h
2026-12-05 23:23:38  queue 12-06: fifth core segment_m071_400rpm: free disk 46.6 GB
2026-12-05 23:23:41  ntfy low: [kla] Solver finished: segment_m071_500rpm | finished: N_p total 1.618, P_eps/P_shaft 0.54, checks OK
2026-12-05 23:25:07  E uncertainty: segment_m071_400rpm: solving (nice 10, governed)
2026-12-05 23:26:07  ntfy low: [kla] Started: segment_m071_400rpm | run started (simpleFoam)
2026-12-05 23:50:43  ntfy low: [kla] E: segment_m071_400rpm done | N_p 1.650 (lower 0.955, upper 0.695); OK; 163300 cells; 0.4 h (0.1 h paused by the governor)
2026-12-05 23:50:44  E uncertainty: segment_m071_400rpm: OK, N_p 1.6503, 163300 cells, 0.42 h
2026-12-05 23:50:44  queue 12-06: one-way bubble test: free disk 47.4 GB
2026-12-05 23:50:44  queue 12-06: one-way bubble model test on mesh4_s071 (governed)
2026-12-05 23:50:45  350 rpm add-on: waiting for the fifth-core chain to finish and for C to end (segment, 350 rpm, both heights)
2026-12-05 23:50:45  bubble_oneway: set up mesh4_s071_1way: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 494257 internal faces, sparger 4.560 mm2
2026-12-05 23:51:22  ntfy low: [kla] Solver finished: segment_m071_400rpm | finished: N_p total 1.650, P_eps/P_shaft 0.53, checks OK
2026-12-05 23:52:46  ntfy low: [kla] Started: mesh4_s071_1way | run started (scalarTransportFoam)
2026-12-06 00:02:39  bubble_oneway: mesh4_s071_1way: run rc 0 after 11.9 min
2026-12-06 00:08:58  ntfy low: [kla] Solver finished: mesh4_s071_1way | finished at t = 6 s; no results file (expected for this case)
2026-12-06 00:10:44  ntfy low: [kla] One-way bubble test done | mesh4_s071: holdup 4.46e-04, a 0.892 m2/m3, gas balance +0.1 %
2026-12-06 00:10:44  queue 12-06: fifth core segment_d8_r22: free disk 46.7 GB
2026-12-06 00:18:33  E uncertainty: segment_d8_r22: solving (nice 10, governed)
2026-12-06 00:19:34  ntfy low: [kla] Started: segment_d8_r22 | run started (simpleFoam)
2026-12-06 00:46:41  ntfy low: [kla] Solver finished: segment_probe_z23.8_150rpm | finished at t = 3000 s; no results file (expected for this case)
2026-12-06 00:47:16  v3 checks: segment_probe_z23.8_150rpm: OK, N_p 2.094 (lower 1.191, upper 0.903), P_eps/P_shaft 0.74, discharge lower 69 deg, 1.75 h
2026-12-06 00:47:16  ntfy low: [kla] Case done (1/12): 150 rpm, segment, 23.8/53.8 mm, 200 mL, probe | N_p 2.09 (paper 2.12 at 250 mL: -1 %)
2026-12-06 00:47:23  v3 checks: segment_probe_z23.8_200rpm: OK, N_p 1.994 (lower 1.134, upper 0.860), P_eps/P_shaft 0.73, discharge lower 67 deg, 1.75 h
2026-12-06 00:47:23  ntfy low: [kla] Case done (2/12): 200 rpm, segment, 23.8/53.8 mm, 200 mL, probe | N_p 1.99 (paper 2.12 at 250 mL: -6 %)
2026-12-06 00:47:41  ntfy low: [kla] Solver finished: segment_probe_z23.8_200rpm | finished: N_p total 1.994, P_eps/P_shaft 0.73, checks OK
2026-12-06 00:49:41  ntfy low: [kla] Solver finished: segment_probe_z23.8_400rpm | finished at t = 3000 s; no results file (expected for this case)
2026-12-06 00:49:41  ntfy low: [kla] Solver finished: segment_probe_z23.8_300rpm | finished at t = 3000 s; no results file (expected for this case)
2026-12-06 00:50:07  v3 checks: segment_probe_z23.8_300rpm: OK, N_p 1.879 (lower 1.071, upper 0.807), P_eps/P_shaft 0.73, discharge lower 63 deg, 1.80 h
2026-12-06 00:50:07  ntfy low: [kla] Case done (3/12): 300 rpm, segment, 23.8/53.8 mm, 200 mL, probe | N_p 1.88 (paper 2.12 at 250 mL: -11 %)
2026-12-06 00:50:11  v3 checks: segment_probe_z23.8_400rpm: OK, N_p 1.800 (lower 1.031, upper 0.769), P_eps/P_shaft 0.73, discharge lower 62 deg, 1.80 h
2026-12-06 00:50:11  ntfy low: [kla] Case done (4/12): 400 rpm, segment, 23.8/53.8 mm, 200 mL, probe | N_p 1.80 (paper 2.12 at 250 mL: -15 %)
2026-12-06 00:52:47  v3 checks: segment_probe_z23.8_500rpm: final H = 68.905 mm, liquid 199.9862 mL (-0.007 %) (rc 0)
2026-12-06 00:52:50  v3 checks: segment_probe_z23.8_650rpm: final H = 68.905 mm, liquid 199.9862 mL (-0.007 %) (rc 0)
2026-12-06 00:53:22  v3 checks: segment_probe_z23.8_500rpm: mesh PASS  (800706 cells)
2026-12-06 00:53:22  v3 checks: segment_probe_z23.8_500rpm: solving (3000 iterations)
2026-12-06 00:53:25  v3 checks: segment_probe_z23.8_650rpm: mesh PASS  (800706 cells)
2026-12-06 00:53:25  v3 checks: segment_probe_z23.8_650rpm: solving (3000 iterations)
2026-12-06 00:54:22  ntfy low: [kla] Started: segment_probe_z23.8_500rpm | run started (simpleFoam)
2026-12-06 00:54:25  ntfy low: [kla] Started: segment_probe_z23.8_650rpm | run started (simpleFoam)
2026-12-06 00:55:04  v3 checks: segment_probe_z17_300rpm: final H = 68.920 mm, liquid 199.9860 mL (-0.007 %) (rc 0)
2026-12-06 00:55:11  v3 checks: segment_probe_z17_150rpm: final H = 68.920 mm, liquid 199.9860 mL (-0.007 %) (rc 0)
2026-12-06 00:55:41  v3 checks: segment_probe_z17_300rpm: mesh PASS  (805636 cells)
2026-12-06 00:55:41  v3 checks: segment_probe_z17_300rpm: solving (3000 iterations)
2026-12-06 00:55:46  v3 checks: segment_probe_z17_150rpm: mesh PASS  (805636 cells)
2026-12-06 00:55:46  v3 checks: segment_probe_z17_150rpm: solving (3000 iterations)
2026-12-06 00:56:41  ntfy low: [kla] Started: segment_probe_z17_300rpm | run started (simpleFoam)
2026-12-06 00:56:47  ntfy low: [kla] Started: segment_probe_z17_150rpm | run started (simpleFoam)
2026-12-06 01:53:36  E uncertainty: segment_d8_r22: paused for 60 min (slows the main jobs by 19 % > 15 %)
2026-12-06 02:31:07  ntfy low: [kla] Solver finished: segment_probe_z23.8_500rpm | finished at t = 3000 s; no results file (expected for this case)
2026-12-06 02:31:22  v3 checks: segment_probe_z23.8_500rpm: OK, N_p 1.748 (lower 1.001, upper 0.747), P_eps/P_shaft 0.73, discharge lower 61 deg, 1.73 h
2026-12-06 02:31:22  ntfy low: [kla] Case done (5/12): 500 rpm, segment, 23.8/53.8 mm, 200 mL, probe | N_p 1.75 (paper 2.12 at 250 mL: -18 %)
2026-12-06 02:32:48  v3 checks: segment_probe_z17_300rpm: OK, N_p 1.635 (lower 0.809, upper 0.825), P_eps/P_shaft 0.73, discharge lower 43 deg, 1.71 h
2026-12-06 02:32:48  ntfy low: [kla] Case done (6/12): 300 rpm, segment, 17/47 mm, 200 mL, probe | N_p 1.63 (paper 2.12 at 250 mL: -23 %)
2026-12-06 02:32:51  v3 checks: segment_probe_z23.8_650rpm: OK, N_p 1.701 (lower 0.975, upper 0.726), P_eps/P_shaft 0.74, discharge lower 59 deg, 1.76 h
2026-12-06 02:32:51  ntfy low: [kla] Case done (7/12): 650 rpm, segment, 23.8/53.8 mm, 200 mL, probe | N_p 1.70 (paper 2.12 at 250 mL: -20 %)
2026-12-06 02:33:08  ntfy low: [kla] Solver finished: segment_probe_z23.8_650rpm | finished: N_p total 1.701, P_eps/P_shaft 0.74, checks OK
2026-12-06 02:33:10  ntfy low: [kla] Solver finished: segment_probe_z17_300rpm | finished: N_p total 1.635, P_eps/P_shaft 0.73, checks OK
2026-12-06 02:35:14  ntfy low: [kla] Solver finished: segment_probe_z17_150rpm | finished at t = 3000 s; no results file (expected for this case)
2026-12-06 02:35:26  v3 checks: segment_probe_z17_150rpm: OK, N_p 2.079 (lower 1.168, upper 0.911), P_eps/P_shaft 0.75, discharge lower 67 deg, 1.75 h
2026-12-06 02:35:26  ntfy low: [kla] Case done (8/12): 150 rpm, segment, 17/47 mm, 200 mL, probe | N_p 2.08 (paper 2.12 at 250 mL: -2 %)
2026-12-06 02:36:00  v3 checks: segment_probe_z17_200rpm: final H = 68.920 mm, liquid 199.9860 mL (-0.007 %) (rc 0)
2026-12-06 02:36:32  v3 checks: segment_probe_z17_200rpm: mesh PASS  (805636 cells)
2026-12-06 02:36:32  v3 checks: segment_probe_z17_200rpm: solving (3000 iterations)
2026-12-06 02:37:22  v3 checks: segment_probe_z17_400rpm: final H = 68.920 mm, liquid 199.9860 mL (-0.007 %) (rc 0)
2026-12-06 02:37:25  v3 checks: segment_probe_z17_500rpm: final H = 68.920 mm, liquid 199.9860 mL (-0.007 %) (rc 0)
2026-12-06 02:37:33  ntfy low: [kla] Started: segment_probe_z17_200rpm | run started (simpleFoam)
2026-12-06 02:37:56  v3 checks: segment_probe_z17_400rpm: mesh PASS  (805636 cells)
2026-12-06 02:37:56  v3 checks: segment_probe_z17_400rpm: solving (3000 iterations)
2026-12-06 02:37:58  v3 checks: segment_probe_z17_500rpm: mesh PASS  (805636 cells)
2026-12-06 02:37:58  v3 checks: segment_probe_z17_500rpm: solving (3000 iterations)
2026-12-06 02:38:57  ntfy low: [kla] Started: segment_probe_z17_400rpm | run started (simpleFoam)
2026-12-06 02:38:58  ntfy low: [kla] Started: segment_probe_z17_500rpm | run started (simpleFoam)
2026-12-06 02:40:09  v3 checks: segment_probe_z17_650rpm: final H = 68.920 mm, liquid 199.9860 mL (-0.007 %) (rc 0)
2026-12-06 02:40:40  v3 checks: segment_probe_z17_650rpm: mesh PASS  (805636 cells)
2026-12-06 02:40:40  v3 checks: segment_probe_z17_650rpm: solving (3000 iterations)
2026-12-06 02:41:41  ntfy low: [kla] Started: segment_probe_z17_650rpm | run started (simpleFoam)
2026-12-06 03:38:37  E uncertainty: segment_d8_r22: paused for 60 min (slows the main jobs by 17 % > 15 %)
2026-12-06 04:11:26  ntfy low: [kla] Solver finished: segment_probe_z17_500rpm | finished at t = 3000 s; no results file (expected for this case)
2026-12-06 04:11:45  v3 checks: segment_probe_z17_500rpm: OK, N_p 1.505 (lower 0.743, upper 0.762), P_eps/P_shaft 0.73, discharge lower 39 deg, 1.64 h
2026-12-06 04:11:45  ntfy low: [kla] Case done (9/12): 500 rpm, segment, 17/47 mm, 200 mL, probe | N_p 1.50 (paper 2.12 at 250 mL: -29 %)
2026-12-06 04:11:57  v3 checks: segment_probe_z17_200rpm: OK, N_p 1.764 (lower 0.883, upper 0.881), P_eps/P_shaft 0.75, discharge lower 48 deg, 1.67 h
2026-12-06 04:11:57  ntfy low: [kla] Case done (10/12): 200 rpm, segment, 17/47 mm, 200 mL, probe | N_p 1.76 (paper 2.12 at 250 mL: -17 %)
2026-12-06 04:12:13  ntfy low: [kla] Solver finished: segment_probe_z17_200rpm | finished: N_p total 1.764, P_eps/P_shaft 0.75, checks OK
2026-12-06 04:12:24  ntfy low: [kla] Solver finished: segment_probe_z17_400rpm | finished at t = 3000 s; no results file (expected for this case)
2026-12-06 04:12:34  v3 checks: segment_probe_z17_400rpm: OK, N_p 1.554 (lower 0.768, upper 0.786), P_eps/P_shaft 0.73, discharge lower 41 deg, 1.66 h
2026-12-06 04:12:34  ntfy low: [kla] Case done (11/12): 400 rpm, segment, 17/47 mm, 200 mL, probe | N_p 1.55 (paper 2.12 at 250 mL: -27 %)
2026-12-06 04:14:11  v3 checks: segment_probe_z17_650rpm: OK, N_p 1.457 (lower 0.718, upper 0.739), P_eps/P_shaft 0.74, discharge lower 38 deg, 1.64 h
2026-12-06 04:14:11  ntfy low: [kla] Case done (12/12): 650 rpm, segment, 17/47 mm, 200 mL, probe | N_p 1.46 (paper 2.12 at 250 mL: -31 %)
2026-12-06 04:14:11  v3 checks: all done: segment_probe_z23.8_300rpm OK; segment_probe_z23.8_150rpm OK; segment_probe_z23.8_200rpm OK; segment_probe_z23.8_400rpm OK; segment_probe_z23.8_500rpm OK; segment_probe_z23.8_650rpm OK; segment_probe_z17_300rpm OK; segment_probe_z17_150rpm OK; segment_probe_z17_200rpm OK; segment_probe_z17_400rpm OK; segment_probe_z17_500rpm OK; segment_probe_z17_650rpm OK
2026-12-06 04:14:11  ntfy high: [kla] Step C finished: speed sweep (12 ok, 0 failed) | baseline heights, segment: 150 rpm N_p 2.09, 200 rpm N_p 1.99, 300 rpm N_p 1.88, 400 rpm N_p 1.80, 500 rpm N_p 1.75, 650 rpm N_p 1.70
2026-12-06 04:14:11  ntfy default: [kla] Step C finished: 12/12 OK | results/speed_sweep_200mL.csv; D next
2026-12-06 04:14:11  night queue: step D: free disk 29.7 GB
2026-12-06 04:14:13  ntfy low: [kla] Solver finished: segment_probe_z17_650rpm | finished: N_p total 1.457, P_eps/P_shaft 0.74, checks OK
2026-12-06 04:14:30  ntfy default: [kla] Step D started: AMI, 200 mL, 300 rpm | segment_probe_z23.8_300rpm_AMI
2026-12-06 04:15:31  ntfy low: [kla] Started: segment_probe_z23.8_300rpm_AMI | run started (pimpleFoam)
2026-12-06 04:16:31  segment_probe_z23.8_300rpm_AMI settle: t = 0.016 s; window change Lower: 0/20 revs; Upper: 0/20 revs
2026-12-06 04:17:31  ntfy default: [kla] Warning: Courant: segment_probe_z23.8_300rpm_AMI | max Courant 653.67 > 3x its running median 4.57
2026-12-06 04:17:31  ntfy default: [kla] Warning: continuity: segment_probe_z23.8_300rpm_AMI | continuity error 6.96e-01 > 100x its recent level 7.80e-06
2026-12-06 04:17:35  ntfy default: [kla] S1 surface fit done (steady surface eps) | steady, y_h(0) 0 %: c_s 0.066, flagged 1/8, mean |err| 6 %
2026-12-06 04:17:35  s1_after_C: steady surface eps: steady, y_h(0) 0 %: c_s 0.066, flagged 1/8, mean |err| 6 %; steady, y_h(0) 5 %: c_s 0.066, flagged 1/8, mean |err| 6 %; steady, y_h(0) 10 %: c_s 0.066, flagged 1/8, mean |err| 6 %
2026-12-06 04:17:35  s1_after_C: waiting for D to end
2026-12-06 04:18:31  segment_probe_z23.8_300rpm_AMI settle: t = 0.017 s; window change Lower: 0/20 revs; Upper: 0/20 revs
2026-12-06 04:18:31  segment_probe_z23.8_300rpm_AMI settle: pimpleFoam rc 132; settled False; latest written time 0 s
2026-12-06 04:18:32  ntfy high: [kla] Step D FAILED (analysis) | settle rc 0; FileNotFoundError(2, 'No such file or directory')
2026-12-06 04:18:32  queue 12-06: timing test: free disk 30.1 GB
2026-12-06 04:18:32  ntfy low: [kla] Timing test started | F case, 0.03 s on mesh 0.71, then on mesh 1.0 (4 ranks); ~35-45 min
2026-12-06 04:18:33  twophase_v3: built mesh4_s071_2p_timing: sparger 30 faces, A 4.560 mm2, U.air in 0.1033 m/s along [-0.707, -0.707, 0.0], start from cases/uncertainty/mesh4_s071/3000  
2026-12-06 04:19:31  ntfy high: [kla] Solver died: segment_probe_z23.8_300rpm_AMI | the solver died (log.pimpleFoam: no longer written, did not end with 'End')
2026-12-06 04:19:32  ntfy high: [kla] Solver failed: segment_probe_z23.8_300rpm_AMI | solver exited with rc 132 in the settle phase
2026-12-06 04:19:42  ntfy low: [kla] Solver finished: segment_probe_z23.8_300rpm_AMI | finished at t = 0.01667 s; no results file (expected for this case)
2026-12-06 04:20:33  ntfy low: [kla] Started: mesh4_s071_2p_timing | run started (reactingTwoPhaseEulerFoam)
2026-12-06 04:20:33  ntfy default: [kla] Warning: Courant: mesh4_s071_2p_timing | max Courant 0.04 > 3x its running median 0.01
2026-12-06 04:27:35  s1_after_C: finished
2026-12-06 04:30:34  ntfy default: [kla] Warning: torque jump: mesh4_s071_2p_timing | impellerLower torque -5.66e-05 N m is outside ±50 % of its recent mean 0.000982
2026-12-06 04:30:34  ntfy default: [kla] Warning: torque jump: mesh4_s071_2p_timing | impellerUpper torque -3.86e-05 N m is outside ±50 % of its recent mean 0.000992
2026-12-06 04:33:33  twophase_v3: mesh4_s071_2p_timing: Allrun to 0.03 s ended rc 1 after 0.25 h  
2026-12-06 04:33:33  twophase_v3: timing mesh4_s071_2p_timing: {"steps": 780, "s_per_step": 0.8078663239074549, "dt_settled_median": 3.56828e-05, "wall_s_per_sim_s": 22943.71030152588}  
2026-12-06 04:33:34  twophase_v3: built mesh_medium_2p_timing: sparger 51 faces, A 4.479 mm2, U.air in 0.1052 m/s along [-0.707, -0.707, 0.0], start from cases/uncertainty/mesh_medium/3000  
2026-12-06 04:34:45  ntfy low: [kla] Solver finished: mesh4_s071_2p_timing | finished at t = 0.03 s; no results file (expected for this case)
2026-12-06 04:35:34  ntfy low: [kla] Started: mesh_medium_2p_timing | run started (reactingTwoPhaseEulerFoam)
2026-12-06 04:35:35  ntfy default: [kla] Warning: Courant: mesh_medium_2p_timing | max Courant 0.03 > 3x its running median 0.01
2026-12-06 04:44:27  ntfy low: [kla] E: segment_d8_r22 done | N_p 1.791 (lower 1.016, upper 0.774); OK; 887329 cells; 4.4 h (2.4 h paused by the governor)
2026-12-06 04:44:28  E uncertainty: segment_d8_r22: OK, N_p 1.7905, 887329 cells, 4.42 h
2026-12-06 04:44:28  queue 12-06: fifth core segment_d10_r22: free disk 29.2 GB
2026-12-06 04:44:35  ntfy low: [kla] Solver finished: segment_d8_r22 | finished: N_p total 1.791, P_eps/P_shaft 0.73, checks OK
2026-12-06 04:45:36  ntfy default: [kla] Warning: torque jump: mesh_medium_2p_timing | impellerLower torque -9.43e-05 N m is outside ±50 % of its recent mean 0.00309
2026-12-06 04:45:36  ntfy default: [kla] Warning: torque jump: mesh_medium_2p_timing | impellerUpper torque -9.23e-05 N m is outside ±50 % of its recent mean 0.0031
2026-12-06 04:45:44  ntfy urgent: [kla] Runner silent: D: AMI 300 rpm | No status update for 30 min (normal up to 30 min). Running: D: AMI 300 rpm; done 0/1.
2026-12-06 04:46:07  ntfy urgent: [kla] Runner silent: D: AMI 300 rpm | No status update for 31 min (normal up to 30 min). Running: D: AMI 300 rpm; done 0/1.
2026-12-06 04:46:15  ntfy urgent: [kla] Runner silent: D: AMI 300 rpm | No status update for 31 min (normal up to 30 min). Running: D: AMI 300 rpm; done 0/1.
2026-12-06 04:50:28  ntfy high: [kla] E: segment_d10_r22 FAILED | mesh FAIL (see mesh_quality.out)
2026-12-06 04:50:28  queue 12-06: fifth core segment_d8_r21: free disk 29.8 GB
2026-12-06 04:56:26  ntfy high: [kla] E: segment_d8_r21 FAILED | mesh FAIL (see mesh_quality.out)
2026-12-06 04:56:26  ntfy default: [kla] Probe tests finished | d8_r22: OK
2026-12-06 04:56:26  queue 12-06: fifth-core chain finished
2026-12-06 05:00:46  ntfy low: [kla] 350 rpm add-on started | segment, probe, 200 mL, mesh 1.41, heights 23.8/53.8 and 17/47
2026-12-06 05:00:46  350 rpm add-on: starting run_sweep200.py --rpms 350 --side (nice 10, governed)
2026-12-06 05:00:46  v3 checks: start: 2 steady cases + 0 tracers, 1 jobs at a time
2026-12-06 05:00:46  ntfy default: [kla] Add-on 350 rpm started: speed sweep 200 mL (2 cases) | 2 steady cases (150-650 rpm x 2 heights x 2 outlines, probe on), 1 at a time.
2026-12-06 05:06:03  v3 checks: segment_probe_z23.8_350rpm: final H = 68.905 mm, liquid 199.9862 mL (-0.007 %) (rc 0)
2026-12-06 05:06:32  v3 checks: segment_probe_z23.8_350rpm: mesh PASS  (800706 cells)
2026-12-06 05:06:32  v3 checks: segment_probe_z23.8_350rpm: solving (3000 iterations)
2026-12-06 05:07:33  ntfy low: [kla] Started: segment_probe_z23.8_350rpm | run started (simpleFoam)
2026-12-06 05:33:34  twophase_v3: mesh_medium_2p_timing: Allrun to 0.03 s ended rc 1 after 1.00 h  
2026-12-06 05:33:34  twophase_v3: timing mesh_medium_2p_timing: {"steps": 1804, "s_per_step": 1.8728301886792453, "dt_settled_median": 1.37372e-05, "wall_s_per_sim_s": 118984.05714326007}  
2026-12-06 05:33:34  ntfy default: [kla] Timing test done | mesh 0.71: 0.81 s/step, dt 3.6e-05 s -> 1 s 6.4 h, 3 s 19.1 h
2026-12-06 05:33:35  queue 12-06: F 300 rpm: free disk 29.0 GB
2026-12-06 05:33:35  ntfy default: [kla] F 300 rpm started | two-phase, mesh 0.71, from mesh4_s071; 0.2 s check, then 2 % rule (1-3 s)
2026-12-06 05:33:36  twophase_v3: built mesh4_s071_2p: sparger 30 faces, A 4.560 mm2, U.air in 0.1033 m/s along [-0.707, -0.707, 0.0], start from cases/uncertainty/mesh4_s071/3000  
2026-12-06 05:33:53  ntfy low: [kla] Solver finished: mesh_medium_2p_timing | finished at t = 0.03 s; no results file (expected for this case)
2026-12-06 05:35:36  ntfy low: [kla] Started: mesh4_s071_2p | run started (reactingTwoPhaseEulerFoam)
2026-12-06 05:35:36  ntfy default: [kla] Warning: Courant: mesh4_s071_2p | max Courant 0.04 > 3x its running median 0.01
2026-12-06 05:45:38  ntfy default: [kla] Warning: torque jump: mesh4_s071_2p | impellerLower torque -5.71e-05 N m is outside ±50 % of its recent mean 0.0011
2026-12-06 05:45:38  ntfy default: [kla] Warning: torque jump: mesh4_s071_2p | impellerUpper torque -3.94e-05 N m is outside ±50 % of its recent mean 0.00111
2026-12-06 06:33:46  ntfy urgent: [kla] Runner silent: F: two-phase reference | No status update for 60 min (normal up to 60 min). Running: mesh4_s071_2p: 0 -> 0.2 s; done 0/1.
2026-12-06 06:34:08  ntfy urgent: [kla] Runner silent: F: two-phase reference | No status update for 61 min (normal up to 60 min). Running: mesh4_s071_2p: 0 -> 0.2 s; done 0/1.
2026-12-06 06:34:16  ntfy urgent: [kla] Runner silent: F: two-phase reference | No status update for 61 min (normal up to 60 min). Running: mesh4_s071_2p: 0 -> 0.2 s; done 0/1.
2026-12-06 06:48:36  twophase_v3: mesh4_s071_2p: Allrun to 0.2 s ended rc 0 after 1.25 h  
2026-12-06 06:48:37  twophase_v3: built mesh4_s071_2p: sparger 30 faces, A 4.560 mm2, U.air in 0.1033 m/s along [-0.707, -0.707, 0.0], start from cases/uncertainty/mesh4_s071/3000  
2026-12-06 06:48:37  twophase_v3: mesh4_s071_2p: fix attempt 1: rebuilt with maxCo 0.25 (previous run kept in mesh4_s071_2p_attempt0)  
2026-12-06 06:49:02  ntfy low: [kla] Solver finished: segment_probe_z23.8_350rpm | finished at t = 3000 s; no results file (expected for this case)
2026-12-06 06:49:13  v3 checks: segment_probe_z23.8_350rpm: OK, N_p 1.835 (lower 1.048, upper 0.787), P_eps/P_shaft 0.73, discharge lower 62 deg, 1.81 h
2026-12-06 06:49:13  ntfy low: [kla] Case done (1/2): 350 rpm, segment, 23.8/53.8 mm, 200 mL, probe | N_p 1.84 (paper 2.12 at 250 mL: -13 %)
2026-12-06 06:49:46  ntfy default: [kla] Warning: Courant: mesh4_s071_2p | max Courant 0.01 > 3x its running median 0.00
2026-12-06 06:50:37  ntfy low: [kla] Started: mesh4_s071_2p | run started (reactingTwoPhaseEulerFoam)
2026-12-06 06:50:37  ntfy default: [kla] Warning: Courant: mesh4_s071_2p | max Courant 0.01 > 3x its running median 0.00
2026-12-06 06:53:50  v3 checks: segment_probe_z17_350rpm: final H = 68.920 mm, liquid 199.9860 mL (-0.007 %) (rc 0)
2026-12-06 06:54:19  v3 checks: segment_probe_z17_350rpm: mesh PASS  (805636 cells)
2026-12-06 06:54:19  v3 checks: segment_probe_z17_350rpm: solving (3000 iterations)
2026-12-06 06:55:19  ntfy low: [kla] Started: segment_probe_z17_350rpm | run started (simpleFoam)
2026-12-06 07:00:38  ntfy default: [kla] Warning: torque jump: mesh4_s071_2p | impellerLower torque -6.63e-05 N m is outside ±50 % of its recent mean 0.00156
2026-12-06 07:00:39  ntfy default: [kla] Warning: torque jump: mesh4_s071_2p | impellerUpper torque -5.31e-05 N m is outside ±50 % of its recent mean 0.00157
2026-12-06 07:01:47  ntfy default: [kla] Warning: torque jump: mesh4_s071_2p | impellerUpper torque -4.97e-05 N m is outside ±50 % of its recent mean -0.000101
2026-12-06 07:48:47  ntfy urgent: [kla] Runner silent: F: two-phase reference | No status update for 60 min (normal up to 60 min). Running: mesh4_s071_2p: 0 -> 0.2 s; done 0/1.
2026-12-06 07:49:09  ntfy urgent: [kla] Runner silent: F: two-phase reference | No status update for 61 min (normal up to 60 min). Running: mesh4_s071_2p: 0 -> 0.2 s; done 0/1.
2026-12-06 07:49:17  ntfy urgent: [kla] Runner silent: F: two-phase reference | No status update for 61 min (normal up to 60 min). Running: mesh4_s071_2p: 0 -> 0.2 s; done 0/1.
2026-12-06 08:00:00  ntfy default: [kla] 08:00 status: night queue | Gate cases (mesh 1.41): 4/4 done
2026-12-06 08:34:06  ntfy low: [kla] Solver finished: segment_probe_z17_350rpm | finished at t = 3000 s; no results file (expected for this case)
2026-12-06 08:34:29  v3 checks: segment_probe_z17_350rpm: OK, N_p 1.589 (lower 0.786, upper 0.803), P_eps/P_shaft 0.73, discharge lower 42 deg, 1.75 h
2026-12-06 08:34:29  ntfy low: [kla] Case done (2/2): 350 rpm, segment, 17/47 mm, 200 mL, probe | N_p 1.59 (paper 2.12 at 250 mL: -25 %)
2026-12-06 08:34:29  v3 checks: all done: segment_probe_z23.8_350rpm OK; segment_probe_z17_350rpm OK
2026-12-06 08:34:29  ntfy high: [kla] Add-on 350 rpm finished: speed sweep (2 ok, 0 failed) | baseline heights, segment: 150 rpm N_p 2.09, 200 rpm N_p 1.99, 300 rpm N_p 1.88, 350 rpm N_p 1.84, 400 rpm N_p 1.80, 500 rpm N_p 1.75, 650 rpm N_p 1.70
2026-12-06 08:34:33  350 rpm add-on: run_sweep200 rc 0; segment_probe_z23.8_350rpm: OK, N_p 1.835, eps_surf 0.00319 m2/s3; segment_probe_z17_350rpm: OK, N_p 1.589, eps_surf 0.00266 m2/s3 (paused 30 min)
2026-12-06 08:34:44  ntfy default: [kla] S1 surface fit done (350 rpm case added, steady surface eps) | steady, y_h(0) 0 %: c_s 0.066, flagged 1/8, mean |err| 6 %
2026-12-06 08:34:45  s1_after_C: 350 rpm case added, steady surface eps: steady, y_h(0) 0 %: c_s 0.066, flagged 1/8, mean |err| 6 %; steady, y_h(0) 5 %: c_s 0.066, flagged 1/8, mean |err| 6 %; steady, y_h(0) 10 %: c_s 0.066, flagged 1/8, mean |err| 6 %
2026-12-06 08:34:45  350 rpm add-on: finished
2026-12-06 08:53:37  twophase_v3: mesh4_s071_2p: Allrun to 0.2 s ended rc 0 after 2.08 h  
2026-12-06 08:53:37  ntfy high: [kla] Two-phase F stopped at 0.2 s (failed twice) | last solver log did not end with 'End'
2026-12-06 08:53:38  ntfy high: [kla] F STOPPED: 0.2 s check failed twice | 300 rpm; remaining speeds not run. See results/twophase_v3_report.md
2026-12-06 08:53:38  ntfy high: [kla] Main line finished | C, D, timing test, F (300 rpm) done.
2026-12-06 08:53:38  queue 12-06: finished
2026-12-06 08:54:12  ntfy low: [kla] Solver finished: mesh4_s071_2p | finished at t = 0.2 s; no results file (expected for this case)
2026-12-06 08:55:03  ntfy low: [kla] Solver finished: mesh4_s071_2p | finished at t = 0.2 s; no results file (expected for this case)
2026-12-06 10:11:01  queue 12-06: start: F 300 resume -> one-way check (15 % rule) -> F 500 -> F 400 if needed; fifth core: 2 moved probe tests
2026-12-06 10:11:01  queue 12-06: fifth core segment_d10_r22p1: free disk 29.8 GB
2026-12-06 10:11:01  ntfy default: [kla] F 300 rpm restarted | attempt 0 resumed from 0.2 s (check bug fixed)
2026-12-06 10:11:01  queue 12-06: F 300 rpm: free disk 29.8 GB
2026-12-06 10:11:02  twophase_v3: mesh4_s071_2p: resume: 0.2 s check OK (t = 0.2)  
2026-12-06 10:11:02  ntfy low: [kla] Two-phase F: 0.2 s checks passed | inflow 10.00 mL/min (set 10), balance error +0.2 %
2026-12-06 10:16:02  twophase_v3: mesh4_s071_2p: stop rule: t = 0.214 s  
2026-12-06 10:17:02  E uncertainty: segment_d10_r22p1: solving (nice 10, governed)
2026-12-06 10:18:03  ntfy low: [kla] Started: segment_d10_r22p1 | run started (simpleFoam)
2026-12-06 10:21:02  twophase_v3: mesh4_s071_2p: stop rule: t = 0.228 s  
2026-12-06 10:26:02  twophase_v3: mesh4_s071_2p: stop rule: t = 0.243 s  
2026-12-06 10:31:02  twophase_v3: mesh4_s071_2p: stop rule: t = 0.259 s  
2026-12-06 10:36:02  twophase_v3: mesh4_s071_2p: stop rule: t = 0.276 s  
2026-12-06 10:41:02  twophase_v3: mesh4_s071_2p: stop rule: t = 0.295 s  
2026-12-06 10:46:02  twophase_v3: mesh4_s071_2p: stop rule: t = 0.312 s  
2026-12-06 10:51:03  twophase_v3: mesh4_s071_2p: stop rule: t = 0.329 s  
2026-12-06 10:56:03  twophase_v3: mesh4_s071_2p: stop rule: t = 0.345 s  
2026-12-06 11:01:03  twophase_v3: mesh4_s071_2p: stop rule: t = 0.362 s  
2026-12-06 11:06:03  twophase_v3: mesh4_s071_2p: stop rule: t = 0.377 s  
2026-12-06 11:11:03  twophase_v3: mesh4_s071_2p: Allrun to 3.0 s ended rc 0 after 1.00 h  
2026-12-06 11:11:11  ntfy high: [kla] Divergence: mesh4_s071_2p | NaN or Inf in the solver log (divergence?)
2026-12-06 11:11:11  ntfy high: [kla] FOAM FATAL: mesh4_s071_2p | FOAM FATAL in the solver log
2026-12-06 11:11:12  ntfy default: [kla] Warning: torque jump: mesh4_s071_2p | impellerUpper torque -0.000335 N m is outside ±50 % of its recent mean -3.49e-05
2026-12-06 11:11:12  ntfy high: [kla] Two-phase F ended with problems | N_p gassed 1.89 vs gas-free 1.71 (ratio 1.11)
2026-12-06 11:11:12  ntfy default: [kla] One-way check at 300 rpm | one-way FAILS the 15 % rule: holdup whole tank +117 %, a whole tank +117 %, holdup without outlet cells +92 %, a without outlet cells +92 % (worst: holdup whole tank +117 %) -> F 400 rpm runs
2026-12-06 11:11:13  ntfy default: [kla] F 500 rpm started | two-phase, mesh 0.71, from segment_m071_500rpm; 0.2 s check, then 2 % rule (1-3 s)
2026-12-06 11:11:13  queue 12-06: F 500 rpm: free disk 25.7 GB
2026-12-06 11:11:14  twophase_v3: built segment_m071_500rpm_2p: sparger 30 faces, A 4.560 mm2, U.air in 0.1033 m/s along [-0.707, -0.707, 0.0], start from cases/twophase_refs/segment_m071_500rpm/3000  
2026-12-06 11:11:22  ntfy low: [kla] Solver finished: mesh4_s071_2p | finished at t = 0.3881 s; no results file (expected for this case)
2026-12-06 11:13:14  ntfy low: [kla] Started: segment_m071_500rpm_2p | run started (reactingTwoPhaseEulerFoam)
2026-12-06 11:13:14  ntfy default: [kla] Warning: Courant: segment_m071_500rpm_2p | max Courant 0.03 > 3x its running median 0.01
2026-12-06 11:23:16  ntfy default: [kla] Warning: torque jump: segment_m071_500rpm_2p | impellerLower torque -0.000152 N m is outside ±50 % of its recent mean 0.00323
2026-12-06 11:23:16  ntfy default: [kla] Warning: torque jump: segment_m071_500rpm_2p | impellerUpper torque -0.000112 N m is outside ±50 % of its recent mean 0.00326
2026-12-06 11:24:59  ntfy default: [kla] F 400 rpm started | two-phase, mesh 0.71, from segment_m071_400rpm; 0.2 s check, then 2 % rule (1-3 s)
2026-12-06 11:24:59  queue 12-06: F 400 rpm: free disk 23.5 GB
2026-12-06 11:25:00  twophase_v3: all /Users/saros/research/cfd-bioreactor/studies/2026-12_kla/cases/twophase_refs/segment_m071_400rpm: not started: logs/F_HOLD exists (user 2026-12-06 11:20: stop all F, wait for the user (F 300 diverged at 0.388 s))  
2026-12-06 11:25:00  ntfy urgent: [kla] Queue 12-06b: main line error | FileNotFoundError(2, 'No such file or directory')
2026-12-06 11:25:02  ntfy urgent: [kla] Runner crashed: F: two-phase reference | The driver (pid 51173) is gone but the status still says running. Last update 2026-12-06 11:21:14; done 0/1; was running: segment_m071_500rpm_2p: t = 0.0120363 s of 0.2 s.
2026-12-06 11:25:21  ntfy default: [kla] F held: waiting for you | F 300 diverged at t = 0.388 s (gas pocket at the lower hub).
2026-12-06 11:35:49  ntfy default: [kla] F 300 fix 1 started | restart from 0.3 s: air residualAlpha 1e-4, air T limited 300-320 K
2026-12-06 11:35:49  queue 12-06: F 300 rpm: free disk 24.5 GB
2026-12-06 11:35:49  twophase_v3: mesh4_s071_2p: diverged log moved to diverged_run/log.reactingTwoPhaseEulerFoam  
2026-12-06 11:53:35  queue 12-06: fifth core segment_m071_300rpm_tube20: free disk 24.8 GB
2026-12-06 11:55:13  ntfy high: [kla] Moved-outlet ref 300 rpm | FAILED
2026-12-06 11:55:13  queue 12-06: fifth core segment_m071_500rpm_tube20: free disk 24.6 GB
2026-12-06 11:55:13  ntfy high: [kla] Moved outlet: 300 rpm prerequisites failed | reference or one-way run failed; attempt 1 left running; waiting for you
2026-12-06 11:56:44  ntfy high: [kla] Moved-outlet ref 500 rpm | FAILED
2026-12-06 11:56:44  queue 12-06: fifth core segment_m071_400rpm_tube20: free disk 24.5 GB
2026-12-06 11:58:03  queue 12-06: fifth core segment_m071_300rpm_tube20: free disk 24.5 GB
2026-12-06 11:58:21  ntfy default: [kla] Moved-outlet refs: false alarm, restarted | The FAILED alerts at 11:55-11:57 were a mesh-check script bug (outboard tube).
2026-12-06 11:59:34  E uncertainty: segment_m071_300rpm_tube20: solving (nice 10, governed)
2026-12-06 12:00:35  ntfy low: [kla] Started: segment_m071_300rpm_tube20 | run started (simpleFoam)
2026-12-06 12:11:52  ntfy low: [kla] Solver finished: segment_d10_r22p1 | finished at t = 3000 s; no results file (expected for this case)
2026-12-06 12:12:02  ntfy low: [kla] E: segment_d10_r22p1 done | N_p 1.806 (lower 1.020, upper 0.786); OK; 876016 cells; 1.9 h (0.2 h paused by the governor)
2026-12-06 12:12:02  E uncertainty: segment_d10_r22p1: OK, N_p 1.8064, 876016 cells, 1.90 h
2026-12-06 12:12:02  queue 12-06: fifth core segment_d8_r21p1: free disk 24.1 GB
2026-12-06 12:15:49  twophase_v3: mesh4_s071_2p: Allrun to 0.5 s ended rc 0 after 0.67 h  
2026-12-06 12:15:54  ntfy high: [kla] FOAM FATAL: mesh4_s071_2p | FOAM FATAL in the solver log
2026-12-06 12:17:58  E uncertainty: segment_d8_r21p1: solving (nice 10, governed)
2026-12-06 12:18:59  ntfy low: [kla] Started: segment_d8_r21p1 | run started (simpleFoam)
2026-12-06 12:19:45  ntfy low: [kla] E: segment_m071_300rpm_tube20 done | N_p 1.697 (lower 0.989, upper 0.709); OK; 160013 cells; 0.3 h (0.0 h paused by the governor)
2026-12-06 12:19:45  E uncertainty: segment_m071_300rpm_tube20: OK, N_p 1.6973, 160013 cells, 0.33 h
2026-12-06 12:19:45  ntfy low: [kla] Moved-outlet ref 300 rpm | N_p 1.697 (OK); vs the old outlet (mesh4_s071, N_p 1.707): -0.58 %
2026-12-06 12:19:45  queue 12-06: one-way 300 rpm (moved outlet): free disk 22.6 GB
2026-12-06 12:19:46  bubble_oneway: set up segment_m071_300rpm_tube20_1way: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 484264 internal faces, sparger 4.464 mm2
2026-12-06 12:19:50  ntfy low: [kla] Solver finished: segment_m071_300rpm_tube20 | finished: N_p total 1.697, P_eps/P_shaft 0.52, checks OK
2026-12-06 12:21:46  ntfy low: [kla] Started: segment_m071_300rpm_tube20_1way | run started (scalarTransportFoam)
2026-12-06 12:28:28  bubble_oneway: segment_m071_300rpm_tube20_1way: run rc 0 after 8.7 min
2026-12-06 12:33:36  ntfy low: [kla] One-way 300 rpm (moved outlet) done | holdup 2.04e-04, a 0.408 m2/m3; alpha>1 cells 24
2026-12-06 12:33:36  queue 12-06: fifth core segment_m071_500rpm_tube20: free disk 22.0 GB
2026-12-06 12:33:43  ntfy default: [kla] F 300 attempt 1 stopped (fallback kept) | t = 0.37514 s; FOAM FATAL in the solver log; last solver log has no 'End' line near its end; max |U.water| 56.21 m/s > 5 x tip speed 0.41; trapped gas 6.8 %
2026-12-06 12:33:43  queue 12-06: residualAlpha check: free disk 22.1 GB
2026-12-06 12:33:58  ntfy low: [kla] Solver finished: segment_m071_300rpm_tube20_1way | finished at t = 6 s; no results file (expected for this case)
2026-12-06 12:35:02  E uncertainty: segment_m071_500rpm_tube20: solving (nice 10, governed)
2026-12-06 12:35:44  ntfy low: [kla] Started: mesh4_s071_2p_racheck | run started (reactingTwoPhaseEulerFoam)
2026-12-06 12:36:02  ntfy low: [kla] Started: segment_m071_500rpm_tube20 | run started (simpleFoam)
2026-12-06 12:55:16  ntfy low: [kla] Solver finished: segment_m071_500rpm_tube20 | finished: N_p total 1.609, P_eps/P_shaft 0.54, checks OK
2026-12-06 12:55:19  ntfy low: [kla] E: segment_m071_500rpm_tube20 done | N_p 1.609 (lower 0.935, upper 0.674); OK; 160013 cells; 0.3 h (0.0 h paused by the governor)
2026-12-06 12:55:19  E uncertainty: segment_m071_500rpm_tube20: OK, N_p 1.6088, 160013 cells, 0.33 h
2026-12-06 12:55:19  ntfy low: [kla] Moved-outlet ref 500 rpm | N_p 1.609 (OK)
2026-12-06 12:55:19  queue 12-06: fifth core segment_m071_400rpm_tube20: free disk 21.7 GB
2026-12-06 12:56:47  E uncertainty: segment_m071_400rpm_tube20: solving (nice 10, governed)
2026-12-06 12:57:48  ntfy low: [kla] Started: segment_m071_400rpm_tube20 | run started (simpleFoam)
2026-12-06 13:17:00  ntfy low: [kla] E: segment_m071_400rpm_tube20 done | N_p 1.641 (lower 0.954, upper 0.687); OK; 160013 cells; 0.3 h (0.0 h paused by the governor)
2026-12-06 13:17:00  E uncertainty: segment_m071_400rpm_tube20: OK, N_p 1.6407, 160013 cells, 0.33 h
2026-12-06 13:17:00  ntfy low: [kla] Moved-outlet ref 400 rpm | N_p 1.641 (OK)
2026-12-06 13:17:00  queue 12-06: one-way 500 rpm (moved outlet): free disk 21.3 GB
2026-12-06 13:17:02  bubble_oneway: set up segment_m071_500rpm_tube20_1way: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 484264 internal faces, sparger 4.464 mm2
2026-12-06 13:17:02  ntfy low: [kla] Solver finished: segment_m071_400rpm_tube20 | finished: N_p total 1.641, P_eps/P_shaft 0.53, checks OK
2026-12-06 13:18:00  E uncertainty: segment_d8_r21p1: paused for 60 min (slows the main jobs by 29 % > 15 %)
2026-12-06 13:19:02  ntfy low: [kla] Started: segment_m071_500rpm_tube20_1way | run started (scalarTransportFoam)
2026-12-06 13:23:50  ntfy default: [kla] Warning: torque jump: mesh4_s071_2p_racheck | impellerUpper torque -0.000841 N m is outside ±50 % of its recent mean -3.53e-05
2026-12-06 13:25:50  ntfy high: [kla] Divergence: mesh4_s071_2p_racheck | NaN or Inf in the solver log (divergence?)
2026-12-06 13:25:50  ntfy high: [kla] FOAM FATAL: mesh4_s071_2p_racheck | FOAM FATAL in the solver log
2026-12-06 13:26:45  bubble_oneway: segment_m071_500rpm_tube20_1way: run rc 0 after 9.7 min
2026-12-06 13:28:44  twophase_v3: mesh4_s071_2p_racheck: Allrun to 0.3 s ended rc 0 after 0.92 h  
2026-12-06 13:28:44  ntfy default: [kla] residualAlpha check | check could not be completed: production uses the original 1e-6 (+ temperature limit)
2026-12-06 13:28:45  ntfy default: [kla] F 300 rpm (moved outlet) started | residualAlpha 1e-06; 0.2 s check, then the 2 % stop rule
2026-12-06 13:28:45  queue 12-06: F 300 rpm: free disk 20.8 GB
2026-12-06 13:28:46  twophase_v3: built segment_m071_300rpm_tube20_2p: sparger 28 faces, A 4.464 mm2, U.air in 0.1057 m/s along [-0.707, -0.707, 0.0], start from cases/twophase_refs/segment_m071_300rpm_tube20/3000  
2026-12-06 13:30:01  ntfy low: [kla] Solver finished: mesh4_s071_2p_racheck | finished at t = 0.2957 s; no results file (expected for this case)
2026-12-06 13:30:46  ntfy low: [kla] Started: segment_m071_300rpm_tube20_2p | run started (reactingTwoPhaseEulerFoam)
2026-12-06 13:30:46  ntfy default: [kla] Warning: Courant: segment_m071_300rpm_tube20_2p | max Courant 0.04 > 3x its running median 0.01
2026-12-06 13:31:51  ntfy low: [kla] One-way 500 rpm (moved outlet) done | holdup 1.81e-04, a 0.362 m2/m3; alpha>1 cells 4
2026-12-06 13:31:51  queue 12-06: one-way 400 rpm (moved outlet): free disk 20.6 GB
2026-12-06 13:31:53  bubble_oneway: set up segment_m071_400rpm_tube20_1way: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 484264 internal faces, sparger 4.464 mm2
2026-12-06 13:33:14  ntfy low: [kla] Solver finished: segment_m071_500rpm_tube20_1way | finished at t = 6 s; no results file (expected for this case)
2026-12-06 13:33:53  ntfy low: [kla] Started: segment_m071_400rpm_tube20_1way | run started (scalarTransportFoam)
2026-12-06 13:40:47  ntfy default: [kla] Warning: torque jump: segment_m071_300rpm_tube20_2p | impellerLower torque -5.79e-05 N m is outside ±50 % of its recent mean 0.0012
2026-12-06 13:40:48  ntfy default: [kla] Warning: torque jump: segment_m071_300rpm_tube20_2p | impellerUpper torque -4.1e-05 N m is outside ±50 % of its recent mean 0.00121
2026-12-06 13:42:07  bubble_oneway: segment_m071_400rpm_tube20_1way: run rc 0 after 10.2 min
2026-12-06 13:48:05  ntfy low: [kla] Solver finished: segment_m071_400rpm_tube20_1way | finished at t = 6 s; no results file (expected for this case)
2026-12-06 13:51:52  ntfy low: [kla] One-way 400 rpm (moved outlet) done | holdup 1.91e-04, a 0.382 m2/m3; alpha>1 cells 10
2026-12-06 14:48:46  twophase_v3: segment_m071_300rpm_tube20_2p: Allrun to 0.2 s ended rc 0 after 1.33 h  
2026-12-06 14:48:46  ntfy low: [kla] Two-phase F: 0.2 s checks passed | inflow 10.00 mL/min (set 10), balance error +0.2 %
2026-12-06 14:48:46  twophase_v3: segment_m071_300rpm_tube20_2p: stopped 1 old watcher(s)  
2026-12-06 14:53:46  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.212 s  
2026-12-06 14:58:46  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.225 s  
2026-12-06 15:03:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.240 s  
2026-12-06 15:08:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.253 s  
2026-12-06 15:13:45  ntfy low: [kla] Solver finished: segment_d8_r21p1 | finished at t = 3000 s; no results file (expected for this case)
2026-12-06 15:13:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.265 s  
2026-12-06 15:14:24  ntfy low: [kla] E: segment_d8_r21p1 done | N_p 1.783 (lower 1.013, upper 0.770); OK; 890680 cells; 2.9 h (1.3 h paused by the governor)
2026-12-06 15:14:24  E uncertainty: segment_d8_r21p1: OK, N_p 1.7834, 890680 cells, 2.93 h
2026-12-06 15:14:24  ntfy default: [kla] Probe tests (moved probes) finished | d10_r22p1: OK
2026-12-06 15:14:24  ntfy high: [kla] Queue 12-06b finished | see STATUS.md
2026-12-06 15:18:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.278 s  
2026-12-06 15:23:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.293 s  
2026-12-06 15:28:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.306 s  
2026-12-06 15:33:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.320 s  
2026-12-06 15:38:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.333 s  
2026-12-06 15:43:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.347 s  
2026-12-06 15:48:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.361 s  
2026-12-06 15:53:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.374 s  
2026-12-06 15:58:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.388 s  
2026-12-06 16:03:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.402 s  
2026-12-06 16:08:48  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.416 s  
2026-12-06 16:13:48  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.430 s  
2026-12-06 16:18:48  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.443 s  
2026-12-06 16:23:48  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.457 s  
2026-12-06 16:28:48  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.470 s  
2026-12-06 16:33:03  ntfy high: [kla] FOAM FATAL: segment_m071_300rpm_tube20_2p | FOAM FATAL in the solver log
2026-12-06 16:33:03  ntfy default: [kla] Warning: torque jump: segment_m071_300rpm_tube20_2p | impellerUpper torque -0.000778 N m is outside ±50 % of its recent mean -3.53e-05
2026-12-06 16:33:48  twophase_v3: segment_m071_300rpm_tube20_2p: Allrun to 3.0 s ended rc 0 after 1.75 h  
2026-12-06 16:33:58  ntfy high: [kla] Two-phase F ended with problems | N_p gassed 2.06 vs gas-free 1.70 (ratio 1.21)
2026-12-06 16:33:58  ntfy high: [kla] F 300 (moved outlet) not usable | solver/driver rc 1
2026-12-06 16:33:58  queue 12-06: queue 12-06d finished
2026-12-06 16:35:14  ntfy low: [kla] Solver finished: segment_m071_300rpm_tube20_2p | finished at t = 0.4804 s; no results file (expected for this case)
2026-12-07 01:44:39  queue 12-06: F 300 rpm: free disk 20.9 GB
2026-12-07 01:44:39  twophase_v3: segment_m071_300rpm_tube20_2p: fix attempt 1 applied: blending none, continuous water  
2026-12-07 01:44:39  twophase_v3: segment_m071_300rpm_tube20_2p: diverged log moved to diverged_run/log.reactingTwoPhaseEulerFoam  
2026-12-07 01:44:39  ntfy low: [kla] F 300 fix 1 (no blending) started from 0.4 s | inflow 10.00 mL/min (set 10), balance error +0.2 %
2026-12-07 01:49:40  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.412 s  
2026-12-07 01:54:40  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.425 s  
2026-12-07 01:59:40  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.438 s  
2026-12-07 02:04:40  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.451 s  
2026-12-07 02:09:40  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.465 s  
2026-12-07 02:14:40  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.478 s  
2026-12-07 02:19:41  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.492 s  
2026-12-07 02:24:41  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.505 s; holdup +81.43 %, gassed N_p -5.14 % (last two 0.25 s windows)  
2026-12-07 02:29:41  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.518 s; holdup +68.93 %, gassed N_p -1.00 % (last two 0.25 s windows)  
2026-12-07 02:34:41  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.531 s; holdup +58.16 %, gassed N_p -0.01 % (last two 0.25 s windows)  
2026-12-07 02:39:41  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.544 s; holdup +48.65 %, gassed N_p +0.46 % (last two 0.25 s windows)  
2026-12-07 02:44:41  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.557 s; holdup +41.03 %, gassed N_p +0.74 % (last two 0.25 s windows)  
2026-12-07 02:49:41  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.571 s; holdup +34.74 %, gassed N_p +0.92 % (last two 0.25 s windows)  
2026-12-07 02:54:41  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.584 s; holdup +29.83 %, gassed N_p +1.06 % (last two 0.25 s windows)  
2026-12-07 02:59:41  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.597 s; holdup +25.81 %, gassed N_p +1.26 % (last two 0.25 s windows)  
2026-12-07 03:04:42  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.611 s; holdup +22.38 %, gassed N_p +1.48 % (last two 0.25 s windows)  
2026-12-07 03:09:42  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.624 s; holdup +19.51 %, gassed N_p +1.65 % (last two 0.25 s windows)  
2026-12-07 03:14:42  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.638 s; holdup +17.18 %, gassed N_p +1.78 % (last two 0.25 s windows)  
2026-12-07 03:19:42  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.651 s; holdup +15.32 %, gassed N_p +1.85 % (last two 0.25 s windows)  
2026-12-07 03:24:42  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.665 s; holdup +13.91 %, gassed N_p +1.85 % (last two 0.25 s windows)  
2026-12-07 03:29:42  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.679 s; holdup +12.92 %, gassed N_p +1.83 % (last two 0.25 s windows)  
2026-12-07 03:34:42  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.692 s; holdup +12.23 %, gassed N_p +1.79 % (last two 0.25 s windows)  
2026-12-07 03:39:43  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.705 s; holdup +11.77 %, gassed N_p +1.76 % (last two 0.25 s windows)  
2026-12-07 03:44:43  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.719 s; holdup +11.45 %, gassed N_p +1.74 % (last two 0.25 s windows)  
2026-12-07 03:49:43  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.733 s; holdup +11.22 %, gassed N_p +1.72 % (last two 0.25 s windows)  
2026-12-07 03:54:43  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.746 s; holdup +11.04 %, gassed N_p +1.72 % (last two 0.25 s windows)  
2026-12-07 03:59:43  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.759 s; holdup +10.91 %, gassed N_p +1.72 % (last two 0.25 s windows)  
2026-12-07 04:04:43  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.773 s; holdup +10.81 %, gassed N_p +1.71 % (last two 0.25 s windows)  
2026-12-07 04:09:44  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.786 s; holdup +10.72 %, gassed N_p +1.70 % (last two 0.25 s windows)  
2026-12-07 04:14:44  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.800 s; holdup +10.67 %, gassed N_p +1.68 % (last two 0.25 s windows)  
2026-12-07 04:19:44  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.813 s; holdup +10.61 %, gassed N_p +1.67 % (last two 0.25 s windows)  
2026-12-07 04:24:44  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.827 s; holdup +10.56 %, gassed N_p +1.65 % (last two 0.25 s windows)  
2026-12-07 04:29:44  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.840 s; holdup +10.49 %, gassed N_p +1.62 % (last two 0.25 s windows)  
2026-12-07 04:34:44  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.854 s; holdup +10.42 %, gassed N_p +1.58 % (last two 0.25 s windows)  
2026-12-07 04:39:45  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.867 s; holdup +10.31 %, gassed N_p +1.52 % (last two 0.25 s windows)  
2026-12-07 04:44:45  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.881 s; holdup +10.19 %, gassed N_p +1.46 % (last two 0.25 s windows)  
2026-12-07 04:49:45  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.894 s; holdup +10.06 %, gassed N_p +1.39 % (last two 0.25 s windows)  
2026-12-07 04:54:45  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.908 s; holdup +9.92 %, gassed N_p +1.33 % (last two 0.25 s windows)  
2026-12-07 04:59:45  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.921 s; holdup +9.77 %, gassed N_p +1.27 % (last two 0.25 s windows)  
2026-12-07 05:04:46  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.935 s; holdup +9.61 %, gassed N_p +1.21 % (last two 0.25 s windows)  
2026-12-07 05:09:46  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.948 s; holdup +9.42 %, gassed N_p +1.15 % (last two 0.25 s windows)  
2026-12-07 05:14:46  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.962 s; holdup +9.22 %, gassed N_p +1.09 % (last two 0.25 s windows)  
2026-12-07 05:19:46  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.976 s; holdup +8.98 %, gassed N_p +1.02 % (last two 0.25 s windows)  
2026-12-07 05:24:46  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 0.989 s; holdup +8.72 %, gassed N_p +0.96 % (last two 0.25 s windows)  
2026-12-07 05:29:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.003 s; holdup +8.44 %, gassed N_p +0.88 % (last two 0.25 s windows)  
2026-12-07 05:34:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.017 s; holdup +8.11 %, gassed N_p +0.81 % (last two 0.25 s windows)  
2026-12-07 05:39:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.031 s; holdup +7.77 %, gassed N_p +0.73 % (last two 0.25 s windows)  
2026-12-07 05:44:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.045 s; holdup +7.41 %, gassed N_p +0.65 % (last two 0.25 s windows)  
2026-12-07 05:49:47  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.059 s; holdup +7.03 %, gassed N_p +0.56 % (last two 0.25 s windows)  
2026-12-07 05:54:48  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.073 s; holdup +6.65 %, gassed N_p +0.47 % (last two 0.25 s windows)  
2026-12-07 05:59:48  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.086 s; holdup +6.27 %, gassed N_p +0.40 % (last two 0.25 s windows)  
2026-12-07 06:04:48  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.100 s; holdup +5.89 %, gassed N_p +0.33 % (last two 0.25 s windows)  
2026-12-07 06:09:48  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.114 s; holdup +5.53 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-07 06:14:48  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.128 s; holdup +5.16 %, gassed N_p +0.26 % (last two 0.25 s windows)  
2026-12-07 06:19:49  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.142 s; holdup +4.80 %, gassed N_p +0.23 % (last two 0.25 s windows)  
2026-12-07 06:24:49  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.156 s; holdup +4.43 %, gassed N_p +0.19 % (last two 0.25 s windows)  
2026-12-07 06:29:49  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.170 s; holdup +4.08 %, gassed N_p +0.16 % (last two 0.25 s windows)  
2026-12-07 06:34:49  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.184 s; holdup +3.74 %, gassed N_p +0.13 % (last two 0.25 s windows)  
2026-12-07 06:39:50  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.198 s; holdup +3.42 %, gassed N_p +0.12 % (last two 0.25 s windows)  
2026-12-07 06:44:50  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.212 s; holdup +3.12 %, gassed N_p +0.11 % (last two 0.25 s windows)  
2026-12-07 06:49:50  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.226 s; holdup +2.83 %, gassed N_p +0.10 % (last two 0.25 s windows)  
2026-12-07 06:54:50  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.240 s; holdup +2.55 %, gassed N_p +0.11 % (last two 0.25 s windows)  
2026-12-07 06:59:51  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.254 s; holdup +2.29 %, gassed N_p +0.13 % (last two 0.25 s windows)  
2026-12-07 07:04:51  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.268 s; holdup +2.04 %, gassed N_p +0.15 % (last two 0.25 s windows)  
2026-12-07 07:09:51  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule: t = 1.282 s; holdup +1.82 %, gassed N_p +0.18 % (last two 0.25 s windows)  
2026-12-07 07:09:51  twophase_v3: segment_m071_300rpm_tube20_2p: stop rule met -> stopAt writeNow  
2026-12-07 07:14:51  twophase_v3: segment_m071_300rpm_tube20_2p: Allrun to 3.0 s ended rc 0 after 5.50 h  
2026-12-07 07:15:11  ntfy high: [kla] Two-phase F finished | N_p gassed 1.81 (no two-phase gas-free value to compare)
2026-12-07 07:15:30  ntfy high: [kla] F held: carrying on with independent work | F 300 fix 1 not usable: trapped-gas flag: 11.0 % of the gas in cells with alpha > 0.3 after settling; no attempt 2; S2 stands on the one-way model (unvalidated vs two-phase)
2026-12-07 07:15:30  queue 12-06: queue 12-07 finished
2026-12-07 13:26:51  ntfy default: [kla] F 500 rpm started (moved outlet) | same settings as the accepted F 300 (no blending); 0.2 s check, then the 2 % stop rule (min 1 s, cap 3 s)
2026-12-07 13:26:51  queue 12-06: F 500 rpm: free disk 18.1 GB
2026-12-07 13:26:52  twophase_v3: built segment_m071_500rpm_tube20_2p: sparger 28 faces, A 4.464 mm2, U.air in 0.1057 m/s along [-0.707, -0.707, 0.0], start from cases/twophase_refs/segment_m071_500rpm_tube20/3000  
2026-12-07 13:26:52  twophase_v3: segment_m071_500rpm_tube20_2p: fix attempt 1 applied: blending none, continuous water  
2026-12-07 13:28:53  ntfy low: [kla] Started: segment_m071_500rpm_tube20_2p | run started (reactingTwoPhaseEulerFoam)
2026-12-07 13:28:53  ntfy default: [kla] Warning: Courant: segment_m071_500rpm_tube20_2p | max Courant 0.04 > 3x its running median 0.01
2026-12-07 13:38:56  ntfy default: [kla] Warning: torque jump: segment_m071_500rpm_tube20_2p | impellerLower torque -0.000152 N m is outside ±50 % of its recent mean 0.00291
2026-12-07 13:38:56  ntfy default: [kla] Warning: torque jump: segment_m071_500rpm_tube20_2p | impellerUpper torque -0.00011 N m is outside ±50 % of its recent mean 0.00293
2026-12-07 15:46:53  twophase_v3: segment_m071_500rpm_tube20_2p: Allrun to 0.2 s ended rc 0 after 2.33 h  
2026-12-07 15:46:54  ntfy low: [kla] Two-phase F: 0.2 s checks passed | inflow 10.00 mL/min (set 10), balance error +0.3 %
2026-12-07 15:46:54  twophase_v3: segment_m071_500rpm_tube20_2p: stopped 1 old watcher(s)  
2026-12-07 15:51:54  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.206 s  
2026-12-07 15:56:54  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.213 s  
2026-12-07 16:01:54  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.221 s  
2026-12-07 16:06:54  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.228 s  
2026-12-07 16:11:54  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.236 s  
2026-12-07 16:16:54  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.244 s  
2026-12-07 16:21:54  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.251 s  
2026-12-07 16:26:55  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.259 s  
2026-12-07 16:31:55  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.267 s  
2026-12-07 16:36:55  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.275 s  
2026-12-07 16:41:55  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.282 s  
2026-12-07 16:46:55  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.290 s  
2026-12-07 16:51:55  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.297 s  
2026-12-07 16:56:55  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.305 s  
2026-12-07 17:01:55  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.312 s  
2026-12-07 17:06:55  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.320 s  
2026-12-07 17:11:56  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.327 s  
2026-12-07 17:16:56  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.335 s  
2026-12-07 17:21:56  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.342 s  
2026-12-07 17:26:56  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.350 s  
2026-12-07 17:31:56  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.357 s  
2026-12-07 17:36:56  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.364 s  
2026-12-07 17:41:56  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.372 s  
2026-12-07 17:46:56  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.380 s  
2026-12-07 17:51:57  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.387 s  
2026-12-07 17:56:57  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.395 s  
2026-12-07 18:01:57  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.402 s  
2026-12-07 18:06:57  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.410 s  
2026-12-07 18:11:57  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.418 s  
2026-12-07 18:16:57  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.425 s  
2026-12-07 18:21:58  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.433 s  
2026-12-07 18:26:58  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.440 s  
2026-12-07 18:31:58  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.448 s  
2026-12-07 18:36:58  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.455 s  
2026-12-07 18:41:58  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.462 s  
2026-12-07 18:46:58  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.470 s  
2026-12-07 18:51:59  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.477 s  
2026-12-07 18:56:59  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.484 s  
2026-12-07 19:01:59  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.492 s  
2026-12-07 19:06:59  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.499 s  
2026-12-07 19:11:59  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.506 s; holdup +74.59 %, gassed N_p -2.10 % (last two 0.25 s windows)  
2026-12-07 19:16:59  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.513 s; holdup +68.06 %, gassed N_p -0.84 % (last two 0.25 s windows)  
2026-12-07 19:22:00  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.518 s; holdup +63.05 %, gassed N_p -0.46 % (last two 0.25 s windows)  
2026-12-07 19:27:00  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.525 s; holdup +57.17 %, gassed N_p -0.17 % (last two 0.25 s windows)  
2026-12-07 19:29:22  ntfy default: [kla] Warning: torque jump: segment_m071_500rpm_tube20_2p | impellerUpper torque 0.000102 N m is outside ±50 % of its recent mean -9.1e-05
2026-12-07 19:31:23  ntfy default: [kla] Warning: torque jump: segment_m071_500rpm_tube20_2p | impellerLower torque 8.16e-05 N m is outside ±50 % of its recent mean -0.000128
2026-12-07 19:32:00  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.526 s; holdup +57.08 %, gassed N_p +7.73 % (last two 0.25 s windows)  
2026-12-07 19:37:00  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.532 s; holdup +52.29 %, gassed N_p +8.72 % (last two 0.25 s windows)  
2026-12-07 19:42:00  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.539 s; holdup +47.55 %, gassed N_p +8.88 % (last two 0.25 s windows)  
2026-12-07 19:47:01  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.547 s; holdup +43.29 %, gassed N_p +8.99 % (last two 0.25 s windows)  
2026-12-07 19:52:01  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.554 s; holdup +39.59 %, gassed N_p +9.12 % (last two 0.25 s windows)  
2026-12-07 19:57:01  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.561 s; holdup +36.08 %, gassed N_p +9.28 % (last two 0.25 s windows)  
2026-12-07 20:02:01  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.568 s; holdup +32.96 %, gassed N_p +9.43 % (last two 0.25 s windows)  
2026-12-07 20:07:01  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.575 s; holdup +30.30 %, gassed N_p +9.54 % (last two 0.25 s windows)  
2026-12-07 20:12:02  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.582 s; holdup +27.80 %, gassed N_p +9.64 % (last two 0.25 s windows)  
2026-12-07 20:17:02  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.588 s; holdup +25.64 %, gassed N_p +9.71 % (last two 0.25 s windows)  
2026-12-07 20:22:02  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.594 s; holdup +23.84 %, gassed N_p +9.76 % (last two 0.25 s windows)  
2026-12-07 20:27:03  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.601 s; holdup +22.12 %, gassed N_p +9.79 % (last two 0.25 s windows)  
2026-12-07 20:32:03  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.607 s; holdup +20.56 %, gassed N_p +9.81 % (last two 0.25 s windows)  
2026-12-07 20:37:03  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.613 s; holdup +19.13 %, gassed N_p +9.82 % (last two 0.25 s windows)  
2026-12-07 20:42:03  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.619 s; holdup +17.90 %, gassed N_p +9.84 % (last two 0.25 s windows)  
2026-12-07 20:47:04  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.625 s; holdup +16.74 %, gassed N_p +9.86 % (last two 0.25 s windows)  
2026-12-07 20:52:04  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.631 s; holdup +15.65 %, gassed N_p +9.89 % (last two 0.25 s windows)  
2026-12-07 20:57:04  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.638 s; holdup +14.66 %, gassed N_p +9.92 % (last two 0.25 s windows)  
2026-12-07 21:02:04  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.643 s; holdup +13.81 %, gassed N_p +9.94 % (last two 0.25 s windows)  
2026-12-07 21:07:05  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.650 s; holdup +13.01 %, gassed N_p +9.96 % (last two 0.25 s windows)  
2026-12-07 21:12:05  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.656 s; holdup +12.34 %, gassed N_p +9.98 % (last two 0.25 s windows)  
2026-12-07 21:17:05  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.662 s; holdup +11.72 %, gassed N_p +9.99 % (last two 0.25 s windows)  
2026-12-07 21:22:06  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.668 s; holdup +11.22 %, gassed N_p +9.99 % (last two 0.25 s windows)  
2026-12-07 21:27:06  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.674 s; holdup +10.78 %, gassed N_p +9.99 % (last two 0.25 s windows)  
2026-12-07 21:32:06  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.680 s; holdup +10.36 %, gassed N_p +9.98 % (last two 0.25 s windows)  
2026-12-07 21:37:07  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.687 s; holdup +9.98 %, gassed N_p +9.96 % (last two 0.25 s windows)  
2026-12-07 21:42:07  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.694 s; holdup +9.63 %, gassed N_p +9.93 % (last two 0.25 s windows)  
2026-12-07 21:47:07  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.702 s; holdup +9.34 %, gassed N_p +9.90 % (last two 0.25 s windows)  
2026-12-07 21:52:07  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.708 s; holdup +9.11 %, gassed N_p +9.86 % (last two 0.25 s windows)  
2026-12-07 21:57:08  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.715 s; holdup +8.90 %, gassed N_p +9.83 % (last two 0.25 s windows)  
2026-12-07 22:02:08  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.722 s; holdup +8.72 %, gassed N_p +9.79 % (last two 0.25 s windows)  
2026-12-07 22:07:08  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.728 s; holdup +8.55 %, gassed N_p +9.74 % (last two 0.25 s windows)  
2026-12-07 22:12:09  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.735 s; holdup +8.39 %, gassed N_p +9.69 % (last two 0.25 s windows)  
2026-12-07 22:17:09  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.742 s; holdup +8.25 %, gassed N_p +9.63 % (last two 0.25 s windows)  
2026-12-07 22:21:59  ntfy default: [kla] Warning: Courant: segment_m071_500rpm_tube20_2p | max Courant 0.51 > 3x its running median 0.14
2026-12-07 22:22:09  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.748 s; holdup +8.15 %, gassed N_p +9.65 % (last two 0.25 s windows)  
2026-12-07 22:27:10  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.754 s; holdup +8.03 %, gassed N_p +9.60 % (last two 0.25 s windows)  
2026-12-07 22:32:10  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.761 s; holdup +7.91 %, gassed N_p +9.55 % (last two 0.25 s windows)  
2026-12-07 22:37:10  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.767 s; holdup +7.79 %, gassed N_p +9.49 % (last two 0.25 s windows)  
2026-12-07 22:42:11  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.772 s; holdup +7.72 %, gassed N_p +9.46 % (last two 0.25 s windows)  
2026-12-07 22:47:11  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.778 s; holdup +7.60 %, gassed N_p -7.23 % (last two 0.25 s windows)  
2026-12-07 22:52:11  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.784 s; holdup +7.51 %, gassed N_p -7.31 % (last two 0.25 s windows)  
2026-12-07 22:57:12  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.790 s; holdup +7.43 %, gassed N_p -7.38 % (last two 0.25 s windows)  
2026-12-07 23:02:12  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.795 s; holdup +7.34 %, gassed N_p -7.44 % (last two 0.25 s windows)  
2026-12-07 23:07:13  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.802 s; holdup +7.24 %, gassed N_p -7.50 % (last two 0.25 s windows)  
2026-12-07 23:12:13  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.809 s; holdup +7.15 %, gassed N_p -7.55 % (last two 0.25 s windows)  
2026-12-07 23:17:14  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.815 s; holdup +7.06 %, gassed N_p -7.58 % (last two 0.25 s windows)  
2026-12-07 23:22:14  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.822 s; holdup +6.97 %, gassed N_p -7.61 % (last two 0.25 s windows)  
2026-12-07 23:27:14  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.829 s; holdup +6.88 %, gassed N_p -7.64 % (last two 0.25 s windows)  
2026-12-07 23:32:14  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.836 s; holdup +6.80 %, gassed N_p -7.66 % (last two 0.25 s windows)  
2026-12-07 23:37:15  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.843 s; holdup +6.72 %, gassed N_p -7.69 % (last two 0.25 s windows)  
2026-12-07 23:42:15  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.850 s; holdup +6.64 %, gassed N_p -7.71 % (last two 0.25 s windows)  
2026-12-07 23:47:15  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.857 s; holdup +6.56 %, gassed N_p -7.73 % (last two 0.25 s windows)  
2026-12-07 23:52:16  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.864 s; holdup +6.49 %, gassed N_p -7.75 % (last two 0.25 s windows)  
2026-12-07 23:57:16  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.871 s; holdup +6.42 %, gassed N_p -7.77 % (last two 0.25 s windows)  
2026-12-08 00:02:16  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.878 s; holdup +6.36 %, gassed N_p -7.80 % (last two 0.25 s windows)  
2026-12-08 00:07:17  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.886 s; holdup +6.29 %, gassed N_p -7.83 % (last two 0.25 s windows)  
2026-12-08 00:12:17  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.894 s; holdup +6.22 %, gassed N_p -7.85 % (last two 0.25 s windows)  
2026-12-08 00:17:17  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.901 s; holdup +6.16 %, gassed N_p -7.88 % (last two 0.25 s windows)  
2026-12-08 00:22:18  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.909 s; holdup +6.11 %, gassed N_p -7.90 % (last two 0.25 s windows)  
2026-12-08 00:27:18  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.916 s; holdup +6.05 %, gassed N_p -7.91 % (last two 0.25 s windows)  
2026-12-08 00:32:18  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.924 s; holdup +6.00 %, gassed N_p -7.93 % (last two 0.25 s windows)  
2026-12-08 00:37:19  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.932 s; holdup +5.95 %, gassed N_p -7.93 % (last two 0.25 s windows)  
2026-12-08 00:42:19  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.939 s; holdup +5.90 %, gassed N_p -7.94 % (last two 0.25 s windows)  
2026-12-08 00:47:19  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.947 s; holdup +5.85 %, gassed N_p -7.93 % (last two 0.25 s windows)  
2026-12-08 00:52:20  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.955 s; holdup +5.80 %, gassed N_p -7.93 % (last two 0.25 s windows)  
2026-12-08 00:57:20  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.961 s; holdup +5.77 %, gassed N_p -7.91 % (last two 0.25 s windows)  
2026-12-08 01:02:20  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.969 s; holdup +5.74 %, gassed N_p -7.89 % (last two 0.25 s windows)  
2026-12-08 01:07:21  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.976 s; holdup +5.70 %, gassed N_p -7.87 % (last two 0.25 s windows)  
2026-12-08 01:12:21  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.983 s; holdup +5.66 %, gassed N_p -7.84 % (last two 0.25 s windows)  
2026-12-08 01:17:22  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.990 s; holdup +5.62 %, gassed N_p -7.81 % (last two 0.25 s windows)  
2026-12-08 01:18:03  queue 12-08: waiting for F 500 (driver pid 8508) to finish; nothing else runs meanwhile
2026-12-08 01:22:22  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 0.998 s; holdup +5.58 %, gassed N_p -7.94 % (last two 0.25 s windows)  
2026-12-08 01:27:22  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.005 s; holdup +5.54 %, gassed N_p -7.91 % (last two 0.25 s windows)  
2026-12-08 01:32:23  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.013 s; holdup +5.49 %, gassed N_p -7.86 % (last two 0.25 s windows)  
2026-12-08 01:37:23  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.021 s; holdup +5.46 %, gassed N_p -7.82 % (last two 0.25 s windows)  
2026-12-08 01:42:23  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.028 s; holdup +5.30 %, gassed N_p +0.08 % (last two 0.25 s windows)  
2026-12-08 01:47:24  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.036 s; holdup +5.27 %, gassed N_p +0.16 % (last two 0.25 s windows)  
2026-12-08 01:52:24  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.044 s; holdup +5.25 %, gassed N_p +0.23 % (last two 0.25 s windows)  
2026-12-08 01:57:25  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.051 s; holdup +5.22 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-08 02:02:25  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.059 s; holdup +5.21 %, gassed N_p +0.34 % (last two 0.25 s windows)  
2026-12-08 02:07:25  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.067 s; holdup +5.19 %, gassed N_p +0.38 % (last two 0.25 s windows)  
2026-12-08 02:12:26  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.074 s; holdup +5.18 %, gassed N_p +0.42 % (last two 0.25 s windows)  
2026-12-08 02:17:26  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.082 s; holdup +5.17 %, gassed N_p +0.44 % (last two 0.25 s windows)  
2026-12-08 02:22:26  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.090 s; holdup +5.16 %, gassed N_p +0.47 % (last two 0.25 s windows)  
2026-12-08 02:27:27  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.098 s; holdup +5.16 %, gassed N_p +0.50 % (last two 0.25 s windows)  
2026-12-08 02:32:27  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.105 s; holdup +5.15 %, gassed N_p +0.52 % (last two 0.25 s windows)  
2026-12-08 02:37:28  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.113 s; holdup +5.14 %, gassed N_p +0.55 % (last two 0.25 s windows)  
2026-12-08 02:42:28  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.121 s; holdup +5.14 %, gassed N_p +0.58 % (last two 0.25 s windows)  
2026-12-08 02:47:28  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.128 s; holdup +5.13 %, gassed N_p +0.62 % (last two 0.25 s windows)  
2026-12-08 02:52:29  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.136 s; holdup +5.12 %, gassed N_p +0.65 % (last two 0.25 s windows)  
2026-12-08 02:57:29  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.144 s; holdup +5.12 %, gassed N_p +0.69 % (last two 0.25 s windows)  
2026-12-08 03:02:30  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.152 s; holdup +5.11 %, gassed N_p +0.72 % (last two 0.25 s windows)  
2026-12-08 03:07:30  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.159 s; holdup +5.10 %, gassed N_p +0.75 % (last two 0.25 s windows)  
2026-12-08 03:12:30  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.167 s; holdup +5.09 %, gassed N_p +0.78 % (last two 0.25 s windows)  
2026-12-08 03:17:31  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.175 s; holdup +5.07 %, gassed N_p +0.80 % (last two 0.25 s windows)  
2026-12-08 03:22:31  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.183 s; holdup +5.06 %, gassed N_p +0.82 % (last two 0.25 s windows)  
2026-12-08 03:27:32  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.191 s; holdup +5.04 %, gassed N_p +0.84 % (last two 0.25 s windows)  
2026-12-08 03:32:32  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.199 s; holdup +5.02 %, gassed N_p +0.85 % (last two 0.25 s windows)  
2026-12-08 03:37:33  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.206 s; holdup +5.00 %, gassed N_p +0.85 % (last two 0.25 s windows)  
2026-12-08 03:42:33  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.215 s; holdup +4.98 %, gassed N_p +0.86 % (last two 0.25 s windows)  
2026-12-08 03:47:33  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.222 s; holdup +4.96 %, gassed N_p +0.86 % (last two 0.25 s windows)  
2026-12-08 03:52:34  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.230 s; holdup +4.94 %, gassed N_p +0.85 % (last two 0.25 s windows)  
2026-12-08 03:57:34  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.238 s; holdup +4.92 %, gassed N_p +0.84 % (last two 0.25 s windows)  
2026-12-08 04:02:35  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.245 s; holdup +4.92 %, gassed N_p +0.83 % (last two 0.25 s windows)  
2026-12-08 04:07:35  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.252 s; holdup +4.89 %, gassed N_p +0.93 % (last two 0.25 s windows)  
2026-12-08 04:12:36  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.260 s; holdup +4.88 %, gassed N_p +0.92 % (last two 0.25 s windows)  
2026-12-08 04:17:36  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.268 s; holdup +4.86 %, gassed N_p +0.90 % (last two 0.25 s windows)  
2026-12-08 04:22:36  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.276 s; holdup +4.84 %, gassed N_p +0.89 % (last two 0.25 s windows)  
2026-12-08 04:27:37  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.284 s; holdup +4.83 %, gassed N_p +0.87 % (last two 0.25 s windows)  
2026-12-08 04:32:37  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.292 s; holdup +4.82 %, gassed N_p +0.86 % (last two 0.25 s windows)  
2026-12-08 04:37:38  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.300 s; holdup +4.80 %, gassed N_p +0.84 % (last two 0.25 s windows)  
2026-12-08 04:42:38  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.308 s; holdup +4.78 %, gassed N_p +0.83 % (last two 0.25 s windows)  
2026-12-08 04:47:39  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.316 s; holdup +4.77 %, gassed N_p +0.81 % (last two 0.25 s windows)  
2026-12-08 04:52:39  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.324 s; holdup +4.75 %, gassed N_p +0.80 % (last two 0.25 s windows)  
2026-12-08 04:57:40  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.332 s; holdup +4.73 %, gassed N_p +0.79 % (last two 0.25 s windows)  
2026-12-08 05:02:40  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.341 s; holdup +4.71 %, gassed N_p +0.78 % (last two 0.25 s windows)  
2026-12-08 05:07:41  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.349 s; holdup +4.70 %, gassed N_p +0.77 % (last two 0.25 s windows)  
2026-12-08 05:12:41  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.357 s; holdup +4.68 %, gassed N_p +0.76 % (last two 0.25 s windows)  
2026-12-08 05:17:42  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.365 s; holdup +4.66 %, gassed N_p +0.74 % (last two 0.25 s windows)  
2026-12-08 05:22:42  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.373 s; holdup +4.65 %, gassed N_p +0.72 % (last two 0.25 s windows)  
2026-12-08 05:27:42  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.381 s; holdup +4.63 %, gassed N_p +0.70 % (last two 0.25 s windows)  
2026-12-08 05:32:43  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.388 s; holdup +4.62 %, gassed N_p +0.68 % (last two 0.25 s windows)  
2026-12-08 05:37:43  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.396 s; holdup +4.61 %, gassed N_p +0.66 % (last two 0.25 s windows)  
2026-12-08 05:42:44  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.404 s; holdup +4.60 %, gassed N_p +0.64 % (last two 0.25 s windows)  
2026-12-08 05:47:44  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.412 s; holdup +4.60 %, gassed N_p +0.63 % (last two 0.25 s windows)  
2026-12-08 05:52:45  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.419 s; holdup +4.60 %, gassed N_p +0.61 % (last two 0.25 s windows)  
2026-12-08 05:57:45  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.427 s; holdup +4.60 %, gassed N_p +0.60 % (last two 0.25 s windows)  
2026-12-08 06:02:46  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.435 s; holdup +4.60 %, gassed N_p +0.58 % (last two 0.25 s windows)  
2026-12-08 06:07:46  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.443 s; holdup +4.61 %, gassed N_p +0.57 % (last two 0.25 s windows)  
2026-12-08 06:12:47  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.451 s; holdup +4.61 %, gassed N_p +0.56 % (last two 0.25 s windows)  
2026-12-08 06:17:47  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.459 s; holdup +4.62 %, gassed N_p +0.55 % (last two 0.25 s windows)  
2026-12-08 06:22:48  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.467 s; holdup +4.62 %, gassed N_p +0.54 % (last two 0.25 s windows)  
2026-12-08 06:27:48  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.475 s; holdup +4.62 %, gassed N_p +0.53 % (last two 0.25 s windows)  
2026-12-08 06:32:49  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.482 s; holdup +4.63 %, gassed N_p +0.51 % (last two 0.25 s windows)  
2026-12-08 06:37:49  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.490 s; holdup +4.64 %, gassed N_p +0.50 % (last two 0.25 s windows)  
2026-12-08 06:42:50  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.498 s; holdup +4.65 %, gassed N_p +0.49 % (last two 0.25 s windows)  
2026-12-08 06:47:50  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.506 s; holdup +4.66 %, gassed N_p +0.48 % (last two 0.25 s windows)  
2026-12-08 06:52:51  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.514 s; holdup +4.67 %, gassed N_p +0.47 % (last two 0.25 s windows)  
2026-12-08 06:57:52  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.522 s; holdup +4.67 %, gassed N_p +0.45 % (last two 0.25 s windows)  
2026-12-08 07:02:52  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.529 s; holdup +4.68 %, gassed N_p +0.44 % (last two 0.25 s windows)  
2026-12-08 07:07:53  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.537 s; holdup +4.69 %, gassed N_p +0.43 % (last two 0.25 s windows)  
2026-12-08 07:12:53  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.545 s; holdup +4.70 %, gassed N_p +0.41 % (last two 0.25 s windows)  
2026-12-08 07:17:54  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.553 s; holdup +4.71 %, gassed N_p +0.41 % (last two 0.25 s windows)  
2026-12-08 07:22:54  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.561 s; holdup +4.71 %, gassed N_p +0.40 % (last two 0.25 s windows)  
2026-12-08 07:27:55  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.569 s; holdup +4.72 %, gassed N_p +0.39 % (last two 0.25 s windows)  
2026-12-08 07:32:55  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.577 s; holdup +4.72 %, gassed N_p +0.37 % (last two 0.25 s windows)  
2026-12-08 07:37:56  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.585 s; holdup +4.73 %, gassed N_p +0.36 % (last two 0.25 s windows)  
2026-12-08 07:42:56  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.593 s; holdup +4.73 %, gassed N_p +0.35 % (last two 0.25 s windows)  
2026-12-08 07:47:57  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.601 s; holdup +4.74 %, gassed N_p +0.34 % (last two 0.25 s windows)  
2026-12-08 07:52:58  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.608 s; holdup +4.75 %, gassed N_p +0.33 % (last two 0.25 s windows)  
2026-12-08 07:57:58  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.617 s; holdup +4.75 %, gassed N_p +0.32 % (last two 0.25 s windows)  
2026-12-08 08:02:59  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.625 s; holdup +4.76 %, gassed N_p +0.31 % (last two 0.25 s windows)  
2026-12-08 08:07:59  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.632 s; holdup +4.76 %, gassed N_p +0.31 % (last two 0.25 s windows)  
2026-12-08 08:13:00  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.640 s; holdup +4.76 %, gassed N_p +0.30 % (last two 0.25 s windows)  
2026-12-08 08:18:00  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.648 s; holdup +4.77 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-08 08:23:01  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.656 s; holdup +4.77 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-08 08:28:01  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.664 s; holdup +4.77 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-08 08:33:02  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.672 s; holdup +4.77 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-08 08:38:03  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.680 s; holdup +4.78 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-08 08:43:03  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.688 s; holdup +4.78 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-08 08:48:04  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.696 s; holdup +4.78 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-08 08:53:04  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.704 s; holdup +4.78 %, gassed N_p +0.28 % (last two 0.25 s windows)  
2026-12-08 08:58:05  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.712 s; holdup +4.78 %, gassed N_p +0.28 % (last two 0.25 s windows)  
2026-12-08 09:03:06  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.720 s; holdup +4.78 %, gassed N_p +0.28 % (last two 0.25 s windows)  
2026-12-08 09:08:06  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.728 s; holdup +4.78 %, gassed N_p +0.28 % (last two 0.25 s windows)  
2026-12-08 09:13:07  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.736 s; holdup +4.78 %, gassed N_p +0.28 % (last two 0.25 s windows)  
2026-12-08 09:18:07  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.744 s; holdup +4.76 %, gassed N_p +0.28 % (last two 0.25 s windows)  
2026-12-08 09:23:08  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.752 s; holdup +4.76 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-08 09:28:09  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.759 s; holdup +4.76 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-08 09:33:09  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.767 s; holdup +4.76 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-08 09:38:10  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.775 s; holdup +4.76 %, gassed N_p +0.29 % (last two 0.25 s windows)  
2026-12-08 09:40:41  ntfy default: [kla] Warning: Courant: segment_m071_500rpm_tube20_2p | max Courant 0.61 > 3x its running median 0.16
2026-12-08 09:43:10  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.782 s; holdup +4.77 %, gassed N_p +0.34 % (last two 0.25 s windows)  
2026-12-08 09:48:11  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.790 s; holdup +4.77 %, gassed N_p +0.34 % (last two 0.25 s windows)  
2026-12-08 09:53:12  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.798 s; holdup +4.77 %, gassed N_p +0.34 % (last two 0.25 s windows)  
2026-12-08 09:58:12  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.806 s; holdup +4.76 %, gassed N_p +0.33 % (last two 0.25 s windows)  
2026-12-08 10:03:13  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.814 s; holdup +4.76 %, gassed N_p +0.34 % (last two 0.25 s windows)  
2026-12-08 10:08:13  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.822 s; holdup +4.76 %, gassed N_p +0.34 % (last two 0.25 s windows)  
2026-12-08 10:13:14  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.829 s; holdup +4.76 %, gassed N_p +0.34 % (last two 0.25 s windows)  
2026-12-08 10:18:15  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.837 s; holdup +4.76 %, gassed N_p +0.35 % (last two 0.25 s windows)  
2026-12-08 10:23:15  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.845 s; holdup +4.76 %, gassed N_p +0.35 % (last two 0.25 s windows)  
2026-12-08 10:28:16  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.853 s; holdup +4.76 %, gassed N_p +0.36 % (last two 0.25 s windows)  
2026-12-08 10:33:17  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.861 s; holdup +4.76 %, gassed N_p +0.37 % (last two 0.25 s windows)  
2026-12-08 10:38:17  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.869 s; holdup +4.76 %, gassed N_p +0.37 % (last two 0.25 s windows)  
2026-12-08 10:43:18  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.877 s; holdup +4.76 %, gassed N_p +0.38 % (last two 0.25 s windows)  
2026-12-08 10:48:19  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.885 s; holdup +4.76 %, gassed N_p +0.39 % (last two 0.25 s windows)  
2026-12-08 10:53:19  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.892 s; holdup +4.76 %, gassed N_p +0.40 % (last two 0.25 s windows)  
2026-12-08 10:58:20  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.900 s; holdup +4.76 %, gassed N_p +0.40 % (last two 0.25 s windows)  
2026-12-08 11:03:21  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.908 s; holdup +4.76 %, gassed N_p +0.41 % (last two 0.25 s windows)  
2026-12-08 11:08:21  twophase_v3: segment_m071_500rpm_tube20_2p: stop rule: t = 1.915 s; holdup +4.76 %, gassed N_p +0.41 % (last two 0.25 s windows)  
2026-12-08 11:13:21  twophase_v3: segment_m071_500rpm_tube20_2p: Allrun to 3.0 s ended rc 0 after 19.44 h  
2026-12-08 11:13:51  ntfy high: [kla] Two-phase F ended with problems | N_p gassed 1.65 (no two-phase gas-free value to compare)
2026-12-08 11:14:39  queue 12-08: F 500: NOT usable: no stop-rule record in case.json (driver ended early); gassed N_p 1.649, holdup 2.35e-04, a 0.476 m2/m3, trapped share (excl. inlet) 11.0 %; 
2026-12-08 11:14:39  ntfy high: [kla] F 500 finished: NOT usable | no stop-rule record in case.json (driver ended early)
2026-12-08 11:14:44  ntfy low: [kla] Hub check updated | results/hub_pocket_geometry_check.md (trapped share by speed)
2026-12-08 11:14:44  queue 12-06: fifth core segment_m071_450rpm_tube20: free disk 34.8 GB
2026-12-08 11:15:20  ntfy low: [kla] Solver finished: segment_m071_500rpm_tube20_2p | finished at t = 1.923 s; no results file (expected for this case)
2026-12-08 11:15:31  ntfy high: [kla] F 500 stopped: NOT usable | (a) free-gas holdup +4.5 % between windows (limit 2 %)
2026-12-08 11:15:55  E uncertainty: segment_m071_450rpm_tube20: solving (nice 10, governed)
2026-12-08 11:16:55  ntfy low: [kla] Started: segment_m071_450rpm_tube20 | run started (simpleFoam)
2026-12-08 11:18:19  ntfy default: [kla] Queue paused | F 500: stopped, NOT usable (acceptance rule failed)
2026-12-09 02:01:35  ntfy low: [kla] E: segment_m071_450rpm_tube20 done | N_p 1.623 (lower 0.943, upper 0.679); OK; 160013 cells; 14.8 h (0.0 h paused by the governor)
2026-12-09 02:01:35  E uncertainty: segment_m071_450rpm_tube20: OK, N_p 1.6228, 160013 cells, 14.76 h
2026-12-09 02:01:35  ntfy low: [kla] S3 reference 450 rpm done | N_p 1.623 (OK, 160013 cells)
2026-12-09 02:01:35  queue 12-06: one-way 450 rpm 6 mL/min: free disk 42.7 GB
2026-12-09 02:01:35  queue 12-06: one-way 450 rpm 20 mL/min: free disk 42.7 GB
2026-12-09 02:01:36  bubble_oneway: set up segment_m071_450rpm_tube20_q6_1way: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 484264 internal faces, sparger 4.464 mm2
2026-12-09 02:01:36  bubble_oneway: set up segment_m071_450rpm_tube20_q20_1way: u_slip 0.2985 m/s (Re 1287, C_D 0.440), 484264 internal faces, sparger 4.464 mm2
2026-12-09 02:02:07  ntfy low: [kla] Solver finished: segment_m071_450rpm_tube20 | finished: N_p total 1.623, P_eps/P_shaft 0.53, checks OK
2026-12-09 02:03:37  ntfy low: [kla] Started: segment_m071_450rpm_tube20_q6_1way | run started (scalarTransportFoam)
2026-12-09 02:03:37  ntfy low: [kla] Started: segment_m071_450rpm_tube20_q20_1way | run started (scalarTransportFoam)
2026-12-09 02:10:16  bubble_oneway: segment_m071_450rpm_tube20_q20_1way: run rc 0 after 8.7 min
2026-12-09 02:10:28  bubble_oneway: segment_m071_450rpm_tube20_q6_1way: run rc 0 after 8.9 min
2026-12-09 02:15:26  ntfy low: [kla] One-way 450 rpm 20 mL/min done | holdup 3.65e-04, a 0.73 m2/m3, gas balance +0.08 %, inflow 20.00 mL/min
2026-12-09 02:15:36  ntfy low: [kla] One-way 450 rpm 6 mL/min done | holdup 1.14e-04, a 0.228 m2/m3, gas balance +0.08 %, inflow 6.00 mL/min
2026-12-09 02:15:48  ntfy low: [kla] Solver finished: segment_m071_450rpm_tube20_q6_1way | finished at t = 6 s; no results file (expected for this case)
2026-12-09 02:15:48  ntfy low: [kla] Solver finished: segment_m071_450rpm_tube20_q20_1way | finished at t = 6 s; no results file (expected for this case)
2026-12-09 02:16:25  ntfy default: [kla] S3 gas-rate predictions | measured 2.12 (6) / 4.60 (20 mL/min), ratio 2.17
2026-12-09 02:16:25  queue 12-06: d: SST and zones at mesh 1.41: free disk 41.9 GB
2026-12-09 02:16:25  E uncertainty: sst_m141: solving (nice 10, governed)
2026-12-09 02:17:26  ntfy low: [kla] Started: sst_m141 | run started (simpleFoam)
2026-12-09 02:21:22  E uncertainty: zones_m141: solving (nice 10, governed)
2026-12-09 02:22:22  ntfy low: [kla] Started: zones_m141 | run started (simpleFoam)
2026-12-09 03:46:42  ntfy low: [kla] Solver finished: zones_m141 | finished at t = 3000 s; no results file (expected for this case)
2026-12-09 03:46:46  ntfy low: [kla] Solver finished: sst_m141 | finished at t = 3000 s; no results file (expected for this case)
2026-12-09 03:46:56  ntfy low: [kla] E: zones_m141 done | N_p 1.885 (lower 1.055, upper 0.830); OK; 865246 cells; 1.4 h (0.0 h paused by the governor)
2026-12-09 03:46:56  E uncertainty: zones_m141: OK, N_p 1.8849, 865246 cells, 1.41 h
2026-12-09 05:10:31  ntfy low: [kla] E: sst_m141 done | N_p 1.903 (lower 1.094, upper 0.809); FAILED-CHECKS; 800706 cells; 2.9 h (0.0 h paused by the governor)
2026-12-09 05:10:31  E uncertainty: sst_m141: FAILED-CHECKS, N_p 1.9028, 800706 cells, 2.88 h
2026-12-09 05:10:31  ntfy default: [kla] SST and zones at mesh 1.41 done | sst_m141: N_p 1.903 (+1.3 % vs k-ε base), FAILED-CHECKS
2026-12-09 05:10:31  ntfy high: [kla] Queue 12-08 finished | F 500: no stop-rule record in case.json (driver ended early); gassed N_p 1.649, holdup 2.35e-04, a 0.476 m2/m3, trapped share (excl. inlet) 11.0 %
2026-12-09 05:10:31  queue 12-08: queue 12-08 finished (main steps): F 500: no stop-rule record in case.json (driver ended early); gassed N_p 1.649, holdup 2.35e-04, a 0.476 m2/m3, trapped share (excl. inlet) 11.0 % | not run: F 500 not usable | S3: Table 2 | S2 fixed d_b: 6 mL/min 1.67 (-2.2σ), 20 mL/min 3.65 (-3.0σ), ratio 2.19; Table 2 | S2b break-up, cap 4 mm: 6 mL/min 1.81 (-1.5σ), 20 mL/min 4.12 (-1.5σ), ratio 2.27; Fig. 1a | S2 fixed d_b: 6 mL/min 1.76 (-1.8σ), 20 mL/min 4.12 (-1.5σ), ratio 2.34; Fig. 1a | S2b break-up, cap 4 mm: 6 mL/min 1.97 (-0.7σ), 20 mL/min 4.82 (+0.7σ), ratio 2.45 | SST/zones m1.41: sst_m141: N_p 1.903 (+1.3 % vs k-ε base), FAILED-CHECKS; zones_m141: N_p 1.885 (+0.3 % vs k-ε base), OK | rounded hub: skipped: no worst-cell or kink flag; nearest wall of the pocket cells: impellerUpper_blades 174, impellerUpper_hub 2; 170 beside the hub, 6 above or below it; gas 99 % under the blades. The trap is at the blade roots, not at the hub ends, so a rounded hub would not test it
2026-12-09 05:10:31  queue 12-08: queue 12-08 finished
2026-12-09 09:29:11  ntfy low: [kla] [kla] SST attempt 2 started | sst_m141 from 6000 to 10000
2026-12-09 09:29:11  SST attempt 2: started (6000 -> 10000, relax U 0.5, k/omega 0.5, cap 2.0 h)
2026-12-09 11:17:02  ntfy low: [kla] [kla] SST attempt 2 done | N_p 1.916 ± 3.8 % (+2.0 % vs k-eps 1.879)
2026-12-09 11:17:02  SST attempt 2: done: FAILED-CHECKS, N_p 1.9164
