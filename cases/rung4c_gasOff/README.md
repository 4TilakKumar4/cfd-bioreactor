# Rung 4c: gas-off control for rung 4 (PROVISIONAL)

**Purpose.** Separate the effect of the gas from the effect of the two-phase solver itself. Rung 4's torque
rose to 1.27x / 1.42x ungassed rung 3 L1 by t = 2.77 s and its mean nut grew 3.4x. This case is the rung 4 set-up
with no gas. "Gassed / ungassed" for rung 4 is then gassed rung 4 / this control at matching times.

**Geometry.** Same as rung 4: Ambr 250 target vessel, two 4-blade PBTs on rung 3's L1 mesh (blade level 1),
169,576 cells. `constant/polyMesh` copied from `../rung4_ambrBlades2p`.

**Models.** As rung 4: reactingTwoPhaseEulerFoam, basicTwoPhaseSystem, 3 mm bubbles, Schiller-Naumann, virtual
mass 0.5, Burns dispersion, mixtureKEpsilon; MRF (staircase zones, 300 rpm); degassing top. Initial fields: rung 3
L1 solution mapped at t = 0 (Allrun, `scripts/map_rung3_fields.py`). Monitors: `../common/functions.twoPhase`
(same file as rung 4). 4 ranks.

**What changed from rung 4 (`rung4_ambrBlades2p`).**
- Sparger closed: `0.orig/U.air` sparger (0 0 0) (was (0 0 0.07112) = 10 mL/min); `0.orig/alpha.air` sparger 0
  (was 0.5).
- endTime 2.8 s (the gassed run's span), not 20.
- Everything else identical (diff-checked). Details in `results/rung4_setup_notes.md`, "Gas-off control".

Not a new rung on the ladder. PROVISIONAL: the staircase MRF zones inject energy, as in rung 4.

Run: `openfoam ./Allrun` (from zsh). Stop: `bash scripts/stop_rung4.sh cases/rung4c_gasOff` (repo root).
Report: `python3 scripts/post/rung4_torque_turb.py --control cases/rung4c_gasOff --md results/rung4c_control.md`.
