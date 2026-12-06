# Status: studies/2026-12_kla

_Updated 2026-12-05 21:00_

## Your request of 2026-12-04 ~17:50 (Miranda et al. 2026)
| item | what | state |
|---|---|---|
| 0 | status of the 3 Dec queue | reported in chat (see studies/2026-11_geometry_sweep/STATUS.md) |
| 1 | geometry v3 (`config/geometry_v3.yaml`), blades from W and α, 2 planforms, pH probe, baffles 6.35 mm, render | **done 18:10**: `results/figures/blades/v3_planforms.png`, `results/blades_v3.json`; test mesh PASS (367k cells) |
| 2 | power numbers: 2 planforms × probe on/off × 2 heights, down-pumping (8 cases; your message said 16) + up-pumping at the baseline (4) | **queued**: `scripts/chain_v3_20261204.sh` starts `scripts/run_v3_checks.py` when the 2026-11 injection test ends (~18:50); ~1 h per case, 4 at a time -> 3 rounds, ~3 h |
| 3 | frozen-flow mixing, baseline, 2 planforms × probe on/off, paper criterion + plane map | queued after item 2's first round (same driver; ~45 min) |
| 4 | report `results/geometry_v3_checks.md`; then stop and wait for you before any AMI or two-phase run | written by the driver at the end (~22:00) |

Cost measured on the build test (`cases/_buildtest/ellipse_probe`, 367k cells): mesh 3 min; simpleFoam ~1.0 s per iteration on
one core (3000 iterations ~50-60 min with 4 jobs side by side); tracer 0.3 s per 2 ms step (15 s ~40 min).

## Notifications (changed 2026-12-04 18:30, your request)
Phone messages now have a title, a short multi-line message and a priority: **silent** for routine (each case done:
"Case done (3/16): ellipse, probe, 23.8/53.8 mm, down" + N_p vs paper + batch progress and ETA), **normal** for the batch
start and warnings, **loud** for failures, low disk and the batch end, **urgent** only if the driver crashes or goes silent
(watchdog). At a glance: `python3 scripts/status.py`; history `logs/events.jsonl`; snapshot `logs/status.json`.

## Night queue 2026-12-04 (your message ~18:40): notes, newest first
<!-- night queue notes -->
- 2026-12-05 21:00 Gate queue (`scripts/queue_20261205.py`) STOPPED at 21:01 at your request ("wait before starting a run"), during meshing of the 4 gate cases; no solver ran. Partly meshed folders in cases/v3_checks_m141/ (not deleted). Restart: nohup python3 -u scripts/queue_20261205.py &
- 2026-12-05 20:59 gate on mesh 1.41 started: 4 cases (ellipse/segment x probe/no probe), 250 mL, 441 rpm, baseline heights; ~2 h
- 2026-12-05 20:44 Four-mesh study finished 16:13 (results/meshstudy4_v3.md): N_p 1.707 / 1.788 / 1.879 / 1.900 at scale 0.71 / 1.0 / 1.41 / 2.0; finest triplet monotonic, extrapolated 1.906, GCI fine 0.39 %, medium (1.41) 1.81 %. The production mesh (1.0) is ~6 % below the extrapolated value. Nothing running; C, D, F wait for the user (power gate). Disk 57 GB free (20:44).
- 2026-12-05 12:50 Four-mesh study running (`scripts/run_meshstudy4_v3.py`, pid `logs/run_meshstudy4_v3.pid`, started 12:49): segment, probe, 200 mL, 300 rpm; background scale 0.71 / 1.0 (E medium, reused) / 1.41 / 2.0 so that r ~1.3; 3 serial jobs, watchers + phone alerts; ~5-6 h; results/meshstudy4_v3.md.
- 2026-12-05 05:56 E report corrected (script wording bug): the mesh study is DIVERGENT (fine +4.36 % vs medium, medium +0.46 % vs coarse); the GCI 0.08 % / p 12.58 in the 00:20 phone message are not valid and are no longer quoted. Disk 11 GB free (was 25 GB at 19:00).
- 2026-12-04 19:25 E started: mesh study + zones + SST on the fifth core (outline segment; pid 31340)
- 2026-12-04 19:25 B power gate: STOP C, D, F: no outline within 20 % (or no trusted results); only E runs; outline segment; FLAG power gate failed: best outline 'segment' 20.5 % off; results/power_gate.md
- 2026-12-04 19:04 **Rule (user 2026-12-04): no git writes, ever.** No commit, branch, stash or push, during or after the queue. The user commits. Checked: no script in A-F, the orchestrator, the watcher, notify or the 08:00 summary calls git. Also recorded in the study CLAUDE.md.
- 2026-12-04 19:02 F script ready: `scripts/twophase_v3.py` (built and run 43 steps serially on the build-test mesh, then removed the test report: inflow 10.00 mL/min, gas balance -3.8 %, no NaN). Sparger = 45-degree cut end of the tube: air enters along the tube axis, flux 10 mL/min through the cut face. Check thresholds at 0.2 s are mine (see the script docstring).
- 2026-12-04 18:42 night queue started (`scripts/queue_night_20261204.py`): A running; B when its 4 baseline cases are done

## Running
- A: `scripts/run_v3_checks.py` (pid `logs/run_v3_checks.pid`, started 18:37 by the chain): 4 baseline down cases running. Watcher and phone
  alert per case; results in `results/v3_checks.json`; errors in `logs/error_log.md`.
- Night queue `scripts/queue_night_20261204.py` (pid `logs/queue_night_20261204.pid`): B gate -> E, C, D, F. 08:00 summary `scripts/summary_0800.py`.

## Choices made (say if you want them changed)
- Blade root: chord 2.40 mm at r = 2.0 mm, so the root edge sits inside the Ø5 × 5 mm hub (assumed hub from v2).
- 'segment' planform: full chord out to r = 9.05 mm, then the outline follows the swept circle (top view ≈ circular segment).
- pH probe azimuth 135° (between baffles, opposite side from the sparge tube at 45°); tracer feed azimuth 315° (same vertical
  plane as the probe, so one map shows both).
- The model always contains the sparge tube, so the "no probe" cases are tube-only (between the paper's 1.58 and 2.12).
- Up-pumping: the 4 baseline cases (both planforms × probe on/off) to compare with 1.34 and 1.90.
