# Error log: studies/2026-12_kla

How to use this file:
- Each new error is appended as a row at the end of the table in section (a).
- In the same edit, update its status and the counters table in section (b).
- Never append rows below sections (b) or (c).

Status: **open**, **resolved**, or **superseded** (with the time of the entry or rule that superseded it).

## (a) Error log

| case | time | error | cause | fix | result | counts against attempts | status |
|---|---|---|---|---|---|---|---|
| ellipse_noprobe_z23.8_up | 2026-12-04 20:02 | not converged: torque_lower 1.06 %, torque_upper 0.77 % | slow convergence | attempt 1: restart 3000 -> 6000 iterations | running | yes (attempt 1) | open |
| ellipse_probe_z23.8_up | 2026-12-04 20:07 | not converged: torque_upper 1.52 %, mean_magU 0.58 %, mean_eps 1.04 % | slow convergence | attempt 1: restart 3000 -> 6000 iterations | running | yes (attempt 1) | open |
| segment_noprobe_z23.8_up | 2026-12-04 20:08 | not converged: torque_lower 1.27 %, mean_eps 0.59 % | slow convergence | attempt 1: restart 3000 -> 6000 iterations | running | yes (attempt 1) | open |
| segment_probe_z23.8_up | 2026-12-04 20:14 | not converged: torque_lower 1.40 % | slow convergence | attempt 1: restart 3000 -> 6000 iterations | running | yes (attempt 1) | open |
| ellipse_noprobe_z23.8_up | 2026-12-04 20:43 | after attempt 1: FAILED-CHECKS (not converged: torque_lower 0.69 %) | slow convergence | attempt 1 done | FAILED-CHECKS | yes (attempt 1) | open |
| ellipse_noprobe_z23.8_up | 2026-12-04 20:43 | checks failed: not converged: torque_lower 0.69 % | (to diagnose) | - | FAILED (reported) | pending: an error is not an attempt; counted when a fix is applied | open |
| segment_noprobe_z23.8_up | 2026-12-04 20:51 | after attempt 1: OK | slow convergence | attempt 1 done | OK | yes (attempt 1) | resolved |
| ellipse_probe_z23.8_up | 2026-12-04 20:52 | after attempt 1: FAILED-CHECKS (not converged: torque_lower 0.92 %, torque_upper 0.73 %, mean_magU 0.94 %, mean_eps 1.31 %) | slow convergence | attempt 1 done | FAILED-CHECKS | yes (attempt 1) | open |
| ellipse_probe_z23.8_up | 2026-12-04 20:52 | checks failed: not converged: torque_lower 0.92 %, torque_upper 0.73 %, mean_magU 0.94 %, mean_eps 1.31 % | (to diagnose) | - | FAILED (reported) | pending: an error is not an attempt; counted when a fix is applied | open |
| segment_probe_z23.8_up | 2026-12-04 21:01 | after attempt 1: FAILED-CHECKS (not converged: torque_upper 1.69 %, mean_eps 1.59 %) | slow convergence | attempt 1 done | FAILED-CHECKS | yes (attempt 1) | open |
| segment_probe_z23.8_up | 2026-12-04 21:01 | checks failed: not converged: torque_upper 1.69 %, mean_eps 1.59 % | (to diagnose) | - | FAILED (reported) | pending: an error is not an attempt; counted when a fix is applied | open |
| E_sst | 2026-12-04 23:41 | not converged: torque_lower 3.70 %, mean_magU 2.87 %, mean_eps 4.66 % | slow convergence | attempt 1: restart 3000 -> 6000 | running | yes (attempt 1) | open |
| E_sst | 2026-12-05 00:20 | after attempt 1: FAILED-CHECKS | slow convergence | attempt 1 done | FAILED-CHECKS | yes (attempt 1) | open |
| segment_probe_z23.8_300rpm_AMI | 2026-12-06 04:18 | AMI analyse failed: FileNotFoundError(2, 'No such file or directory') (settle rc 0) | (to diagnose) | - | case marked FAILED, skipped | pending: an error is not an attempt; counted when a fix is applied | open |
| E_segment_d10_r22 | 2026-12-06 04:50 | mesh FAIL: probe-zone clearance 0.955 mm < 1 mm | (to diagnose) | - | not run | pending: an error is not an attempt; counted when a fix is applied | open |
| E_segment_d8_r21 | 2026-12-06 04:56 | mesh FAIL: probe-zone clearance 0.982 mm < 1 mm | (to diagnose) | - | not run | pending: an error is not an attempt; counted when a fix is applied | open |
| mesh4_s071_2p | 2026-12-06 06:48 | 0.2 s check failed (rc 0): last solver log did not end with 'End' | (to diagnose) | restart from 0 with maxCo 0.25 | retrying | attempt 1 | open |
| mesh4_s071_2p | 2026-12-06 08:53 | 0.2 s check failed (rc 0): last solver log did not end with 'End' | (to diagnose) | - | F stopped | 2 of 2 used | open |
| step_F | 2026-12-06 08:53 | F 300 rpm: the 0.2 s check failed twice | (to diagnose) | - | F and the remaining speeds stopped | pending: an error is not an attempt; counted when a fix is applied | open |
| mesh4_s071_2p | 2026-12-06 10:10 | the two 0.2 s check failures (06:48, 08:53) were a bug in twophase_v3.check(): the parallel log ends 'End' + 'Finalising parallel run', so endswith('End') failed; both runs had reached t = 0.2 s cleanly (alpha max 0.58 / 0.65, balance 0.15 %, no NaN) | script bug (check), not the run | check now looks for an 'End' line among the last 20 lines; counter reset to 0 (user 2026-12-06) | F 300 rpm resumed from attempt 0's 0.2 s state | not counted (script bug); counter reset to 0 | resolved |
| step_F | 2026-12-06 10:10 | F stopped by the 0.2 s check bug (see mesh4_s071_2p) | script bug | check fixed; F restarted (300, 500, conditional 400 rpm) | F restarted 2026-12-06 | not counted | resolved |
| mesh4_s071_2p | 2026-12-06 11:11 | 3 s run: rc 0; NaN/Inf in the solver log; FOAM FATAL in the solver log; last solver log has no 'End' line near its end; max /U.water/ 56.21 m/s > 5 x tip speed 0.41 | (to diagnose) | - | analysed up to the last time | pending: an error is not an attempt; counted when a fix is applied | open |
| queue_20261206b | 2026-12-06 11:25 | main line exception: FileNotFoundError(2, 'No such file or directory') | (to diagnose) | - | main line stopped | pending: an error is not an attempt; counted when a fix is applied | open |
| mesh4_s071_2p | 2026-12-06 11:25 | diverged at t = 0.388 s (run from 0.2 s): gas pocket alpha ~0.6 behind the lower impeller near the hub (r 8 mm, z 27 mm); Ur Courant spike, dt 5.5e-5 -> 5e-8 s, e.air NaN, FOAM FATAL 'Negative initial temperature'; max Co 0.23 before | numerical: high local gas fraction with drag coupling (to confirm) | none yet: user 11:20 'stop all F, wait for me' | F held (logs/F_HOLD) | no fix attempt used (0 of 2) | open |
| queue_20261206b | 2026-12-06 11:25 | after F 300 ended with problems (rc 1) the queue still ran the 15 % check on unsettled, diverging fields and started F 500; the 15 % result is invalid | script bug (queue accepted rc 1) | F stopped by hand 11:24 (F 500 killed at t < 0.2 s); compare report marked invalid | F held | not counted | resolved |
| 5th_segment_m071_300rpm_tube20 | 2026-12-06 11:55 | driver exception: AttributeError("'NoneType' object has no attribute 'group'") | (to diagnose) | - | case marked FAILED | pending: an error is not an attempt; counted when a fix is applied | open |
| 5th_segment_m071_500rpm_tube20 | 2026-12-06 11:56 | driver exception: AttributeError("'NoneType' object has no attribute 'group'") | (to diagnose) | - | case marked FAILED | pending: an error is not an attempt; counted when a fix is applied | open |
| queue_20261206d | 2026-12-06 11:58 | mesh_quality_v3.py crashed (TypeError np.inf & array) on all three moved-outlet meshes: unparenthesised conditional when no tube point lies under the rotor zone | script bug (outboard outlet case never exercised) | parenthesised; re-check on segment_m071_300rpm_tube20: PASS, clr 2.98 mm, V_err -0.008 %; queue d stopped and restarted (cases rebuilt) | restarted | no (script bug) | resolved |
| mesh4_s071_2p | 2026-12-06 12:15 | fix attempt 1 failed before 0.5 s (rc 0, t = 0.37514): FOAM FATAL in the solver log; last solver log has no 'End' line near its end; max /U.water/ 56.21 m/s > 5 x tip speed 0.41 | (to diagnose) | attempt 1: residualAlpha air 1e-4 + limitTemperature air | F stopped; sparger move to be proposed | attempt 1 of 2 | open |
| mesh4_s071_2p | 2026-12-06 12:33 | fix attempt 1 (fallback) stopped by plan at t = 0.37514 s; check: FOAM FATAL in the solver log; last solver log has no 'End' line near its end; max /U.water/ 56.21 m/s > 5 x tip speed 0.41 | plan change (moved outlet is the main path) | attempt 1 used | fields kept (fallback) | attempt 1 of 2 | resolved |
| mesh4_s071_2p | 2026-12-06 12:55 | correction: fix attempt 1 diverged on its own at 12:15 (t = 0.37514 s, FOAM FATAL "Negative initial temperature T0: -294.125" on rank 3), before the planned stop at 12:33; limitTemperature did not prevent it (the error is raised in the energy-to-T inversion, before the fvOption limit acts) | gas pocket at the hub (old outlet r 8 mm) | none further (moved outlet is the main path) | attempt 1 failed before 0.5 s | attempt 1 of 2 | resolved |
| ra_check | 2026-12-06 13:28 | run rc 0, compare rc 1 | (to diagnose) | - | production uses residualAlpha 1e-6 (original value) | pending: an error is not an attempt; counted when a fix is applied | open |
| segment_m071_300rpm_tube20_2p | 2026-12-06 16:33 | 3 s run: rc 0; FOAM FATAL in the solver log; last solver log has no 'End' line near its end; max /U.water/ 2497.00 m/s > 5 x tip speed 0.41 | (to diagnose) | - | analysed up to the last time | pending: an error is not an attempt; counted when a fix is applied | open |
| segment_m071_300rpm_tube20_2p | 2026-12-07 01:38 | F 300 on the moved outlet (r 20 mm) diverged at t = 0.4804 s (16:33): FOAM FATAL negative air temperature (T0 -1.5 K, rank 3), dt collapsed to 1.7e-8 s, alpha max 0.74. Lower hub stayed gas-free; a new cluster formed at the UPPER impeller hub (r 3-8 mm, z 50-54 mm, upper impeller centre z 53.8 mm): 34 cells alpha > 0.3, 1.2 % of the gas at 0.4 s (results/f300_tube20_pocket_diagnosis.md) | gas accumulation at an impeller hub (now the upper one); all three crashes occur once alpha max passes 0.6-0.74, inside the linear blending range 0.5-0.7 (air-in-water -> water-in-air models) | none (F held, logs/F_HOLD; user decides) | F 300 not usable; one-way check, F 500, F 400 not run | attempt 0 of 2 | open |
| segment_m071_300rpm_tube20_2p | 2026-12-07 01:51 | fix attempt 1 started (user 2026-12-07): restart from 0.4 s with blending none (air dispersed in continuous water), all else unchanged; trapped-gas check now excludes the inlet face cells; 2 % stop rule | crash at 0.480 s (alpha > 0.5 into the blending range) | attempt 1: no blending | running (queue_20261207.py) | attempt 1 of 2 | open |
| segment_m071_300rpm_tube20_2p | 2026-12-07 07:15 | fix attempt 1 (no blending) not usable: trapped-gas flag: 11.0 % of the gas in cells with alpha > 0.3 after settling | (to diagnose) | attempt 1 used; no attempt 2 (user 2026-12-07) | S2 on the one-way model, unvalidated against two-phase | attempt 1 of 2 | open |
| segment_m071_300rpm_tube20_2p | 2026-12-07 13:26 | fix attempt 1 accepted with caveat (user 2026-12-07 13:20): trapped-gas share 10.4-11 % from 0.8 s, stable; limit 10 % heuristic | gas pocket at the upper hub, stable | - | accepted; main values without trapped cells, whole tank = upper bound; one-way check passes 15 % | no new attempt | resolved |
| segment_m071_500rpm_tube20_2p | 2026-12-08 11:13 | 3 s run: rc 0; max /U.water/ 22.37 m/s > 5 x tip speed 0.69 | (to diagnose) | - | analysed up to the last time | pending: an error is not an attempt; counted when a fix is applied | open |
| segment_m071_500rpm_tube20_2p | 2026-12-08 11:14 | F 500 not usable: no stop-rule record in case.json (driver ended early) | (to diagnose) | - | held; waiting for the user (no automatic fix); queue carries on | pending: an error is not an attempt; counted when a fix is applied | open |
| segment_m071_500rpm_tube20_2p | 2026-12-08 11:15 | F 500 not usable: acceptance rule (user 2026-12-08) failed: (a) free-gas holdup +4.5 % between the last two 0.25 s windows (limit 2 %); (b) trapped cells only 29 % of the continuing build-up over the last 0.5 s (limit 80 %); stopped at t = 1.92 s (writeNow). results/f500_acceptance_check.md | free gas not settled (not only the pocket) | - | stopped; 500 rpm two-phase not usable (user rule); queue carries on | pending: an error is not an attempt; counted when a fix is applied | resolved |
| E_sst_m141 | 2026-12-09 03:47 | not converged: torque_upper 2.03 %, mean_eps 0.68 % | slow convergence | attempt 1: restart 3000 -> 6000 | running | yes (attempt 1) | open |
| E_sst_m141 | 2026-12-09 05:10 | after attempt 1: FAILED-CHECKS | slow convergence | attempt 1 done | FAILED-CHECKS | yes (attempt 1) | open |
| E_sst_m141 | 2026-12-09 09:29 | after attempt 1: FAILED-CHECKS (not converged) | slow convergence (steady SST oscillates) | attempt 2 (user 2026-12-09, the last): continue 6000 -> 10000, relaxation U 0.7 -> 0.5, k/omega 0.7 -> 0.5, 2 h cap | running | yes (attempt 2) | open |
| E_sst_m141 | 2026-12-09 11:17 | after attempt 2: FAILED-CHECKS (not converged: torque_upper 1.13 %, mean_magU 2.05 %, mean_eps 1.95 %) | steady SST oscillates | attempt 2 done; reported as last-2000-iteration mean with min-max amplitude | indicative (steady SST does not converge to 0.5%; averaged): N_p 1.916 | yes (attempt 2, the last) | resolved |

## (b) Fix-attempt counters (per case; at most 2, then FAILED)

| case | attempts used | note |
|---|---|---|
| ellipse_noprobe_z23.8_up | 1 | open error 2026-12-04 20:02: see (a); open error 2026-12-04 20:43: see (a); open error 2026-12-04 20:43: see (a) |
| ellipse_probe_z23.8_up | 1 | open error 2026-12-04 20:07: see (a); open error 2026-12-04 20:52: see (a); open error 2026-12-04 20:52: see (a) |
| segment_noprobe_z23.8_up | 1 | open error 2026-12-04 20:08: see (a); open error 2026-12-04 20:51: see (a) |
| segment_probe_z23.8_up | 1 | open error 2026-12-04 20:14: see (a); open error 2026-12-04 21:01: see (a); open error 2026-12-04 21:01: see (a) |
| E_sst | 1 | open error 2026-12-04 23:41: see (a); open error 2026-12-05 00:20: see (a) |
| segment_probe_z23.8_300rpm_AMI | 0 | open error 2026-12-06 04:18: see (a) |
| E_segment_d10_r22 | 0 | open error 2026-12-06 04:50: see (a) |
| E_segment_d8_r21 | 0 | open error 2026-12-06 04:56: see (a) |
| mesh4_s071_2p | 1 | open error 2026-12-06 06:48: see (a); open error 2026-12-06 08:53: see (a); 2026-12-06: counter RESET to 0 by the user (both failures were the check bug); open error 2026-12-06 11:11: see (a); open error 2026-12-06 11:25: see (a); open error 2026-12-06 12:15: see (a); open error 2026-12-06 12:33: see (a); open error 2026-12-06 12:55: see (a) |
| step_F | 0 | open error 2026-12-06 08:53: see (a); 2026-12-06: resolved, F restarted |
| queue_20261206b | 0 | open error 2026-12-06 11:25: see (a); open error 2026-12-06 11:25: see (a) |
| 5th_segment_m071_300rpm_tube20 | 0 | open error 2026-12-06 11:55: see (a) |
| 5th_segment_m071_500rpm_tube20 | 0 | open error 2026-12-06 11:56: see (a) |
| queue_20261206d | 0 | open error 2026-12-06 11:58: see (a) |
| ra_check | 0 | open error 2026-12-06 13:28: see (a) |
| segment_m071_300rpm_tube20_2p | 1 | open error 2026-12-06 16:33: see (a); open error 2026-12-07 01:38: see (a); open error 2026-12-07 01:51: see (a); open error 2026-12-07 07:15: see (a); open error 2026-12-07 13:26: see (a) |
| segment_m071_500rpm_tube20_2p | 0 | open error 2026-12-08 11:13: see (a); open error 2026-12-08 11:14: see (a); open error 2026-12-08 11:15: see (a) |
| E_sst_m141 | 2 | open error 2026-12-09 03:47: see (a); open error 2026-12-09 05:10: see (a); open error 2026-12-09 09:29: see (a); open error 2026-12-09 11:17: see (a) |


## (c) Prevention and rule changes

**2026-12-04: rules carried over from studies/2026-11_geometry_sweep** (user rules 2026-11-20/21): at most two fix attempts per
case, then FAILED with the reason; a systematic bug in a shared study script that is fixed in the script does not count against
any case; the same error in >= 3 cases stops the batch (probably systematic). Drivers write through `scripts/errlog.py` (file lock).
