# rung3t_cylindrical status

Queued 2026-11-20 11:35 EST in the overnight driver `scripts/night_rung3_20261120.sh` (runs 2 and 3, after rung 3f; staircase
first). pimpleFoam MRF, 4 ranks (scotch), to 2.8 s, maxCo 1. A cost check at t = 0.004 -> 0.014 s projects the run;
if that predicts > 3 h, maxCo is raised to 2 (pre-approved). The projection and decision are logged below.
Write every 0.1 s, purgeWrite 0.

## Stop / restart

```sh
bash scripts/stop_rung4.sh cases/rung3t_cylindrical      # clean stop (writeNow); the driver then moves on
cd cases/rung3t_cylindrical && nohup caffeinate -dimsu openfoam ./Allrun > run.out 2>&1 & echo $! > run.pid   # restart from latest time
```

## Log
- 2026-11-20 13:54 run started (to 2.8 s, maxCo 1, 4 ranks)
- 2026-11-20 13:54 cost check t 0.0041->0.0191 s: 734 s wall per simulated s at maxCo 1 (Delta t 2.498e-04 s, max Co 1.00); projected total to 2.8 s: 0.57 h <= 3 h -> maxCo stays 1
- 2026-11-20 14:14 endTime raised from 2.8 to 6 s while running (runTimeModifiable), to cover the 2-5.2 s window of the rung 3f torque rise
- 2026-11-20 14:18 drift test changed to the last 2 s (4-6 s vs steady; 4-5 vs 5-6 s); report has torque per revolution over the whole record (scripts/post/rung3t_report.py)
- 2026-11-20 14:32 no flow-pattern monitors in this run (already running when they were written; not restarted): computed afterwards from the 0.1 s saves.
- 2026-11-20 15:08 flow pattern from the saved fields to 5.1 s (scripts/post/flowmon.py): stays merged, stream-function M 0.982 constant (disc M_disc 0.94), N_p and inflow within 0.5 %. results/figures/flowmon/rung3t_cylindrical_to5.1.*
- 2026-11-20 15:10 run finished (Time = 6)
- 2026-11-20 15:29 0-6 s analysed: stays merged (stream-function M 0.982 constant, M_disc 0.94); N_p +1.6 % vs steady, flat; does not drift. Ladder rows added.
