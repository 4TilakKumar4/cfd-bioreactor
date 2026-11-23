# Rung 4 status: two-way coupled run (RUNG4_TWOWAY.md)

**STOPPED cleanly at t = 2.76681 s (2026-11-20 10:04 EST, stop_rung4.sh; reconstructed; `stopAt endTime`
restored).** Restartable as below. PROVISIONAL (staircase MRF zones).

Since then (2026-11-20): torque split and turbulence means in `results/rung4_torque_turb.md`. The torque rise is
93-95 % pressure part vs rung 3; mean nut.water is 3.4x rung 3 at 2.77 s. Gas-off control running in
`../rung4c_gasOff/` (its STATUS.md); don't restart this case while it runs. `cases/common/functions.twoPhase`
tankAverage now also writes nut.water and k.water (a restart puts them in a new monitor folder; the scripts align
columns by name).

| item | value |
|---|---|
| segment 1 | 2026-11-19 23:33 -> 2026-11-20 00:35, t = 0 -> 0.326947 s; stopped by the watchdog's old F_z check (hub and p_rgh effect, not a pumping failure: `results/rung4_setup_notes.md`, `results/rung4_fz_split.md`); `WATCHDOG_STOP_2026-11-20T0035.md`, `log.reactingTwoPhaseEulerFoam.1` |
| segment 2 | 2026-11-20 01:01:36 -> 10:04 EST, t = 0.326947 -> 2.76681 s (stopped with stop_rung4.sh); `log.reactingTwoPhaseEulerFoam` |
| machine | this Mac (5 performance cores), on AC power |
| ranks | 4 (`system/decomposeParDict`, scotch) |
| mesh | rung 3 **L1** (blade level 1), 169,576 cells; cells next to blades median 0.555 mm (h/d_b = 0.19) |
| physics | reactingTwoPhaseEulerFoam, basicTwoPhaseSystem, 3 mm bubbles, Schiller-Naumann, virtual mass 0.5, Burns, mixtureKEpsilon; degassing top; gas on from t = 0; start from rung 3 L1 flow |
| Delta t | ~6.1e-5 s (Ur-Courant limited, maxCo 0.5) |
| cost | 13,300 s wall per simulated second (segment 2, first minutes); 12,500 in segment 1 |
| **endTime** | **20.0 s = "until I stop it"** (`stopAt endTime`, writeInterval 0.1 s, purgeWrite 5). At this cost 20 s would take ~3 days, so in practice it runs until you stop it |
| progress | ~0.27 s simulated per hour of wall time, ~2.4 s per 9 h |
| force monitor | **pure-water pressure reference** p - rho_w (g.x), rho_w = 1027.11 kg/m^3 (case's volume-mean water density): `postProcessing/impeller*Forces/`. p_rgh version for comparison only: `impeller*Forces_prgh/` (includes the 0-0.327 s record). Per-surface F_z: `impeller*Split/`. Gas pockets under the hubs: `hubGas/` |
| watchdog | `scripts/post/rung4_watchdog.py`, every 10 min (`watchdog.log`). **Stops** on G-top (air influx or water flux at the top >= 1 % of the sparge rate) or G-pump (blades-only F_z <= 0 or disc U_z >= 0, either impeller). **Warns only** on torque: per-impeller N_p outside +-25 % of ungassed rung 3 L1 (appended below). Skips the first 2 ms after any start or restart |

Keep the laptop plugged in with the lid open (or on an external display). Nothing else heavy on this Mac
while it runs.

## Stop the run

```sh
bash scripts/stop_rung4.sh        # from the repo root (another case: bash scripts/stop_rung4.sh cases/rung4c_gasOff)
```

It sets `stopAt writeNow` (the solver writes the current time and exits; Allrun reconstructs it), waits for
the run to finish, then sets `stopAt endTime` back. The watchdog exits by itself once the solver has stopped.

## Check progress

```sh
cd cases/rung4_ambrBlades2p
tail -f log.reactingTwoPhaseEulerFoam          # Time, deltaT, Courant numbers
ps -p $(cat run.pid)                           # still running?
tail -3 watchdog.log                           # gates, torque ratio, hub forces every 10 min
ls WATCHDOG_STOP.md 2>/dev/null                # exists only if the watchdog stopped the run
```

Report (any time, light): `python3 scripts/post/rung4_morning.py --csv` from the repo root.

## Restart (after a stop)

Check the gates first. `stopAt` must be `endTime` (stop_rung4.sh restores it; after a watchdog stop, set it
by hand). Keep or change `endTime` (a multiple of 0.1 s). Allrun continues from the latest time in
`processor*/`, without re-mapping or re-copying `0.orig`, and keeps the previous log as
`log.reactingTwoPhaseEulerFoam.<n>`:

```sh
cd cases/rung4_ambrBlades2p
nohup caffeinate -dimsu openfoam ./Allrun > run.out 2>&1 &
echo $! > run.pid
cd ../.. && nohup python3 scripts/post/rung4_watchdog.py cases/rung4_ambrBlades2p > /dev/null 2>&1 &
```

## Watchdog warnings

Torque check (warning only, the run continues):

- none so far (first check 01:03:35, t = 0.3347 s: lower 1.017x, upper 1.039x ungassed)
- 2026-11-20T04:33:37, t = 1.3522 s: **WARNING** upper impeller N_p = 1.258 x ungassed rung 3 L1 (outside +-25 %)
- 2026-11-20T07:13:41, t = 2.0564 s: **WARNING** lower impeller N_p = 1.251 x ungassed rung 3 L1 (outside +-25 %)
- 2026-11-20 14:18 flow-pattern comparison with rung 3f (scripts/post/loops.py) at 0, 0.1, 0.3, 2.43, 2.63, 2.77 s: merged (stream-function M 0.96) -> partly merged (stream-function M 0.71) by 2.43 s; lower loop -33 %. 2.43-2.73 s reconstructed from processor*. See results/flowpattern_report.md
