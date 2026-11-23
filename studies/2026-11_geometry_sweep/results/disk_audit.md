# Disk audit (2026-11-21, about 19:45; deletions logged at the end)

The disk has 65 GB free of 460 GB (85 % used). The whole project folder is 26 GB, so most of the used space is outside the project.
The AMI run now in progress will add about 2–2.5 GB (one binary write per simulated second, at most 22 writes).

Sizes come from `du` and a Python file-size sum. "Report depends" means a script or report in the project reads that folder; I
checked the post-processing scripts that read each case.

## The 20 largest folders (non-overlapping units)

| # | folder | size | what it is | report depends? | regenerable? | proposal |
|---|---|---|---|---|---|---|
| 1 | `cases/rung3t_cylindrical/processor*` | 2.32 GB | decomposed copies of times 0–6 s; the same 61 times are also reconstructed in the case folder | no: `rung3t_report.py` and `flowmap.py` read the reconstructed times (flowmap falls back to processor* only when there are none) | yes: `decomposePar` (minutes), needed only for a parallel restart | **can be freed** |
| 2 | `studies/.../cases/sweep/*/constant` (39 cases) | 2.30 GB | meshes, STLs, feature edges | yes: the sanity pass, stream-function M and the collapse analysis (STL) | re-meshing about 1.5 min per case | keep |
| 3 | `cases/rung3t_cylindrical/` reconstructed times | 2.12 GB | fields every 0.1 s, 0–6 s | yes: `results/rung3t_report.md`, `results/flowpattern_report.md` | only by rerunning (hours) | keep |
| 4 | `studies/.../cases/sweep/*/3000` | 1.58 GB | final steady fields of the 39 sweep cases | yes: checks, P_ε, M (the sanity pass reruns them) | rerun about 25 min per case | keep |
| 5 | `cases/rung3t_staircase/processor*` | 1.56 GB | decomposed copies of times 0–6 s, also reconstructed | no (as #1) | yes: `decomposePar` | **can be freed** |
| 6 | `studies/.../cases/candidates/*_tracer/` time folders | 1.53 GB | frozen-flow tracer fields every 1 s, 0–15 s (4 candidates) | no: the reports use `tracer.json` and `postProcessing/` only, which would be kept | yes: `mixing_v2.py setup` + `run`, about 75 min for all four in parallel | **can be freed** (keep tracer.json, postProcessing/, system/) |
| 7 | `cases/rung3t_staircase/` reconstructed times | 1.42 GB | fields every 0.1 s, 0–6 s | yes: `rung3t_report.md`, `rung4_viscous_check.md` | only by rerunning | keep |
| 8 | `studies/.../cases/candidates/*_250mL_441rpm` (4) | 1.42 GB | candidate steady runs, all saved iterations | yes: candidate tables; the source of the AMI and tracer cases | rerun | keep (spec: "keep all saved times for the candidate runs") |
| 9 | `cases/rung3f_ambrBladesAMI/processor*` | 1.40 GB | rung 3f, paused at 7.985 s; the only copy of 6.2–7.985 s | needed to resume rung 3f | no (hours) | keep (rung 3f stays paused, restartable) |
| 10 | `studies/.../cases/bridge/` (8 cases) | 0.99 GB | B1, B2, the splits, B2b_zones | yes: bridge and decomposition tables | rerun about 30 min each | keep |
| 11 | `studies/.../cases/sweep/*/0` | 0.95 GB | initial fields plus cell centres and volumes | yes: `check_case_v2.py` reads the cell volumes | yes, with the mesh | keep |
| 12 | `cases/reference/` | 0.73 GB | the professor's files | – | no | keep (never modified) |
| 13 | `studies/.../cases/candidates/*_117mL_441rpm` (4) | 0.71 GB | single-impeller candidate runs | yes: the 117.5 mL table | rerun | keep (spec rule as #8) |
| 14 | `cases/rung4_ambrBlades2p/processor*` | 0.62 GB | decomposed copies; rung 4 was stopped and reconstructed (its STATUS.md) | no: `rung4_torque_turb.py` reads the reconstructed times, or processor0 only when those are missing | yes: `decomposePar -latestTime` before a restart (its STATUS restart steps would need that one extra command) | can be freed (small) |
| 15 | `cases/rung3_ambrBlades1p/` | 0.57 GB | rung 3 with the mesh and rpm studies | yes: `results/rung3_report.md` | rerun | keep |
| 16 | `studies/.../cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI_wcheck` | 0.55 GB | today's 25-step AMI weights diagnostic; the finding is in `logs/run_log.md` | no | yes, about 5 min | **can be freed** |
| 17 | `cases/rung4_ambrBlades2p/` reconstructed times | 0.54 GB | rung 4 fields | yes: rung 4 reports | no | keep |
| 18 | `studies/.../cases/sweep/*/postProcessing` | 0.46 GB | monitors (forces, averages, discs) | yes: convergence checks, N_p | rerun | keep |
| 19 | `cases/rung3f_ambrBladesAMI/` reconstructed times | 0.35 GB | 4.5–6 s, also in processor* | possibly (`scripts/post/rung3f_ami.py`) | yes: `reconstructPar` | keep (small) |
| 20 | `cases/rung4_ambrBlades2p/diag_degassingTop` | 0.27 GB | rung 4 diagnostic | not checked | not checked | no proposal without checking |

## Summary

- **Safe to free, no report depends on it, regenerable in minutes:** #1, #5, #16 = **4.43 GB**.
- **Safe to free, regenerable in about 75 min:** #6 (tracer time folders) = **1.53 GB**.
- **Freeable but small, one extra restart step:** #14 = 0.62 GB.
- Everything else is read by a report, is the only copy of a run (rung 3f), or falls under a keep rule.

Total if all proposals are taken: about **6.6 GB**. Most of the 369 GB used is outside the project, so the project is not where
large savings are.

## Log

### Space freed by the user (2026-11-21, between the AMI cost test at about 19:12 and this audit at about 19:45)

The user freed disk space themselves in this window, which is why free space went from 27 GB at the AMI set-up to 65 GB at
the audit. **Which files they deleted was not stated** (the user's note left that part blank). The check below found nothing
missing from the folders this study or its reports need.

### Check that the "keep" folders are intact (2026-11-21 19:53, before any deletion by me)

| folder | check | result |
|---|---|---|
| `cases/rung3f_ambrBladesAMI/processor0–3` | times 0 … 7.98504 on every processor; the 10 times after 6.1 s (6.19976 … 7.98504) have U, p, k, epsilon, nut | intact: 15 times each, all complete |
| candidate runs, 250 mL and 117.5 mL (8) | saved iterations 0, 500 … 3000, checks.json, postProcessing, mesh | intact: 7 times each |
| tracer cases (4) | times 0 … 15 s, tracer.json, postProcessing, mesh | intact: 16 times each |
| AMI case | mesh, 0/, case.json; run in progress | intact |
| bridge cases (8: B1, B2, B2_clear1.00, B2_fixedSurface, B2a, B2b, B2b_zones, B2c) | checks.json, postProcessing, mesh, final fields | intact |
| sweep cases (39) | 3000/ fields, mesh, blade STL, 0/V, postProcessing, checks.json | intact: 39/39 |
| `cases/reference` | `git status` | no changes (0.73 GB) |
| reconstructed times read by the reports | rung 3t cylindrical and staircase (0.1–6 s, 60 each), rung 4 (9 times to 2.76681 s), rung 3f (4.5–6 s) | intact, fields complete |
| `cases/rung3_ambrBlades1p`, `cases/rung3e_conformingMRF` | present | 0.57 GB, 0.26 GB |

### Deleted on the user's instruction (2026-11-21 19:54)

Before deleting, I checked that each processor folder of rung 3t held the same 61 times (0 … 6 s) as the reconstructed case
folder, with the same fields. The one difference: rung 3t staircase at 2.9–6 s also had `expressions/exprResultGlobals` on each
processor. It's an empty global-variable table (`0()`), the same on all 4 processors and holding no state, so nothing was lost.
No process had files open in these folders.

| deleted | size | why it was safe |
|---|---|---|
| `cases/rung3t_cylindrical/processor0–3` | 2.31 GB | duplicates of the reconstructed times 0–6 s; no report reads them |
| `cases/rung3t_staircase/processor0–3` | 1.56 GB | as above |
| `studies/2026-11_geometry_sweep/cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI_wcheck` | 0.55 GB | today's 25-step AMI weights diagnostic; the result is in `logs/run_log.md` (19:40) |
| **total** | **4.43 GB** | |

Free space: 65.3 GB before (68,497,932 KB) → **70 GB after**.

- **Restart note:** to restart rung 3t in parallel, run `decomposePar -latestTime` first. Their own STATUS and README files were
  not edited (project folders).
- **Kept, as instructed:** everything else, including the tracer time folders (1.53 GB) and the rung 4 processor folders.

### Free space against the AMI run's output (19:54)

- The run had written no fields yet at this point (its first write is at t = 1 s).
- Estimate, scaled from rung 3f's measured ~97 MB per decomposed binary write at 250k cells: about 110 MB per write for this
  run's 283k cells, plus the tracer fields after injection. At most 22 writes (settle cap 12 s + tracer cap 10 s) gives about
  2.5 GB.
- The monitors write every time step (forces, averages, discs), about 0.1–0.2 GB over 22 s.
- **Expected output: up to about 3 GB, against 70 GB free.** No disk risk.
