# Flow pattern: do the two impellers' loops merge or separate? Rungs 3f (AMI), 3t (transient MRF) and 4 (PROVISIONAL)

2026-11-20. These are snapshots of single saved fields, azimuthally averaged. Nothing here is validated.

## How it was computed

- **Figures:** `scripts/post/flowmap.py` → `results/figures/flowmaps_rung3f/` and `results/figures/flowmaps_rung4/`. Each has y = 0 slices, horizontal slices at z = 17, 25, 32, 39 and 47 mm, and radial U_z profiles at 12 and 42 mm.
- **Numbers:** `scripts/post/loops.py` (it uses flowmap's loader; the method is in its docstring) → `results/figures/loops/rung3f.{png,md}` and `rung4.{png,md}`.
  - Velocity (U, or U.water for rung 4) is averaged over 36 azimuths on an r–z grid.
  - From that average: the Stokes stream function ψ, the downward flow through each height Q_down(z) as the flow number Fl = Q_down/(N D³), and the circulation cells (minima of ψ).
  - **Two merging indices are used. They are never mixed in one table, and both are shown where both exist:**
    - **stream-function M:** Fl at the pass between the two ψ cells divided by Fl of the weaker cell. M ≥ 0.8 means merged (one loop through both impellers); M ≤ 0.3 means separate; in between is partly merged. Saved fields only.
    - **disc-monitor M_disc** = Q_down(32 mm)/Q_down(42 mm) through the r ≤ 13 mm disc: the share of the upper impeller's core downflow still going down at mid-gap. It comes from the disc monitors (`cases/common/flowPattern`, from tonight's runs on), or from the same discs evaluated on saved fields. It follows M, but reads 0.03–0.14 lower, so the two are not interchangeable.
  - Impellers are at z = 17 and 47 mm. The between-impeller band is z = 25–39 mm. "Below" means 5 mm under each impeller centre (z = 12 and 42 mm).
- **Saved times used:**
  - Rung 3f: 0 (= the converged rung 3e solution), 4.50, 5.00, 5.50 and 6.00 s. These are the only fields on disk; purgeWrite 4 removed 0.5–4.0 s.
  - Rung 4 (gassed): 0 (= rung 3 L1), 0.1, 0.3, 2.43, 2.63 and 2.77 s. 2.43–2.73 s were reconstructed from `processor*` today.

## Results: rung 3f and rung 4

**Table 1: stream-function merging index M** (with the cells, the pass and the discharge)

| case, t (s) | lower cell (r, z) mm, Fl | upper cell (r, z) mm, Fl | pass z (mm) | Fl at pass | **stream-function M** | mean U_z over r < D/2 at z = 25 / 32 / 39 mm (mm/s) | lower discharge: angle from straight down, radius of peak downflow | upper discharge: angle, radius |
|---|---|---|---|---|---|---|---|---|
| 3f 0 (3e) | (21.4, 15.5), 1.005 | (12.8, 47.0), 0.599 | 46.5 | 0.588 | **0.98** merged | −95 / −100 / −105 | 31°, 11.6 mm | −3°, 6.9 mm |
| 3f 4.50 | (21.4, 12.5), 0.917 | (12.8, 47.0), 0.566 | 33.5 | 0.407 | **0.72** partly | −64 / −56 / −72 | 18°, 9.6 mm | 9°, 6.9 mm |
| 3f 5.00 | (21.4, 12.0), 0.932 | (12.8, 47.0), 0.564 | 33.0 | 0.405 | **0.72** partly | −57 / −55 / −75 | 18°, 9.2 mm | 7°, 6.5 mm |
| 3f 5.50 | (21.4, 12.5), 0.955 | (13.2, 47.0), 0.590 | 33.5 | 0.399 | **0.68** partly | −63 / −55 / −71 | 13°, 8.9 mm | 8°, 6.9 mm |
| 3f 6.00 | (21.4, 12.0), 0.983 | (12.8, 47.0), 0.576 | 33.5 | 0.434 | **0.75** partly | −64 / −60 / −75 | 15°, 9.2 mm | 8°, 6.9 mm |
| rung 4 0 (3 L1) | (20.6, 14.0), 0.883 | (15.9, 43.5), 0.663 | 34.5 | 0.640 | **0.96** merged | −79 / −82 / −95 | 25°, 10.4 mm | 2°, 6.9 mm |
| rung 4 0.1 | (20.6, 14.0), 0.874 | (16.7, 43.5), 0.660 | 34.5 | 0.629 | **0.95** merged | −78 / −80 / −92 | 26°, 10.4 mm | 2°, 6.5 mm |
| rung 4 0.3 | (20.2, 14.0), 0.810 | (17.1, 43.5), 0.688 | 33.0 | 0.600 | **0.87** merged | −72 / −72 / −88 | 27°, 10.0 mm | 4°, 6.9 mm |
| rung 4 2.43 | (17.1, 15.0), 0.590 | (16.7, 43.5), 0.606 | 30.0 | 0.422 | **0.72** partly | −55 / −51 / −71 | 32°, 9.2 mm | 10°, 7.3 mm |
| rung 4 2.63 | (17.1, 15.0), 0.585 | (16.7, 43.5), 0.602 | 30.5 | 0.415 | **0.71** partly | −55 / −49 / −70 | 32°, 9.2 mm | 10°, 7.3 mm |
| rung 4 2.77 | (17.1, 15.0), 0.583 | (16.7, 43.5), 0.599 | 30.5 | 0.411 | **0.71** partly | −54 / −49 / −70 | 32°, 9.2 mm | 11°, 7.3 mm |

U_z is downward (negative) over the whole r < D/2 disc at every time, in every case. The core never reverses between the impellers.

**Table 2: disc-monitor merging index M_disc** (the same fields; `results/figures/loops/rung3f.md`, `rung4.md`)

| case, t (s) | downward Fl through the r ≤ 13 mm disc at z = 12 / 22 / 32 / 42 / 52 mm | **M_disc** |
|---|---|---|
| 3f 0 (3e) | 0.481 / 0.577 / 0.598 / 0.636 / 0.347 | **0.94** |
| 3f 4.50 | 0.604 / 0.453 / 0.338 / 0.502 / 0.316 | **0.67** |
| 3f 5.00 | 0.584 / 0.402 / 0.333 / 0.519 / 0.312 | **0.64** |
| 3f 5.50 | 0.637 / 0.452 / 0.330 / 0.507 / 0.355 | **0.65** |
| 3f 6.00 | 0.615 / 0.441 / 0.359 / 0.514 / 0.330 | **0.70** |
| rung 4 0 (3 L1) | 0.516 / 0.501 / 0.492 / 0.601 / 0.403 | **0.82** |
| rung 4 0.1 | 0.492 / 0.496 / 0.480 / 0.581 / 0.402 | **0.83** |
| rung 4 0.3 | 0.476 / 0.468 / 0.435 / 0.576 / 0.407 | **0.75** |
| rung 4 2.43 | 0.396 / 0.400 / 0.304 / 0.492 / 0.355 | **0.62** |
| rung 4 2.63 | 0.393 / 0.397 / 0.297 / 0.487 / 0.353 | **0.61** |
| rung 4 2.77 | 0.392 / 0.395 / 0.293 / 0.484 / 0.352 | **0.60** |

Inflow to the lower impeller (Fl at z = 22 mm) falls in both runs: 3f 0.58 → 0.40–0.45; rung 4 0.50 → 0.40.

## What changes

1. **Both runs leave the merged single loop of their steady starting solution and reach the same partly merged state: stream-function M ≈ 0.7 (M_disc 0.60–0.70).**
   - The downward core flow between the impellers drops by about 35–45 %:
     - Fl at the pass: 3f 0.59 → 0.40–0.43; rung 4 0.64 → 0.41–0.42.
     - Mean core U_z at z = 32 mm: 3f −100 → −55 to −60 mm/s; rung 4 −82 → −49 mm/s.
   - The pass, the narrowest point of the downward flow, moves to mid-gap (z ≈ 30–34 mm).
   - The core still flows down. More of the upper impeller's discharge now turns outward and returns up the wall above the lower impeller, rather than feeding the lower impeller.
   - Rung 3f has no gas and uses no MRF zones. So this change in the loops needs neither gas nor the MRF method.
2. **The two runs differ at the lower impeller.**
   - **3f:** the lower loop keeps its strength (Fl 0.92–0.98 vs 1.0). Its discharge becomes more axial (31° → 13–18° from straight down) and moves inward (peak downflow at r = 11.6 → 9–9.6 mm). Its centre drops 3 mm.
   - **Rung 4:** the lower loop weakens by a third (Fl 0.88 → 0.58), its centre moves in (r 20.6 → 17.1 mm), and the discharge turns slightly more outward (25° → 32°). That weakening is consistent with gas loading of the lower impeller, but this comparison does not show the cause.
3. **The upper impeller changes little in either run.** Its discharge is nearly axial (2–11°). In 3f its peak downflow at z = 42 mm drops from −0.15 to −0.12 m/s (`flowmaps_rung3f/radial_Uz_profiles.png`).
4. **Timing** (stream-function M).
   - Rung 4 is still merged at 0.3 s (M 0.87, already falling) and has settled at M 0.71–0.72 from 2.43 to 2.77 s.
   - 3f is in the new state at 4.5 s and stays there through 6 s. There are no saved fields between 0 and 4.5 s.
   - The 3f torque was flat for 2 s and then rose from 2 to 5.2 s, so the change in the loops and the torque rise can't yet be placed in order. The rung 3t runs write every 0.1 s and will show this (running tonight).

## Rung 3t: transient MRF, no gas, 0–6 s (fields every 0.1 s; `scripts/post/flowmon.py`)

Source: the saved fields (loops.py analysis) and the torque from `postProcessing/impeller*Forces/0/moment.dat`, as one-revolution means around each time. Full series: `results/figures/flowmon/rung3t_{staircase,cylindrical}.{csv,md,png}`; also `results/rung3t_report.md`.

**Table 3: stream-function merging index M, rung 3t**

| t (s) | staircase (L1 mesh): M | N_p lower / upper | cylindrical (3e mesh, the same cells as 3f): M | N_p lower / upper |
|---|---|---|---|---|
| 0 | 0.965 | 0.830 / 0.775 | 0.982 | 0.783 / 0.803 |
| 1.0 | 0.936 | 0.831 / 0.777 | 0.982 | 0.780 / 0.807 |
| 2.0 | 0.928 | 0.835 / 0.778 | 0.982 | 0.780 / 0.807 |
| 2.8 | 0.925 | 0.836 / 0.777 | 0.982 | 0.779 / 0.806 |
| 4.0 | 0.925 | 0.836 / 0.777 | 0.982 | 0.780 / 0.806 |
| 5.0 | 0.925 | 0.836 / 0.777 | 0.982 | 0.779 / 0.806 |
| 6.0 | 0.925 | 0.836 / 0.777 | 0.982 | 0.779 / 0.807 |

**Table 4: disc-monitor merging index M_disc, rung 3t** (from the same saved fields; the staircase run also has the disc monitors from 2.8 s, which give 0.788 from 2.9 to 5.9 s, against 0.787 from the fields)

| t (s) | staircase: M_disc | inflow Fl lower (z 22) / upper (z 52) | cylindrical: M_disc | inflow Fl lower / upper |
|---|---|---|---|---|
| 0 | 0.818 | 0.501 / 0.403 | 0.941 | 0.577 / 0.347 |
| 1.0 | 0.799 | 0.500 / 0.423 | 0.938 | 0.579 / 0.348 |
| 2.0 | 0.791 | 0.495 / 0.423 | 0.939 | 0.579 / 0.349 |
| 2.8 | 0.788 | 0.492 / 0.422 | 0.939 | 0.580 / 0.349 |
| 4.0 | 0.787 | 0.491 / 0.422 | 0.938 | 0.579 / 0.349 |
| 5.0 | 0.787 | 0.491 / 0.422 | 0.938 | 0.579 / 0.349 |
| 6.0 | 0.787 | 0.491 / 0.422 | 0.938 | 0.579 / 0.349 |

- **Cylindrical (transient MRF on the 3e/3f cells) stays merged to 6 s.** Stream-function M is 0.982 throughout, and torque and inflow are within 0.5 %. On the same cells, rung 3f (AMI) was at M 0.72 by 4.5 s and its torque had risen 20–30 % from 2 to 5.2 s. So with the mesh fixed, the rotation method makes the difference.
- **Staircase (transient MRF on the L1 cells) shifts slightly, then stays merged to 6 s.** M goes 0.965 → 0.925 by about 2.8 s and then holds. Lower N_p rises 0.7 % and inflow above the lower impeller falls 2 %. Rung 4 (gassed, the same L1 cells, MRF) was at 0.87 by 0.3 s and 0.72 by 2.43 s.

## Interpretation table (filled in as the results come in)

| Rung 3t (transient MRF) at 6 s | AMI at 16 s | Gas-off control | Reading | Status |
|---|---|---|---|---|
| Stays merged | Leaves merged | Stays merged | Frozen-rotor MRF holds the merged state; blade passage (AMI) or gas (rung 4) triggers the transition | rung 3t ✔ (both); AMI: left by 4.5 s, 16 s pending; control pending |
| Stays merged | Leaves merged | Leaves merged | The two-phase solver itself perturbs the flow, gas or not | rung 3t ✔ (both); AMI: left by 4.5 s, 16 s pending; control pending |
| Leaves merged (late) | Leaves merged | either | Transient MRF also transitions, just more slowly; the steady solution is the outlier | ruled out to 6 s: neither rung 3t case leaves (stream-function M 0.925 and 0.982, flat after 2.8 s) |

**Current evidence** (2026-11-20 15:30):
- **Rung 3t at 6 s: stays merged (both).**
  - Cylindrical: stream-function M 0.982, M_disc 0.94, constant 0–6 s.
  - Staircase: stream-function M 0.925, M_disc 0.787, flat from 2.8 to 6 s.
  - Torque against the steady start: cylindrical +1.6 %, staircase +4.5 %, both flat after 2 s (`results/rung3t_report.md`).
- **AMI at 16 s:** not in yet. By 4.5–6 s it had already left the merged state (stream-function M 0.68–0.75; M_disc 0.64–0.70). The 6–16 s record (every revolution, with monitors) will show whether it stays there, goes further or comes back.
- **Gas-off control:** not in yet (resumes tonight, ~9.3 h). At 0.051 s: stream-function M 0.96, M_disc 0.82.
- **So far: row 1 or row 2.** Transient MRF holds the merged state, while AMI leaves it. Row 3 is ruled out to 6 s. The gas-off control decides between rows 1 and 2, and the 16 s AMI record shows whether the AMI state lasts.

## Hypothesis to test, not a finding

The steady MRF solutions (rung 3 L1 and rung 3e) may have converged to a merged-loop state that a time-accurate run doesn't keep. If so, part of rung 4's torque and flow change from its steady start comes from this flow-pattern transition, not from gas. The tests:
- Do rung 3t staircase and cylindrical (transient MRF, no gas, fields every 0.1 s) also go to M ≈ 0.7, and when? **No, not to 6 s:** see the interpretation table. If they stay merged, the hypothesis narrows: frozen-rotor MRF, steady or transient, holds the merged state, and blade passage or gas breaks it.
- Does each case's torque rise at the same time as M falls? This will be timed from the 3f 6–16 s monitors, the rung 3t series and the gas-off control (`scripts/post/flowmon.py`: t10/t50/t90 of M, inflow and torque).
