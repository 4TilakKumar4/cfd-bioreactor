# Study 2026-11_geometry_sweep: corrected Ambr 250 geometry + single-phase blade sweep

## Purpose
Build the Ambr 250 geometry as close to the real vessel as the available information allows (37 °C water,
impellers at 24/54 mm, shaft, hubs, bearing boss, sparge tube), then run a single-phase sweep of elephant-ear
blades (θ × t × w = 4 × 3 × 3 = 36 steady runs) to find which geometries give N_p close to 1.34 (both impellers),
and check up to four candidates against mixing time. Task spec: `GEOMETRY_SWEEP.md` (this folder); the user's
study instructions of 2026-11-20 override its folder layout.

## Folder rules
- Everything new for this task lives in this folder: cases in `cases/{bridge,sweep,candidates}/`, scripts in
  `scripts/`, configs in `config/`, results in `results/`, logs in `logs/`.
- Do NOT move, rename or edit anything in the project's `cases/`, `results/` or `scripts/`. Shared tools are used
  by path; a tool that needs changes is copied to `scripts/<name>_v2.py` here and edited there.
- Exceptions (project-wide, append only): rows in `results/ladder.csv` (note `study 2026-11_geometry_sweep`) and one
  pointer line in `PLAN.md`.
- Don't commit large field data (time directories, processor*/, postProcessing/, polyMesh/, log.*).

## Shared tools used (by path, unchanged)
- `cases/common/functions`, `cases/common/flowPattern` (function objects: forces, tank averages, y+, slices,
  flow-pattern disc monitors)
- `cases/rung3f_ambrBladesAMI/mesh/` (rung 3e mesh pipeline: source of the `_v2` copies)
- `scripts/make_pbt_stl.py` (old rectangular PBT blades, B2), `scripts/mesh_interface_check.py`
- `scripts/post/energy_split.py`, `scripts/post/foamio.py`, `scripts/post/loops.py` (stream-function M),
  `scripts/post/flowmap.py`, `scripts/post/flowmon.py`

## Scheduling
- Start runs only after the sparge-plate controls (cases/rung2s_noPlate, cases/rung3e_plate) have finished
  (`cases/night_rung3.log`; run by `scripts/run_plate_controls.sh` after the user stopped the night queue).
- Order: bridge B1, B2 -> **report and wait for the user** -> sweep (4 serial jobs at a time; measure the
  first batch and report) -> candidates.
- The gas-off control (cases/rung4c_gasOff) runs right after the AMI run, to completion (user 2026-11-21 22:38; `scripts/chain_gasoff.sh`).
- Runs > 30 min need a cost estimate and the user's go-ahead (project rule), except as planned in the spec.
- Every long run (> 30 min) gets a watcher (user 2026-11-21): `python3 scripts/watch_run.py <case> [--driver-pid <pidfile>]`,
  started with nohup beside the run. It reads files only and sends one-line phone alerts through `scripts/notify.sh`
  (topic in `config/ntfy_topic`): phase changes, divergence (NaN/Inf, Courant, time step, continuity, residuals, torque) and
  errors (FOAM FATAL, solver died, log stale for 15 min, disk < 10 GB), at most one per type per 15 min; a time-step dip alerts only after 5 consecutive checks; a case without a results file
  finishes with "finished at t = …; no results file (expected for this case)".

## Fixed decisions (user, 2026-11-20), all "assumed"
- Rotor zones: one fixed extent for B2 and all 36 variants: the lower zone bottom 1.5 mm below the lowest blade
  point of any variant (θ 45°, w 0.50, t 1.5 mm), the upper zone top 1.5 mm above the highest; radius 16 mm.
- Sparge tube: one fixed geometry for B2 and all variants: vertical run at r = 26 mm, 45° between two baffles;
  one bend at the outlet height; horizontal run inward to r_out = 8 mm; 45° down-inward open end. Tube top
  1 mm below the lower zone bottom (outlet centre = zone bottom − 1 − 1.5 mm), rim checked to clear by ≥ 1 mm.

## Checks and fix limits (user, 2026-11-20)
- Every case: checkMesh -allGeometry -allTopology on the final mesh -> `results/mesh_quality.csv`; flags
  FAIL (negative volumes, volume error > 1 %, clearance violation), WARN (max non-orth > 70°, > 10 skewed faces,
  interface max |n·θ̂| > 0.1), PASS otherwise. FAIL cases run only after a fix; WARN cases are kept and marked.
- Before trusting a case: mesh check; convergence (torque, mean |U|, mean ε change < 0.5 % over the last 20 %);
  P_ε/P_shaft ≤ 1; F_z > 0 (pumps down); no NaN / FOAM FATAL; volume within ±1 %.
- May fix on my own: script bugs, dictionary syntax/keywords (check against v2606 tutorials), meshing settings
  (refinement, snapping, quality controls, feature edges, layers between levels, rotor-zone extents within the
  clearance rules), numerical robustness (relaxation, non-orthogonal correctors, iteration count), restarts,
  environment problems.
- Must NOT change without asking: fluid properties, turbulence model, sweep levels (θ, t, w), fixed geometry
  (impeller heights, shaft, tube, vessel), targets, convergence criteria, acceptance thresholds.
- At most two fix attempts per case, then mark it FAILED with the reason and continue. A systematic bug in a shared study
  script that hits several cases and is fixed in that script does not count against any case's attempts (user, 2026-11-20);
  counters are kept in `logs/error_log.md`.
- Meshing always re-meshes from scratch: Allmesh and `scripts/mesh_v2.py` clear the mesh logs, constant/polyMesh and 0/
  first (OpenFOAM's runApplication skips a step whose log exists). Sweep and candidate cases mesh through mesh_v2.py
  (free surface set for 200 mL ± 0.1 %).
- Log every error in `logs/error_log.md`. It has three sections in this order: (a) one chronological error table
  (case, time, error, cause, fix, result, counts against attempts, status open / resolved / superseded with the
  superseding time), (b) the fix-attempt counters, (c) dated prevention and rule notes. Append each new error as a row
  at the end of table (a), and update its status and the counters in (b) in the same edit; never append below (b)
  or (c). Drivers use `scripts/errlog.py`. The same error in ≥ 3 cases: stop the sweep and report (probably
  systematic).
- Final sanity pass before the sweep report: re-run all checks; flag N_p values breaking the trend in θ (same
  t, w) by > 5 % as possible outliers and investigate them.
- Keep `STATUS.md` current (running, done, failed, expected finish). Never say "validated".
