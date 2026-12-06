# Study 2026-12_kla: v3 geometry (Miranda et al. 2026) and the kLa plan

## Purpose
Reproduce Xu et al. (2017) kLa with a headspace model (plan: `KLA_PLAN_V2.md`; papers in `literature/`). First step
(user 2026-12-04): geometry v3 from Miranda et al. (2026) (D 26.2 mm, W 11.8 mm, alpha 30 deg, C/T 0.39, baffles 6.35 mm,
optional pH probe), checked against the paper's power numbers (1.58 / 2.12 down-pumping; 1.34 / 1.90 up) and mixing
numbers (N t_m 37.8 / 57.6) at 250 mL, 441 rpm. **Stop and wait for the user before any AMI or two-phase run.**

## Folder rules (as studies/2026-11_geometry_sweep)
- Everything new lives here: `cases/`, `scripts/`, `config/`, `results/`, `logs/`, `data/`, `literature/`.
- Do NOT edit the project's `cases/`, `results/`, `scripts/`, nor anything in `studies/2026-11_geometry_sweep/` (its
  config/geometry_v2.yaml and cases stay as they are). Tools that need changes are copied here as `*_v3.py`.
- Exceptions (append only): rows in `results/ladder.csv` (note `study 2026-12_kla`) and one pointer line in `PLAN.md`.
- Don't commit time directories, processor*/, postProcessing/, polyMesh/, log.*, triSurface/ (regenerated).
- **No git writes, ever (user 2026-12-04): the user does all commits.** No commit, branch, stash, push, reset, checkout,
  add or tag, during or after any queue, and no scripts that do so. Leave the working tree as it is. Read-only git
  (status, log, diff) is fine.

## Geometry v3
- `config/geometry_v3.yaml`: every entry labelled paper / spec / assumed / derived / v2.
- `scripts/geometry_v3.py` (derived numbers), `make_ear_v3.py` (blades from W and alpha, planforms ellipse / segment, checks,
  render), `make_hardware_stl_v3.py` (+ pH probe), `make_target_mesh_v3.py` (baffles 6.35 mm), `build_case_v3.py`,
  `mesh_v3.py` (surface for the volume; probe tip re-set at 0.45 H_L each pass), `mesh_quality_v3.py` (+ probe clearance),
  `check_case_v3.py` (D and pumping direction from case.json), `mixing_v3.py` (paper criterion, plane map).

## Runs and checks (carried over from the 2026-11 study and the project CLAUDE.md)
- Every run gets a watcher (`scripts/watch_run.py CASE --driver-pid FILE`) and phone alerts (topic in `config/ntfy_topic`,
  git-ignored). Notifications (2026-12-04, `scripts/notify.py`): events have an ASCII title, a UTF-8 message (several short
  lines: result vs target, details, batch progress + ETA), a priority and emoji tags: low = routine (case done, started),
  default = batch start / warnings, high = failures, low disk, batch finished, urgent = runner crashed / silent / run stale.
  History in `logs/events.jsonl`; batch snapshot in `logs/status.json` (`set_status`, replaced whole), read by
  `scripts/watchdog.py` (urgent alert if the driver dies or the snapshot goes stale) and `scripts/status.py` (at a glance). Never two 4-rank jobs at once; steady batches: 4 serial jobs.
- Runs > 30 min need a wall-time estimate and the user's go-ahead unless the user asked for them explicitly.
- Checks before trusting a case: mesh (FAIL: negative volumes, volume error > 1 %, clearance violation tube or probe to a zone
  < 1 mm; WARN: non-orth > 70, > 10 skewed faces, interface fraction > 2x rung 3e); convergence (torque, mean |U|, mean
  epsilon change < 0.5 % over the last 20 %); P_eps/P_shaft <= 1; F_z sign = pumping direction; no NaN / FOAM FATAL.
- May fix on my own: script bugs, dictionary syntax, meshing settings, numerical robustness, restarts, environment.
  Must NOT change without asking: fluid properties, turbulence model, geometry values in geometry_v3.yaml, targets,
  convergence criteria, thresholds. At most two fix attempts per case; errors through `scripts/errlog.py` into
  `logs/error_log.md` (sections a, b, c).
- purgeWrite 1 (only the final fields) unless a later step needs more. Keep `STATUS.md` current. Never say "validated".
