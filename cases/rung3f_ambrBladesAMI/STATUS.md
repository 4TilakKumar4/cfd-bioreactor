# Rung 3f status: AMI full run on this Mac

**Started 2026-11-20 11:35 EST** by the overnight driver `scripts/night_rung3_20261120.sh` (run 1 of 3). 6 s
(30 revolutions), 4 ranks (`system/decomposeParDict.mac4`, hierarchical 1 1 4, the same as the 0.05 s test),
fixed Δt 5.6e-4 s.

| item | value |
|---|---|
| expected cost | 1,266 s wall per simulated s (Mac test) -> **~2.1 h**, finish ~13:45 |
| then | `reconstructPar -newTimes`, then `scripts/post/rung3f_ami.py --csv` -> `results/rung3f_report.md` and ladder rows |
| run.pid | the solver launcher (written by the driver) |
| shipped package | `rung3f_for_windows.tgz` is unchanged (6-rank decomposition inside); this folder is now 4-rank |

## Stop / restart

```sh
bash scripts/stop_rung4.sh cases/rung3f_ambrBladesAMI     # clean stop (writeNow); the driver then goes on to run 2
kill $(cat cases/night_rung3.pid)                         # first, if the whole night should stop
```

Restart, continuing from the latest time in processor*/:

```sh
cd cases/rung3f_ambrBladesAMI
mv log.pimpleFoam log.pimpleFoam.1
nohup caffeinate -dimsu openfoam -c 'mpirun -np 4 pimpleFoam -parallel -decomposeParDict system/decomposeParDict.mac4 > log.pimpleFoam 2>&1' > run.out 2>&1 & echo $! > run.pid
```

Progress: `grep '^Time =' cases/rung3f_ambrBladesAMI/log.pimpleFoam | tail -1`; driver log: `cases/night_rung3.log`.

## Log
- 2026-11-20 11:35 run started (6 s, 4 ranks, driver scripts/night_rung3_20261120.sh)
- 2026-11-20 13:42 run finished (Time = 5.99984)
- 2026-11-20 13:45 post-processed: N_p 1.92 over revs 21-29 is NOT converged (torque flat for 10 revs, then +20-30 %); nut -17 %; caveat in results/rung3f_report.md
- 2026-11-20 14:18 flow-pattern check (scripts/post/loops.py, flowmap.py) on t = 0, 4.5, 5.0, 5.5, 6.0: loops go from merged (stream-function M 0.98, the 3e solution) to partly merged (stream-function M 0.68-0.75); core downflow between impellers -40 %; lower discharge more axial (31 -> 13-18 deg). results/flowpattern_report.md
- 2026-11-20 14:18 queued by driver scripts/night_rung3_20261120b.sh: extend 6 s -> 16 s after both rung3t runs (startFrom latestTime, same settings, ~3.5 h); analysis scripts/post/rung3f_long.py -> results/rung3f_long_report.md. Stop: bash scripts/stop_rung4.sh cases/rung3f_ambrBladesAMI (or set stopAt writeNow). Restart: rerun the mpirun line in the driver.
- 2026-11-20 14:32 before the 6 -> 16 s restart: writeInterval 0.5 -> 0.2 s (every revolution), purgeWrite 4 -> 0, flow-pattern monitors inlined (cases/common/flowPattern: disc flows at z = 12/22/32/42/52 mm, gap probes). Numerics unchanged (fixed dt 5.6e-4, same PIMPLE, schemes). Disk: ~97 MB decomposed + ~89 MB reconstructed per write, 50 writes ~9.3 GB (< 10 GB; 76 GB free). Serial 10-step test: monitors cost within noise (2.91 vs 3.05 s/step).
- 2026-11-20 15:25 restart from 6 s to 16 s (startFrom latestTime, same settings, 4 ranks; ~3.5 h expected), driver scripts/night_rung3_20261120b.sh
- 2026-11-20 15:29 extension 6 -> 16 s running (started 15:25, ~3.5 h -> ~19:00); disc monitors writing (disc32 Fl 0.36 at 6.03 s, consistent with the 6.0 s field).
- 2026-11-20 16:10 STOPPED by the user's request at t = 7.98504 s (stopAt writeNow; clean End). Saved: processor*/6.2 ... 7.8, 7.98504 (every 0.2 s), not reconstructed. endTime still 16, stopAt back to endTime. Resume: from the repo root, (cd cases/rung3f_ambrBladesAMI && n=1; while [ -f log.pimpleFoam.$n ]; do n=$((n+1)); done; mv log.pimpleFoam log.pimpleFoam.$n; nohup caffeinate -dimsu openfoam -c 'mpirun -np 4 pimpleFoam -parallel -decomposeParDict system/decomposeParDict.mac4 > log.pimpleFoam 2>&1' &)
