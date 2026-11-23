# Status: studies/2026-11_geometry_sweep

_Updated 2026-11-22 21:45_

## Running
- **Isolation test B continued 1.0 -> 2.8 s** (user 2026-11-22 evening; started 21:28; watcher on; ~5 h at ~9,900 s wall per
  simulated s, expected ~02:30-03:30). `scripts/chain_isolationB_ext.sh` (pid logs/chain_isolationB_ext.pid) then reconstructs,
  runs flowmon and regenerates results/twophase_isolation.md (stability and offset section), and sends a phone message.

- **Queued: impeller-height sensitivity test 17/47 mm** (user 2026-11-22 ~22:00; `scripts/chain_z17_ami.sh`, pid
  logs/chain_z17_ami.pid). Starts when the B chain has ended (~02:00): build + mesh + steady MRF (~40 min) -> AMI case (writeInterval
  0.5 s, purgeWrite 0, flow monitors shifted with the impellers: config/flowPattern_v2_z17_47) -> 0.1 s cost test -> phone message with
  the estimate; goes ahead only if the expected finish (settle 6.6 s as at 24/54 + tracer to the 12 s cap) is before 2026-11-23 15:00
  (at the 24/54 cost: ~13:00; worst case if the settle also hits its 12 s cap ~15:40) -> settle (2 %, cap 12 s) -> tracer (cap 12 s,
  2 s hold) -> results/ami_heights_sensitivity.md (side by side with 24/54; labelled a sensitivity test, not a geometry estimate).
  Code: geometry_v2.py V2_ZIMP / set_zimp / flow_pattern_file; build_case_v2.py --zimp; mesh_v2.py reads zimp from case.json;
  build_ami_v2.py --write-interval. Regression: a 24/54 rebuild is identical to the original candidate (cases/_buildtest/, test only;
  can be removed). Cancel before it starts: `kill $(cat logs/chain_z17_ami.pid)`.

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
