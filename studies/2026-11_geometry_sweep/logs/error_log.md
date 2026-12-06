# Error log: studies/2026-11_geometry_sweep

How to use this file:
- Each new error is appended as a row at the end of the table in section (a).
- In the same edit, update its status and the counters table in section (b).
- Never append rows below sections (b) or (c).

Status: **open**, **resolved**, or **superseded** (with the time of the entry or rule that superseded it).

## (a) Error log

| case | time | error | cause | fix | result | counts against attempts | status |
|---|---|---|---|---|---|---|---|
| B2 (this run is now `cases/bridge/B2_fixedSurface`) | 2026-11-20 16:41 | mesh_quality_v2.py IndexError (index 230824 out of bounds) after a good mesh | cell count taken as owner.max()+1; the last cell appears only as a neighbour | nC = max(owner, neighbour) + 1; also fixed the Min/Total volume regex | rerun: B2 mesh WARN (interface max abs(n.theta) 0.498); B2 solve started by hand (fix 1 of 2) | no: shared-script bug, fixed in the script (rule of 2026-11-20 23:29) | superseded: the script error was resolved at 16:41; the mesh WARN was superseded by the area-fraction interface rule of 2026-11-20 evening (section c): PASS |
| B2 (this run is now `cases/bridge/B2_clear1.00`), B2a, B2b, B2c | 2026-11-20 23:18 | mesh_v2.py: the free surface was raised (67.52 -> 68.69 mm) but the liquid volume stayed 198.1919 mL in all three passes; the cases then passed the old +-1 % check and started solving at -0.90 % | runApplication (Allmesh) skips a step whose log exists, so passes 2-3 never re-meshed and the first checkMesh log was re-read | killed the four solves and cleaned the cases; mesh_v2.py now deletes the mesh logs, constant/polyMesh and 0/ before each pass | rerun (fix 1 of 2 for each case); one systematic script bug in 4 cases, reported to the user | no: systematic shared-script bug, fixed in the script (rule of 2026-11-20 23:29; counters reset) | resolved: 23:20 rerun reached 200.0 mL ± 0.02 % in 2 passes, all 4 PASS, finished 23:42 |
| th30_t1_w0.30 | 2026-11-20 23:44 | mesh check FAIL: tube-zone clearance 0.917 mm < 1 mm | (to diagnose) | - | case marked FAILED, skipped | no: systematic, fixed in the shared geometry by user decision (00:19) | superseded by the 2026-11-21 00:19 fix (rerun) |
| th45_t1_w0.30 | 2026-11-20 23:44 | mesh check FAIL: tube-zone clearance 0.917 mm < 1 mm | (to diagnose) | - | case marked FAILED, skipped | no: systematic, fixed in the shared geometry by user decision (00:19) | superseded by the 2026-11-21 00:19 fix (rerun) |
| th40_t1_w0.30 | 2026-11-20 23:44 | mesh check FAIL: tube-zone clearance 0.917 mm < 1 mm | (to diagnose) | - | case marked FAILED, skipped | no: systematic, fixed in the shared geometry by user decision (00:19) | superseded by the 2026-11-21 00:19 fix (rerun) |
| th35_t1_w0.30 | 2026-11-20 23:44 | mesh check FAIL: tube-zone clearance 0.917 mm < 1 mm | (to diagnose) | - | case marked FAILED, skipped | no: systematic, fixed in the shared geometry by user decision (00:19) | superseded by the 2026-11-21 00:19 fix (rerun) |
| th30/35/40/45_t1_w0.30 (systematic) | 2026-11-20 23:45 | DIAGNOSIS of the 4 rows above: mesh-measured tube-zone clearance 0.917-0.94 mm < 1 mm | the tube was placed with exactly 1.000 mm design clearance (user rule), so there is no margin. Snapping puts the meshed tube top 0.11 mm above the STL (16.481 against 16.373 mm); the zone bottom is right (17.369-17.373 mm). B2 measured 0.998-1.008 mm only because its background cell layers fell differently (surface 68.116 against 68.231 mm) | none yet: needs a change to the fixed tube position or to the clearance check, which are user decisions | sweep STOPPED (systematic, >= 3 cases); asking the user | no: diagnosis entry | resolved by the 2026-11-21 00:19 fix |
| th30/35/40/45_t1_w0.30 (systematic) | 2026-11-21 00:19 | FIX for the clearance failures | as diagnosed above | user decision 2026-11-21: tube lowered 0.25 mm (design clearance 1.25 mm, outlet / bend z 14.62 mm), tube surface refined to level 2; the 1 mm acceptance rule is unchanged; B2 rerun with it (the old B2 is kept as cases/bridge/B2_clear1.00) | rerun of the sweep from the first batch; systematic, so it does not count against these cases' attempts | no: systematic fix in the shared geometry | resolved: 00:21 rerun meshed PASS for all 4 first-batch cases (about 250k cells) and for B2 (tube-zone clearance 1.252 mm) |
| th30_t1.5_w0.40_250mL_441rpm_AMI | 2026-11-22 06:04 | AMI tracer phase (6.59-16.59 s) ran with no tracer: no tracerProbes/tracerVolume output, theta95 n/a | foamDictionary -set (stopAt writeNow, settle phase) rewrote controlDict with includes expanded, dropping #includeIfPresent "tracerFunctions" (file absent then); C07/C09 were set but never transported | scripts/ami_v2.py inject re-inserts #include "tracerFunctions" and refuses to run unless C07/C09/tracerProbes/tracerVolume are listed (tested on a copy). Shared-script bug: does not count against the case | flow and N_p usable; tracer rerun 16.59-26.59 s (2026-11-22 12:00-17:21) transported the tracer: theta95 volume 8.57 / 8.94 s, mass drift -0.05 % | no (shared-script bug) | resolved 2026-11-22 17:21 |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI | 2026-11-23 12:20 | ami_heights_report.py exited rc 1 at 12:10: FileNotFoundError, case.foam missing (the chain's phone message still said 'written') | script bug: report opens <case>/case.foam; build_ami_v2.py does not create it (the 24/54 AMI case had one from earlier hand post-processing) | report now creates the empty case.foam marker if missing; reran 12:19 | rc 0; results/ami_heights_sensitivity.md written | pending: an error is not an attempt; counted when a fix is applied | resolved 2026-11-23 12:19 |
| th30_t1.5_w0.40_250mL_441rpm_sst | 2026-12-03 23:52 | checks failed: not converged: torque_lower 0.59 %, mean_magU 3.33 %, mean_eps 0.74 % | (to diagnose) | - | kept, flagged | pending: an error is not an attempt; counted when a fix is applied | open |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_sst | 2026-12-03 23:52 | checks failed: not converged: torque_lower 1.52 %, mean_magU 2.28 %, mean_eps 1.92 % | (to diagnose) | - | kept, flagged | pending: an error is not an attempt; counted when a fix is applied | open |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40 | 2026-12-04 00:37 | checks failed: not converged: torque_lower 9.81 %, mean_magU 1.06 %, mean_eps 3.80 % | (to diagnose) | - | kept, flagged | pending: an error is not an attempt; counted when a fix is applied | open |
| th30_t1.2_w0.30_z17_47 | 2026-12-04 02:38 | checks failed: not converged: torque_lower 2.26 %, mean_eps 0.89 % | (to diagnose) | - | case marked FAILED, skipped | pending: an error is not an attempt; counted when a fix is applied | open |
| th45_t1.2_w0.15_z17_47 | 2026-12-04 05:21 | checks failed: not converged: torque_lower 1.53 %, mean_magU 3.58 %, mean_eps 2.35 % | (to diagnose) | - | case marked FAILED, skipped | pending: an error is not an attempt; counted when a fix is applied | open |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40 | 2026-12-04 10:04 | not converged after 3000 iterations (see the 2026-12-04 row above) | slow drift of the steady solution | fix attempt 1: restart from iteration 3000 to 6000 (iteration count; nothing else changed) | running | yes (1 of 2) | open |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_sst | 2026-12-04 10:04 | not converged after 3000 iterations (see the 2026-12-04 row above) | slow drift of the steady solution | fix attempt 1: restart from iteration 3000 to 6000 (iteration count; nothing else changed) | running | yes (1 of 2) | open |
| th30_t1.5_w0.40_250mL_441rpm_sst | 2026-12-04 10:04 | not converged after 3000 iterations (see the 2026-12-04 row above) | slow drift of the steady solution | fix attempt 1: restart from iteration 3000 to 6000 (iteration count; nothing else changed) | running | yes (1 of 2) | open |
| th30_t1.2_w0.30_z17_47 | 2026-12-04 10:04 | not converged after 3000 iterations (see the 2026-12-04 row above) | slow drift of the steady solution | fix attempt 1: restart from iteration 3000 to 6000 (iteration count; nothing else changed) | running | yes (1 of 2) | open |
| th30_t1.5_w0.40_250mL_441rpm_sst | 2026-12-04 10:36 | after fix attempt 1: not converged: torque_upper 2.84 %, mean_magU 2.25 %, mean_eps 1.76 % | (see convergence) | - | kept, flagged | - | open |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_sst | 2026-12-04 10:37 | after fix attempt 1: not converged: torque_lower 1.27 %, torque_upper 4.11 %, mean_magU 2.79 %, mean_eps 1.23 % | (see convergence) | - | kept, flagged | - | open |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_sst | 2026-12-04 10:37 | not converged after 6000 iterations (see the rows above) | sustained ~2 % torque oscillation (k-omega SST, frozen rotor) | fix attempt 2: restarted to 9000 iterations, under-relaxation 0.7 -> 0.5 (numerics only) | running | yes (2 of 2) | open |
| th30_t1.5_w0.40_250mL_441rpm_sst | 2026-12-04 10:37 | not converged after 6000 iterations (see the rows above) | sustained ~2 % torque oscillation (k-omega SST, frozen rotor) | fix attempt 2: restarted to 9000 iterations, under-relaxation 0.7 -> 0.5 (numerics only) | running | yes (2 of 2) | open |
| th45_t1.2_w0.15_z17_47 | 2026-12-04 10:41 | not converged after 3000 iterations (see the 2026-12-04 row above) | slow drift of the steady solution | fix attempt 1: restart from iteration 3000 to 6000 (iteration count; nothing else changed) | running | yes (1 of 2) | open |
| th30_t1.5_w0.40_250mL_441rpm_sst | 2026-12-04 11:05 | after fix attempt 2: not converged: torque_upper 0.93 %, mean_eps 1.86 % | (see convergence) | - | FAILED after 2 attempts (kept, flagged) | - | open |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_sst | 2026-12-04 11:05 | after fix attempt 2: not converged: torque_lower 1.90 %, torque_upper 0.78 %, mean_magU 2.91 %, mean_eps 1.22 % | (see convergence) | - | FAILED after 2 attempts (kept, flagged) | - | open |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_it9000 | 2026-12-04 11:07 | state-check restart failed (rc 1; see log.simpleFoam) | script bug in state_check_20261204.py: the copies sit one folder deeper, so the relative #include paths in controlDict broke | include paths rewritten for the copy (11:10); copies remade and rerun | FAILED (diagnostic copy) | no (shared-script bug) | resolved 2026-12-04 11:10 |
| th30_t1_w0.50_z17_47_it9000 | 2026-12-04 11:07 | state-check restart failed (rc 1; see log.simpleFoam) | script bug in state_check_20261204.py: the copies sit one folder deeper, so the relative #include paths in controlDict broke | include paths rewritten for the copy (11:10); copies remade and rerun | FAILED (diagnostic copy) | no (shared-script bug) | resolved 2026-12-04 11:10 |
| th30_t1_w0.30_z17_47_it9000 | 2026-12-04 11:07 | state-check restart failed (rc 1; see log.simpleFoam) | script bug in state_check_20261204.py: the copies sit one folder deeper, so the relative #include paths in controlDict broke | include paths rewritten for the copy (11:10); copies remade and rerun | FAILED (diagnostic copy) | no (shared-script bug) | resolved 2026-12-04 11:10 |
| th30_t1.5_w0.50_z17_47_it9000 | 2026-12-04 11:07 | state-check restart failed (rc 1; see log.simpleFoam) | script bug in state_check_20261204.py: the copies sit one folder deeper, so the relative #include paths in controlDict broke | include paths rewritten for the copy (11:10); copies remade and rerun | FAILED (diagnostic copy) | no (shared-script bug) | resolved 2026-12-04 11:10 |

## (b) Fix-attempt counters (per case; at most 2, then FAILED)

Rule (user, 2026-11-20 23:29): a systematic bug in a shared study script that hits several cases and is fixed in that script does **not** count against any case's two attempts. The entries in (a) stay as logged.

| case | attempts used | note |
|---|---|---|
| B1 | 0 | no errors |
| B2_fixedSurface (the first B2) | 0 | the mesh_quality_v2.py IndexError (16:41) was a shared-script bug, fixed in the script: does not count |
| B2_clear1.00 (the B2 that ran with the splits) | 0 | reset: mesh_v2.py runApplication/log bug (23:18; shared script, 4 cases) |
| B2 (rerun, 2026-11-21: tube design clearance 1.25 mm, tube level 2) | 0 | no errors of its own; the rerun follows the systematic clearance fix (00:19), which does not count |
| B2a | 0 | reset: mesh_v2.py runApplication/log bug (shared script, 4 cases) |
| B2b | 0 | reset: mesh_v2.py runApplication/log bug (shared script, 4 cases) |
| B2c | 0 | reset: mesh_v2.py runApplication/log bug (shared script, 4 cases) |
| th30_t1_w0.30 | 0 | clearance FAIL at 23:44 was systematic, fixed in the shared geometry by user decision (00:19): does not count |
| th35_t1_w0.30 | 0 | as th30_t1_w0.30 |
| th40_t1_w0.30 | 0 | as th30_t1_w0.30 |
| th45_t1_w0.30 | 0 | as th30_t1_w0.30 |
| th30_t1.5_w0.40_250mL_441rpm_AMI | 0 | open error 2026-11-22 06:04: see (a) |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI | 0 | open error 2026-11-23 12:20: see (a) |
| th30_t1.5_w0.40_250mL_441rpm_sst | 2 | open error 2026-12-03 23:52: see (a); attempt 1 2026-12-04 10:04: restart to 6000 iterations; open error 2026-12-04 10:36: see (a); attempt 2 2026-12-04 10:37: restarted to 9000 iterations, under-relaxation 0.7 -> 0.5; open error 2026-12-04 11:05: see (a) |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_sst | 2 | open error 2026-12-03 23:52: see (a); attempt 1 2026-12-04 10:04: restart to 6000 iterations; open error 2026-12-04 10:37: see (a); attempt 2 2026-12-04 10:37: restarted to 9000 iterations, under-relaxation 0.7 -> 0.5; open error 2026-12-04 11:05: see (a) |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40 | 1 | open error 2026-12-04 00:37: see (a); attempt 1 2026-12-04 10:04: restart to 6000 iterations |
| th30_t1.2_w0.30_z17_47 | 1 | open error 2026-12-04 02:38: see (a); attempt 1 2026-12-04 10:04: restart to 6000 iterations |
| th45_t1.2_w0.15_z17_47 | 1 | open error 2026-12-04 05:21: see (a); attempt 1 2026-12-04 10:41: restart to 6000 iterations |
| th30_t1.5_w0.40_250mL_441rpm_z17_47_it9000 | 0 | include-path bug in the state-check script (11:07), fixed in the script: does not count |
| th30_t1_w0.50_z17_47_it9000 | 0 | include-path bug in the state-check script (11:07), fixed in the script: does not count |
| th30_t1_w0.30_z17_47_it9000 | 0 | include-path bug in the state-check script (11:07), fixed in the script: does not count |
| th30_t1.5_w0.50_z17_47_it9000 | 0 | include-path bug in the state-check script (11:07), fixed in the script: does not count |


## (c) Prevention and rule changes

**2026-11-20 evening (before the 23:17 splits): rule changes (user)**
- **Interface:** the WARN rule changed from max |n·θ̂| > 0.1 to the area fraction of interface faces with |n·θ̂| > 0.1. It is calibrated on rung 3e (lower 0.82 %, upper 0.66 %), and a case WARNs above 2× that. The mean, max and count are always reported.
- **Volume:** the free surface is set per case for 200 mL ± 0.1 % of liquid (`scripts/mesh_v2.py`).

**2026-11-20 23:29: prevention after the mesh_v2.py bug; fix-attempt rule (user)**
- Every generated Allmesh now clears the mesh logs, constant/polyMesh and 0/ before blockMesh. The bridge cases' Allmesh files were patched the same way.
- mesh_v2.py does the same before every pass.
- The sweep driver now meshes through mesh_v2.py (surface for 200 mL), not Allmesh directly. It rebuilds and re-meshes on every (re)run.
- Tested on a temporary worst-case sweep case (θ 45°, t 1.5 mm, w 0.50):
  - pass 1 at the spec surface: −1.401 %;
  - pass 2 at 68.424 mm: −0.009 % (re-meshed);
  - rerun of the whole wrapper on the same case: snappyHexMesh ran again (log time 23:28:48 against 23:27:49).
  - Mesh PASS. The test case was then deleted.
- Fix-attempt rule: as stated in (b).

**2026-11-21 00:19: clearance design margin (user)**
- The sparge tube is placed with 1.25 mm design clearance below the lower rotor zone (1 mm rule + 0.25 mm for snapping). Outlet and bend are at z = 14.62 mm.
- The tube surface is refined to level 2.
- The 1 mm acceptance rule (checked on the mesh) is unchanged.

**2026-11-21 00:37: structure of this file (user)**
- Three sections: (a) one chronological error table, (b) the counters, (c) these notes.
- New errors are appended as rows at the end of the table in (a). Each row's status and the counters in (b) are updated in the same edit. Rows are never appended below (b) or (c).
- `scripts/errlog.py` does this for the automated drivers.

**2026-11-21 00:39: concurrent writes (user)**
- `scripts/errlog.py` now holds an exclusive `fcntl.flock` on `logs/.error_log.lock` (plus a thread lock) around the whole read-modify-write. It writes a temporary file and `os.replace`s it.
- Tested on a copy with 8 processes × 2 threads × 15 writes at once:
  - with the lock: 240 of 240 rows and counter notes kept, sections intact, nothing below (c);
  - lock disabled (control): only 72 of 240 kept.
- Applied before the second sweep batch.
