# rung3t_staircase status

Queued 2026-11-20 11:35 EST in the overnight driver `scripts/night_rung3_20261120.sh` (runs 2 and 3, after rung 3f; staircase
first). pimpleFoam MRF, 4 ranks (scotch), to 2.8 s, maxCo 1. A cost check at t = 0.004 -> 0.014 s projects the run;
if that predicts > 3 h, maxCo is raised to 2 (pre-approved). The projection and decision are logged below.
Write every 0.1 s, purgeWrite 0.

## Stop / restart

```sh
bash scripts/stop_rung4.sh cases/rung3t_staircase      # clean stop (writeNow); the driver then moves on
cd cases/rung3t_staircase && nohup caffeinate -dimsu openfoam ./Allrun > run.out 2>&1 & echo $! > run.pid   # restart from latest time
```

## Log
- 2026-11-20 13:42 run started (to 2.8 s, maxCo 1, 4 ranks)
- 2026-11-20 13:42 cost check t 0.0039->0.0553 s: 273 s wall per simulated s at maxCo 1 (Delta t 5.081e-04 s, max Co 1.00); projected total to 2.8 s: 0.21 h <= 3 h -> maxCo stays 1
- 2026-11-20 13:54 run finished (Time = 2.8)
- 2026-11-20 14:18 drift test changed to the last 2 s (4-6 s vs steady; 4-5 vs 5-6 s); report has torque per revolution over the whole record (scripts/post/rung3t_report.py)
- 2026-11-20 14:32 flow-pattern monitors added before the 2.8 -> 6 s restart (#include ../../common/flowPattern; function objects only, numerics unchanged). The 0-2.8 s part has none: computed afterwards from the 0.1 s saves.
- 2026-11-20 15:10 restart from 2.8 s to 6 s (startFrom latestTime, maxCo 1, 4 ranks), driver scripts/night_rung3_20261120b.sh
- 2026-11-20 15:11 cost check t 2.8056->2.8667 s: 262 s wall per simulated s (max Co 1.00); projected 0.23 h for the remaining 3.13 s to 6 s <= 3 h -> maxCo stays 1
- 2026-11-20 15:25 run finished (Time = 6)
- 2026-11-20 15:29 0-6 s analysed: stays merged (stream-function M 0.965 -> 0.925 by 2.8 s, then flat; M_disc 0.787 fields / 0.788 monitors). N_p +4.5 % vs steady from rev 1, flat after 2 s; nut +11 % by 2 s, flat. 'DRIFTS' verdict = offset, not growth. results/rung3t_report.md, results/flowpattern_report.md; ladder rows added.
