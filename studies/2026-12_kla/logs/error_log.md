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

## (b) Fix-attempt counters (per case; at most 2, then FAILED)

| case | attempts used | note |
|---|---|---|
| ellipse_noprobe_z23.8_up | 1 | open error 2026-12-04 20:02: see (a); open error 2026-12-04 20:43: see (a); open error 2026-12-04 20:43: see (a) |
| ellipse_probe_z23.8_up | 1 | open error 2026-12-04 20:07: see (a); open error 2026-12-04 20:52: see (a); open error 2026-12-04 20:52: see (a) |
| segment_noprobe_z23.8_up | 1 | open error 2026-12-04 20:08: see (a); open error 2026-12-04 20:51: see (a) |
| segment_probe_z23.8_up | 1 | open error 2026-12-04 20:14: see (a); open error 2026-12-04 21:01: see (a); open error 2026-12-04 21:01: see (a) |
| E_sst | 1 | open error 2026-12-04 23:41: see (a); open error 2026-12-05 00:20: see (a) |


## (c) Prevention and rule changes

**2026-12-04: rules carried over from studies/2026-11_geometry_sweep** (user rules 2026-11-20/21): at most two fix attempts per
case, then FAILED with the reason; a systematic bug in a shared study script that is fixed in the script does not count against
any case; the same error in >= 3 cases stops the batch (probably systematic). Drivers write through `scripts/errlog.py` (file lock).
