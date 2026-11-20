# Task: rung 4, two-way coupled run (feasible version)

Read `PLAN.md`, `CLAUDE.md`, `results/rung4_setup_notes.md` and `cases/rung4_ambrBlades2p/README.md` first. This task **continues from where the previous rung 4 setup stopped** (Phase 1 setup and Phase 2 down-pumping checks passed; the launch was blocked by air entering through the reference top boundary; cost about 49,000 s wall per simulated second on 4 ranks). It is self-contained: no other task file is needed. Keep the **full two-way coupled physics** (`reactingTwoPhaseEulerFoam`, basic two-phase system, 3 mm bubbles, Schiller-Naumann, virtual mass, Burns, mixtureKEpsilon). Everything stays **provisional** (staircase MRF zones).

## Decisions already made

1. **Top boundary:** use the tested **degassing top** from `diag_degassingTop/` (U.water `slip`; alpha.air `inletOutlet` with inletValue 0; U.air and p_rgh as in the reference). Do not use the reference top.
2. **Coupling:** two-way. No frozen-flow or one-way shortcuts.
3. **Cost target:** get to at least **0.5 s simulated per night** with gas in balance, then extend over several nights with `startFrom latestTime`.

## Phase A: cut the cost without changing the physics

The time step is pinned by about 80 nearly gas-free cells at the blades (Ur Courant number), not by the flow. Try these **in order**, stopping when cost is below about **15,000 s wall per simulated second** (3 × faster than now):

1. **Coarser blade mesh for two-phase.** Euler-Euler averaging assumes cells larger than bubbles; the blade-surface cells are much smaller than 3 mm. Build the case on the **rung 3 L1 mesh** (single-phase total N_p 1.543, −4.9 % vs L2), and if needed one blade-refinement level coarser than L1 (call it `L0`). Report the smallest cell size next to the blades and its ratio to d_b. Run rung 3 single phase on any new mesh too, so gassed and ungassed torque are compared **on the same mesh**.
2. **Measure cost** on a 0.01 s window (4 ranks on the Mac) for each mesh tried. Report wall seconds per simulated second and Δt.
3. **Only if 1 is not enough:** investigate whether near-empty cells can be stopped from setting Δt with standard settings (for example `residualAlpha` for the dispersed phase in the drag/virtual-mass blending, or how v2606 computes the Ur Courant number). Check the v2606 source or tutorials. Test any change on a 0.01 s window against the unchanged case: adopt it **only if** per-impeller torque and holdup change by less than 2 %. Document exactly what was changed and why.

Do **not** raise `maxCo` above 0.5 and do not change drag, bubble size or turbulence settings to save time.

## Phase B: set up the run

1. Start from the converged single-phase flow on the chosen mesh, mapped cell by cell as before (`scripts/map_rung3_fields.py`), gas on from t = 0.
2. `writeControl adjustable; writeInterval 0.1; purgeWrite 5;` and **endTime a multiple of 0.1 s** (the solver writes nothing at endTime otherwise).
3. Monitors (keep everything from Phase 2, using `functions.twoPhase`):
   - per-impeller forces and torque (coded object, p_rgh, water viscous stress);
   - holdup (volume average of alpha.air), mean and max ε;
   - gas flux in at the sparger and out at the top; **air influx at the top** (must stay about zero);
   - water volume flux through the top (must stay about zero);
   - down-pumping probes and disc U_z below each impeller.
4. `STATUS.md`: start time, machine, ranks, mesh, Δt, cost per simulated second, expected simulated time by morning, and the restart command.

## Phase C: gates (checked by `scripts/post/rung4_morning.py`)

| Gate | Criterion | When |
|---|---|---|
| G-top | Air entering through the top < 1 % of the sparge rate; water flux through the top about 0 | Whole run |
| G-pump | F_z > 0 and disc U_z < 0 for both impellers | Whole run |
| G-arrive | Gas has reached the top (outflow > 50 % of inflow) | Report the time it happens |
| G-balance | Gas outflow within 8 % of inflow, averaged over the last 0.5 s (criterion used by Xing et al. 2024) | After G-arrive |
| G-drift | Holdup, mean ε and per-impeller torque change < 5 % over the last 0.5 s, then over the last 2 s once available | Each morning |
| G-gassed | Gassed vs ungassed torque on the same mesh (report the ratio; expect close to 1 at this gas rate) | Each morning |

If G-top or G-pump fails at any point, stop the run and report.

## Phase D: launch

On the Mac (keep it plugged in, lid open or on a display):

```sh
cd cases/rung4_ambrBlades2p
nohup caffeinate -dimsu openfoam ./Allrun > run.out 2>&1 &
echo $! > run.pid
```

Each following night: check the gates, then extend `endTime` by the next multiple of 0.1 s that fits and restart from `latestTime` (no re-mapping, no `0.orig` copy).

## Phase E: second machine (optional, after the Mac run is going)

A Windows PC (Intel i5-14600K, 32 GB) is available. Prepare `docs/second_machine.md` with:

- WSL2 + Ubuntu setup and installing **the same OpenFOAM version (ESI v2606)** from openfoam.com's Ubuntu packages (check the exact package name on the openfoam.com download page; don't guess it);
- how to copy the case over (`git` or `tar` without time folders, `processor*/`, `postProcessing/`);
- running with `mpirun -np 6` on the performance cores first, then measuring whether 8 to 12 ranks are faster;
- a 0.01 s timing test to compare cost with the Mac before trusting it for overnight runs.

**Suggested split:** the faster machine runs rung 4 (long, two-phase); the other runs the conforming-MRF tests (rungs 2e and 3e, single phase, minutes to hours). Decide after the timing test.

## Rules

- Don't modify `cases/reference/` or any rung 1 to 3 case; build new meshes in new folders.
- Every change from the reference physics or numerics must be listed in `results/rung4_setup_notes.md` with its reason.
- Ask before any change not listed in this file.
