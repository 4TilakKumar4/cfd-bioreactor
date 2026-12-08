# Decision record: sparge-tube outlet moved from r = 8 mm to r = 20 mm for the two-phase work

Decision by the user, 2026-12-06 ~12:00. Moving the outlet is now the main path for F, not the fallback. Written by Claude
from the runs listed below. Model results only.

## Evidence

**1. F at 300 rpm diverged at t = 0.388 s.** This was the run with the outlet at r = 8 mm, starting from 0.2 s (case
`cases/twophase/mesh4_s071_2p`, log in `diverged_run/`).
- What happened: a gas pocket formed with α up to 0.60, the time step collapsed from 5.5e-5 to 5e-8 s, the air energy went
  NaN, and the solver stopped with "negative temperature".
- The Courant number before the crash was 0.23, so this was not a time-step problem.

**2. Pocket diagnosis** (`results/f300_pocket_diagnosis.md`, fields at 0.1–0.3 s):

| item | value |
|---|---|
| where | lower-impeller hub and blade roots: gas-weighted centre r ≈ 6 mm, z 21–24 mm, about 15° in azimuth from the outlet |
| size | 117–234 cells with α > 0.3, holding 7–10 % of all gas in the tank; α max 0.46 → 0.59 |
| source | the outlet directly below (r 8.0 mm, azimuth 45°, z 13.7 mm); a continuous gas column (α 3–14e-3) rises from the outlet to the pocket |
| liquid flow at the pocket | downflow only 0.03–0.04 m/s, against a bubble rise velocity of 0.30 m/s (3 mm): weakly stirred, so the liquid does not carry the gas away |
| pressure | about 80 Pa below the mean at the same height: a low-pressure region at the hub (part of this is the normal pressure drop toward the axis in swirling flow) |
| gas flow number | Q_g / (N D³) = 1.85e-3 (10 mL/min, 300 rpm, D 26.2 mm): far below where pitched-blade impellers form large gas cavities, so a pocket holding several % of the gas is not expected physically |

**3. The model's outlet is not where the real one is.**
- The r = 8 mm position was assumed from photos in the 2026-11 study (`config/geometry_v3.yaml`: "v2 (assumed)"). It puts
  the outlet under the hub.
- The real sparger line in Miranda et al. (2026), Fig. 7, ends well outboard, per your reading of the figure. The study's
  notes on the paper (`literature/Paper - Miranda et al 2026 Ambr 250 Mixing and Power.md`) don't record its radius.
- r ≈ 20 mm is your estimate of the closer position.

**4. Numerical fixes alone don't remove the pocket.**
- Fix attempt 1 (from 0.3 s: air residualAlpha 1e-4, air temperature limited to 300–320 K, maxCo unchanged) kept the
  solver going for a while, but the gas still collected: α max reached 0.69 at t ≈ 0.32 s (0.64 at 0.34 s), above the 0.60 of the original run.
- Attempt 1 then diverged on its own at t = 0.375 s (12:15), with the same error as the original (negative air temperature, T0 = −294 K), slightly earlier than the original's 0.388 s. The temperature limit did not prevent it: the error is raised when the solver converts energy to temperature, before the limit is applied.
- At best these settings make the solver tolerate the pocket for a while. They don't change where the gas is delivered or how weakly the hub
  region is stirred. The pocket comes from the source position and the local flow, so a numerical fix can, at best, stop
  the crash while the trapped gas still inflates holdup and interfacial area.
- Partial elimination of the drag coupling is not a switch in v2606's reactingTwoPhaseEulerFoam (only in
  reactingMultiphaseEulerFoam). That solver already treats drag implicitly in its pressure equation.

## What changes

- **New outlet:** r = 20 mm, same height (centre z 13.65 mm), same 45° down-inward cut, horizontal run shortened (tube now
  spans r 18.5–27.5 mm). Clearance to the rotor zone (r 16 mm) is 2.5 mm, against the 1 mm rule. The vertical run at
  r 26 mm, between the baffles, is unchanged. Built with `build_case_v3.py --r-out 0.020`. `config/geometry_v3.yaml` is
  unchanged: its r_out = 8 mm stays the value for C, S1 and every earlier case.
- **On the new outlet:** F (300, 500, and 400 rpm if needed), its mesh-0.71 single-phase references
  (`cases/twophase_refs/segment_m071_<rpm>rpm_tube20`), and the one-way bubble runs
  (`cases/bubble_oneway/segment_m071_<rpm>rpm_tube20_1way`).
- **Keep the old tube:** C (speed sweep) and S1 (surface fit). The tube changes N_p by under 2 % in the 2026-11 bridge runs
  (`studies/2026-11_geometry_sweep/results/bridge_splits_report.md`): adding the tube +1.7 % (B2c); moving its outlet from
  r = 15 to 8 mm +0.1 % (B2_clear1.00). The 300 rpm references of the old and new outlet will give a direct number on mesh
  0.71 (`results/tube_move_np.json`).
- **F at 300 rpm, fix attempt 1** (old outlet) runs as a fallback and stability check until the 300 rpm moved-outlet
  reference and its one-way run are ready. It is then stopped cleanly with its fields kept. The production F 300 uses the
  same settings as attempt 1. The residualAlpha value depends on the check in `results/residual_alpha_check.md` (> 5 %
  difference → back to 1e-6).
