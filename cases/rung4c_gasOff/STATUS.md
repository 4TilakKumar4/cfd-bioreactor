# Rung 4c status: gas-off control

**PAUSED at t = 0.0505548 s (2026-11-20 10:40 EST, stop_rung4.sh; `stopAt endTime` restored)** so the Mac
is free for RUNG3F_AMI.md Phases 1-3 (your choice: pause, resume later). Restart with the commands below; it
continues from 0.0505548 s (one extra restart in the record; the 2 ms start-up skip covers it). Started
2026-11-20 10:29 EST, t = 0 -> 2.8 s. PROVISIONAL (staircase MRF zones).

| item | value |
|---|---|
| run | launched 2026-11-20 10:29:02 EST; `run.pid` = 61870 (caffeinate/launcher) |
| set-up | exact copy of `../rung4_ambrBlades2p` with the sparger closed (README.md) |
| machine | this Mac, 4 ranks, on AC power. Nothing else heavy while it runs |
| cost | 12,900 s wall per simulated second (t = 0.002 -> 0.012 s); same as the gassed run |
| endTime | 2.8 s (stopAt endTime, writeInterval 0.1, purgeWrite 5); ~10 h from the restart |
| monitors | as rung 4, plus nut.water and k.water in `tankAverage` |
| watchdog | `scripts/post/rung4_watchdog.py` (same gates as rung 4: stops on G-top or G-pump, warns on torque) |

The first torque warnings below (t = 0.0055 s) come from the start-up pressure transient. The gassed run had the
same transient, identical to 3 digits for the first 12 ms, and the 2 ms skip does not cover it. They are not a
control problem.

## Stop / check / report

```sh
bash scripts/stop_rung4.sh cases/rung4c_gasOff          # from the repo root: clean stop (writeNow), restorable
tail -f cases/rung4c_gasOff/log.reactingTwoPhaseEulerFoam
tail -3 cases/rung4c_gasOff/watchdog.log
python3 scripts/post/rung4_torque_turb.py --control cases/rung4c_gasOff --md results/rung4c_control.md   # light
```

Restart after a stop (continues from processor*/ latest time):

```sh
cd cases/rung4c_gasOff && nohup caffeinate -dimsu openfoam ./Allrun > run.out 2>&1 & echo $! > run.pid
cd ../.. && nohup python3 scripts/post/rung4_watchdog.py cases/rung4c_gasOff > /dev/null 2>&1 &
```

## Watchdog warnings

Torque check (warning only, the run continues):
- 2026-11-20T10:31:03, t = 0.0055 s: **WARNING** lower impeller N_p = 1.589 x ungassed rung 3 L1 (outside +-25 %)
- 2026-11-20T10:31:03, t = 0.0055 s: **WARNING** upper impeller N_p = 1.638 x ungassed rung 3 L1 (outside +-25 %)
- 2026-11-20 14:42 prepared for the resume to 2.8 s: purgeWrite 5 -> 0 (writes every 0.1 s kept), flow-pattern monitors (common/functions.twoPhase now includes flowPattern.twoPhase), force object with explicit snGrad (identical numbers: results/rung4_viscous_check.md, so no switch point in the force record and no recomputation of 0-0.05 s needed). Cost 12,100 s wall per simulated s -> ~9.3 h for 0.0506 -> 2.8 s; disk ~3.4 GB.
- 2026-11-20 16:10 NOT resumed: the night sequence was stopped by the user before it reached the gas-off control. Still paused at t = 0.0505548 s; prepared settings (purgeWrite 0, monitors, snGrad force object) are in place.
- 2026-11-22T07:47:25, t = 1.3517 s: **WARNING** upper impeller N_p = 1.264 x ungassed rung 3 L1 (outside +-25 %)
- 2026-11-22T09:07:27, t = 1.8226 s: **WARNING** lower impeller N_p = 1.252 x ungassed rung 3 L1 (outside +-25 %)
