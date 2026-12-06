# Status: studies/2026-11_geometry_sweep

_Updated 2026-12-03 23:40_

## Plan of 2026-12-03 (queued 23:09; limit 2026-12-04 11:00, extended by you to 15:00 at 10:02, then to 22:00 at 12:40)
Driver: `scripts/chain_plan_20261203.sh` (pid logs/chain_plan_20261203.pid). Phone alert after each step; a watcher on
every run. Nothing is committed (user: commits at the end). Order 1 -> 2 -> 3 -> 4 -> 5; never two 4-rank jobs at once.
Disk at the start: 53 GB free; expected new output ~10 GB.

| item | what | state |
|---|---|---|
| 1 | mixing-time map from the saved AMI tracer fields | **done 23:18**: `results/mixing_map.md` |
| 1 | commit; remove cases/_buildtest | skipped: already done (commits 313502d, 54b061a; _buildtest removed 2026-11-23); no new commit (your word) |
| 2 | steady sensitivities (zones 1.5 D, rotor +20/+40°, k-ω SST) at 24/54 and 17/47 mm, 8 cases | done 00:48: 5 OK; SST (both heights) and rot40 @17/47 failed **only** the convergence check -> fix attempt 1 running (below) |
| 3 | injection-position test (AMI tracer restart) | skipped overnight (01:00 limit); **queued 12:32 on your word**, starts when the state check ends (~13:55): `scripts/chain_inject_20261204.sh`, case `cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI_injLow`; 6-12 s of AMI = ~3.3-6.5 h -> ends ~17:15 at the earliest, ~20:30 at the 12 s cap; hard stop at 21:55 if still running (`scripts/guard_2200_20261204.sh`) |
| 4 | 17/47 mm blade sweep (36 + 3) + GP with height | done 05:21: 37 OK; th30_t1.2_w0.30 and th45_t1.2_w0.15 failed only the convergence check -> fix attempt 1 running; GP refit after |
| 5 | LaheyKEpsilon gas-off check to 1.0 s | done 07:52: behaves like test B -> `results/twophase_lahey_check.md` |

Choices made (no decision was needed; say if you want them changed):
- "011:00" read as 11:00 on 2026-12-04.
- Item 2 zones: radius 19.5 mm; axial extent kept (13.26 mm = 2.0 blade heights of this 6.5 mm blade, >= 1.5 asked). Taller
  zones (1.5 blade heights above and below) are impossible: the tube would reach the floor and the boss enter the zone.
- Item 2 rotation: +20/+40° about +z (counter-clockwise from above), both impellers, baffles and tube fixed.
- Item 2 SST: on the baseline's mesh; epsilon = 0.09 k omega computed each iteration for the monitors and the energy balance.
- Item 5: LaheyKEpsilon with laminar air stops at step 1 on a floating-point trap (it divides the gas k-epsilon, 0/0); the
  term is multiplied by zero without gas, so the case runs with FOAM_SIGFPE=false (tested: no NaN). See its README.
- blade_sweep.csv: new column height_mm (24 for the old rows); every older reader (sweep/sensitivity/iso/collapse/finish
  reports) now keeps only the 24/54 rows, so their results are unchanged.

Chain notes (newest first):
<!-- plan 2026-12-03 chain notes -->
- 2026-12-04 18:37 item 3 finished: theta95 volume Sc_t 0.7 5.56 s, 0.9 5.62 s (surface 8.57 / 8.94 s); results/injection_position_20261204.md.
- 2026-12-04 14:22 item 3 cost 1866 s wall per simulated s; latest end (12 s cap) ~20:26, earlier if the mixing criterion is met.
- 2026-12-04 14:12 item 3 started (your word, 12:30): injection-position test, cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI_injLow, 6-12 s of AMI (~3.3-6.5 h).
- 2026-12-04 07:52 item 5 finished: without gas, LaheyKEpsilon behaves like test B; results/twophase_lahey_check.md.
- 2026-12-04 05:21 item 5 started: cases/rung4iL_gasOffLaheyKEpsilon to 1.0 s (4 ranks).
- 2026-12-04 05:21 item 4 finished (sweep rc 0): 37 OK, 2 FAILED, 0 skipped of 39; GP LOO RMSE total 1.35 %, lower 2.39 %. results/blade_sweep.csv (height_mm column), results/gp_heights.md.
- 2026-12-04 00:48 item 4 started: 17/47 mm blade sweep, 39 cases (cases/sweep_z17_47/), projected end 05:55.
- 2026-12-04 00:48 item 3 SKIPPED: the injection-position test could not finish by its 01:00 limit (queue reached at 00:48; the tracer needs at least 6 s of AMI = ~3.3 h, up to 12 s = ~6.5 h). Waiting for your word on when to run it.
- 2026-12-04 00:48 item 2 finished: 8 of 8 done, FAILED: sst@24/54, sst@17/47, rot40@17/47; results/sensitivities_20261203.md.

## Running
- **Item 3, injection-position test** (started 14:12, `scripts/chain_inject_20261204.sh`, 4 ranks, watcher): case
  `cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI_injLow` (copy; slug at r 8 mm, azimuth 225°, z 16.87 mm, 912 cells; the
  surface slug had 718). Ends when mixed + 2 s hold (>= 6 s) or at the 12 s cap: ~17:30 earliest, ~20:45 at the cap; guard stops
  it at 21:55 (limit 22:00). -> `results/injection_position_20261204.md`.

## Done 2026-12-04 (afternoon)
- **State check, 17/47 mm** (11:09-14:12; `results/state_check_20261204.md`): 12 copies run 3000 -> 9000 iterations;
  **0 of 12 changed** (all quantities to 4 figures). The low state (lower discharge 30-45°) is a converged second steady solution,
  not a slow transient. 35 of 37 passing 17/47 sweep rows and the 17/47 baseline are in it; the 17/47 AMI run (N_p 1.34-1.38)
  matches the high state instead. So the 17/47 steady sweep (and the GP refit with height) mixes two solution branches.
  **Decision for you:** re-run the 17/47 sweep from a high-state start, or use 17/47 with AMI only, or leave as is (flagged).

## Done 2026-12-04 (morning)
- **Fix attempts for the 5 convergence failures** (`scripts/extend_20261204.py`; errors and counters in logs/error_log.md):
  | case | attempt 1: 3000 -> 6000 it. | attempt 2: relaxation 0.7 -> 0.5, to 9000 it. | result |
  |---|---|---|---|
  | th30_t1.2_w0.30_z17_47 | OK (N_p 1.104 -> 1.176; lower discharge 49 -> 62°, low -> high state) | – | OK |
  | th45_t1.2_w0.15_z17_47 | OK (N_p 1.538 -> 1.550) | – | OK |
  | rot40 @17/47 | OK (N_p total 1.338, lower 0.732; high state) | – | OK |
  | SST @24/54 | failed (torque oscillates ~2 %) | failed: torque_upper 0.93 %, mean_eps 1.86 % | **FAILED** (2 attempts used); N_p 1.339 (+0.1 % vs k-ε) |
  | SST @17/47 | failed | failed: torque_lower 1.90 %, mean_magU 2.91 % | **FAILED** (2 attempts used); N_p 1.284 |
  SST also gives P_ε/P_shaft 0.44 against 0.64–0.67 with k-ε (ε = 0.09 k ω under-predicts tank dissipation by ~30 %).
- `results/sensitivities_20261203.md` and `results/gp_heights.md` rebuilt at 11:05 with these results.
- Item 3 (injection test): queued at 12:32 on your word, after the state check (see the plan table).

## Finished 2026-11-23
- **Impeller-height sensitivity test 17/47 mm** (`scripts/chain_z17_ami.sh`; steady 01:50-02:14, AMI 02:17-12:10; cost
  2,005 s wall per simulated s). Report `results/ami_heights_sensitivity.md` (a sensitivity test, not a geometry estimate;
  PROVISIONAL); 4 ladder rows (rungG_candidateAMI_z17_47). 17/47 vs 24/54 mm:
  - steady N_p 1.201 vs 1.337 (-10 %); discharge lower 39° vs 64°; M 0.875 vs 0.872;
  - AMI settled at 6.15 s; N_p after settling 1.376 vs 1.512 (-9 %; vs 1.34 +2.7 %, vs 1.47 -6.4 %; trend +0.16 %/s over 10.6 s);
  - M snapshots mean 0.746 vs 0.820, below 0.8 in 70 % vs 33 % of snapshots; torque-M r -0.68 vs -0.74 per revolution;
  - theta95 volume 8.48 / 8.82 s vs 8.57 / 8.94 s (Sc_t 0.7 / 0.9; reference 4.4 s); probes floor 7.08 vs 9.40, between
    5.68 vs 6.89, surface 8.62 vs 8.83 s. Tracer stopped on the mixing rule (all values held >= 2 s) at 10.8 s.
  - The report step first failed (case.foam missing; error log row 2026-11-23 12:20); fixed and rerun 12:19.
- **Isolation test B to 2.8 s** (01:47): standard k-epsilon stays stable (N_p, nu_t, k change < 0.5 % 1.8-2.0 -> 2.6-2.8 s;
  M 0.97-0.98); the offset against rung 3t persists (-7.7 % first revolution, -9.0 % at 2.6-2.8 s). results/twophase_isolation.md.
- `cases/_buildtest/` (two test builds for the 17/47 code, 20 MB) removed 2026-11-23 on your word.

## Finished 2026-11-22 afternoon/evening
- AMI tracer rerun (17:21): report `results/ami_candidate_report.md` (conditional on the 24/54 mm heights); ladder rows added;
  error-log row resolved. N_p 1.483 (settle window) / 1.512 (mean of everything after settling; the better estimate) against
  steady 1.337 (+11 to +13 %); within +1 to +3 % of 1.47. No trend after settling (-0.04 %/s) but 2 s means swing
  1.497-1.546, anti-correlated with M_disc (r -0.97). theta95 volume 8.57 / 8.94 s (frozen flow 3.60 / 3.80; target 4.4);
  probes floor 9.40 / between 6.89 / surface 8.83 s (Sc_t 0.7); run hit the 10 s cap, values held 0.5-3.1 s, not the 2 s rule.
- Isolation tests A (17:47, to 2.8 s) and B (20:09, to 1.0 s): results/twophase_isolation.md. Neither reproduces the gas-off
  rise; points to mixtureKEpsilon. B sits 7.7 % below rung 3t from the first revolution (unexplained). Recommendation section
  added (standard k-epsilon water + laminar air as default, pending B at 2.8 s; reference case uses mixtureKEpsilon).

## Gas-off control (finished 2026-11-22 11:53)
- Reached t = 2.8 s (last written fields 2.7505548). Report `results/rung4c_control.md` (PROVISIONAL, staircase MRF zones).
- Gassed / gas-off total N_p, 2.7-2.8 s: lower 0.987, upper 1.006; nut.water gas-off 1.31e-4 m^2/s = 3.3x rung 3 L1. The torque
  rise and nut growth of rung 4 also happen without gas.
- Against rung 3t staircase (single-phase pimpleFoam, same staircase zones, cells, 300 rpm and start; section in
  `results/rung4c_control.md`, `scripts/post/rung4c_vs_rung3t.py`): total N_p 0.2-0.4 -> 2.6-2.8 s: 3t +0.4 %, gas-off +28.5 %;
  nu_t / start 1.11 vs 3.33; M 0.926 vs 0.753. Attribution: the two-phase solver set-up (mixtureKEpsilon, schemes, or the liquid
  treatment), not the staircase zones and not the gas. PROVISIONAL.
- Watcher sent 29 alerts, 21 of them epsilonm residual (mixture field, degenerate with no gas; now excluded) and 4 time-step dips (now alerted only after 5 consecutive checks).

## AMI run (finished 2026-11-22 04:02)
- Torque settled at t = 6.59 s (two-window change lower 0.04 %, upper 1.41 %). The flow then ran 10 s more to 16.59 s.
- N_p (ami.json, settle window 4.63-6.53 s): lower 0.820, upper 0.663, total 1.483. Over 6.59-16.59 s (from the force
  monitors): lower 0.850, upper 0.665, total 1.515; last 5 s 1.527. (Superseded: over the whole record to 26.5 s there is no trend; see results/ami_candidate_report.md.)
  Steady MRF: 1.337. P_eps/P_shaft 0.62.
- **Tracer: no result.** The tracer was injected but never transported (controlDict lost the tracerFunctions include; error
  log row 2026-11-22 06:04). ami_v2.py fixed and tested on a copy.
- **Tracer rerun queued** (user 2026-11-22 06:06): `scripts/chain_ami_tracer.sh` (pid `logs/chain_ami_tracer.pid`) starts when the
  gas-off chain ends (~12:00): new slug at 16.59 s, to mixed + 2 s (6-10 s, ~3-5 h), analyse; expected result ~15:00-17:00.
  First run's ami.json kept as ami_run1.json. Cancel before start: `kill $(cat logs/chain_ami_tracer.pid)`.
- Done today (19:45):
  - three added 45° cases (t 1.2 mm, w/D 0.15 / 0.20 / 0.25: N_p 1.490 / 1.719 / 1.991, all OK);
  - iso-line mapping (`results/iso_map.md`): at 45°, 1.47 at w/D ≈ 0.146 and 1.34 at w/D ≈ 0.10–0.12, both below the data;
  - B2b_zones (`results/b2b_zones_report.md`): zones and hubs change N_p lower by +1.2 % and the discharge by +1.3°, so the
    heights cause the +35 % and the 63° discharge;
  - collapse analysis, sensitivities, professor summary, disk audit (`results/disk_audit.md`; proposals only, nothing deleted).
- Overnight run (finished 06:03): report `results/geometry_sweep_report.md`.

## Overnight result (2026-11-21)
- Sweep: 36 of 36 cases completed with all checks; 0 FAILED; 0 not started (deadline).
- Candidates selected: th30_t1.2_w0.50, th30_t1.5_w0.40, th30_t1.5_w0.30, th30_t1_w0.50.
- 250 mL / 441 rpm steady runs finished: 4 of 4; mixing times: 4 of 4.
- 117.5 mL single-impeller runs finished: 4 of 4.
- Steps run and skipped (logs/overnight_steps.md):
  - 2026-11-21 04:29 sweep finished; post-sweep chain started
  - 2026-11-21 04:30 sweep report and mesh-quality report written
  - 2026-11-21 04:30 candidates at 250 mL / 441 rpm started: th30_t1.2_w0.50, th30_t1.5_w0.40, th30_t1.5_w0.30, th30_t1_w0.50
  - 2026-11-21 05:49 candidates at 250 mL / 441 rpm finished
  - 2026-11-21 05:49 candidates at 117.5 mL started
  - 2026-11-21 06:03 candidates at 117.5 mL finished
- Rung 3f is still paused at 7.985 s; the gas-off control was not started.

## Decisions taken (user, 2026-11-20 evening)
- **Volume:** the free surface is set per case for 200 mL ± 0.1 % of liquid (`scripts/mesh_v2.py`). B2 surface 68.116 mm, B2a 67.958, B2b 67.629, B2c about 68.10 (spec 67.52).
- **Interface:** WARN when the area fraction of interface faces with |n·θ̂| > 0.1 exceeds 2× rung 3e's (rung 3e: lower 0.82 %, upper 0.66 %). Mean, max and count are always reported. The energy balance is the functional check.
- **B2 split** into B2a / B2b / B2c, as above.

## Done
- 2026-11-20 17:01 **Bridge runs done**, both OK-WARN:
  - B1 (37 °C water): N_p total 1.5588 (−0.1 % against rung 3e).
  - B2 (v2 hardware): 1.7567 (+12.5 %); lower +31.8 %, upper −6.2 %; P_ε/P_shaft 0.703; stream-function M 0.988.
  - Wall times: B1 ~19 min; B2 ~19 min solve plus 24 s for snappy (both on one core, side by side).
- Sparge-plate controls done (results/controls_20261120.md): the plate changes nothing in either control.
- Study folder, CLAUDE.md, README.md; GEOMETRY_SWEEP.md moved here.
- config/geometry_v2.yaml; derived geometry in results/parameters_derived.md. Fixed zones: z = 17.37–30.63 and 47.37–60.63 mm, r = 16 mm. Tube outlet / bend at z = 14.87 mm, its top 1.00 mm below the lower zone.
- Scripts: geometry_v2.py, make_target_mesh_v2.py, make_hardware_stl_v2.py, make_elephant_ear_stl.py, build_case_v2.py, mesh_quality_v2.py, check_case_v2.py (tested on a copy of rung 3e: it reproduces its N_p and P_ε/P_shaft), loops_v2.py, config/flowPattern_v2, blade_catalogue.py.
- Blade generator checked: all STLs closed; swept radius 13.000 mm for all 36 variants; renders in results/figures/blades/; table in results/blade_catalogue.md.

## Failed
- (none)

## Next
- After the user's go-ahead: the sweep, 36 cases, 4 serial jobs at a time (first batch timed and reported), then the candidates.
- The gas-off control runs after the AMI run (queued 2026-11-21 22:38).
