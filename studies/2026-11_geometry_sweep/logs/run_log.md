# Run log, studies/2026-11_geometry_sweep

2026-11-20 16:18:20  rung2s_noPlate: start (steady, serial; prerequisite of studies/2026-11_geometry_sweep)
2026-11-20 16:20:31  rung2s_noPlate: finished (Time = 1779)
2026-11-20 16:20:31  rung3e_plate: start (steady, serial; prerequisite of studies/2026-11_geometry_sweep)
2026-11-20 16:39:33  rung3e_plate: finished (Time = 3000)
2026-11-20 16:39:34  controls_20261120.py -> results/controls_20261120.md
2026-11-20 16:39:34  sparge-plate controls finished
2026-11-20 16:40:01  bridge: plate controls done; starting B1 (solve) and B2 (mesh, check, solve)
2026-11-20 16:41:32  B2: mesh WARN (interface |n.theta| max 0.498); solve started by hand after the mesh_quality_v2 crash (see error_log)
2026-11-20 16:59:09  B1: ended (rc 0)
2026-11-20 16:59:17  B1: mesh WARN, checks OK-WARN
2026-11-20 16:59:17  B2: ended (mesh_quality failed)
2026-11-20 16:59:17  bridge: done; waiting for the user before the sweep
2026-11-20 17:01:43  bridge report written (results/bridge_report.md); waiting for the user (volume rule, interface WARN, B2 decomposition) before the sweep
2026-11-20 23:16:45  B2a: mesh (surface for 200 mL)
2026-11-20 23:16:45  B2: mesh (surface for 200 mL)
2026-11-20 23:16:45  B2c: mesh (surface for 200 mL)
2026-11-20 23:16:45  B2b: mesh (surface for 200 mL)
2026-11-20 23:17:13  B2b: final H = 67.846 mm (spec 67.52 mm), liquid 199.6630 mL (-0.169 %) (rc 2)
2026-11-20 23:17:15  B2a: final H = 68.815 mm (spec 67.52 mm), liquid 198.6617 mL (-0.669 %) (rc 2)
2026-11-20 23:17:18  B2c: final H = 69.223 mm (spec 67.52 mm), liquid 198.2400 mL (-0.880 %) (rc 2)
2026-11-20 23:17:18  B2: final H = 69.269 mm (spec 67.52 mm), liquid 198.1919 mL (-0.904 %) (rc 2)
2026-11-20 23:17:18  B2b: mesh PASS 
2026-11-20 23:17:21  B2a: mesh PASS 
2026-11-20 23:17:24  B2c: mesh PASS 
2026-11-20 23:17:24  B2: mesh PASS 
2026-11-20 23:18:15  B2b: done, checks FAILED-CHECKS, N_p total 1.9394707758035485
2026-11-20 23:18:15  B2a: done, checks FAILED-CHECKS, N_p total 1.8395799868938565
2026-11-20 23:18:15  B2c: done, checks FAILED-CHECKS, N_p total 1.829314078104448
2026-11-20 23:18:15  B2: done, checks FAILED-CHECKS, N_p total 1.8312002727176184
2026-11-20 23:18:59  splits stopped by hand: mesh_v2 volume loop did not re-mesh (see error_log); fixed, restarting
2026-11-20 23:18:59  B2: mesh (surface for 200 mL)
2026-11-20 23:18:59  B2a: mesh (surface for 200 mL)
2026-11-20 23:18:59  B2b: mesh (surface for 200 mL)
2026-11-20 23:18:59  B2c: mesh (surface for 200 mL)
2026-11-20 23:19:52  B2b: final H = 67.629 mm (spec 67.52 mm), liquid 200.0005 mL (+0.000 %) (rc 0)
2026-11-20 23:19:56  B2a: final H = 67.958 mm (spec 67.52 mm), liquid 200.0142 mL (+0.007 %) (rc 0)
2026-11-20 23:19:57  B2b: mesh PASS 
2026-11-20 23:20:00  B2c: final H = 68.100 mm (spec 67.52 mm), liquid 200.0267 mL (+0.013 %) (rc 0)
2026-11-20 23:20:01  B2a: mesh PASS 
2026-11-20 23:20:01  B2: final H = 68.116 mm (spec 67.52 mm), liquid 200.0273 mL (+0.014 %) (rc 0)
2026-11-20 23:20:06  B2c: mesh PASS 
2026-11-20 23:20:07  B2: mesh PASS 
2026-11-20 23:41:36  B2b: done, checks OK, N_p total 1.7826107788101373
2026-11-20 23:42:00  B2a: done, checks OK, N_p total 1.756498075117141
2026-11-20 23:42:10  B2c: done, checks OK, N_p total 1.7868858257204674
2026-11-20 23:42:25  B2: done, checks OK, N_p total 1.7888033703602106
2026-11-20 23:42:25  splits: done; waiting for the user (no sweep)
2026-11-20 23:42:53  night: splits finished; writing the decomposition report
2026-11-20 23:42:55  results/bridge_splits_report.md written
results/ladder.csv: 3 rows replaced, 9 appended
2026-11-20 23:42:55  tube rule: sweep with the sparge outlet at r = 0.008 m (results/sweep_baseline_rule.md)
2026-11-20 23:42:55  sweep: start 4 cases, 4 serial jobs side by side, sparge outlet r = 8 mm
2026-11-20 23:42:55  th30_t1_w0.30: build + mesh
2026-11-20 23:42:55  th35_t1_w0.30: build + mesh
2026-11-20 23:42:55  th40_t1_w0.30: build + mesh
2026-11-20 23:42:55  th45_t1_w0.30: build + mesh
2026-11-20 23:44:16  th30_t1_w0.30: ERROR mesh check FAIL: tube-zone clearance 0.917 mm < 1 mm
2026-11-20 23:44:18  th45_t1_w0.30: ERROR mesh check FAIL: tube-zone clearance 0.917 mm < 1 mm
2026-11-20 23:44:18  th40_t1_w0.30: ERROR mesh check FAIL: tube-zone clearance 0.917 mm < 1 mm -- same error class in >= 3 cases: STOPPING the sweep (systematic?)
2026-11-20 23:44:20  th35_t1_w0.30: ERROR mesh check FAIL: tube-zone clearance 0.917 mm < 1 mm -- same error class in >= 3 cases: STOPPING the sweep (systematic?)
2026-11-20 23:44:20  sweep: finished (STOPPED: systematic error)
2026-11-20 23:44:20  sweep first batch (4 cases): 1 min wall; projected total for 36 cases 0.21 h; failed in batch: 4; driver rc 3
2026-11-20 23:44:20  sweep STOPPED after the first batch (projection > 6 h, >= 2 failures, or systematic): waiting for the user
2026-11-21 00:19:53  B2 (clearance 1.25 mm): mesh
2026-11-21 00:19:53  sweep: start 4 cases, 4 serial jobs side by side, sparge outlet r = 8 mm
2026-11-21 00:19:53  th30_t1_w0.30: build + mesh
2026-11-21 00:19:53  th35_t1_w0.30: build + mesh
2026-11-21 00:19:53  th40_t1_w0.30: build + mesh
2026-11-21 00:19:53  th45_t1_w0.30: build + mesh
2026-11-21 00:21:13  B2: mesh PASS tube-zone 1.2524 mm
2026-11-21 00:21:25  th30_t1_w0.30: mesh PASS (250706 cells); solving
2026-11-21 00:21:26  th40_t1_w0.30: mesh PASS (250472 cells); solving
2026-11-21 00:21:27  th45_t1_w0.30: mesh PASS (250206 cells); solving
2026-11-21 00:21:27  th35_t1_w0.30: mesh PASS (250642 cells); solving
2026-11-21 00:48:08  B2: done, checks OK, N_p total 1.7882714523187326
2026-11-21 00:48:13  driver run_sweep3.sh took over (new limits: sweep projection must end by 09:30; all work by 10:00)
2026-11-21 00:49:04  th40_t1_w0.30: done, N_p 1.77705, P_eps/P_shaft 0.6978, M 0.9629, OK, 0.49 h
2026-11-21 00:49:20  th30_t1_w0.30: done, N_p 1.1173, P_eps/P_shaft 0.6275, M 0.912, OK, 0.49 h
2026-11-21 00:50:06  th45_t1_w0.30: done, N_p 2.1559, P_eps/P_shaft 0.7235, M 0.9613, OK, 0.50 h
2026-11-21 00:50:08  th35_t1_w0.30: done, N_p 1.42795, P_eps/P_shaft 0.6633, M 0.9248, OK, 0.50 h
2026-11-21 00:50:08  sweep: finished
2026-11-21 00:50:13  sweep first batch (4 cases, B2 alongside): 30 min wall; projected end of all 36 cases 04:52 (limit 09:30); failed in batch: 0; systematic: 0
2026-11-21 00:50:13  sweep: continuing with the remaining 32 cases
2026-11-21 00:50:13  sweep: start 32 cases, 4 serial jobs side by side, sparge outlet r = 8 mm
2026-11-21 00:50:13  th30_t1_w0.40: build + mesh
2026-11-21 00:50:13  th35_t1_w0.40: build + mesh
2026-11-21 00:50:13  th40_t1_w0.40: build + mesh
2026-11-21 00:50:13  th45_t1_w0.40: build + mesh
2026-11-21 00:52:04  th30_t1_w0.40: mesh PASS (258715 cells); solving
2026-11-21 00:52:05  th45_t1_w0.40: mesh PASS (257522 cells); solving
2026-11-21 00:52:06  th35_t1_w0.40: mesh PASS (258593 cells); solving
2026-11-21 00:52:08  th40_t1_w0.40: mesh PASS (257753 cells); solving
2026-11-21 01:02:09  post-sweep chain prepared (sweep_report.py, run_candidate.sh, mixing_v2.py, final_report.py, finish_status.py, post_sweep_chain.sh); tested: candidate meshing at 250 / 117.5 mL, tracer on B2, report on synthetic data
2026-11-21 01:17:26  th40_t1_w0.40: done, N_p 2.00127, P_eps/P_shaft 0.7265, M 0.9718, OK, 0.45 h
2026-11-21 01:17:26  th30_t1_w0.50: build + mesh
2026-11-21 01:17:39  th45_t1_w0.40: done, N_p 2.46573, P_eps/P_shaft 0.7497, M 0.9881, OK, 0.46 h
2026-11-21 01:17:39  th35_t1_w0.50: build + mesh
2026-11-21 01:17:48  th35_t1_w0.40: done, N_p 1.56982, P_eps/P_shaft 0.6907, M 0.9483, OK, 0.46 h
2026-11-21 01:17:48  th40_t1_w0.50: build + mesh
2026-11-21 01:18:12  th30_t1_w0.40: done, N_p 1.21149, P_eps/P_shaft 0.6493, M 0.9074, OK, 0.47 h
2026-11-21 01:18:12  th45_t1_w0.50: build + mesh
2026-11-21 01:19:06  th30_t1_w0.50: mesh PASS (266929 cells); solving
2026-11-21 01:19:18  th35_t1_w0.50: mesh PASS (267264 cells); solving
2026-11-21 01:19:27  th40_t1_w0.50: mesh PASS (266053 cells); solving
2026-11-21 01:19:50  th45_t1_w0.50: mesh PASS (265625 cells); solving
2026-11-21 01:46:16  th40_t1_w0.50: done, N_p 2.15797, P_eps/P_shaft 0.7448, M 0.9702, OK, 0.47 h
2026-11-21 01:46:16  th30_t1.2_w0.30: build + mesh
2026-11-21 01:46:38  th35_t1_w0.50: done, N_p 1.68061, P_eps/P_shaft 0.7095, M 0.9576, OK, 0.48 h
2026-11-21 01:46:38  th35_t1.2_w0.30: build + mesh
2026-11-21 01:46:48  th30_t1_w0.50: done, N_p 1.27965, P_eps/P_shaft 0.6651, M 0.9157, OK, 0.49 h
2026-11-21 01:46:48  th40_t1.2_w0.30: build + mesh
2026-11-21 01:46:55  th45_t1_w0.50: done, N_p 2.69816, P_eps/P_shaft 0.767, M 1.0, OK, 0.48 h
2026-11-21 01:46:55  th45_t1.2_w0.30: build + mesh
2026-11-21 01:47:47  th30_t1.2_w0.30: mesh PASS (250959 cells); solving
2026-11-21 01:48:06  th35_t1.2_w0.30: mesh PASS (250636 cells); solving
2026-11-21 01:48:15  th40_t1.2_w0.30: mesh PASS (250366 cells); solving
2026-11-21 01:48:21  th45_t1.2_w0.30: mesh PASS (249886 cells); solving
2026-11-21 02:12:21  th30_t1.2_w0.30: done, N_p 1.18349, P_eps/P_shaft 0.6273, M 0.9101, OK, 0.43 h
2026-11-21 02:12:21  th30_t1.2_w0.40: build + mesh
2026-11-21 02:13:10  th35_t1.2_w0.30: done, N_p 1.48628, P_eps/P_shaft 0.6604, M 0.9197, OK, 0.44 h
2026-11-21 02:13:10  th35_t1.2_w0.40: build + mesh
2026-11-21 02:13:29  th40_t1.2_w0.30: done, N_p 1.83711, P_eps/P_shaft 0.693, M 0.9653, OK, 0.45 h
2026-11-21 02:13:29  th40_t1.2_w0.40: build + mesh
2026-11-21 02:13:39  th45_t1.2_w0.30: done, N_p 2.21, P_eps/P_shaft 0.7203, M 0.957, OK, 0.45 h
2026-11-21 02:13:39  th45_t1.2_w0.40: build + mesh
2026-11-21 02:13:58  th30_t1.2_w0.40: mesh PASS (258634 cells); solving
2026-11-21 02:14:43  th35_t1.2_w0.40: mesh PASS (258485 cells); solving
2026-11-21 02:15:03  th40_t1.2_w0.40: mesh PASS (258245 cells); solving
2026-11-21 02:15:14  th45_t1.2_w0.40: mesh PASS (257724 cells); solving
2026-11-21 02:39:45  th30_t1.2_w0.40: done, N_p 1.2692, P_eps/P_shaft 0.6481, M 0.8942, OK, 0.46 h
2026-11-21 02:39:45  th30_t1.2_w0.50: build + mesh
2026-11-21 02:40:10  th35_t1.2_w0.40: done, N_p 1.62289, P_eps/P_shaft 0.6874, M 0.9342, OK, 0.45 h
2026-11-21 02:40:10  th35_t1.2_w0.50: build + mesh
2026-11-21 02:40:18  th40_t1.2_w0.40: done, N_p 2.03382, P_eps/P_shaft 0.7231, M 0.948, OK, 0.45 h
2026-11-21 02:40:18  th40_t1.2_w0.50: build + mesh
2026-11-21 02:40:39  th45_t1.2_w0.40: done, N_p 2.49022, P_eps/P_shaft 0.7472, M 0.9827, OK, 0.45 h
2026-11-21 02:40:39  th45_t1.2_w0.50: build + mesh
2026-11-21 02:41:29  th30_t1.2_w0.50: mesh PASS (267515 cells); solving
2026-11-21 02:41:48  th35_t1.2_w0.50: mesh PASS (267105 cells); solving
2026-11-21 02:41:54  th40_t1.2_w0.50: mesh PASS (266472 cells); solving
2026-11-21 02:42:17  th45_t1.2_w0.50: mesh PASS (265971 cells); solving
2026-11-21 03:07:44  th40_t1.2_w0.50: done, N_p 2.18287, P_eps/P_shaft 0.743, M 0.9689, OK, 0.46 h
2026-11-21 03:07:44  th30_t1.5_w0.30: build + mesh
2026-11-21 03:08:25  th35_t1.2_w0.50: done, N_p 1.72366, P_eps/P_shaft 0.7049, M 0.9329, OK, 0.47 h
2026-11-21 03:08:25  th35_t1.5_w0.30: build + mesh
2026-11-21 03:08:33  th30_t1.2_w0.50: done, N_p 1.32477, P_eps/P_shaft 0.661, M 0.8949, OK, 0.48 h
2026-11-21 03:08:33  th40_t1.5_w0.30: build + mesh
2026-11-21 03:08:36  th45_t1.2_w0.50: done, N_p 2.73004, P_eps/P_shaft 0.7642, M 1.0, OK, 0.47 h
2026-11-21 03:08:36  th45_t1.5_w0.30: build + mesh
2026-11-21 03:09:18  th30_t1.5_w0.30: mesh PASS (251781 cells); solving
2026-11-21 03:09:53  th35_t1.5_w0.30: mesh PASS (251229 cells); solving
2026-11-21 03:10:02  th40_t1.5_w0.30: mesh PASS (251136 cells); solving
2026-11-21 03:10:06  th45_t1.5_w0.30: mesh PASS (250537 cells); solving
2026-11-21 03:32:53  th30_t1.5_w0.30: done, N_p 1.30606, P_eps/P_shaft 0.6249, M 0.8734, OK, 0.42 h
2026-11-21 03:32:53  th30_t1.5_w0.40: build + mesh
2026-11-21 03:34:22  th35_t1.5_w0.30: done, N_p 1.59674, P_eps/P_shaft 0.6597, M 0.8824, OK, 0.43 h
2026-11-21 03:34:22  th35_t1.5_w0.40: build + mesh
2026-11-21 03:34:32  th30_t1.5_w0.40: mesh PASS (259511 cells); solving
2026-11-21 03:34:56  th45_t1.5_w0.30: done, N_p 2.31012, P_eps/P_shaft 0.7248, M 0.9452, OK, 0.44 h
2026-11-21 03:34:56  th40_t1.5_w0.40: build + mesh
2026-11-21 03:34:58  th40_t1.5_w0.30: done, N_p 1.92402, P_eps/P_shaft 0.6938, M 0.9428, OK, 0.44 h
2026-11-21 03:34:58  th45_t1.5_w0.40: build + mesh
2026-11-21 03:35:58  th35_t1.5_w0.40: mesh PASS (258832 cells); solving
2026-11-21 03:36:31  th40_t1.5_w0.40: mesh PASS (258646 cells); solving
2026-11-21 03:36:35  th45_t1.5_w0.40: mesh PASS (258131 cells); solving
2026-11-21 03:59:46  th30_t1.5_w0.40: done, N_p 1.35736, P_eps/P_shaft 0.6422, M 0.8588, OK, 0.45 h
2026-11-21 03:59:46  th30_t1.5_w0.50: build + mesh
2026-11-21 04:00:46  th35_t1.5_w0.40: done, N_p 1.70713, P_eps/P_shaft 0.6822, M 0.8933, OK, 0.44 h
2026-11-21 04:00:46  th35_t1.5_w0.50: build + mesh
2026-11-21 04:00:56  th40_t1.5_w0.40: done, N_p 2.1184, P_eps/P_shaft 0.7213, M 0.9521, OK, 0.43 h
2026-11-21 04:00:56  th40_t1.5_w0.50: build + mesh
2026-11-21 04:01:30  th30_t1.5_w0.50: mesh PASS (268170 cells); solving
2026-11-21 04:01:45  th45_t1.5_w0.40: done, N_p 2.5562, P_eps/P_shaft 0.7446, M 0.9627, OK, 0.45 h
2026-11-21 04:01:45  th45_t1.5_w0.50: build + mesh
2026-11-21 04:02:27  th35_t1.5_w0.50: mesh PASS (267372 cells); solving
2026-11-21 04:02:36  th40_t1.5_w0.50: mesh PASS (266864 cells); solving
2026-11-21 04:03:27  th45_t1.5_w0.50: mesh PASS (266098 cells); solving
2026-11-21 04:28:35  th30_t1.5_w0.50: done, N_p 1.40212, P_eps/P_shaft 0.6528, M 0.8713, OK, 0.48 h
2026-11-21 04:28:44  th35_t1.5_w0.50: done, N_p 1.78403, P_eps/P_shaft 0.6977, M 0.9125, OK, 0.47 h
2026-11-21 04:29:39  th45_t1.5_w0.50: done, N_p 2.75434, P_eps/P_shaft 0.761, M 0.9931, OK, 0.47 h
2026-11-21 04:29:45  th40_t1.5_w0.50: done, N_p 2.22333, P_eps/P_shaft 0.739, M 0.9582, OK, 0.48 h
2026-11-21 04:29:45  sweep: finished
2026-11-21 04:29:45  sweep: remaining cases finished (driver rc 0)
2026-11-21 04:30:53  sweep report written (results/geometry_sweep_sweep_part.md, mesh_quality_report.md, candidates.json)
2026-11-21 04:30:53  th30_t1_w0.50_250mL_441rpm: build + mesh
2026-11-21 04:30:53  th30_t1.5_w0.30_250mL_441rpm: build + mesh
2026-11-21 04:30:53  th30_t1.5_w0.40_250mL_441rpm: build + mesh
2026-11-21 04:30:53  th30_t1.2_w0.50_250mL_441rpm: build + mesh
2026-11-21 04:32:20  th30_t1.5_w0.30_250mL_441rpm: final H = 84.362 mm (spec 67.52 mm), liquid 249.9950 mL (-0.002 %) (rc 0)
2026-11-21 04:32:23  th30_t1.5_w0.40_250mL_441rpm: final H = 84.425 mm (spec 67.52 mm), liquid 249.9934 mL (-0.003 %) (rc 0)
2026-11-21 04:32:27  th30_t1_w0.50_250mL_441rpm: final H = 84.384 mm (spec 67.52 mm), liquid 249.9947 mL (-0.002 %) (rc 0)
2026-11-21 04:32:28  th30_t1.5_w0.30_250mL_441rpm: mesh PASS 
2026-11-21 04:32:29  th30_t1.2_w0.50_250mL_441rpm: final H = 84.426 mm (spec 67.52 mm), liquid 249.9936 mL (-0.003 %) (rc 0)
2026-11-21 04:32:30  th30_t1.5_w0.40_250mL_441rpm: mesh PASS 
2026-11-21 04:32:35  th30_t1_w0.50_250mL_441rpm: mesh PASS 
2026-11-21 04:32:36  th30_t1.2_w0.50_250mL_441rpm: mesh PASS 
2026-11-21 04:59:09  th30_t1.5_w0.30_250mL_441rpm: steady done, checks OK, N_p total 1.2999275223673565
2026-11-21 04:59:10  th30_t1.5_w0.30_250mL_441rpm: tracer (frozen flow, Sc_t 0.7 / 0.9, 15 s)
2026-11-21 05:00:43  th30_t1.5_w0.40_250mL_441rpm: steady done, checks OK, N_p total 1.3371388354935538
2026-11-21 05:00:43  th30_t1.5_w0.40_250mL_441rpm: tracer (frozen flow, Sc_t 0.7 / 0.9, 15 s)
2026-11-21 05:01:31  th30_t1_w0.50_250mL_441rpm: steady done, checks OK, N_p total 1.238711488105812
2026-11-21 05:01:31  th30_t1_w0.50_250mL_441rpm: tracer (frozen flow, Sc_t 0.7 / 0.9, 15 s)
2026-11-21 05:02:15  th30_t1.2_w0.50_250mL_441rpm: steady done, checks OK, N_p total 1.2801128777154638
2026-11-21 05:02:15  th30_t1.2_w0.50_250mL_441rpm: tracer (frozen flow, Sc_t 0.7 / 0.9, 15 s)
2026-11-21 05:44:45  th30_t1.5_w0.30_250mL_441rpm: mixing done (theta95 CoV Sc_t 0.7: 3.7 s; 0.9: 4.12 s)
2026-11-21 05:45:53  th30_t1_w0.50_250mL_441rpm: mixing done (theta95 CoV Sc_t 0.7: 3.3 s; 0.9: 3.56 s)
2026-11-21 05:47:01  th30_t1.5_w0.40_250mL_441rpm: mixing done (theta95 CoV Sc_t 0.7: 3.6 s; 0.9: 3.8 s)
2026-11-21 05:49:35  th30_t1.2_w0.50_250mL_441rpm: mixing done (theta95 CoV Sc_t 0.7: 3.36 s; 0.9: 3.58 s)
2026-11-21 05:49:35  th30_t1.5_w0.40_117mL_441rpm: build + mesh
2026-11-21 05:49:35  th30_t1_w0.50_117mL_441rpm: build + mesh
2026-11-21 05:49:35  th30_t1.5_w0.30_117mL_441rpm: build + mesh
2026-11-21 05:49:35  th30_t1.2_w0.50_117mL_441rpm: build + mesh
2026-11-21 05:50:19  th30_t1.5_w0.30_117mL_441rpm: final H = 40.918 mm (spec 67.52 mm), liquid 117.5030 mL (+0.003 %) (rc 0)
2026-11-21 05:50:21  th30_t1.5_w0.40_117mL_441rpm: final H = 40.951 mm (spec 67.52 mm), liquid 117.5025 mL (+0.002 %) (rc 0)
2026-11-21 05:50:23  th30_t1_w0.50_117mL_441rpm: final H = 40.930 mm (spec 67.52 mm), liquid 117.5029 mL (+0.002 %) (rc 0)
2026-11-21 05:50:24  th30_t1.2_w0.50_117mL_441rpm: final H = 40.952 mm (spec 67.52 mm), liquid 117.5025 mL (+0.002 %) (rc 0)
2026-11-21 05:50:24  th30_t1.5_w0.30_117mL_441rpm: mesh PASS 
2026-11-21 05:50:26  th30_t1.5_w0.40_117mL_441rpm: mesh PASS 
2026-11-21 05:50:27  th30_t1_w0.50_117mL_441rpm: mesh PASS 
2026-11-21 05:50:28  th30_t1.2_w0.50_117mL_441rpm: mesh PASS 
2026-11-21 06:02:29  th30_t1.5_w0.30_117mL_441rpm: steady done, checks OK-WARN, N_p total 0.6344709077871713
2026-11-21 06:03:22  th30_t1.2_w0.50_117mL_441rpm: steady done, checks OK-WARN, N_p total 0.6463734143395184
2026-11-21 06:03:33  th30_t1.5_w0.40_117mL_441rpm: steady done, checks OK-WARN, N_p total 0.6720131294294948
2026-11-21 06:03:38  th30_t1_w0.50_117mL_441rpm: steady done, checks OK-WARN, N_p total 0.6247326486211309
2026-11-21 06:03:38  results/geometry_sweep_report.md written
2026-11-21 06:03:38  STATUS.md and ladder rows updated
2026-11-21 06:03:38  post-sweep chain done
2026-11-21 06:04:58  report reviewed; final_report.py: 117.5 mL OK-WARN explained (single-impeller mark only), derived-geometry heading level; report regenerated
2026-11-21 17:13:42  sensitivity_report.py: GP sensitivities, N_p at 45°, probe theta95 -> results/sensitivity_report.md, included in geometry_sweep_report.md (no new runs)
2026-11-21 18:40:04  geometry_sweep_report.md rebuilt (with the sensitivity section); short summary for the professor: results/geometry_sweep_summary.md
2026-11-21 18:41:26  sweep: start 3 cases, 3 serial jobs side by side, sparge outlet r = 8 mm
2026-11-21 18:41:26  th45_t1.2_w0.15: build + mesh
2026-11-21 18:41:26  th45_t1.2_w0.20: build + mesh
2026-11-21 18:41:26  th45_t1.2_w0.25: build + mesh
2026-11-21 18:42:56  th45_t1.2_w0.15: mesh PASS (239327 cells); solving
2026-11-21 18:42:57  th45_t1.2_w0.20: mesh PASS (242794 cells); solving
2026-11-21 18:42:59  th45_t1.2_w0.25: mesh PASS (246464 cells); solving
2026-11-21 19:05:56  th45_t1.2_w0.20: done, N_p 1.7194, P_eps/P_shaft 0.6805, M 0.9764, OK, 0.41 h
2026-11-21 19:06:28  th45_t1.2_w0.15: done, N_p 1.4897, P_eps/P_shaft 0.6454, M 0.9022, OK, 0.42 h
2026-11-21 19:07:19  th45_t1.2_w0.25: done, N_p 1.99083, P_eps/P_shaft 0.7073, M 0.9477, OK, 0.43 h
2026-11-21 19:07:19  sweep: finished
2026-11-21 19:13:00  B2b_zones: mesh (surface for 200 mL)
2026-11-21 19:13:51  B2b_zones: final H = 67.631 mm (spec 67.52 mm), liquid 199.9997 mL (-0.000 %) (rc 0)
2026-11-21 19:13:57  B2b_zones: mesh PASS 
2026-11-21 19:32:27  B2b_zones: done, checks OK, N_p total 1.8039584659375945
2026-11-21 19:40:10  AMI weights check (cases/candidates/*_AMI_wcheck, serial 25 steps, AMIWeights): 24 of ~9000 faces per interface have weight < 0.9, all at r 2.16-2.38 mm (the ring next to the shaft on the AMI end caps); none > 1.1. Full AMI run started (user option: check weights, then run)
2026-11-21 19:42:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.064 s; window change Lower: 0/28 revs; Upper: 0/28 revs
2026-11-21 19:44:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.129 s; window change Lower: 0/28 revs; Upper: 0/28 revs
2026-11-21 19:46:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.196 s; window change Lower: 1/28 revs; Upper: 1/28 revs
2026-11-21 19:48:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.263 s; window change Lower: 1/28 revs; Upper: 1/28 revs
2026-11-21 19:50:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.328 s; window change Lower: 2/28 revs; Upper: 2/28 revs
2026-11-21 19:52:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.390 s; window change Lower: 2/28 revs; Upper: 2/28 revs
2026-11-21 19:54:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.450 s; window change Lower: 3/28 revs; Upper: 3/28 revs
2026-11-21 19:54:24  disk: user freed space outside this session (contents not stated); keep folders checked intact; deleted on the user's instruction: rung3t_cylindrical/processor*, rung3t_staircase/processor*, AMI_wcheck (4.43 GB); free 70 GB (results/disk_audit.md)
2026-11-21 19:56:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.512 s; window change Lower: 3/28 revs; Upper: 3/28 revs
2026-11-21 19:58:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.574 s; window change Lower: 4/28 revs; Upper: 4/28 revs
2026-11-21 20:00:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.634 s; window change Lower: 4/28 revs; Upper: 4/28 revs
2026-11-21 20:02:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.699 s; window change Lower: 5/28 revs; Upper: 5/28 revs
2026-11-21 20:04:10  ntfy phone notifications for the AMI run: scripts/ami_notify.py (watcher beside run_ami.sh; driver untouched); test notification sent 19:59
2026-11-21 20:04:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.760 s; window change Lower: 5/28 revs; Upper: 5/28 revs
2026-11-21 20:06:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.825 s; window change Lower: 6/28 revs; Upper: 6/28 revs
2026-11-21 20:08:04  AMI rule change (user): if the torque has not settled by the 12 s cap, inject the tracer at 12 s anyway; label the results 'torque not settled' with the torque over the last 4 s (ami_v2.py inject/analyse; the running settle phase is unaffected). Watcher restarted with the new messages; test notification 2 sent
2026-11-21 20:08:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.887 s; window change Lower: 6/28 revs; Upper: 6/28 revs
2026-11-21 20:10:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 0.949 s; window change Lower: 6/28 revs; Upper: 6/28 revs
2026-11-21 20:12:06  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_AMI: run started (pimpleFoam)
2026-11-21 20:12:10  ntfy sent (rc 0): CFD test 3: run watcher active on the AMI case (divergence, errors, phases; max 1 alert per type per 15 min)
2026-11-21 20:12:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.012 s; window change Lower: 7/28 revs; Upper: 7/28 revs
2026-11-21 20:12:19  run watcher scripts/watch_run.py + scripts/notify.sh (topic config/ntfy_topic) started on the AMI case (replaces ami_notify.py); rule for all future long runs in the study CLAUDE.md
2026-11-21 20:14:07  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_AMI: run started (pimpleFoam)
2026-11-21 20:14:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.074 s; window change Lower: 7/28 revs; Upper: 7/28 revs
2026-11-21 20:16:07  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_AMI: run started (pimpleFoam)
2026-11-21 20:16:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.140 s; window change Lower: 8/28 revs; Upper: 8/28 revs
2026-11-21 20:18:08  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_AMI: run started (pimpleFoam)
2026-11-21 20:18:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.204 s; window change Lower: 8/28 revs; Upper: 8/28 revs
2026-11-21 20:20:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.266 s; window change Lower: 9/28 revs; Upper: 9/28 revs
2026-11-21 20:22:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.330 s; window change Lower: 9/28 revs; Upper: 9/28 revs
2026-11-21 20:22:39  watcher fixed (log identity = inode + birth time, not ctime; state in CASE/.watch_state.json; phases once per run; flock) and restarted on the AMI case without a new 'run started'
2026-11-21 20:24:12  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.395 s; window change Lower: 10/28 revs; Upper: 10/28 revs
2026-11-21 20:26:13  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.460 s; window change Lower: 10/28 revs; Upper: 10/28 revs
2026-11-21 20:28:13  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.526 s; window change Lower: 11/28 revs; Upper: 11/28 revs
2026-11-21 20:30:13  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.593 s; window change Lower: 11/28 revs; Upper: 11/28 revs
2026-11-21 20:32:13  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.659 s; window change Lower: 12/28 revs; Upper: 12/28 revs
2026-11-21 20:34:13  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.726 s; window change Lower: 12/28 revs; Upper: 12/28 revs
2026-11-21 20:36:13  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.791 s; window change Lower: 13/28 revs; Upper: 13/28 revs
2026-11-21 20:38:13  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.856 s; window change Lower: 13/28 revs; Upper: 13/28 revs
2026-11-21 20:40:13  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.921 s; window change Lower: 14/28 revs; Upper: 14/28 revs
2026-11-21 20:42:13  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 1.987 s; window change Lower: 14/28 revs; Upper: 14/28 revs
2026-11-21 20:44:13  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.054 s; window change Lower: 15/28 revs; Upper: 15/28 revs
2026-11-21 20:46:13  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.120 s; window change Lower: 15/28 revs; Upper: 15/28 revs
2026-11-21 20:48:13  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.186 s; window change Lower: 16/28 revs; Upper: 16/28 revs
2026-11-21 20:50:14  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.253 s; window change Lower: 16/28 revs; Upper: 16/28 revs
2026-11-21 20:52:14  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.320 s; window change Lower: 17/28 revs; Upper: 17/28 revs
2026-11-21 20:54:14  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.386 s; window change Lower: 17/28 revs; Upper: 17/28 revs
2026-11-21 20:56:14  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.453 s; window change Lower: 18/28 revs; Upper: 18/28 revs
2026-11-21 20:58:14  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.519 s; window change Lower: 18/28 revs; Upper: 18/28 revs
2026-11-21 21:00:14  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.585 s; window change Lower: 19/28 revs; Upper: 19/28 revs
2026-11-21 21:02:14  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.652 s; window change Lower: 19/28 revs; Upper: 19/28 revs
2026-11-21 21:04:14  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.719 s; window change Lower: 19/28 revs; Upper: 19/28 revs
2026-11-21 21:06:14  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.785 s; window change Lower: 20/28 revs; Upper: 20/28 revs
2026-11-21 21:08:15  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.851 s; window change Lower: 20/28 revs; Upper: 20/28 revs
2026-11-21 21:10:15  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.918 s; window change Lower: 21/28 revs; Upper: 21/28 revs
2026-11-21 21:12:15  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 2.984 s; window change Lower: 21/28 revs; Upper: 21/28 revs
2026-11-21 21:14:15  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.048 s; window change Lower: 22/28 revs; Upper: 22/28 revs
2026-11-21 21:16:15  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.115 s; window change Lower: 22/28 revs; Upper: 22/28 revs
2026-11-21 21:18:15  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.181 s; window change Lower: 23/28 revs; Upper: 23/28 revs
2026-11-21 21:20:15  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.247 s; window change Lower: 23/28 revs; Upper: 23/28 revs
2026-11-21 21:22:16  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.314 s; window change Lower: 24/28 revs; Upper: 24/28 revs
2026-11-21 21:24:16  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.381 s; window change Lower: 24/28 revs; Upper: 24/28 revs
2026-11-21 21:26:16  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.447 s; window change Lower: 25/28 revs; Upper: 25/28 revs
2026-11-21 21:28:16  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.514 s; window change Lower: 25/28 revs; Upper: 25/28 revs
2026-11-21 21:30:16  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.580 s; window change Lower: 26/28 revs; Upper: 26/28 revs
2026-11-21 21:32:16  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.647 s; window change Lower: 26/28 revs; Upper: 26/28 revs
2026-11-21 21:34:16  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.713 s; window change Lower: 27/28 revs; Upper: 27/28 revs
2026-11-21 21:36:17  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.780 s; window change Lower: 27/28 revs; Upper: 27/28 revs
2026-11-21 21:38:17  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.847 s; window change Lower: 3.77 % (28 revs); Upper: 2.00 % (28 revs)
2026-11-21 21:40:17  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.914 s; window change Lower: 3.77 % (28 revs); Upper: 2.00 % (28 revs)
2026-11-21 21:42:17  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 3.981 s; window change Lower: 4.56 % (29 revs); Upper: 2.58 % (29 revs)
2026-11-21 21:44:17  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.048 s; window change Lower: 4.56 % (29 revs); Upper: 2.58 % (29 revs)
2026-11-21 21:46:17  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.116 s; window change Lower: 5.25 % (30 revs); Upper: 3.33 % (30 revs)
2026-11-21 21:48:18  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.184 s; window change Lower: 5.25 % (30 revs); Upper: 3.33 % (30 revs)
2026-11-21 21:50:18  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.251 s; window change Lower: 5.81 % (31 revs); Upper: 4.45 % (31 revs)
2026-11-21 21:52:18  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.319 s; window change Lower: 5.81 % (31 revs); Upper: 4.45 % (31 revs)
2026-11-21 21:54:18  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.387 s; window change Lower: 6.65 % (32 revs); Upper: 5.62 % (32 revs)
2026-11-21 21:56:18  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.455 s; window change Lower: 6.65 % (32 revs); Upper: 5.62 % (32 revs)
2026-11-21 21:58:19  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.522 s; window change Lower: 7.62 % (33 revs); Upper: 6.54 % (33 revs)
2026-11-21 22:00:19  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.589 s; window change Lower: 7.62 % (33 revs); Upper: 6.54 % (33 revs)
2026-11-21 22:02:19  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.656 s; window change Lower: 8.26 % (34 revs); Upper: 7.21 % (34 revs)
2026-11-21 22:04:19  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.723 s; window change Lower: 8.26 % (34 revs); Upper: 7.21 % (34 revs)
2026-11-21 22:06:19  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.790 s; window change Lower: 8.61 % (35 revs); Upper: 7.58 % (35 revs)
2026-11-21 22:08:20  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.856 s; window change Lower: 8.61 % (35 revs); Upper: 7.58 % (35 revs)
2026-11-21 22:10:20  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.923 s; window change Lower: 8.89 % (36 revs); Upper: 7.70 % (36 revs)
2026-11-21 22:12:20  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 4.991 s; window change Lower: 8.89 % (36 revs); Upper: 7.70 % (36 revs)
2026-11-21 22:14:20  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.058 s; window change Lower: 9.17 % (37 revs); Upper: 7.88 % (37 revs)
2026-11-21 22:16:20  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.125 s; window change Lower: 9.17 % (37 revs); Upper: 7.88 % (37 revs)
2026-11-21 22:18:21  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.193 s; window change Lower: 9.62 % (38 revs); Upper: 8.44 % (38 revs)
2026-11-21 22:20:21  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.261 s; window change Lower: 9.62 % (38 revs); Upper: 8.44 % (38 revs)
2026-11-21 22:22:21  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.328 s; window change Lower: 10.08 % (39 revs); Upper: 9.20 % (39 revs)
2026-11-21 22:24:21  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.396 s; window change Lower: 10.08 % (39 revs); Upper: 9.20 % (39 revs)
2026-11-21 22:26:22  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.463 s; window change Lower: 10.32 % (40 revs); Upper: 9.86 % (40 revs)
2026-11-21 22:28:22  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.530 s; window change Lower: 10.32 % (40 revs); Upper: 9.86 % (40 revs)
2026-11-21 22:30:22  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.597 s; window change Lower: 10.20 % (41 revs); Upper: 10.25 % (41 revs)
2026-11-21 22:32:22  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.660 s; window change Lower: 10.20 % (41 revs); Upper: 10.25 % (41 revs)
2026-11-21 22:34:23  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.727 s; window change Lower: 9.66 % (42 revs); Upper: 10.14 % (42 revs)
2026-11-21 22:36:23  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.793 s; window change Lower: 9.66 % (42 revs); Upper: 10.14 % (42 revs)
2026-11-21 22:38:23  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.859 s; window change Lower: 8.71 % (43 revs); Upper: 9.48 % (43 revs)
2026-11-21 22:38:46  rung4c_gasOff chain: waiting for the AMI driver (pid 76241) to end
2026-11-21 22:40:23  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.923 s; window change Lower: 8.71 % (43 revs); Upper: 9.48 % (43 revs)
2026-11-21 22:42:24  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 5.989 s; window change Lower: 7.31 % (44 revs); Upper: 8.42 % (44 revs)
2026-11-21 22:44:24  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 6.054 s; window change Lower: 7.31 % (44 revs); Upper: 8.42 % (44 revs)
2026-11-21 22:46:24  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 6.121 s; window change Lower: 7.31 % (44 revs); Upper: 8.42 % (44 revs)
2026-11-21 22:48:24  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 6.187 s; window change Lower: 5.65 % (45 revs); Upper: 6.58 % (45 revs)
2026-11-21 22:50:25  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 6.253 s; window change Lower: 5.65 % (45 revs); Upper: 6.58 % (45 revs)
2026-11-21 22:52:25  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 6.320 s; window change Lower: 3.73 % (46 revs); Upper: 4.50 % (46 revs)
2026-11-21 22:54:25  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 6.386 s; window change Lower: 3.73 % (46 revs); Upper: 4.50 % (46 revs)
2026-11-21 22:56:25  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 6.452 s; window change Lower: 1.74 % (47 revs); Upper: 2.73 % (47 revs)
2026-11-21 22:58:26  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 6.519 s; window change Lower: 1.74 % (47 revs); Upper: 2.73 % (47 revs)
2026-11-21 23:00:26  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 6.585 s; window change Lower: 0.04 % (48 revs); Upper: 1.41 % (48 revs)
2026-11-21 23:00:27  th30_t1.5_w0.40_250mL_441rpm_AMI settle: criterion met; stopAt writeNow
2026-11-21 23:00:52  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_AMI: torque settled at t ≈ 6.585 s
2026-11-21 23:02:27  th30_t1.5_w0.40_250mL_441rpm_AMI settle: t = 6.587 s; window change Lower: 0.04 % (48 revs); Upper: 1.41 % (48 revs)
2026-11-21 23:02:27  th30_t1.5_w0.40_250mL_441rpm_AMI settle: pimpleFoam rc 0; settled True; latest written time 6.58655 s
2026-11-21 23:02:29  th30_t1.5_w0.40_250mL_441rpm_AMI inject: tracer slug set at t = 6.58655 s; running to mixed + 2 s (at least 6 s, at most 10 s)
2026-11-21 23:02:53  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_AMI: tracer injected at t = 6.59 s
2026-11-21 23:04:30  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:06:30  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:08:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:10:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:12:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:14:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:16:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:18:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:20:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:22:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:24:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:26:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:28:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:30:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:32:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:34:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:36:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:38:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:40:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:42:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:44:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:46:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:48:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:50:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:52:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:54:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:56:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-21 23:58:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:00:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:02:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:04:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:06:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:08:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:10:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:12:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:14:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:16:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:18:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:20:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:22:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:24:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:26:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:28:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:30:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:32:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:34:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:36:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:38:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:40:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:42:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:44:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:46:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:48:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:50:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:52:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:54:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:56:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 00:58:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:00:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:02:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:04:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:06:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:08:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:10:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:12:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:14:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:16:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:18:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:20:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:22:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:24:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:26:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:28:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:30:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:32:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:34:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:36:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:38:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:40:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:42:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:44:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:46:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:48:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:50:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:52:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:54:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:56:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 01:58:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:00:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:02:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:04:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:06:31  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:08:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:10:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:12:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:14:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:16:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:18:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:20:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:22:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:24:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:26:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:28:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:30:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:32:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:34:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:36:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:38:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:40:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:42:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:44:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:46:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:48:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:50:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:52:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:54:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:56:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 02:58:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:00:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:02:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:04:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:06:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:08:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:10:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:12:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:14:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:16:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:18:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:20:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:22:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:24:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:26:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:28:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:30:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:32:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:34:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:36:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:38:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:40:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:42:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:44:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:46:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:48:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:50:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:52:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:54:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:56:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 03:58:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 04:00:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 04:02:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 04:02:32  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: pimpleFoam rc 0; stopped on the mixing criterion: False
2026-11-22 04:02:34  AMI driver finished
2026-11-22 04:03:21  rung4c_gasOff chain: AMI driver ended; starting the gas-off control
2026-11-22 04:03:21  rung4c_gasOff chain: Allrun started (run.pid 91388)
2026-11-22 04:03:47  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_AMI: finished: N_p total 1.483; θ95 volume n/a / n/a s (Sc_t 0.7/0.9)
2026-11-22 04:05:21  rung4c_gasOff chain: watchers started (rung4_watchdog; watch_run pid 92134)
2026-11-22 04:05:22  ntfy sent (rc 0): CFD rung4c_gasOff: run started (reactingTwoPhaseEulerFoam)
2026-11-22 04:15:23  ntfy sent (rc 0): CFD rung4c_gasOff: impellerLower torque -3.97e-05 N m is outside ±50 % of its recent mean -2.32e-05
2026-11-22 04:15:23  ntfy sent (rc 0): CFD rung4c_gasOff: impellerUpper torque -3.79e-05 N m is outside ±50 % of its recent mean -2.16e-05
2026-11-22 06:06:23  th30_t1.5_w0.40_250mL_441rpm_AMI tracer-rerun chain: waiting for the gas-off chain (pid 82712) to end
2026-11-22 06:21:37  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 20 steps (now 0.1)
2026-11-22 06:37:39  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 1449 steps (now 0.1)
2026-11-22 06:53:41  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 2993 steps (now 0.11)
2026-11-22 07:09:44  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 4538 steps (now 0.11)
2026-11-22 07:25:46  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 6084 steps (now 0.11)
2026-11-22 07:41:49  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 7645 steps (now 0.11)
2026-11-22 07:57:51  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 9199 steps (now 0.11)
2026-11-22 08:13:53  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 10760 steps (now 0.11)
2026-11-22 08:29:56  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 12341 steps (now 0.11)
2026-11-22 08:45:58  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 13939 steps (now 0.11)
2026-11-22 09:02:01  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 15550 steps (now 0.11)
2026-11-22 09:18:04  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 17164 steps (now 0.11)
2026-11-22 09:34:07  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 18796 steps (now 0.11)
2026-11-22 09:40:08  ntfy sent (rc 0): CFD rung4c_gasOff: time step 1.28e-05 s < 1/3 of its running median 5.86e-05 s
2026-11-22 09:50:10  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 20404 steps (now 0.11)
2026-11-22 10:06:13  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 22009 steps (now 0.11)
2026-11-22 10:22:16  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 23623 steps (now 0.11)
2026-11-22 10:38:19  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 25232 steps (now 0.11)
2026-11-22 10:50:22  ntfy sent (rc 0): CFD rung4c_gasOff: time step 1.3e-05 s < 1/3 of its running median 5.82e-05 s
2026-11-22 10:54:22  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 26845 steps (now 0.11)
2026-11-22 11:08:25  ntfy sent (rc 0): CFD rung4c_gasOff: time step 6.18e-06 s < 1/3 of its running median 5.82e-05 s
2026-11-22 11:10:26  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 28468 steps (now 0.12)
2026-11-22 11:26:29  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 30101 steps (now 0.12)
2026-11-22 11:26:29  ntfy sent (rc 0): CFD rung4c_gasOff: time step 1.54e-05 s < 1/3 of its running median 5.81e-05 s
2026-11-22 11:42:33  ntfy sent (rc 0): CFD rung4c_gasOff: epsilonm initial residual above 0.1 for 31718 steps (now 0.12)
2026-11-22 11:53:25  rung4c_gasOff chain: Allrun ended; latest reconstructed time 2.7505548
2026-11-22 11:53:28  rung4c_gasOff chain: control report rc 0 (results/rung4c_control.md)
2026-11-22 11:53:28  rung4c_gasOff chain: chain finished
2026-11-22 11:54:46  ntfy sent (rc 0): CFD rung4c_gasOff: finished (no results file found)
2026-11-22 11:54:58  th30_t1.5_w0.40_250mL_441rpm_AMI tracer-rerun chain: starting (watch_run pid 1088)
2026-11-22 11:55:01  th30_t1.5_w0.40_250mL_441rpm_AMI inject: tracer slug set at t = 16.5865 s; running to mixed + 2 s (at least 6 s, at most 10 s)
2026-11-22 11:56:59  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_AMI: run started (pimpleFoam)
2026-11-22 11:56:59  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_AMI: tracer injected at t = 16.59 s
2026-11-22 11:57:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: no tracer data yet
2026-11-22 11:59:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.12 s; C07 CoV 23.005, C09 CoV 24.517
2026-11-22 12:01:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.18 s; C07 CoV 19.578, C09 CoV 21.357
2026-11-22 12:03:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.25 s; C07 CoV 16.599, C09 CoV 18.515
2026-11-22 12:05:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.31 s; C07 CoV 14.298, C09 CoV 16.247
2026-11-22 12:07:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.37 s; C07 CoV 12.243, C09 CoV 14.158
2026-11-22 12:09:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.43 s; C07 CoV 10.636, C09 CoV 12.472
2026-11-22 12:11:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.49 s; C07 CoV 9.328, C09 CoV 11.061
2026-11-22 12:13:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.56 s; C07 CoV 8.215, C09 CoV 9.833
2026-11-22 12:15:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.62 s; C07 CoV 7.373, C09 CoV 8.890
2026-11-22 12:17:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.68 s; C07 CoV 6.684, C09 CoV 8.106
2026-11-22 12:19:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.74 s; C07 CoV 6.075, C09 CoV 7.406
2026-11-22 12:21:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.80 s; C07 CoV 5.587, C09 CoV 6.840
2026-11-22 12:23:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.86 s; C07 CoV 5.161, C09 CoV 6.339
2026-11-22 12:25:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.93 s; C07 CoV 4.756, C09 CoV 5.859
2026-11-22 12:27:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 0.99 s; C07 CoV 4.409, C09 CoV 5.444
2026-11-22 12:29:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.05 s; C07 CoV 4.087, C09 CoV 5.055
2026-11-22 12:31:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.11 s; C07 CoV 3.788, C09 CoV 4.687
2026-11-22 12:33:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.17 s; C07 CoV 3.512, C09 CoV 4.343
2026-11-22 12:35:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.23 s; C07 CoV 3.259, C09 CoV 4.022
2026-11-22 12:37:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.29 s; C07 CoV 3.031, C09 CoV 3.728
2026-11-22 12:39:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.35 s; C07 CoV 2.826, C09 CoV 3.462
2026-11-22 12:41:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.41 s; C07 CoV 2.646, C09 CoV 3.226
2026-11-22 12:43:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.47 s; C07 CoV 2.490, C09 CoV 3.021
2026-11-22 12:45:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.53 s; C07 CoV 2.355, C09 CoV 2.845
2026-11-22 12:47:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.59 s; C07 CoV 2.237, C09 CoV 2.693
2026-11-22 12:49:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.65 s; C07 CoV 2.139, C09 CoV 2.568
2026-11-22 12:51:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.71 s; C07 CoV 2.045, C09 CoV 2.448
2026-11-22 12:53:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.77 s; C07 CoV 1.960, C09 CoV 2.341
2026-11-22 12:55:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.83 s; C07 CoV 1.882, C09 CoV 2.244
2026-11-22 12:57:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.89 s; C07 CoV 1.810, C09 CoV 2.156
2026-11-22 12:59:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 1.95 s; C07 CoV 1.743, C09 CoV 2.074
2026-11-22 13:01:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.01 s; C07 CoV 1.681, C09 CoV 1.998
2026-11-22 13:03:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.07 s; C07 CoV 1.623, C09 CoV 1.929
2026-11-22 13:05:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.13 s; C07 CoV 1.572, C09 CoV 1.868
2026-11-22 13:07:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.19 s; C07 CoV 1.523, C09 CoV 1.810
2026-11-22 13:09:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.25 s; C07 CoV 1.479, C09 CoV 1.757
2026-11-22 13:11:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.31 s; C07 CoV 1.438, C09 CoV 1.710
2026-11-22 13:13:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.37 s; C07 CoV 1.401, C09 CoV 1.668
2026-11-22 13:15:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.43 s; C07 CoV 1.366, C09 CoV 1.628
2026-11-22 13:17:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.49 s; C07 CoV 1.333, C09 CoV 1.591
2026-11-22 13:19:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.55 s; C07 CoV 1.302, C09 CoV 1.556
2026-11-22 13:21:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.61 s; C07 CoV 1.270, C09 CoV 1.521
2026-11-22 13:23:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.67 s; C07 CoV 1.239, C09 CoV 1.486
2026-11-22 13:25:02  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.73 s; C07 CoV 1.208, C09 CoV 1.451
2026-11-22 13:27:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.79 s; C07 CoV 1.175, C09 CoV 1.415
2026-11-22 13:29:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.85 s; C07 CoV 1.141, C09 CoV 1.376
2026-11-22 13:31:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.91 s; C07 CoV 1.105, C09 CoV 1.335
2026-11-22 13:33:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 2.97 s; C07 CoV 1.070, C09 CoV 1.295
2026-11-22 13:35:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.03 s; C07 CoV 1.034, C09 CoV 1.252
2026-11-22 13:37:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.09 s; C07 CoV 0.999, C09 CoV 1.210
2026-11-22 13:39:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.15 s; C07 CoV 0.965, C09 CoV 1.170
2026-11-22 13:41:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.21 s; C07 CoV 0.935, C09 CoV 1.133
2026-11-22 13:43:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.27 s; C07 CoV 0.903, C09 CoV 1.095
2026-11-22 13:45:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.33 s; C07 CoV 0.872, C09 CoV 1.057
2026-11-22 13:47:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.39 s; C07 CoV 0.842, C09 CoV 1.022
2026-11-22 13:49:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.45 s; C07 CoV 0.816, C09 CoV 0.990
2026-11-22 13:51:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.51 s; C07 CoV 0.789, C09 CoV 0.957
2026-11-22 13:53:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.57 s; C07 CoV 0.763, C09 CoV 0.927
2026-11-22 13:55:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.63 s; C07 CoV 0.739, C09 CoV 0.897
2026-11-22 13:57:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.69 s; C07 CoV 0.716, C09 CoV 0.870
2026-11-22 13:59:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.75 s; C07 CoV 0.695, C09 CoV 0.844
2026-11-22 14:01:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.81 s; C07 CoV 0.674, C09 CoV 0.819
2026-11-22 14:03:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.87 s; C07 CoV 0.655, C09 CoV 0.797
2026-11-22 14:05:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.93 s; C07 CoV 0.636, C09 CoV 0.773
2026-11-22 14:07:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 3.99 s; C07 CoV 0.616, C09 CoV 0.749
2026-11-22 14:09:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.04 s; C07 CoV 0.598, C09 CoV 0.728
2026-11-22 14:11:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.11 s; C07 CoV 0.579, C09 CoV 0.704
2026-11-22 14:13:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.17 s; C07 CoV 0.561, C09 CoV 0.681
2026-11-22 14:15:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.23 s; C07 CoV 0.542, C09 CoV 0.658
2026-11-22 14:17:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.29 s; C07 CoV 0.525, C09 CoV 0.637
2026-11-22 14:19:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.35 s; C07 CoV 0.508, C09 CoV 0.615
2026-11-22 14:21:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.41 s; C07 CoV 0.490, C09 CoV 0.593
2026-11-22 14:23:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.46 s; C07 CoV 0.476, C09 CoV 0.575
2026-11-22 14:24:38  twophase isolation chain: waiting for the AMI tracer-rerun chain (pid 94700) to end
2026-11-22 14:25:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.52 s; C07 CoV 0.460, C09 CoV 0.554
2026-11-22 14:27:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.59 s; C07 CoV 0.444, C09 CoV 0.533
2026-11-22 14:29:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.65 s; C07 CoV 0.428, C09 CoV 0.513
2026-11-22 14:31:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.71 s; C07 CoV 0.414, C09 CoV 0.495
2026-11-22 14:33:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.78 s; C07 CoV 0.399, C09 CoV 0.476
2026-11-22 14:35:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.84 s; C07 CoV 0.386, C09 CoV 0.459
2026-11-22 14:37:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.90 s; C07 CoV 0.372, C09 CoV 0.442
2026-11-22 14:39:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 4.96 s; C07 CoV 0.359, C09 CoV 0.426
2026-11-22 14:41:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.03 s; C07 CoV 0.346, C09 CoV 0.410
2026-11-22 14:43:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.09 s; C07 CoV 0.334, C09 CoV 0.395
2026-11-22 14:45:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.15 s; C07 CoV 0.322, C09 CoV 0.380
2026-11-22 14:47:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.21 s; C07 CoV 0.311, C09 CoV 0.366
2026-11-22 14:49:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.28 s; C07 CoV 0.299, C09 CoV 0.352
2026-11-22 14:51:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.34 s; C07 CoV 0.288, C09 CoV 0.338
2026-11-22 14:53:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.40 s; C07 CoV 0.277, C09 CoV 0.325
2026-11-22 14:55:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.46 s; C07 CoV 0.267, C09 CoV 0.313
2026-11-22 14:57:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.53 s; C07 CoV 0.257, C09 CoV 0.301
2026-11-22 14:59:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.59 s; C07 CoV 0.248, C09 CoV 0.289
2026-11-22 15:01:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.65 s; C07 CoV 0.239, C09 CoV 0.278
2026-11-22 15:03:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.71 s; C07 CoV 0.230, C09 CoV 0.268
2026-11-22 15:05:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.78 s; C07 CoV 0.220, C09 CoV 0.257
2026-11-22 15:07:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.84 s; C07 CoV 0.211, C09 CoV 0.246
2026-11-22 15:09:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.90 s; C07 CoV 0.203, C09 CoV 0.236
2026-11-22 15:11:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 5.96 s; C07 CoV 0.194, C09 CoV 0.226
2026-11-22 15:13:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.02 s; C07 CoV 0.187, C09 CoV 0.218
2026-11-22 15:15:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.09 s; C07 CoV 0.179, C09 CoV 0.209
2026-11-22 15:17:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.15 s; C07 CoV 0.173, C09 CoV 0.202
2026-11-22 15:19:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.21 s; C07 CoV 0.166, C09 CoV 0.194
2026-11-22 15:21:03  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.27 s; C07 CoV 0.161, C09 CoV 0.188
2026-11-22 15:23:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.33 s; C07 CoV 0.155, C09 CoV 0.181
2026-11-22 15:25:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.40 s; C07 CoV 0.149, C09 CoV 0.175
2026-11-22 15:27:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.46 s; C07 CoV 0.144, C09 CoV 0.169
2026-11-22 15:29:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.52 s; C07 CoV 0.139, C09 CoV 0.163
2026-11-22 15:31:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.58 s; C07 CoV 0.135, C09 CoV 0.158
2026-11-22 15:33:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.64 s; C07 CoV 0.130, C09 CoV 0.153
2026-11-22 15:35:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.71 s; C07 CoV 0.126, C09 CoV 0.148
2026-11-22 15:37:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.77 s; C07 CoV 0.121, C09 CoV 0.143
2026-11-22 15:39:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.83 s; C07 CoV 0.117, C09 CoV 0.138
2026-11-22 15:41:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.89 s; C07 CoV 0.113, C09 CoV 0.134
2026-11-22 15:43:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 6.96 s; C07 CoV 0.110, C09 CoV 0.129
2026-11-22 15:45:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.02 s; C07 CoV 0.106, C09 CoV 0.126
2026-11-22 15:47:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.08 s; C07 CoV 0.103, C09 CoV 0.122
2026-11-22 15:49:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.14 s; C07 CoV 0.100, C09 CoV 0.118
2026-11-22 15:51:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.21 s; C07 CoV 0.097, C09 CoV 0.115
2026-11-22 15:53:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.27 s; C07 CoV 0.094, C09 CoV 0.111
2026-11-22 15:55:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.33 s; C07 CoV 0.091, C09 CoV 0.108
2026-11-22 15:57:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.40 s; C07 CoV 0.088, C09 CoV 0.105
2026-11-22 15:59:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.46 s; C07 CoV 0.086, C09 CoV 0.102
2026-11-22 16:01:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.52 s; C07 CoV 0.083, C09 CoV 0.099
2026-11-22 16:03:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.59 s; C07 CoV 0.080, C09 CoV 0.096
2026-11-22 16:05:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.65 s; C07 CoV 0.078, C09 CoV 0.093
2026-11-22 16:07:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.71 s; C07 CoV 0.076, C09 CoV 0.090
2026-11-22 16:09:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.77 s; C07 CoV 0.073, C09 CoV 0.088
2026-11-22 16:11:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.84 s; C07 CoV 0.071, C09 CoV 0.085
2026-11-22 16:13:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.90 s; C07 CoV 0.069, C09 CoV 0.083
2026-11-22 16:15:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 7.96 s; C07 CoV 0.067, C09 CoV 0.081
2026-11-22 16:17:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.02 s; C07 CoV 0.065, C09 CoV 0.079
2026-11-22 16:19:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.08 s; C07 CoV 0.063, C09 CoV 0.076
2026-11-22 16:21:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.15 s; C07 CoV 0.061, C09 CoV 0.074
2026-11-22 16:23:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.21 s; C07 CoV 0.060, C09 CoV 0.072
2026-11-22 16:25:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.27 s; C07 CoV 0.058, C09 CoV 0.070
2026-11-22 16:27:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.34 s; C07 CoV 0.056, C09 CoV 0.068
2026-11-22 16:29:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.40 s; C07 CoV 0.055, C09 CoV 0.066
2026-11-22 16:31:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.46 s; C07 CoV 0.053, C09 CoV 0.064
2026-11-22 16:33:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.52 s; C07 CoV 0.051, C09 CoV 0.063
2026-11-22 16:35:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.59 s; C07 CoV 0.050, C09 CoV 0.061
2026-11-22 16:37:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.65 s; C07 CoV 0.048, C09 CoV 0.059
2026-11-22 16:39:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.71 s; C07 CoV 0.046, C09 CoV 0.057
2026-11-22 16:41:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.78 s; C07 CoV 0.045, C09 CoV 0.055
2026-11-22 16:43:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.84 s; C07 CoV 0.043, C09 CoV 0.053
2026-11-22 16:45:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.90 s; C07 CoV 0.041, C09 CoV 0.051
2026-11-22 16:47:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 8.96 s; C07 CoV 0.040, C09 CoV 0.049
2026-11-22 16:49:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.03 s; C07 CoV 0.038, C09 CoV 0.047
2026-11-22 16:51:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.09 s; C07 CoV 0.037, C09 CoV 0.046
2026-11-22 16:53:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.15 s; C07 CoV 0.036, C09 CoV 0.044
2026-11-22 16:55:04  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.21 s; C07 CoV 0.034, C09 CoV 0.042
2026-11-22 16:57:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.28 s; C07 CoV 0.033, C09 CoV 0.041
2026-11-22 16:59:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.34 s; C07 CoV 0.032, C09 CoV 0.039
2026-11-22 17:01:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.40 s; C07 CoV 0.031, C09 CoV 0.038
2026-11-22 17:03:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.46 s; C07 CoV 0.030, C09 CoV 0.037
2026-11-22 17:05:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.52 s; C07 CoV 0.029, C09 CoV 0.035
2026-11-22 17:07:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.59 s; C07 CoV 0.028, C09 CoV 0.034
2026-11-22 17:09:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.65 s; C07 CoV 0.027, C09 CoV 0.033
2026-11-22 17:11:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.71 s; C07 CoV 0.026, C09 CoV 0.032
2026-11-22 17:13:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.77 s; C07 CoV 0.025, C09 CoV 0.031
2026-11-22 17:15:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.83 s; C07 CoV 0.024, C09 CoV 0.030
2026-11-22 17:17:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.90 s; C07 CoV 0.023, C09 CoV 0.029
2026-11-22 17:19:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 9.96 s; C07 CoV 0.023, C09 CoV 0.028
2026-11-22 17:21:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: t - t_inj = 10.00 s; C07 CoV 0.022, C09 CoV 0.027
2026-11-22 17:21:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer: pimpleFoam rc 0; stopped on the mixing criterion: False
2026-11-22 17:21:05  th30_t1.5_w0.40_250mL_441rpm_AMI tracer-rerun chain: inject phase rc 0
2026-11-22 17:21:07  th30_t1.5_w0.40_250mL_441rpm_AMI tracer-rerun chain: analyse rc 0
2026-11-22 17:21:07  AMI driver finished
2026-11-22 17:22:11  twophase isolation chain: rung4iA_singlePhaseGasOffNumerics: Allrun started (run.pid 13577)
2026-11-22 17:22:14  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_AMI: finished: N_p total 1.483; θ95 volume 8.57 / 8.94 s (Sc_t 0.7/0.9)
2026-11-22 17:23:11  twophase isolation chain: rung4iA_singlePhaseGasOffNumerics: watcher started (pid 14077)
2026-11-22 17:23:11  ntfy sent (rc 0): CFD rung4iA_singlePhaseGasOffNumerics: run started (pimpleFoam)
2026-11-22 17:32:11  twophase isolation chain: rung4iA_singlePhaseGasOffNumerics: cost 504 s wall per simulated s; t = 1.1919 s; about 0.2 h to go
2026-11-22 17:46:11  twophase isolation chain: rung4iA_singlePhaseGasOffNumerics: Allrun ended; latest time 2.8
2026-11-22 17:46:31  twophase isolation chain: A: flowmon rc 0
wrote /Users/saros/research/cfd-bioreactor/results/twophase_isolation.md
2026-11-22 17:46:32  twophase isolation chain: report after A rc 0
2026-11-22 17:46:32  twophase isolation chain: rung4iB_gasOffKEpsilon: Allrun started (run.pid 14957)
2026-11-22 17:47:25  ntfy sent (rc 0): CFD rung4iA_singlePhaseGasOffNumerics: finished at t = 2.8 s; no results file (expected for this case)
2026-11-22 17:47:32  twophase isolation chain: rung4iB_gasOffKEpsilon: watcher started (pid 15670)
2026-11-22 17:47:32  ntfy sent (rc 0): CFD rung4iB_gasOffKEpsilon: run started (reactingTwoPhaseEulerFoam)
2026-11-22 17:47:32  ntfy sent (rc 0): CFD rung4iB_gasOffKEpsilon: max Courant 0.05 > 3x its running median 0.01
2026-11-22 17:56:32  twophase isolation chain: rung4iB_gasOffKEpsilon: cost 9884 s wall per simulated s; t = 0.0559 s; about 2.6 h to go
2026-11-22 17:57:33  ntfy sent (rc 0): CFD rung4iB_gasOffKEpsilon: impellerLower torque -3.71e-05 N m is outside ±50 % of its recent mean 0.000237
2026-11-22 17:57:33  ntfy sent (rc 0): CFD rung4iB_gasOffKEpsilon: impellerUpper torque -3.42e-05 N m is outside ±50 % of its recent mean 0.000233
2026-11-22 20:09:34  twophase isolation chain: rung4iB_gasOffKEpsilon: Allrun ended; latest time 1
2026-11-22 20:09:38  twophase isolation chain: B: reconstruct for flowmon rc 0
2026-11-22 20:09:46  twophase isolation chain: B: flowmon rc 0
wrote /Users/saros/research/cfd-bioreactor/results/twophase_isolation.md
2026-11-22 20:09:47  twophase isolation chain: report after B rc 0
2026-11-22 20:09:47  ntfy sent (rc 0): CFD isolation tests A and B done; results/twophase_isolation.md written
2026-11-22 20:09:47  twophase isolation chain: chain finished
2026-11-22 20:09:57  ntfy sent (rc 0): CFD rung4iB_gasOffKEpsilon: finished at t = 1 s; no results file (expected for this case)
2026-11-22 21:28:43  isolation B extension chain: Allrun started from t = 1.0 s to 2.8 s (run.pid 19396)
2026-11-22 21:29:43  isolation B extension chain: watcher started (pid 19977)
2026-11-22 21:29:43  ntfy sent (rc 0): CFD rung4iB_gasOffKEpsilon: run started (reactingTwoPhaseEulerFoam)
2026-11-22 21:38:43  isolation B extension chain: cost 9393 s wall per simulated s; t = 1.0621 s; about 4.5 h to go
2026-11-22 22:10:09  z17/47 AMI chain: waiting for the isolation B extension chain (pid 19380) to end
2026-11-23 01:46:47  isolation B extension chain: Allrun ended; latest time 2.8
2026-11-23 01:46:52  isolation B extension chain: reconstruct for flowmon rc 0
2026-11-23 01:47:13  isolation B extension chain: flowmon rc 0
wrote /Users/saros/research/cfd-bioreactor/results/twophase_isolation.md
2026-11-23 01:47:14  isolation B extension chain: report rc 0
2026-11-23 01:47:14  ntfy sent (rc 0): CFD isolation B to 2.8 s done; results/twophase_isolation.md updated
2026-11-23 01:47:14  isolation B extension chain: chain finished
2026-11-23 01:48:42  z17/47 AMI chain: build + mesh (impellers 17/47 mm)
2026-11-23 01:48:46  ntfy sent (rc 0): CFD rung4iB_gasOffKEpsilon: finished at t = 2.8 s; no results file (expected for this case)
2026-11-23 01:50:11  z17/47 AMI chain: final H = 84.441 mm (spec 67.52 mm), liquid 249.9926 mL (-0.003 %)
2026-11-23 01:50:19  z17/47 AMI chain: mesh PASS 
2026-11-23 01:50:19  z17/47 AMI chain: steady MRF run started (simpleFoam, 3000 iterations; ~30 min at 24/54 mm)
2026-11-23 02:13:57  z17/47 AMI chain: steady MRF done, checks OK: N_p 1.201 (lower 0.594, upper 0.608); M 0.875; discharge 39/-2 deg (24/54 mm: N_p 1.337, M 0.872, discharge 64/-3 deg)
2026-11-23 02:13:57  ntfy sent (rc 0): CFD z17/47: steady MRF done, checks OK: N_p 1.201 (lower 0.594, upper 0.608); M 0.875; discharge 39/-2 deg (24/54 mm: N_p 1.337, M 0.872, discharge 64/-3 deg)
2026-11-23 02:14:05  z17/47 AMI chain: AMI case ready; cost test to 0.1 s
2026-11-23 02:17:31  z17/47 AMI chain: watcher started (pid 31220)
2026-11-23 02:17:31  z17/47 AMI chain: AMI cost 2005 s per simulated s (max Co 2.22; AMI weights 0.307-1.403; 24/54 mm: 1870). Expected finish ~13:05 (settle 6.6 s + tracer to the 12 s cap), worst case 23-16:05 (day-hh:mm) if the settle also runs to 12 s. Before 2026-11-23 15:00: going ahead.
2026-11-23 02:17:31  ntfy sent (rc 0): CFD z17/47: AMI cost 2005 s per simulated s (max Co 2.22; AMI weights 0.307-1.403; 24/54 mm: 1870). Expected finish ~13:05 (settle 6.6 s + tracer to the 12 s cap), worst case 23-16:05 (day-hh:mm) if t
2026-11-23 02:19:31  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI: run started (pimpleFoam)
2026-11-23 02:19:32  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.058 s; window change Lower: 0/28 revs; Upper: 0/28 revs
2026-11-23 02:21:32  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.118 s; window change Lower: 0/28 revs; Upper: 0/28 revs
2026-11-23 02:23:32  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.177 s; window change Lower: 1/28 revs; Upper: 1/28 revs
2026-11-23 02:25:32  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.237 s; window change Lower: 1/28 revs; Upper: 1/28 revs
2026-11-23 02:27:32  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.297 s; window change Lower: 2/28 revs; Upper: 2/28 revs
2026-11-23 02:29:32  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.356 s; window change Lower: 2/28 revs; Upper: 2/28 revs
2026-11-23 02:31:32  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.416 s; window change Lower: 3/28 revs; Upper: 3/28 revs
2026-11-23 02:33:32  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.476 s; window change Lower: 3/28 revs; Upper: 3/28 revs
2026-11-23 02:35:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.535 s; window change Lower: 3/28 revs; Upper: 3/28 revs
2026-11-23 02:37:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.594 s; window change Lower: 4/28 revs; Upper: 4/28 revs
2026-11-23 02:39:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.652 s; window change Lower: 4/28 revs; Upper: 4/28 revs
2026-11-23 02:41:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.711 s; window change Lower: 5/28 revs; Upper: 5/28 revs
2026-11-23 02:43:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.769 s; window change Lower: 5/28 revs; Upper: 5/28 revs
2026-11-23 02:45:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.828 s; window change Lower: 6/28 revs; Upper: 6/28 revs
2026-11-23 02:47:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.886 s; window change Lower: 6/28 revs; Upper: 6/28 revs
2026-11-23 02:49:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 0.945 s; window change Lower: 6/28 revs; Upper: 6/28 revs
2026-11-23 02:51:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.003 s; window change Lower: 7/28 revs; Upper: 7/28 revs
2026-11-23 02:53:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.062 s; window change Lower: 7/28 revs; Upper: 7/28 revs
2026-11-23 02:55:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.120 s; window change Lower: 8/28 revs; Upper: 8/28 revs
2026-11-23 02:57:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.179 s; window change Lower: 8/28 revs; Upper: 8/28 revs
2026-11-23 02:59:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.237 s; window change Lower: 9/28 revs; Upper: 9/28 revs
2026-11-23 03:01:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.296 s; window change Lower: 9/28 revs; Upper: 9/28 revs
2026-11-23 03:03:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.354 s; window change Lower: 9/28 revs; Upper: 9/28 revs
2026-11-23 03:05:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.411 s; window change Lower: 10/28 revs; Upper: 10/28 revs
2026-11-23 03:07:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.469 s; window change Lower: 10/28 revs; Upper: 10/28 revs
2026-11-23 03:09:33  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.528 s; window change Lower: 11/28 revs; Upper: 11/28 revs
2026-11-23 03:11:34  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.585 s; window change Lower: 11/28 revs; Upper: 11/28 revs
2026-11-23 03:13:34  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.642 s; window change Lower: 12/28 revs; Upper: 12/28 revs
2026-11-23 03:15:34  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.701 s; window change Lower: 12/28 revs; Upper: 12/28 revs
2026-11-23 03:17:34  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.759 s; window change Lower: 12/28 revs; Upper: 12/28 revs
2026-11-23 03:19:34  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.807 s; window change Lower: 13/28 revs; Upper: 13/28 revs
2026-11-23 03:21:34  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.859 s; window change Lower: 13/28 revs; Upper: 13/28 revs
2026-11-23 03:23:34  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.915 s; window change Lower: 14/28 revs; Upper: 14/28 revs
2026-11-23 03:25:34  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 1.972 s; window change Lower: 14/28 revs; Upper: 14/28 revs
2026-11-23 03:27:34  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.026 s; window change Lower: 14/28 revs; Upper: 14/28 revs
2026-11-23 03:29:34  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.084 s; window change Lower: 15/28 revs; Upper: 15/28 revs
2026-11-23 03:31:34  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.144 s; window change Lower: 15/28 revs; Upper: 15/28 revs
2026-11-23 03:33:35  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.203 s; window change Lower: 16/28 revs; Upper: 16/28 revs
2026-11-23 03:35:35  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.262 s; window change Lower: 16/28 revs; Upper: 16/28 revs
2026-11-23 03:37:35  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.321 s; window change Lower: 17/28 revs; Upper: 17/28 revs
2026-11-23 03:39:35  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.380 s; window change Lower: 17/28 revs; Upper: 17/28 revs
2026-11-23 03:41:35  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.440 s; window change Lower: 17/28 revs; Upper: 17/28 revs
2026-11-23 03:43:35  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.500 s; window change Lower: 18/28 revs; Upper: 18/28 revs
2026-11-23 03:45:35  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.560 s; window change Lower: 18/28 revs; Upper: 18/28 revs
2026-11-23 03:47:35  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.620 s; window change Lower: 19/28 revs; Upper: 19/28 revs
2026-11-23 03:49:35  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.680 s; window change Lower: 19/28 revs; Upper: 19/28 revs
2026-11-23 03:51:36  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.741 s; window change Lower: 20/28 revs; Upper: 20/28 revs
2026-11-23 03:53:36  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.801 s; window change Lower: 20/28 revs; Upper: 20/28 revs
2026-11-23 03:55:36  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.862 s; window change Lower: 21/28 revs; Upper: 21/28 revs
2026-11-23 03:57:36  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.921 s; window change Lower: 21/28 revs; Upper: 21/28 revs
2026-11-23 03:59:36  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 2.981 s; window change Lower: 21/28 revs; Upper: 21/28 revs
2026-11-23 04:01:36  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.041 s; window change Lower: 22/28 revs; Upper: 22/28 revs
2026-11-23 04:03:36  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.101 s; window change Lower: 22/28 revs; Upper: 22/28 revs
2026-11-23 04:05:36  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.161 s; window change Lower: 23/28 revs; Upper: 23/28 revs
2026-11-23 04:07:37  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.221 s; window change Lower: 23/28 revs; Upper: 23/28 revs
2026-11-23 04:09:37  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.281 s; window change Lower: 24/28 revs; Upper: 24/28 revs
2026-11-23 04:11:37  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.342 s; window change Lower: 24/28 revs; Upper: 24/28 revs
2026-11-23 04:13:37  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.402 s; window change Lower: 25/28 revs; Upper: 25/28 revs
2026-11-23 04:15:37  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.463 s; window change Lower: 25/28 revs; Upper: 25/28 revs
2026-11-23 04:17:37  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.523 s; window change Lower: 25/28 revs; Upper: 25/28 revs
2026-11-23 04:19:38  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.584 s; window change Lower: 26/28 revs; Upper: 26/28 revs
2026-11-23 04:21:38  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.645 s; window change Lower: 26/28 revs; Upper: 26/28 revs
2026-11-23 04:23:38  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.706 s; window change Lower: 27/28 revs; Upper: 27/28 revs
2026-11-23 04:25:38  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.767 s; window change Lower: 27/28 revs; Upper: 27/28 revs
2026-11-23 04:27:38  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.829 s; window change Lower: 6.63 % (28 revs); Upper: 3.32 % (28 revs)
2026-11-23 04:29:38  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.890 s; window change Lower: 6.63 % (28 revs); Upper: 3.32 % (28 revs)
2026-11-23 04:31:39  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 3.951 s; window change Lower: 7.33 % (29 revs); Upper: 3.80 % (29 revs)
2026-11-23 04:33:39  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.012 s; window change Lower: 7.33 % (29 revs); Upper: 3.80 % (29 revs)
2026-11-23 04:35:39  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.073 s; window change Lower: 7.33 % (29 revs); Upper: 3.80 % (29 revs)
2026-11-23 04:37:39  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.134 s; window change Lower: 8.21 % (30 revs); Upper: 4.22 % (30 revs)
2026-11-23 04:39:39  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.195 s; window change Lower: 8.21 % (30 revs); Upper: 4.22 % (30 revs)
2026-11-23 04:41:39  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.256 s; window change Lower: 8.72 % (31 revs); Upper: 4.50 % (31 revs)
2026-11-23 04:43:40  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.317 s; window change Lower: 8.72 % (31 revs); Upper: 4.50 % (31 revs)
2026-11-23 04:45:40  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.378 s; window change Lower: 8.65 % (32 revs); Upper: 4.61 % (32 revs)
2026-11-23 04:47:40  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.439 s; window change Lower: 8.65 % (32 revs); Upper: 4.61 % (32 revs)
2026-11-23 04:49:40  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.500 s; window change Lower: 8.23 % (33 revs); Upper: 4.53 % (33 revs)
2026-11-23 04:51:40  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.560 s; window change Lower: 8.23 % (33 revs); Upper: 4.53 % (33 revs)
2026-11-23 04:53:41  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.621 s; window change Lower: 8.23 % (33 revs); Upper: 4.53 % (33 revs)
2026-11-23 04:55:41  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.681 s; window change Lower: 7.74 % (34 revs); Upper: 4.34 % (34 revs)
2026-11-23 04:57:41  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.741 s; window change Lower: 7.74 % (34 revs); Upper: 4.34 % (34 revs)
2026-11-23 04:59:41  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.802 s; window change Lower: 7.43 % (35 revs); Upper: 4.11 % (35 revs)
2026-11-23 05:01:41  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.862 s; window change Lower: 7.43 % (35 revs); Upper: 4.11 % (35 revs)
2026-11-23 05:03:42  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.923 s; window change Lower: 7.61 % (36 revs); Upper: 3.87 % (36 revs)
2026-11-23 05:05:42  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 4.984 s; window change Lower: 7.61 % (36 revs); Upper: 3.87 % (36 revs)
2026-11-23 05:07:42  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.044 s; window change Lower: 8.13 % (37 revs); Upper: 3.66 % (37 revs)
2026-11-23 05:09:42  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.105 s; window change Lower: 8.13 % (37 revs); Upper: 3.66 % (37 revs)
2026-11-23 05:11:43  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.166 s; window change Lower: 8.13 % (37 revs); Upper: 3.66 % (37 revs)
2026-11-23 05:13:43  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.228 s; window change Lower: 8.27 % (38 revs); Upper: 3.53 % (38 revs)
2026-11-23 05:15:43  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.289 s; window change Lower: 8.27 % (38 revs); Upper: 3.53 % (38 revs)
2026-11-23 05:17:43  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.351 s; window change Lower: 7.90 % (39 revs); Upper: 3.36 % (39 revs)
2026-11-23 05:19:43  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.413 s; window change Lower: 7.90 % (39 revs); Upper: 3.36 % (39 revs)
2026-11-23 05:21:44  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.475 s; window change Lower: 7.53 % (40 revs); Upper: 2.93 % (40 revs)
2026-11-23 05:23:44  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.537 s; window change Lower: 7.53 % (40 revs); Upper: 2.93 % (40 revs)
2026-11-23 05:25:44  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.599 s; window change Lower: 7.30 % (41 revs); Upper: 2.38 % (41 revs)
2026-11-23 05:27:44  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.660 s; window change Lower: 7.30 % (41 revs); Upper: 2.38 % (41 revs)
2026-11-23 05:29:45  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.721 s; window change Lower: 6.54 % (42 revs); Upper: 1.81 % (42 revs)
2026-11-23 05:31:45  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.783 s; window change Lower: 6.54 % (42 revs); Upper: 1.81 % (42 revs)
2026-11-23 05:33:45  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.844 s; window change Lower: 6.54 % (42 revs); Upper: 1.81 % (42 revs)
2026-11-23 05:35:45  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.905 s; window change Lower: 5.03 % (43 revs); Upper: 1.15 % (43 revs)
2026-11-23 05:37:46  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 5.966 s; window change Lower: 5.03 % (43 revs); Upper: 1.15 % (43 revs)
2026-11-23 05:39:46  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 6.026 s; window change Lower: 3.09 % (44 revs); Upper: 0.39 % (44 revs)
2026-11-23 05:41:46  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 6.087 s; window change Lower: 3.09 % (44 revs); Upper: 0.39 % (44 revs)
2026-11-23 05:43:47  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 6.149 s; window change Lower: 1.37 % (45 revs); Upper: 0.28 % (45 revs)
2026-11-23 05:43:48  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: criterion met; stopAt writeNow
2026-11-23 05:43:56  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI: torque settled at t ≈ 6.149 s
2026-11-23 05:45:48  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: t = 6.149 s; window change Lower: 1.37 % (45 revs); Upper: 0.28 % (45 revs)
2026-11-23 05:45:48  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI settle: pimpleFoam rc 0; settled True; latest written time 6.14928 s
2026-11-23 05:45:48  z17/47 AMI chain: settle phase rc 0
2026-11-23 05:45:48  z17/47 AMI chain: settled True at t = 6.15 s; tracer to at most 12 s ends by ~12:47
2026-11-23 05:45:48  ntfy sent (rc 0): CFD z17/47: z17/47 AMI chain: settled True at t = 6.15 s; tracer to at most 12 s ends by ~12:47
2026-11-23 05:45:51  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI inject: tracer slug set at t = 6.14928 s; running to mixed + 2 s (at least 6 s, at most 12 s)
2026-11-23 05:45:56  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI: tracer injected at t = 6.15 s
2026-11-23 05:47:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: no tracer data yet
2026-11-23 05:49:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.11 s; C07 CoV 26.774, C09 CoV 27.929
2026-11-23 05:51:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.17 s; C07 CoV 23.722, C09 CoV 25.187
2026-11-23 05:53:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.23 s; C07 CoV 21.076, C09 CoV 22.760
2026-11-23 05:55:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.29 s; C07 CoV 18.871, C09 CoV 20.697
2026-11-23 05:57:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.35 s; C07 CoV 16.778, C09 CoV 18.695
2026-11-23 05:59:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.41 s; C07 CoV 14.939, C09 CoV 16.894
2026-11-23 06:01:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.47 s; C07 CoV 13.434, C09 CoV 15.383
2026-11-23 06:03:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.52 s; C07 CoV 12.125, C09 CoV 14.039
2026-11-23 06:05:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.59 s; C07 CoV 10.920, C09 CoV 12.773
2026-11-23 06:07:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.64 s; C07 CoV 9.941, C09 CoV 11.721
2026-11-23 06:09:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.70 s; C07 CoV 9.079, C09 CoV 10.775
2026-11-23 06:11:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.76 s; C07 CoV 8.316, C09 CoV 9.920
2026-11-23 06:13:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.81 s; C07 CoV 7.641, C09 CoV 9.150
2026-11-23 06:15:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.87 s; C07 CoV 7.044, C09 CoV 8.460
2026-11-23 06:17:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.93 s; C07 CoV 6.484, C09 CoV 7.810
2026-11-23 06:19:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 0.99 s; C07 CoV 6.023, C09 CoV 7.270
2026-11-23 06:21:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.04 s; C07 CoV 5.614, C09 CoV 6.790
2026-11-23 06:23:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.10 s; C07 CoV 5.249, C09 CoV 6.360
2026-11-23 06:25:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.16 s; C07 CoV 4.922, C09 CoV 5.972
2026-11-23 06:27:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.21 s; C07 CoV 4.627, C09 CoV 5.621
2026-11-23 06:29:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.27 s; C07 CoV 4.343, C09 CoV 5.280
2026-11-23 06:31:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.33 s; C07 CoV 4.100, C09 CoV 4.987
2026-11-23 06:33:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.39 s; C07 CoV 3.876, C09 CoV 4.716
2026-11-23 06:35:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.44 s; C07 CoV 3.670, C09 CoV 4.465
2026-11-23 06:37:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.50 s; C07 CoV 3.479, C09 CoV 4.230
2026-11-23 06:39:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.56 s; C07 CoV 3.301, C09 CoV 4.012
2026-11-23 06:41:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.61 s; C07 CoV 3.147, C09 CoV 3.821
2026-11-23 06:43:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.67 s; C07 CoV 2.994, C09 CoV 3.630
2026-11-23 06:45:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.72 s; C07 CoV 2.852, C09 CoV 3.452
2026-11-23 06:47:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.78 s; C07 CoV 2.721, C09 CoV 3.288
2026-11-23 06:49:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.84 s; C07 CoV 2.600, C09 CoV 3.135
2026-11-23 06:51:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.89 s; C07 CoV 2.488, C09 CoV 2.993
2026-11-23 06:53:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 1.95 s; C07 CoV 2.385, C09 CoV 2.862
2026-11-23 06:55:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.00 s; C07 CoV 2.296, C09 CoV 2.749
2026-11-23 06:57:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.06 s; C07 CoV 2.208, C09 CoV 2.636
2026-11-23 06:59:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.12 s; C07 CoV 2.126, C09 CoV 2.531
2026-11-23 07:01:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.17 s; C07 CoV 2.051, C09 CoV 2.434
2026-11-23 07:03:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.23 s; C07 CoV 1.985, C09 CoV 2.349
2026-11-23 07:05:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.28 s; C07 CoV 1.919, C09 CoV 2.264
2026-11-23 07:07:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.34 s; C07 CoV 1.858, C09 CoV 2.185
2026-11-23 07:09:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.40 s; C07 CoV 1.801, C09 CoV 2.111
2026-11-23 07:11:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.45 s; C07 CoV 1.747, C09 CoV 2.041
2026-11-23 07:13:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.51 s; C07 CoV 1.695, C09 CoV 1.976
2026-11-23 07:15:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.57 s; C07 CoV 1.647, C09 CoV 1.913
2026-11-23 07:17:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.62 s; C07 CoV 1.603, C09 CoV 1.858
2026-11-23 07:19:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.68 s; C07 CoV 1.555, C09 CoV 1.797
2026-11-23 07:21:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.74 s; C07 CoV 1.512, C09 CoV 1.743
2026-11-23 07:23:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.79 s; C07 CoV 1.471, C09 CoV 1.691
2026-11-23 07:25:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.85 s; C07 CoV 1.431, C09 CoV 1.641
2026-11-23 07:27:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.91 s; C07 CoV 1.392, C09 CoV 1.593
2026-11-23 07:29:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 2.96 s; C07 CoV 1.355, C09 CoV 1.547
2026-11-23 07:31:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.02 s; C07 CoV 1.317, C09 CoV 1.502
2026-11-23 07:33:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.08 s; C07 CoV 1.280, C09 CoV 1.458
2026-11-23 07:35:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.13 s; C07 CoV 1.243, C09 CoV 1.414
2026-11-23 07:37:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.19 s; C07 CoV 1.206, C09 CoV 1.370
2026-11-23 07:39:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.25 s; C07 CoV 1.170, C09 CoV 1.327
2026-11-23 07:41:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.30 s; C07 CoV 1.133, C09 CoV 1.284
2026-11-23 07:43:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.36 s; C07 CoV 1.097, C09 CoV 1.242
2026-11-23 07:45:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.42 s; C07 CoV 1.062, C09 CoV 1.200
2026-11-23 07:47:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.47 s; C07 CoV 1.026, C09 CoV 1.159
2026-11-23 07:49:52  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.53 s; C07 CoV 0.991, C09 CoV 1.118
2026-11-23 07:51:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.59 s; C07 CoV 0.957, C09 CoV 1.078
2026-11-23 07:53:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.64 s; C07 CoV 0.923, C09 CoV 1.039
2026-11-23 07:55:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.70 s; C07 CoV 0.889, C09 CoV 1.000
2026-11-23 07:57:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.76 s; C07 CoV 0.856, C09 CoV 0.962
2026-11-23 07:59:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.81 s; C07 CoV 0.824, C09 CoV 0.926
2026-11-23 08:01:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.87 s; C07 CoV 0.793, C09 CoV 0.890
2026-11-23 08:03:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.93 s; C07 CoV 0.763, C09 CoV 0.855
2026-11-23 08:05:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 3.98 s; C07 CoV 0.733, C09 CoV 0.821
2026-11-23 08:07:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.04 s; C07 CoV 0.705, C09 CoV 0.789
2026-11-23 08:09:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.10 s; C07 CoV 0.678, C09 CoV 0.758
2026-11-23 08:11:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.15 s; C07 CoV 0.652, C09 CoV 0.729
2026-11-23 08:13:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.21 s; C07 CoV 0.628, C09 CoV 0.701
2026-11-23 08:15:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.27 s; C07 CoV 0.605, C09 CoV 0.675
2026-11-23 08:17:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.32 s; C07 CoV 0.583, C09 CoV 0.651
2026-11-23 08:19:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.38 s; C07 CoV 0.563, C09 CoV 0.628
2026-11-23 08:21:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.44 s; C07 CoV 0.544, C09 CoV 0.606
2026-11-23 08:23:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.49 s; C07 CoV 0.526, C09 CoV 0.585
2026-11-23 08:25:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.55 s; C07 CoV 0.508, C09 CoV 0.565
2026-11-23 08:27:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.61 s; C07 CoV 0.491, C09 CoV 0.546
2026-11-23 08:29:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.66 s; C07 CoV 0.475, C09 CoV 0.527
2026-11-23 08:31:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.72 s; C07 CoV 0.459, C09 CoV 0.509
2026-11-23 08:33:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.78 s; C07 CoV 0.444, C09 CoV 0.491
2026-11-23 08:35:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.83 s; C07 CoV 0.430, C09 CoV 0.475
2026-11-23 08:37:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.89 s; C07 CoV 0.415, C09 CoV 0.459
2026-11-23 08:39:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 4.95 s; C07 CoV 0.402, C09 CoV 0.443
2026-11-23 08:41:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.00 s; C07 CoV 0.389, C09 CoV 0.429
2026-11-23 08:43:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.06 s; C07 CoV 0.376, C09 CoV 0.414
2026-11-23 08:45:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.11 s; C07 CoV 0.362, C09 CoV 0.399
2026-11-23 08:47:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.17 s; C07 CoV 0.350, C09 CoV 0.384
2026-11-23 08:49:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.23 s; C07 CoV 0.337, C09 CoV 0.370
2026-11-23 08:51:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.28 s; C07 CoV 0.325, C09 CoV 0.357
2026-11-23 08:53:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.34 s; C07 CoV 0.313, C09 CoV 0.343
2026-11-23 08:55:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.39 s; C07 CoV 0.301, C09 CoV 0.330
2026-11-23 08:57:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.45 s; C07 CoV 0.290, C09 CoV 0.317
2026-11-23 08:59:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.51 s; C07 CoV 0.279, C09 CoV 0.305
2026-11-23 09:01:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.56 s; C07 CoV 0.268, C09 CoV 0.292
2026-11-23 09:03:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.62 s; C07 CoV 0.258, C09 CoV 0.281
2026-11-23 09:05:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.67 s; C07 CoV 0.247, C09 CoV 0.270
2026-11-23 09:07:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.73 s; C07 CoV 0.238, C09 CoV 0.259
2026-11-23 09:09:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.79 s; C07 CoV 0.229, C09 CoV 0.249
2026-11-23 09:11:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.84 s; C07 CoV 0.221, C09 CoV 0.240
2026-11-23 09:13:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.90 s; C07 CoV 0.213, C09 CoV 0.231
2026-11-23 09:15:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 5.96 s; C07 CoV 0.206, C09 CoV 0.223
2026-11-23 09:17:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.01 s; C07 CoV 0.199, C09 CoV 0.216
2026-11-23 09:19:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.07 s; C07 CoV 0.193, C09 CoV 0.208
2026-11-23 09:21:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.13 s; C07 CoV 0.186, C09 CoV 0.201
2026-11-23 09:23:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.18 s; C07 CoV 0.180, C09 CoV 0.195
2026-11-23 09:25:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.24 s; C07 CoV 0.175, C09 CoV 0.188
2026-11-23 09:27:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.30 s; C07 CoV 0.169, C09 CoV 0.182
2026-11-23 09:29:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.36 s; C07 CoV 0.163, C09 CoV 0.176
2026-11-23 09:31:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.41 s; C07 CoV 0.158, C09 CoV 0.170
2026-11-23 09:33:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.47 s; C07 CoV 0.153, C09 CoV 0.165
2026-11-23 09:35:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.53 s; C07 CoV 0.148, C09 CoV 0.160
2026-11-23 09:37:53  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.58 s; C07 CoV 0.144, C09 CoV 0.155
2026-11-23 09:39:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.64 s; C07 CoV 0.139, C09 CoV 0.150
2026-11-23 09:41:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.70 s; C07 CoV 0.134, C09 CoV 0.145
2026-11-23 09:43:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.75 s; C07 CoV 0.130, C09 CoV 0.141
2026-11-23 09:45:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.81 s; C07 CoV 0.126, C09 CoV 0.136
2026-11-23 09:47:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.87 s; C07 CoV 0.122, C09 CoV 0.132
2026-11-23 09:49:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.92 s; C07 CoV 0.118, C09 CoV 0.128
2026-11-23 09:51:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 6.98 s; C07 CoV 0.115, C09 CoV 0.125
2026-11-23 09:53:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.04 s; C07 CoV 0.111, C09 CoV 0.121
2026-11-23 09:55:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.09 s; C07 CoV 0.107, C09 CoV 0.118
2026-11-23 09:57:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.15 s; C07 CoV 0.104, C09 CoV 0.114
2026-11-23 09:59:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.21 s; C07 CoV 0.101, C09 CoV 0.111
2026-11-23 10:01:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.26 s; C07 CoV 0.098, C09 CoV 0.108
2026-11-23 10:03:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.32 s; C07 CoV 0.095, C09 CoV 0.105
2026-11-23 10:05:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.38 s; C07 CoV 0.092, C09 CoV 0.102
2026-11-23 10:07:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.43 s; C07 CoV 0.089, C09 CoV 0.099
2026-11-23 10:09:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.49 s; C07 CoV 0.087, C09 CoV 0.096
2026-11-23 10:11:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.55 s; C07 CoV 0.084, C09 CoV 0.094
2026-11-23 10:13:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.60 s; C07 CoV 0.081, C09 CoV 0.091
2026-11-23 10:15:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.66 s; C07 CoV 0.079, C09 CoV 0.089
2026-11-23 10:17:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.72 s; C07 CoV 0.076, C09 CoV 0.086
2026-11-23 10:19:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.77 s; C07 CoV 0.074, C09 CoV 0.084
2026-11-23 10:21:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.83 s; C07 CoV 0.071, C09 CoV 0.081
2026-11-23 10:23:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.89 s; C07 CoV 0.069, C09 CoV 0.079
2026-11-23 10:25:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 7.94 s; C07 CoV 0.067, C09 CoV 0.076
2026-11-23 10:27:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.00 s; C07 CoV 0.064, C09 CoV 0.074
2026-11-23 10:29:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.06 s; C07 CoV 0.062, C09 CoV 0.072
2026-11-23 10:31:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.11 s; C07 CoV 0.060, C09 CoV 0.070
2026-11-23 10:33:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.17 s; C07 CoV 0.059, C09 CoV 0.068
2026-11-23 10:35:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.23 s; C07 CoV 0.057, C09 CoV 0.066
2026-11-23 10:37:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.28 s; C07 CoV 0.055, C09 CoV 0.065
2026-11-23 10:39:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.34 s; C07 CoV 0.054, C09 CoV 0.063
2026-11-23 10:41:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.40 s; C07 CoV 0.052, C09 CoV 0.061
2026-11-23 10:43:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.45 s; C07 CoV 0.051, C09 CoV 0.060
2026-11-23 10:45:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.51 s; C07 CoV 0.049, C09 CoV 0.058
2026-11-23 10:47:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.57 s; C07 CoV 0.048, C09 CoV 0.057
2026-11-23 10:49:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.62 s; C07 CoV 0.046, C09 CoV 0.055
2026-11-23 10:51:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.68 s; C07 CoV 0.045, C09 CoV 0.054
2026-11-23 10:53:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.74 s; C07 CoV 0.043, C09 CoV 0.052
2026-11-23 10:55:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.79 s; C07 CoV 0.042, C09 CoV 0.051
2026-11-23 10:57:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.85 s; C07 CoV 0.041, C09 CoV 0.049
2026-11-23 10:59:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.91 s; C07 CoV 0.039, C09 CoV 0.048
2026-11-23 11:01:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 8.96 s; C07 CoV 0.038, C09 CoV 0.046
2026-11-23 11:03:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.02 s; C07 CoV 0.036, C09 CoV 0.045
2026-11-23 11:05:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.08 s; C07 CoV 0.035, C09 CoV 0.043
2026-11-23 11:07:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.13 s; C07 CoV 0.034, C09 CoV 0.042
2026-11-23 11:09:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.19 s; C07 CoV 0.033, C09 CoV 0.041
2026-11-23 11:11:54  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.25 s; C07 CoV 0.032, C09 CoV 0.040
2026-11-23 11:13:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.30 s; C07 CoV 0.031, C09 CoV 0.039
2026-11-23 11:15:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.36 s; C07 CoV 0.030, C09 CoV 0.038
2026-11-23 11:17:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.41 s; C07 CoV 0.029, C09 CoV 0.037
2026-11-23 11:19:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.47 s; C07 CoV 0.028, C09 CoV 0.036
2026-11-23 11:21:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.53 s; C07 CoV 0.027, C09 CoV 0.035
2026-11-23 11:23:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.58 s; C07 CoV 0.027, C09 CoV 0.034
2026-11-23 11:25:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.64 s; C07 CoV 0.026, C09 CoV 0.033
2026-11-23 11:27:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.70 s; C07 CoV 0.025, C09 CoV 0.032
2026-11-23 11:29:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.75 s; C07 CoV 0.025, C09 CoV 0.031
2026-11-23 11:31:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.81 s; C07 CoV 0.024, C09 CoV 0.030
2026-11-23 11:33:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.87 s; C07 CoV 0.023, C09 CoV 0.030
2026-11-23 11:35:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.92 s; C07 CoV 0.023, C09 CoV 0.029
2026-11-23 11:37:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 9.98 s; C07 CoV 0.022, C09 CoV 0.028
2026-11-23 11:39:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.04 s; C07 CoV 0.021, C09 CoV 0.027
2026-11-23 11:41:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.09 s; C07 CoV 0.021, C09 CoV 0.027
2026-11-23 11:43:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.15 s; C07 CoV 0.020, C09 CoV 0.026
2026-11-23 11:45:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.21 s; C07 CoV 0.020, C09 CoV 0.025
2026-11-23 11:47:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.26 s; C07 CoV 0.019, C09 CoV 0.025
2026-11-23 11:49:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.32 s; C07 CoV 0.019, C09 CoV 0.024
2026-11-23 11:51:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.38 s; C07 CoV 0.018, C09 CoV 0.024
2026-11-23 11:53:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.43 s; C07 CoV 0.018, C09 CoV 0.023
2026-11-23 11:55:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.49 s; C07 CoV 0.017, C09 CoV 0.023
2026-11-23 11:57:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.55 s; C07 CoV 0.017, C09 CoV 0.022
2026-11-23 11:59:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.60 s; C07 CoV 0.016, C09 CoV 0.022
2026-11-23 12:01:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.66 s; C07 CoV 0.016, C09 CoV 0.021
2026-11-23 12:03:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.72 s; C07 CoV 0.016, C09 CoV 0.020
2026-11-23 12:05:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.77 s; C07 CoV 0.015, C09 CoV 0.020
2026-11-23 12:07:55  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.83 s; C07 CoV 0.015, C09 CoV 0.020
2026-11-23 12:07:56  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: criterion met; stopAt writeNow
2026-11-23 12:09:56  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: t - t_inj = 10.83 s; C07 CoV 0.015, C09 CoV 0.020
2026-11-23 12:09:56  th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI tracer: pimpleFoam rc 0; stopped on the mixing criterion: True
2026-11-23 12:09:56  z17/47 AMI chain: inject phase rc 0
2026-11-23 12:09:58  z17/47 AMI chain: analyse rc 0
2026-11-23 12:09:58  AMI driver finished
2026-11-23 12:10:32  z17/47 AMI chain: side-by-side report rc 1 (results/ami_heights_sensitivity.md)
2026-11-23 12:10:33  ntfy sent (rc 0): CFD z17/47 AMI done; results/ami_heights_sensitivity.md written
2026-11-23 12:10:33  z17/47 AMI chain: chain finished
2026-11-23 12:11:12  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI: finished: N_p total 1.335; θ95 volume 8.48 / 8.82 s (Sc_t 0.7/0.9)
2026-12-03 23:16:44  plan 2026-12-03 item 1: mixing-time map started (scripts/mixmap.py)
2026-12-03 23:18:41  ntfy sent (rc 0): CFD plan item 1 done: mixing map results/mixing_map.md. Layer above upper impeller theta95 8.95/9.02 s vs rest 8.05/7.42 s (24/54 vs 17/47, Sc_t 0.7); volume mixed from 4.4 s on: 1 % / 0 %
2026-12-03 23:18:41  plan 2026-12-03 item 1: mixing map written (results/mixing_map.md)
2026-12-03 23:18:41  sensitivity 2026-12-03: start 1 cases, 4 serial jobs side by side
2026-12-03 23:18:41  sensitivity 2026-12-03: batch finished
2026-12-03 23:19:37  plan 2026-12-03 item 2: steady sensitivity batch started (scripts/sens_20261203.py; 8 cases, 4 serial jobs)
2026-12-03 23:19:37  sensitivity 2026-12-03: start 8 cases, 4 serial jobs side by side
2026-12-03 23:19:39  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_zoneR19.5: mesh (4 volume passes)
2026-12-03 23:19:39  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_zoneR19.5: mesh (4 volume passes)
2026-12-03 23:19:47  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_sst: mesh PASS; solving (simpleFoam, serial, 3000 iterations)
2026-12-03 23:19:47  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_sst: mesh PASS; solving (simpleFoam, serial, 3000 iterations)
2026-12-03 23:20:47  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_sst: run started (simpleFoam)
2026-12-03 23:20:47  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_z17_47_sst: run started (simpleFoam)
2026-12-03 23:21:43  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_zoneR19.5: mesh PASS; solving (simpleFoam, serial, 3000 iterations)
2026-12-03 23:21:54  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_zoneR19.5: mesh PASS; solving (simpleFoam, serial, 3000 iterations)
2026-12-03 23:22:43  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_zoneR19.5: run started (simpleFoam)
2026-12-03 23:22:54  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_z17_47_zoneR19.5: run started (simpleFoam)
2026-12-03 23:28:08  plan 2026-12-03 chain: waiting for the steady sensitivity batch (pid 42244)
2026-12-03 23:52:02  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_sst: ERROR checks failed: not converged: torque_lower 0.59 %, mean_magU 3.33 %, mean_eps 0.74 %
2026-12-03 23:52:02  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_sst: done, N_p 1.3344 (lower 0.7359, upper 0.5985), P_eps/P_shaft 0.422, M 0.834, FAILED-CHECKS, 0.54 h
2026-12-03 23:52:32  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_sst: ERROR checks failed: not converged: torque_lower 1.52 %, mean_magU 2.28 %, mean_eps 1.92 %
2026-12-03 23:52:32  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_sst: done, N_p 1.2487 (lower 0.6774, upper 0.5713), P_eps/P_shaft 0.448, M 0.803, FAILED-CHECKS, 0.55 h
2026-12-03 23:53:02  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_zoneR19.5: done, N_p 1.3525 (lower 0.7502, upper 0.6023), P_eps/P_shaft 0.646, M 0.869, OK, 0.56 h
2026-12-03 23:55:07  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_zoneR19.5: done, N_p 1.3564 (lower 0.7426, upper 0.6138), P_eps/P_shaft 0.663, M 0.869, OK, 0.59 h
2026-12-04 00:02:03  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_rot20: mesh (4 volume passes)
2026-12-04 00:02:33  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_rot20: mesh (4 volume passes)
2026-12-04 00:03:03  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_rot40: mesh (4 volume passes)
2026-12-04 00:03:38  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_rot20: mesh PASS; solving (simpleFoam, serial, 3000 iterations)
2026-12-04 00:04:14  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_rot20: mesh PASS; solving (simpleFoam, serial, 3000 iterations)
2026-12-04 00:04:38  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_rot20: run started (simpleFoam)
2026-12-04 00:04:38  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_rot40: mesh PASS; solving (simpleFoam, serial, 3000 iterations)
2026-12-04 00:05:08  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40: mesh (4 volume passes)
2026-12-04 00:05:14  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_z17_47_rot20: run started (simpleFoam)
2026-12-04 00:05:38  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_rot40: run started (simpleFoam)
2026-12-04 00:07:02  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40: mesh PASS; solving (simpleFoam, serial, 3000 iterations)
2026-12-04 00:08:02  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40: run started (simpleFoam)
2026-12-04 00:33:04  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_rot20: done, N_p 1.3408 (lower 0.7509, upper 0.5899), P_eps/P_shaft 0.643, M 0.877, OK, 0.52 h
2026-12-04 00:34:41  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_rot40: done, N_p 1.3477 (lower 0.7462, upper 0.6015), P_eps/P_shaft 0.638, M 0.871, OK, 0.53 h
2026-12-04 00:34:44  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_rot20: done, N_p 1.2089 (lower 0.6017, upper 0.6072), P_eps/P_shaft 0.674, M 0.881, OK, 0.54 h
2026-12-04 00:37:09  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40: ERROR checks failed: not converged: torque_lower 9.81 %, mean_magU 1.06 %, mean_eps 3.80 %
2026-12-04 00:37:09  sensitivity 2026-12-03: th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40: done, N_p 1.3104 (lower 0.7052, upper 0.6052), P_eps/P_shaft 0.669, M 0.869, FAILED-CHECKS, 0.53 h
2026-12-04 00:47:09  sensitivity 2026-12-03: batch finished
2026-12-04 00:48:09  plan 2026-12-03 chain: item 2 done (steady sensitivities, 8 of 8 done, FAILED: sst@24/54, sst@17/47, rot40@17/47): results/sensitivities_20261203.md
2026-12-04 00:48:10  ntfy sent (rc 0): CFD plan: item 2 done (steady sensitivities, 8 of 8 done, FAILED: sst@24/54, sst@17/47, rot40@17/47): results/sensitivities_20261203.md
2026-12-04 00:48:10  plan 2026-12-03 chain: item 3 (injection-position test) SKIPPED: cannot finish by 01:00 (needs >= 6 s of AMI, ~3.3 h at ~1,950 s per simulated s)
2026-12-04 00:48:10  ntfy sent (rc 0): CFD plan: item 3 (injection-position test) SKIPPED: cannot finish by 01:00 (needs >= 6 s of AMI, ~3.3 h at ~1,950 s per simulated s)
2026-12-04 00:48:10  plan 2026-12-03 chain: item 4: 17/47 mm sweep started (39 cases, 4 serial jobs, watcher per case; projected end 05:55; no new case after 10:25)
2026-12-04 00:48:10  sweep: start 39 cases at impeller heights z17_47, 4 serial jobs side by side, sparge outlet r = 8 mm
2026-12-04 00:48:10  th30_t1_w0.30_z17_47: build + mesh
2026-12-04 00:48:10  th35_t1_w0.30_z17_47: build + mesh
2026-12-04 00:48:10  th40_t1_w0.30_z17_47: build + mesh
2026-12-04 00:48:10  th45_t1_w0.30_z17_47: build + mesh
2026-12-04 00:49:44  th40_t1_w0.30_z17_47: mesh PASS (259741 cells); solving
2026-12-04 00:49:44  th45_t1_w0.30_z17_47: mesh PASS (259374 cells); solving
2026-12-04 00:49:45  th35_t1_w0.30_z17_47: mesh PASS (259434 cells); solving
2026-12-04 00:49:46  th30_t1_w0.30_z17_47: mesh PASS (260015 cells); solving
2026-12-04 00:50:45  ntfy sent (rc 0): CFD th40_t1_w0.30: run started (simpleFoam)
2026-12-04 00:50:45  ntfy sent (rc 0): CFD th45_t1_w0.30: run started (simpleFoam)
2026-12-04 00:50:46  ntfy sent (rc 0): CFD th35_t1_w0.30: run started (simpleFoam)
2026-12-04 00:50:46  ntfy sent (rc 0): CFD th30_t1_w0.30: run started (simpleFoam)
2026-12-04 01:14:22  th45_t1_w0.30_z17_47: done, N_p 1.86718, P_eps/P_shaft 0.748, M 0.9354, OK, 0.44 h
2026-12-04 01:14:22  th30_t1_w0.40_z17_47: build + mesh
2026-12-04 01:14:24  th40_t1_w0.30_z17_47: done, N_p 1.57195, P_eps/P_shaft 0.7215, M 0.9436, OK, 0.44 h
2026-12-04 01:14:24  th35_t1_w0.40_z17_47: build + mesh
2026-12-04 01:14:35  th35_t1_w0.30_z17_47: done, N_p 1.28449, P_eps/P_shaft 0.6926, M 0.926, OK, 0.44 h
2026-12-04 01:14:35  th40_t1_w0.40_z17_47: build + mesh
2026-12-04 01:14:59  th30_t1_w0.30_z17_47: done, N_p 1.02825, P_eps/P_shaft 0.6528, M 0.9098, OK, 0.45 h
2026-12-04 01:14:59  th45_t1_w0.40_z17_47: build + mesh
2026-12-04 01:16:02  th30_t1_w0.40_z17_47: mesh PASS (268252 cells); solving
2026-12-04 01:16:03  th35_t1_w0.40_z17_47: mesh WARN (267187 cells); solving
2026-12-04 01:16:13  th40_t1_w0.40_z17_47: mesh PASS (267942 cells); solving
2026-12-04 01:16:39  th45_t1_w0.40_z17_47: mesh WARN (266692 cells); solving
2026-12-04 01:17:02  ntfy sent (rc 0): CFD th30_t1_w0.40: run started (simpleFoam)
2026-12-04 01:17:03  ntfy sent (rc 0): CFD th35_t1_w0.40: run started (simpleFoam)
2026-12-04 01:17:14  ntfy sent (rc 0): CFD th40_t1_w0.40: run started (simpleFoam)
2026-12-04 01:17:39  ntfy sent (rc 0): CFD th45_t1_w0.40: run started (simpleFoam)
2026-12-04 01:41:57  th35_t1_w0.40_z17_47: done, N_p 1.40954, P_eps/P_shaft 0.7184, M 0.9486, OK-WARN, 0.46 h
2026-12-04 01:41:57  th30_t1_w0.50_z17_47: build + mesh
2026-12-04 01:42:07  th40_t1_w0.40_z17_47: done, N_p 1.74722, P_eps/P_shaft 0.7487, M 0.9569, OK, 0.46 h
2026-12-04 01:42:07  th35_t1_w0.50_z17_47: build + mesh
2026-12-04 01:42:17  th30_t1_w0.40_z17_47: done, N_p 1.0928, P_eps/P_shaft 0.6787, M 0.9213, OK, 0.47 h
2026-12-04 01:42:17  th40_t1_w0.50_z17_47: build + mesh
2026-12-04 01:42:20  th45_t1_w0.40_z17_47: done, N_p 2.10334, P_eps/P_shaft 0.7687, M 0.9927, OK-WARN, 0.46 h
2026-12-04 01:42:20  th45_t1_w0.50_z17_47: build + mesh
2026-12-04 01:43:44  th30_t1_w0.50_z17_47: mesh WARN (272466 cells); solving
2026-12-04 01:43:50  th35_t1_w0.50_z17_47: mesh WARN (271163 cells); solving
2026-12-04 01:44:02  th40_t1_w0.50_z17_47: mesh WARN (271111 cells); solving
2026-12-04 01:44:03  th45_t1_w0.50_z17_47: mesh WARN (270239 cells); solving
2026-12-04 01:44:44  ntfy sent (rc 0): CFD th30_t1_w0.50: run started (simpleFoam)
2026-12-04 01:44:50  ntfy sent (rc 0): CFD th35_t1_w0.50: run started (simpleFoam)
2026-12-04 01:45:02  ntfy sent (rc 0): CFD th40_t1_w0.50: run started (simpleFoam)
2026-12-04 01:45:04  ntfy sent (rc 0): CFD th45_t1_w0.50: run started (simpleFoam)
2026-12-04 02:10:28  th45_t1_w0.50_z17_47: done, N_p 2.25975, P_eps/P_shaft 0.7778, M 0.9843, OK-WARN, 0.47 h
2026-12-04 02:10:28  th30_t1.2_w0.30_z17_47: build + mesh
2026-12-04 02:10:32  th35_t1_w0.50_z17_47: done, N_p 1.4841, P_eps/P_shaft 0.7314, M 0.9561, OK-WARN, 0.47 h
2026-12-04 02:10:32  th35_t1.2_w0.30_z17_47: build + mesh
2026-12-04 02:10:35  th40_t1_w0.50_z17_47: done, N_p 1.87511, P_eps/P_shaft 0.7598, M 0.9723, OK-WARN, 0.47 h
2026-12-04 02:10:35  th40_t1.2_w0.30_z17_47: build + mesh
2026-12-04 02:10:48  th30_t1_w0.50_z17_47: done, N_p 1.13517, P_eps/P_shaft 0.6886, M 0.9283, OK-WARN, 0.48 h
2026-12-04 02:10:48  th45_t1.2_w0.30_z17_47: build + mesh
2026-12-04 02:12:04  th30_t1.2_w0.30_z17_47: mesh PASS (260351 cells); solving
2026-12-04 02:12:06  th35_t1.2_w0.30_z17_47: mesh PASS (260102 cells); solving
2026-12-04 02:12:09  th40_t1.2_w0.30_z17_47: mesh PASS (259985 cells); solving
2026-12-04 02:12:20  th45_t1.2_w0.30_z17_47: mesh WARN (259721 cells); solving
2026-12-04 02:13:05  ntfy sent (rc 0): CFD th30_t1.2_w0.30: run started (simpleFoam)
2026-12-04 02:13:06  ntfy sent (rc 0): CFD th35_t1.2_w0.30: run started (simpleFoam)
2026-12-04 02:13:09  ntfy sent (rc 0): CFD th40_t1.2_w0.30: run started (simpleFoam)
2026-12-04 02:13:21  ntfy sent (rc 0): CFD th45_t1.2_w0.30: run started (simpleFoam)
2026-12-04 02:37:07  th35_t1.2_w0.30_z17_47: done, N_p 1.35055, P_eps/P_shaft 0.692, M 0.9205, OK, 0.44 h
2026-12-04 02:37:07  th30_t1.2_w0.40_z17_47: build + mesh
2026-12-04 02:37:14  th45_t1.2_w0.30_z17_47: done, N_p 1.9161, P_eps/P_shaft 0.748, M 0.926, OK-WARN, 0.44 h
2026-12-04 02:37:14  th35_t1.2_w0.40_z17_47: build + mesh
2026-12-04 02:37:14  th40_t1.2_w0.30_z17_47: done, N_p 1.61628, P_eps/P_shaft 0.7202, M 0.9334, OK, 0.44 h
2026-12-04 02:37:14  th40_t1.2_w0.40_z17_47: build + mesh
2026-12-04 02:38:34  th30_t1.2_w0.30_z17_47: ERROR checks failed: not converged: torque_lower 2.26 %, mean_eps 0.89 %
2026-12-04 02:38:34  th30_t1.2_w0.30_z17_47: done, N_p 1.10358, P_eps/P_shaft 0.6543, M 0.905, FAILED-CHECKS, 0.47 h
2026-12-04 02:38:34  th45_t1.2_w0.40_z17_47: build + mesh
2026-12-04 02:38:50  th30_t1.2_w0.40_z17_47: mesh PASS (268598 cells); solving
2026-12-04 02:38:55  th40_t1.2_w0.40_z17_47: mesh WARN (267894 cells); solving
2026-12-04 02:38:56  th35_t1.2_w0.40_z17_47: mesh PASS (267754 cells); solving
2026-12-04 02:39:50  ntfy sent (rc 0): CFD th30_t1.2_w0.40: run started (simpleFoam)
2026-12-04 02:39:56  ntfy sent (rc 0): CFD th40_t1.2_w0.40: run started (simpleFoam)
2026-12-04 02:39:56  ntfy sent (rc 0): CFD th35_t1.2_w0.40: run started (simpleFoam)
2026-12-04 02:40:18  th45_t1.2_w0.40_z17_47: mesh PASS (267334 cells); solving
2026-12-04 02:41:18  ntfy sent (rc 0): CFD th45_t1.2_w0.40: run started (simpleFoam)
2026-12-04 03:04:48  th40_t1.2_w0.40_z17_47: done, N_p 1.79016, P_eps/P_shaft 0.7471, M 0.9418, OK-WARN, 0.46 h
2026-12-04 03:04:48  th30_t1.2_w0.50_z17_47: build + mesh
2026-12-04 03:04:57  th35_t1.2_w0.40_z17_47: done, N_p 1.45312, P_eps/P_shaft 0.7151, M 0.9271, OK, 0.46 h
2026-12-04 03:04:57  th35_t1.2_w0.50_z17_47: build + mesh
2026-12-04 03:05:11  th30_t1.2_w0.40_z17_47: done, N_p 1.14515, P_eps/P_shaft 0.6742, M 0.9126, OK, 0.47 h
2026-12-04 03:05:11  th40_t1.2_w0.50_z17_47: build + mesh
2026-12-04 03:06:02  th45_t1.2_w0.40_z17_47: done, N_p 2.14946, P_eps/P_shaft 0.7689, M 0.976, OK, 0.46 h
2026-12-04 03:06:02  th45_t1.2_w0.50_z17_47: build + mesh
2026-12-04 03:06:34  th30_t1.2_w0.50_z17_47: mesh PASS (273122 cells); solving
2026-12-04 03:06:45  th35_t1.2_w0.50_z17_47: mesh PASS (271795 cells); solving
2026-12-04 03:06:57  th40_t1.2_w0.50_z17_47: mesh PASS (271550 cells); solving
2026-12-04 03:07:35  ntfy sent (rc 0): CFD th30_t1.2_w0.50: run started (simpleFoam)
2026-12-04 03:07:45  ntfy sent (rc 0): CFD th35_t1.2_w0.50: run started (simpleFoam)
2026-12-04 03:07:48  th45_t1.2_w0.50_z17_47: mesh PASS (270628 cells); solving
2026-12-04 03:07:58  ntfy sent (rc 0): CFD th40_t1.2_w0.50: run started (simpleFoam)
2026-12-04 03:08:48  ntfy sent (rc 0): CFD th45_t1.2_w0.50: run started (simpleFoam)
2026-12-04 03:33:41  th35_t1.2_w0.50_z17_47: done, N_p 1.52124, P_eps/P_shaft 0.7289, M 0.9367, OK, 0.48 h
2026-12-04 03:33:41  th30_t1.5_w0.30_z17_47: build + mesh
2026-12-04 03:33:41  th40_t1.2_w0.50_z17_47: done, N_p 1.90227, P_eps/P_shaft 0.7571, M 0.9605, OK, 0.47 h
2026-12-04 03:33:41  th35_t1.5_w0.30_z17_47: build + mesh
2026-12-04 03:33:48  th30_t1.2_w0.50_z17_47: done, N_p 1.17987, P_eps/P_shaft 0.6858, M 0.9112, OK, 0.48 h
2026-12-04 03:33:48  th40_t1.5_w0.30_z17_47: build + mesh
2026-12-04 03:34:16  th45_t1.2_w0.50_z17_47: done, N_p 2.2927, P_eps/P_shaft 0.7756, M 0.9844, OK, 0.47 h
2026-12-04 03:34:16  th45_t1.5_w0.30_z17_47: build + mesh
2026-12-04 03:35:17  th35_t1.5_w0.30_z17_47: mesh WARN (261055 cells); solving
2026-12-04 03:35:17  th30_t1.5_w0.30_z17_47: mesh PASS (260945 cells); solving
2026-12-04 03:35:24  th40_t1.5_w0.30_z17_47: mesh WARN (260936 cells); solving
2026-12-04 03:35:52  th45_t1.5_w0.30_z17_47: mesh WARN (260326 cells); solving
2026-12-04 03:36:17  ntfy sent (rc 0): CFD th35_t1.5_w0.30: run started (simpleFoam)
2026-12-04 03:36:18  ntfy sent (rc 0): CFD th30_t1.5_w0.30: run started (simpleFoam)
2026-12-04 03:36:24  ntfy sent (rc 0): CFD th40_t1.5_w0.30: run started (simpleFoam)
2026-12-04 03:36:53  ntfy sent (rc 0): CFD th45_t1.5_w0.30: run started (simpleFoam)
2026-12-04 04:01:00  th35_t1.5_w0.30_z17_47: done, N_p 1.44057, P_eps/P_shaft 0.6909, M 0.8889, OK-WARN, 0.46 h
2026-12-04 04:01:00  th30_t1.5_w0.40_z17_47: build + mesh
2026-12-04 04:01:04  th45_t1.5_w0.30_z17_47: done, N_p 1.99553, P_eps/P_shaft 0.743, M 0.9292, OK-WARN, 0.45 h
2026-12-04 04:01:04  th35_t1.5_w0.40_z17_47: build + mesh
2026-12-04 04:01:12  th40_t1.5_w0.30_z17_47: done, N_p 1.72264, P_eps/P_shaft 0.7188, M 0.9166, OK-WARN, 0.46 h
2026-12-04 04:01:12  th40_t1.5_w0.40_z17_47: build + mesh
2026-12-04 04:02:28  th30_t1.5_w0.30_z17_47: done, N_p 1.28811, P_eps/P_shaft 0.633, M 0.8695, OK, 0.48 h
2026-12-04 04:02:28  th45_t1.5_w0.40_z17_47: build + mesh
2026-12-04 04:02:44  th30_t1.5_w0.40_z17_47: mesh PASS (264338 cells); solving
2026-12-04 04:02:46  th35_t1.5_w0.40_z17_47: mesh PASS (264544 cells); solving
2026-12-04 04:02:52  th40_t1.5_w0.40_z17_47: mesh WARN (263601 cells); solving
2026-12-04 04:03:44  ntfy sent (rc 0): CFD th30_t1.5_w0.40: run started (simpleFoam)
2026-12-04 04:03:46  ntfy sent (rc 0): CFD th35_t1.5_w0.40: run started (simpleFoam)
2026-12-04 04:03:52  ntfy sent (rc 0): CFD th40_t1.5_w0.40: run started (simpleFoam)
2026-12-04 04:04:13  th45_t1.5_w0.40_z17_47: mesh WARN (263021 cells); solving
2026-12-04 04:05:13  ntfy sent (rc 0): CFD th45_t1.5_w0.40: run started (simpleFoam)
2026-12-04 04:28:36  th40_t1.5_w0.40_z17_47: done, N_p 1.84953, P_eps/P_shaft 0.7411, M 0.9427, OK-WARN, 0.46 h
2026-12-04 04:28:36  th30_t1.5_w0.50_z17_47: build + mesh
2026-12-04 04:28:55  th35_t1.5_w0.40_z17_47: done, N_p 1.53188, P_eps/P_shaft 0.713, M 0.9114, OK, 0.46 h
2026-12-04 04:28:55  th35_t1.5_w0.50_z17_47: build + mesh
2026-12-04 04:29:13  th30_t1.5_w0.40_z17_47: done, N_p 1.22906, P_eps/P_shaft 0.6688, M 0.8643, OK, 0.47 h
2026-12-04 04:29:13  th40_t1.5_w0.50_z17_47: build + mesh
2026-12-04 04:29:47  th45_t1.5_w0.40_z17_47: done, N_p 2.20324, P_eps/P_shaft 0.7658, M 0.9641, OK-WARN, 0.46 h
2026-12-04 04:29:47  th45_t1.5_w0.50_z17_47: build + mesh
2026-12-04 04:30:24  th30_t1.5_w0.50_z17_47: mesh PASS (272938 cells); solving
2026-12-04 04:30:43  th35_t1.5_w0.50_z17_47: mesh PASS (273440 cells); solving
2026-12-04 04:30:58  th40_t1.5_w0.50_z17_47: mesh PASS (272412 cells); solving
2026-12-04 04:31:24  ntfy sent (rc 0): CFD th30_t1.5_w0.50: run started (simpleFoam)
2026-12-04 04:31:34  th45_t1.5_w0.50_z17_47: mesh PASS (271799 cells); solving
2026-12-04 04:31:44  ntfy sent (rc 0): CFD th35_t1.5_w0.50: run started (simpleFoam)
2026-12-04 04:31:59  ntfy sent (rc 0): CFD th40_t1.5_w0.50: run started (simpleFoam)
2026-12-04 04:32:34  ntfy sent (rc 0): CFD th45_t1.5_w0.50: run started (simpleFoam)
2026-12-04 04:57:54  th30_t1.5_w0.50_z17_47: done, N_p 1.24421, P_eps/P_shaft 0.6788, M 0.8858, OK, 0.49 h
2026-12-04 04:57:54  th45_t1.2_w0.15_z17_47: build + mesh
2026-12-04 04:57:55  th35_t1.5_w0.50_z17_47: done, N_p 1.56827, P_eps/P_shaft 0.7254, M 0.9122, OK, 0.48 h
2026-12-04 04:57:55  th45_t1.2_w0.20_z17_47: build + mesh
2026-12-04 04:57:59  th40_t1.5_w0.50_z17_47: done, N_p 1.94053, P_eps/P_shaft 0.7533, M 0.9543, OK, 0.48 h
2026-12-04 04:57:59  th45_t1.2_w0.25_z17_47: build + mesh
2026-12-04 04:58:23  th45_t1.5_w0.50_z17_47: done, N_p 2.32778, P_eps/P_shaft 0.7755, M 0.9748, OK, 0.48 h
2026-12-04 04:59:18  th45_t1.2_w0.15_z17_47: mesh PASS (248259 cells); solving
2026-12-04 04:59:21  th45_t1.2_w0.20_z17_47: mesh PASS (252142 cells); solving
2026-12-04 04:59:28  th45_t1.2_w0.25_z17_47: mesh PASS (255663 cells); solving
2026-12-04 05:00:18  ntfy sent (rc 0): CFD th45_t1.2_w0.15: run started (simpleFoam)
2026-12-04 05:00:22  ntfy sent (rc 0): CFD th45_t1.2_w0.20: run started (simpleFoam)
2026-12-04 05:00:28  ntfy sent (rc 0): CFD th45_t1.2_w0.25: run started (simpleFoam)
2026-12-04 05:21:27  th45_t1.2_w0.25_z17_47: done, N_p 1.76734, P_eps/P_shaft 0.7269, M 0.9247, OK, 0.39 h
2026-12-04 05:21:46  th45_t1.2_w0.15_z17_47: ERROR checks failed: not converged: torque_lower 1.53 %, mean_magU 3.58 %, mean_eps 2.35 %
2026-12-04 05:21:46  th45_t1.2_w0.15_z17_47: done, N_p 1.53792, P_eps/P_shaft 0.6552, M 0.8482, FAILED-CHECKS, 0.40 h
2026-12-04 05:21:50  th45_t1.2_w0.20_z17_47: done, N_p 1.58207, P_eps/P_shaft 0.7062, M 0.8826, OK, 0.40 h
2026-12-04 05:21:50  sweep: finished
2026-12-04 05:21:51  plan 2026-12-03 chain: item 4 done (17/47 mm sweep, rc 0): 37 OK, 2 FAILED, 0 skipped of 39; GP LOO RMSE total 1.35 %, lower 2.39 %; results/gp_heights.md
2026-12-04 05:21:51  ntfy sent (rc 0): CFD plan: item 4 done (17/47 mm sweep, rc 0): 37 OK, 2 FAILED, 0 skipped of 39; GP LOO RMSE total 1.35 %, lower 2.39 %; results/gp_heights.md
2026-12-04 05:21:51  plan 2026-12-03 chain: item 5: LaheyKEpsilon gas-off check started (run.pid 65820)
2026-12-04 05:22:31  ntfy sent (rc 0): CFD th45_t1.2_w0.15: finished: N_p total 1.538, P_eps/P_shaft 0.66, checks FAILED-CHECKS
2026-12-04 05:22:35  ntfy sent (rc 0): CFD th45_t1.2_w0.20: finished: N_p total 1.582, P_eps/P_shaft 0.71, checks OK
2026-12-04 05:22:42  ntfy sent (rc 0): CFD th45_t1.2_w0.25: finished: N_p total 1.767, P_eps/P_shaft 0.73, checks OK
2026-12-04 05:22:51  plan 2026-12-03 chain: item 5: watcher started (pid 66598)
2026-12-04 05:22:51  ntfy sent (rc 0): CFD rung4iL_gasOffLaheyKEpsilon: run started (reactingTwoPhaseEulerFoam)
2026-12-04 05:22:52  ntfy sent (rc 0): CFD rung4iL_gasOffLaheyKEpsilon: max Courant 0.05 > 3x its running median 0.01
2026-12-04 05:31:51  plan 2026-12-03 chain: item 5: cost 10531 s per simulated s (test B ~9,400); expected end ~08:33
2026-12-04 05:31:51  ntfy sent (rc 0): CFD plan: item 5: cost 10531 s per simulated s (test B ~9,400); expected end ~08:33
2026-12-04 05:32:52  ntfy sent (rc 0): CFD rung4iL_gasOffLaheyKEpsilon: impellerLower torque -3.71e-05 N m is outside ±50 % of its recent mean 0.000253
2026-12-04 05:32:52  ntfy sent (rc 0): CFD rung4iL_gasOffLaheyKEpsilon: impellerUpper torque -3.43e-05 N m is outside ±50 % of its recent mean 0.000249
2026-12-04 07:51:53  plan 2026-12-03 chain: item 5: Allrun ended; latest time 1
2026-12-04 07:52:13  plan 2026-12-03 chain: item 5: flowmon rc 0
2026-12-04 07:52:13  plan 2026-12-03 chain: item 5 done: without gas, LaheyKEpsilon behaves like test B (results/twophase_lahey_check.md)
2026-12-04 07:52:14  ntfy sent (rc 0): CFD plan: item 5 done: without gas, LaheyKEpsilon behaves like test B (results/twophase_lahey_check.md)
2026-12-04 07:52:14  plan 2026-12-03 chain: chain finished
2026-12-04 07:53:15  ntfy sent (rc 0): CFD rung4iL_gasOffLaheyKEpsilon: finished at t = 1 s; no results file (expected for this case)
2026-12-04 10:04:23  extend 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40: restart 3000 -> 6000 iterations (fix attempt 1)
2026-12-04 10:04:23  extend 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_z17_47_sst: restart 3000 -> 6000 iterations (fix attempt 1)
2026-12-04 10:04:23  extend 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_sst: restart 3000 -> 6000 iterations (fix attempt 1)
2026-12-04 10:04:23  extend 2026-12-04: th30_t1.2_w0.30_z17_47: restart 3000 -> 6000 iterations (fix attempt 1)
2026-12-04 10:31:16  extend 2026-12-04: th30_t1.2_w0.30_z17_47: done at 6000 iterations, N_p 1.1760 (lower 0.6447), P_eps/P_shaft 0.637, OK; change over last 20 %: torque_lower 0.00 %, torque_upper 0.02 %, mean_magU 0.05 %, mean_eps 0.07 %; 0.45 h
2026-12-04 10:36:00  extend 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40: done at 6000 iterations, N_p 1.3381 (lower 0.7319), P_eps/P_shaft 0.657, OK; change over last 20 %: torque_lower 0.00 %, torque_upper 0.00 %, mean_magU 0.00 %, mean_eps 0.00 %; 0.53 h
2026-12-04 10:36:46  extend 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_sst: done at 6000 iterations, N_p 1.3463 (lower 0.7372), P_eps/P_shaft 0.433, FAILED-CHECKS; change over last 20 %: torque_lower 0.31 %, torque_upper 2.84 %, mean_magU 2.25 %, mean_eps 1.76 %; 0.54 h
2026-12-04 10:37:17  extend 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_z17_47_sst: done at 6000 iterations, N_p 1.2740 (lower 0.7091), P_eps/P_shaft 0.436, FAILED-CHECKS; change over last 20 %: torque_lower 1.27 %, torque_upper 4.11 %, mean_magU 2.79 %, mean_eps 1.23 %; 0.55 h
2026-12-04 10:37:25  extend 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_z17_47_sst: fix attempt 2 (2026-12-04): restarted to 9000 iterations, under-relaxation 0.7 -> 0.5
2026-12-04 10:37:25  extend 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_sst: fix attempt 2 (2026-12-04): restarted to 9000 iterations, under-relaxation 0.7 -> 0.5
2026-12-04 10:41:16  extend 2026-12-04: th45_t1.2_w0.15_z17_47: restart 3000 -> 6000 iterations (fix attempt 1)
2026-12-04 11:03:15  extend 2026-12-04: th45_t1.2_w0.15_z17_47: done at 6000 iterations, N_p 1.5503 (lower 0.8813), P_eps/P_shaft 0.650, OK; change over last 20 %: torque_lower 0.00 %, torque_upper 0.04 %, mean_magU 0.01 %, mean_eps 0.03 %; 0.37 h
2026-12-04 11:05:12  extend 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_sst: done at 9000 iterations, N_p 1.3386 (lower 0.7380), P_eps/P_shaft 0.441, FAILED-CHECKS; change over last 20 %: torque_lower 0.42 %, torque_upper 0.93 %, mean_magU 0.30 %, mean_eps 1.86 %; 0.46 h
2026-12-04 11:05:40  extend 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_z17_47_sst: done at 9000 iterations, N_p 1.2843 (lower 0.7132), P_eps/P_shaft 0.442, FAILED-CHECKS; change over last 20 %: torque_lower 1.90 %, torque_upper 0.78 %, mean_magU 2.91 %, mean_eps 1.22 %; 0.47 h
2026-12-04 11:05:40  extend 2026-12-04: all done: th30_t1.5_w0.40_250mL_441rpm_sst FAILED-CHECKS; th30_t1.5_w0.40_250mL_441rpm_z17_47_sst FAILED-CHECKS
2026-12-04 11:05:41  ntfy sent (rc 0): CFD extend: sst FAILED-CHECKS; z17_47_sst FAILED-CHECKS
2026-12-04 11:07:23  state check 2026-12-04: th30_t1_w0.50_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th30_t1_w0.50)
2026-12-04 11:07:23  state check 2026-12-04: th30_t1.5_w0.50_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th30_t1.5_w0.50)
2026-12-04 11:07:24  state check 2026-12-04: th30_t1_w0.30_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th30_t1_w0.30)
2026-12-04 11:07:24  state check 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th30_t1.5_w0.40_250mL_441rpm_z17_47)
2026-12-04 11:08:24  ntfy sent (rc 0): CFD th30_t1_w0.50: FOAM FATAL in the solver log
2026-12-04 11:08:24  ntfy sent (rc 0): CFD th30_t1.5_w0.50: FOAM FATAL in the solver log
2026-12-04 11:08:24  ntfy sent (rc 0): CFD th30_t1_w0.30: FOAM FATAL in the solver log
2026-12-04 11:08:24  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_z17_47: FOAM FATAL in the solver log
2026-12-04 11:09:04  state check 2026-12-04: th30_t1_w0.50_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th30_t1_w0.50)
2026-12-04 11:09:04  state check 2026-12-04: th30_t1.5_w0.50_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th30_t1.5_w0.50)
2026-12-04 11:09:04  state check 2026-12-04: th30_t1_w0.30_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th30_t1_w0.30)
2026-12-04 11:09:04  state check 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th30_t1.5_w0.40_250mL_441rpm_z17_47)
2026-12-04 11:10:05  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_z17_47: run started (simpleFoam)
2026-12-04 11:13:15  extend 2026-12-04: all done: th30_t1.5_w0.40_250mL_441rpm_sst FAILED-CHECKS; th30_t1.5_w0.40_250mL_441rpm_z17_47_sst FAILED-CHECKS; th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40 OK; th30_t1.2_w0.30_z17_47 OK; th45_t1.2_w0.15_z17_47 OK
2026-12-04 11:13:15  ntfy sent (rc 0): CFD extend: sst FAILED-CHECKS; z17_47_sst FAILED-CHECKS; z17_47_rot40 OK; th30_t1.2_w0.30_z17_47 OK; th45_t1.2_w0.15_z17_47 OK
2026-12-04 12:02:03  state check 2026-12-04: th30_t1_w0.30_z17_47: done at 9000: N_p 1.0282 -> 1.0282, lower 0.4996 -> 0.4996, lower discharge 39.5 -> 39.5 deg, OK
2026-12-04 12:05:20  state check 2026-12-04: th30_t1_w0.50_z17_47: done at 9000: N_p 1.1352 -> 1.1352, lower 0.5376 -> 0.5376, lower discharge 34.1 -> 34.1 deg, OK-WARN
2026-12-04 12:06:02  state check 2026-12-04: th30_t1.5_w0.50_z17_47: done at 9000: N_p 1.2442 -> 1.2442, lower 0.6064 -> 0.6064, lower discharge 37.7 -> 37.7 deg, OK
2026-12-04 12:07:10  state check 2026-12-04: th30_t1.5_w0.40_250mL_441rpm_z17_47: done at 9000: N_p 1.2015 -> 1.2015, lower 0.5937 -> 0.5937, lower discharge 39.2 -> 39.2 deg, OK
2026-12-04 12:12:03  state check 2026-12-04: th45_t1_w0.30_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th45_t1_w0.30)
2026-12-04 12:15:21  state check 2026-12-04: th45_t1_w0.50_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th45_t1_w0.50)
2026-12-04 12:16:02  state check 2026-12-04: th45_t1.5_w0.30_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th45_t1.5_w0.30)
2026-12-04 12:17:11  state check 2026-12-04: th45_t1.5_w0.50_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th45_t1.5_w0.50)
2026-12-04 12:32:35  injection test: copied cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI -> cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI_injLow (settled flow at t = 16.586547950014459 only)
2026-12-04 12:32:45  injection test: waiting for the state check (pid 78828)
2026-12-04 12:56:04  state check 2026-12-04: th45_t1_w0.30_z17_47: done at 9000: N_p 1.8672 -> 1.8672, lower 0.9468 -> 0.9468, lower discharge 37.9 -> 37.9 deg, OK
2026-12-04 13:01:32  state check 2026-12-04: th45_t1.5_w0.30_z17_47: done at 9000: N_p 1.9955 -> 1.9955, lower 1.0439 -> 1.0439, lower discharge 44.7 -> 44.7 deg, OK-WARN
2026-12-04 13:03:10  state check 2026-12-04: th45_t1_w0.50_z17_47: done at 9000: N_p 2.2598 -> 2.2598, lower 1.1086 -> 1.1089, lower discharge 30.6 -> 30.6 deg, OK-WARN
2026-12-04 13:05:32  state check 2026-12-04: th45_t1.5_w0.50_z17_47: done at 9000: N_p 2.3278 -> 2.3278, lower 1.1576 -> 1.1576, lower discharge 33.4 -> 33.4 deg, OK
2026-12-04 13:06:04  state check 2026-12-04: th35_t1.2_w0.40_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th35_t1.2_w0.40)
2026-12-04 13:11:32  state check 2026-12-04: th40_t1.2_w0.40_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th40_t1.2_w0.40)
2026-12-04 13:13:10  state check 2026-12-04: th45_t1.2_w0.25_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th45_t1.2_w0.25)
2026-12-04 13:15:32  state check 2026-12-04: th30_t1.5_w0.40_z17_47: copy restarted 3000 -> 9000 iterations (cases/sensitivity/statecheck/th30_t1.5_w0.40)
2026-12-04 13:52:06  state check 2026-12-04: th35_t1.2_w0.40_z17_47: done at 9000: N_p 1.4531 -> 1.4531, lower 0.7048 -> 0.7048, lower discharge 36.8 -> 36.8 deg, OK
2026-12-04 13:56:52  state check 2026-12-04: th45_t1.2_w0.25_z17_47: done at 9000: N_p 1.7673 -> 1.7673, lower 0.9291 -> 0.9291, lower discharge 42.0 -> 42.0 deg, OK
2026-12-04 13:57:49  state check 2026-12-04: th40_t1.2_w0.40_z17_47: done at 9000: N_p 1.7902 -> 1.7902, lower 0.8837 -> 0.8837, lower discharge 36.8 -> 36.8 deg, OK-WARN
2026-12-04 14:02:26  state check 2026-12-04: th30_t1.5_w0.40_z17_47: done at 9000: N_p 1.2291 -> 1.2291, lower 0.6130 -> 0.6130, lower discharge 41.1 -> 41.1 deg, OK
2026-12-04 14:12:26  state check 2026-12-04: all done: th30_t1.5_w0.40_250mL_441rpm_z17_47 OK; th30_t1_w0.30_z17_47 OK; th30_t1_w0.50_z17_47 OK-WARN; th30_t1.5_w0.50_z17_47 OK; th45_t1_w0.30_z17_47 OK; th45_t1_w0.50_z17_47 OK-WARN; th45_t1.5_w0.30_z17_47 OK-WARN; th45_t1.5_w0.50_z17_47 OK; th35_t1.2_w0.40_z17_47 OK; th40_t1.2_w0.40_z17_47 OK-WARN; th45_t1.2_w0.25_z17_47 OK; th30_t1.5_w0.40_z17_47 OK
2026-12-04 14:12:26  ntfy sent (rc 0): CFD state check done: results/state_check_20261204.md
2026-12-04 14:12:46  injection test: started (low injection at r 8 mm, z 16.87 mm; 4 ranks; ends when mixed + 2 s hold, 6-12 s of flow = ~3.3-6.5 h)
2026-12-04 14:12:46  ntfy sent (rc 0): CFD injection test: started (low injection at r 8 mm, z 16.87 mm; 4 ranks; ends when mixed + 2 s hold, 6-12 s of flow = ~3.3-6.5 h)
2026-12-04 14:12:49  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow inject: tracer slug set at t = 16.5865 s; running to mixed + 2 s (at least 6 s, at most 12 s)
2026-12-04 14:14:16  injection test: watcher started (pid 98436)
2026-12-04 14:14:17  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_AMI_injLow: run started (pimpleFoam)
2026-12-04 14:14:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: no tracer data yet
2026-12-04 14:16:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.13 s; C07 CoV 9.105, C09 CoV 9.950
2026-12-04 14:18:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.19 s; C07 CoV 5.973, C09 CoV 6.489
2026-12-04 14:20:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.25 s; C07 CoV 4.410, C09 CoV 4.733
2026-12-04 14:22:46  injection test: cost 1866 s wall per simulated s (surface run 1,955); end at the 12 s cap ~20:26, earlier if mixed
2026-12-04 14:22:46  ntfy sent (rc 0): CFD injection test: cost 1866 s wall per simulated s (surface run 1,955); end at the 12 s cap ~20:26, earlier if mixed
2026-12-04 14:22:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.31 s; C07 CoV 3.720, C09 CoV 3.988
2026-12-04 14:24:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.38 s; C07 CoV 3.306, C09 CoV 3.571
2026-12-04 14:26:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.44 s; C07 CoV 2.990, C09 CoV 3.254
2026-12-04 14:28:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.51 s; C07 CoV 2.706, C09 CoV 2.963
2026-12-04 14:30:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.57 s; C07 CoV 2.435, C09 CoV 2.676
2026-12-04 14:32:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.64 s; C07 CoV 2.178, C09 CoV 2.399
2026-12-04 14:34:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.70 s; C07 CoV 1.944, C09 CoV 2.143
2026-12-04 14:36:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.76 s; C07 CoV 1.737, C09 CoV 1.913
2026-12-04 14:38:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.83 s; C07 CoV 1.555, C09 CoV 1.709
2026-12-04 14:40:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.89 s; C07 CoV 1.399, C09 CoV 1.535
2026-12-04 14:42:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 0.96 s; C07 CoV 1.269, C09 CoV 1.390
2026-12-04 14:44:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.02 s; C07 CoV 1.158, C09 CoV 1.268
2026-12-04 14:46:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.08 s; C07 CoV 1.068, C09 CoV 1.168
2026-12-04 14:48:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.15 s; C07 CoV 0.985, C09 CoV 1.075
2026-12-04 14:50:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.21 s; C07 CoV 0.912, C09 CoV 0.996
2026-12-04 14:52:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.27 s; C07 CoV 0.850, C09 CoV 0.928
2026-12-04 14:54:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.33 s; C07 CoV 0.789, C09 CoV 0.861
2026-12-04 14:56:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.40 s; C07 CoV 0.731, C09 CoV 0.798
2026-12-04 14:58:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.46 s; C07 CoV 0.679, C09 CoV 0.742
2026-12-04 15:00:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.52 s; C07 CoV 0.628, C09 CoV 0.687
2026-12-04 15:02:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.59 s; C07 CoV 0.583, C09 CoV 0.638
2026-12-04 15:04:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.65 s; C07 CoV 0.545, C09 CoV 0.596
2026-12-04 15:06:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.71 s; C07 CoV 0.510, C09 CoV 0.557
2026-12-04 15:08:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.77 s; C07 CoV 0.480, C09 CoV 0.523
2026-12-04 15:10:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.84 s; C07 CoV 0.450, C09 CoV 0.490
2026-12-04 15:12:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.90 s; C07 CoV 0.422, C09 CoV 0.459
2026-12-04 15:14:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 1.96 s; C07 CoV 0.399, C09 CoV 0.434
2026-12-04 15:16:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.02 s; C07 CoV 0.376, C09 CoV 0.408
2026-12-04 15:18:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.08 s; C07 CoV 0.354, C09 CoV 0.383
2026-12-04 15:20:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.14 s; C07 CoV 0.335, C09 CoV 0.362
2026-12-04 15:22:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.20 s; C07 CoV 0.319, C09 CoV 0.345
2026-12-04 15:24:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.25 s; C07 CoV 0.307, C09 CoV 0.331
2026-12-04 15:26:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.31 s; C07 CoV 0.294, C09 CoV 0.317
2026-12-04 15:28:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.36 s; C07 CoV 0.282, C09 CoV 0.304
2026-12-04 15:30:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.41 s; C07 CoV 0.272, C09 CoV 0.293
2026-12-04 15:32:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.45 s; C07 CoV 0.265, C09 CoV 0.284
2026-12-04 15:34:50  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.50 s; C07 CoV 0.257, C09 CoV 0.276
2026-12-04 15:36:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.55 s; C07 CoV 0.248, C09 CoV 0.266
2026-12-04 15:38:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.60 s; C07 CoV 0.241, C09 CoV 0.258
2026-12-04 15:40:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.65 s; C07 CoV 0.234, C09 CoV 0.250
2026-12-04 15:42:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.71 s; C07 CoV 0.227, C09 CoV 0.243
2026-12-04 15:44:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.75 s; C07 CoV 0.222, C09 CoV 0.236
2026-12-04 15:46:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.80 s; C07 CoV 0.215, C09 CoV 0.229
2026-12-04 15:48:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.86 s; C07 CoV 0.209, C09 CoV 0.222
2026-12-04 15:50:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.91 s; C07 CoV 0.203, C09 CoV 0.215
2026-12-04 15:52:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 2.96 s; C07 CoV 0.197, C09 CoV 0.210
2026-12-04 15:54:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.01 s; C07 CoV 0.192, C09 CoV 0.204
2026-12-04 15:56:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.06 s; C07 CoV 0.186, C09 CoV 0.197
2026-12-04 15:58:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.11 s; C07 CoV 0.182, C09 CoV 0.192
2026-12-04 16:00:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.16 s; C07 CoV 0.177, C09 CoV 0.187
2026-12-04 16:02:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.21 s; C07 CoV 0.172, C09 CoV 0.182
2026-12-04 16:04:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.26 s; C07 CoV 0.168, C09 CoV 0.177
2026-12-04 16:06:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.31 s; C07 CoV 0.163, C09 CoV 0.172
2026-12-04 16:08:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.36 s; C07 CoV 0.158, C09 CoV 0.167
2026-12-04 16:10:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.43 s; C07 CoV 0.153, C09 CoV 0.161
2026-12-04 16:12:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.49 s; C07 CoV 0.148, C09 CoV 0.156
2026-12-04 16:14:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.55 s; C07 CoV 0.143, C09 CoV 0.150
2026-12-04 16:16:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.61 s; C07 CoV 0.138, C09 CoV 0.145
2026-12-04 16:18:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.67 s; C07 CoV 0.134, C09 CoV 0.141
2026-12-04 16:20:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.72 s; C07 CoV 0.130, C09 CoV 0.136
2026-12-04 16:22:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.78 s; C07 CoV 0.126, C09 CoV 0.132
2026-12-04 16:24:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.83 s; C07 CoV 0.122, C09 CoV 0.128
2026-12-04 16:26:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.89 s; C07 CoV 0.118, C09 CoV 0.124
2026-12-04 16:28:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.93 s; C07 CoV 0.115, C09 CoV 0.121
2026-12-04 16:30:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 3.99 s; C07 CoV 0.112, C09 CoV 0.117
2026-12-04 16:32:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.04 s; C07 CoV 0.109, C09 CoV 0.114
2026-12-04 16:34:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.10 s; C07 CoV 0.106, C09 CoV 0.110
2026-12-04 16:36:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.16 s; C07 CoV 0.102, C09 CoV 0.107
2026-12-04 16:38:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.22 s; C07 CoV 0.099, C09 CoV 0.103
2026-12-04 16:40:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.28 s; C07 CoV 0.096, C09 CoV 0.100
2026-12-04 16:42:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.34 s; C07 CoV 0.093, C09 CoV 0.097
2026-12-04 16:44:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.40 s; C07 CoV 0.091, C09 CoV 0.094
2026-12-04 16:46:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.46 s; C07 CoV 0.088, C09 CoV 0.091
2026-12-04 16:48:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.52 s; C07 CoV 0.086, C09 CoV 0.089
2026-12-04 16:50:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.59 s; C07 CoV 0.083, C09 CoV 0.086
2026-12-04 16:52:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: monitor error: operands could not be broadcast together with shapes (1232,) (1231,) 
2026-12-04 16:54:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.71 s; C07 CoV 0.078, C09 CoV 0.081
2026-12-04 16:56:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.78 s; C07 CoV 0.075, C09 CoV 0.078
2026-12-04 16:58:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.84 s; C07 CoV 0.073, C09 CoV 0.075
2026-12-04 17:00:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.90 s; C07 CoV 0.070, C09 CoV 0.072
2026-12-04 17:02:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 4.97 s; C07 CoV 0.068, C09 CoV 0.070
2026-12-04 17:04:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.03 s; C07 CoV 0.065, C09 CoV 0.067
2026-12-04 17:06:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.09 s; C07 CoV 0.063, C09 CoV 0.065
2026-12-04 17:08:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.15 s; C07 CoV 0.061, C09 CoV 0.062
2026-12-04 17:10:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.22 s; C07 CoV 0.059, C09 CoV 0.060
2026-12-04 17:12:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.28 s; C07 CoV 0.057, C09 CoV 0.058
2026-12-04 17:14:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.34 s; C07 CoV 0.055, C09 CoV 0.056
2026-12-04 17:16:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.41 s; C07 CoV 0.053, C09 CoV 0.055
2026-12-04 17:18:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.47 s; C07 CoV 0.052, C09 CoV 0.053
2026-12-04 17:20:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.53 s; C07 CoV 0.051, C09 CoV 0.052
2026-12-04 17:22:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.59 s; C07 CoV 0.049, C09 CoV 0.051
2026-12-04 17:24:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.65 s; C07 CoV 0.048, C09 CoV 0.049
2026-12-04 17:26:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.72 s; C07 CoV 0.046, C09 CoV 0.048
2026-12-04 17:28:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.78 s; C07 CoV 0.045, C09 CoV 0.047
2026-12-04 17:30:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.84 s; C07 CoV 0.044, C09 CoV 0.045
2026-12-04 17:32:51  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.90 s; C07 CoV 0.042, C09 CoV 0.044
2026-12-04 17:34:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 5.96 s; C07 CoV 0.041, C09 CoV 0.043
2026-12-04 17:36:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.02 s; C07 CoV 0.040, C09 CoV 0.042
2026-12-04 17:38:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.09 s; C07 CoV 0.038, C09 CoV 0.040
2026-12-04 17:40:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.15 s; C07 CoV 0.037, C09 CoV 0.039
2026-12-04 17:42:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.21 s; C07 CoV 0.036, C09 CoV 0.038
2026-12-04 17:44:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.28 s; C07 CoV 0.035, C09 CoV 0.037
2026-12-04 17:46:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.34 s; C07 CoV 0.034, C09 CoV 0.036
2026-12-04 17:48:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.39 s; C07 CoV 0.033, C09 CoV 0.035
2026-12-04 17:50:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.44 s; C07 CoV 0.032, C09 CoV 0.034
2026-12-04 17:52:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.50 s; C07 CoV 0.031, C09 CoV 0.033
2026-12-04 17:54:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.55 s; C07 CoV 0.030, C09 CoV 0.032
2026-12-04 17:56:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.61 s; C07 CoV 0.029, C09 CoV 0.031
2026-12-04 17:58:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.65 s; C07 CoV 0.028, C09 CoV 0.030
2026-12-04 18:00:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.70 s; C07 CoV 0.028, C09 CoV 0.029
2026-12-04 18:02:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.75 s; C07 CoV 0.027, C09 CoV 0.029
2026-12-04 18:04:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.80 s; C07 CoV 0.026, C09 CoV 0.028
2026-12-04 18:06:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.84 s; C07 CoV 0.025, C09 CoV 0.027
2026-12-04 18:08:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.88 s; C07 CoV 0.025, C09 CoV 0.027
2026-12-04 18:10:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 6.94 s; C07 CoV 0.024, C09 CoV 0.026
2026-12-04 18:12:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.00 s; C07 CoV 0.023, C09 CoV 0.025
2026-12-04 18:14:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.06 s; C07 CoV 0.023, C09 CoV 0.024
2026-12-04 18:16:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.12 s; C07 CoV 0.022, C09 CoV 0.023
2026-12-04 18:18:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.18 s; C07 CoV 0.021, C09 CoV 0.023
2026-12-04 18:20:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.24 s; C07 CoV 0.020, C09 CoV 0.022
2026-12-04 18:22:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.30 s; C07 CoV 0.020, C09 CoV 0.021
2026-12-04 18:24:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.36 s; C07 CoV 0.019, C09 CoV 0.020
2026-12-04 18:26:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.42 s; C07 CoV 0.018, C09 CoV 0.020
2026-12-04 18:28:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.48 s; C07 CoV 0.018, C09 CoV 0.019
2026-12-04 18:30:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.53 s; C07 CoV 0.017, C09 CoV 0.018
2026-12-04 18:32:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.59 s; C07 CoV 0.017, C09 CoV 0.018
2026-12-04 18:34:52  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.65 s; C07 CoV 0.016, C09 CoV 0.017
2026-12-04 18:34:53  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: criterion met; stopAt writeNow
2026-12-04 18:36:53  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: t - t_inj = 7.65 s; C07 CoV 0.016, C09 CoV 0.017
2026-12-04 18:36:53  th30_t1.5_w0.40_250mL_441rpm_AMI_injLow tracer: pimpleFoam rc 0; stopped on the mixing criterion: True
2026-12-04 18:37:40  ntfy sent (rc 0): CFD th30_t1.5_w0.40_250mL_441rpm_AMI_injLow: finished at t = 24.24 s; no results file (expected for this case)
2026-12-04 18:37:51  injection test: analyse rc 0
2026-12-04 18:37:51  injection test: done: theta95 volume Sc_t 0.7 5.56 s, 0.9 5.62 s (surface 8.57 / 8.94 s); results/injection_position_20261204.md
2026-12-04 18:37:51  ntfy sent (rc 0): CFD injection test: done: theta95 volume Sc_t 0.7 5.56 s, 0.9 5.62 s (surface 8.57 / 8.94 s); results/injection_position_20261204.md
