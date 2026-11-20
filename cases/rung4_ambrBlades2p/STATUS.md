# Rung 4 status

**2026-11-14 04:30: overnight run NOT launched.** Phase 2's down-pumping checks passed, but the reference
top boundary pulls air into the tank once the impellers drive a real circulation. Holdup reached 2.8e-3 in
0.015 s with the sparger closed. Details and numbers: `../../results/rung4_report.md`.

| item | value |
|---|---|
| mesh | rung 3 L2 (201,038 cells), staircase MRF zones; no conforming-MRF mesh exists yet, so PROVISIONAL |
| cores | 4 MPI ranks (`sysctl -n hw.perflevel0.physicalcpu` = 5 performance cores, minus 1) |
| measured cost | 47,000-51,000 s wall per simulated second (4 ranks) |
| 9 h of wall time | about 0.65 s simulated (3.3 revolutions at 300 rpm) |
| 12 s (60 rev) | about 165 h |
| other heavy jobs at 02:51 | none (only VS Code, WindowServer; no OpenFOAM, mpirun or caffeinate) |
| power | on AC, battery 100 % |

## Decisions needed before launching

1. **Top BC.** Options: (a) the degassing top tested in `diag_degassingTop/` (water slip, air out only).
   It stops the ingress, but gas outflow is not yet shown. (b) A gas headspace above the liquid (the usual
   OpenFOAM bubble-column set-up): more cells and a different geometry.
2. **Run length.** At this cost 60 revolutions is about a week. Options: accept about 0.65 s per night;
   reduce the Ur-Courant limit on the time step (about 80 near-empty cells at the blades set it); coarsen the
   blade refinement for two-phase (PLAN.md already suggests it, since Euler-Euler wants cells larger than
   bubbles); or a cluster.

## How to launch once decided

```sh
cd cases/rung4_ambrBlades2p
# edit 0.orig (top BC) and system/controlDict endTime (a multiple of writeInterval 0.5 s, or nothing is written at the end)
nohup caffeinate -dimsu openfoam ./Allrun > run.out 2>&1 &
echo $! > run.pid
```

Keep the laptop plugged in with the lid open (or on an external display). caffeinate only stops idle sleep.

Check progress:

```sh
tail -f log.reactingTwoPhaseEulerFoam        # Time = ..., deltaT, Courant
cat run.pid; ps -p $(cat run.pid)            # still running?
tail -1 postProcessing/tankAverage/0/volFieldValue.dat   # holdup, eps
```

Morning report: `python3 ../../scripts/post/rung4_morning.py --csv` (writes `results/rung4_report.md` and
the ladder rows; it appends `results/rung4_setup_notes.md` as an appendix).
To extend a run: raise endTime and run `./Allrun` again. It restarts from processor*/ at the latest time.
