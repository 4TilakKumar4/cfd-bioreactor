# Flow pictures of the two-phase runs F 300 and F 500 (and what they can be compared with)

Made 2026-12-14 by `scripts/flow_viz.py`, which uses `scripts/flow_viz_extract.py` under ParaView 6.2.1 `pvbatch` to make the cuts.
It only post-processes fields that were already saved; no solver was run, so the computations stay frozen. The numbers on each
plane are in `plane_means.json` (area-weighted means over one plane, not tank means). The cut data are cached in `slices/*.npz`.
All of these are model results; none is compared with measurements.

## Figures

| file | what it shows |
|---|---|
| `fig_A_gas_vertical.png` | gas volume fraction α on the vertical plane through the sparge tube (45°): one-way model, F at t = 1.2 s and F's last state, at 300 and 500 rpm |
| `fig_B_liquid_velocity.png` | liquid speed \|U\|/U_tip with in-plane arrows: single phase vs F, both speeds |
| `fig_C_dissipation.png` | ε/(N³D²) on the same plane: single phase vs F |
| `fig_D_gas_impeller_planes.png` | α on horizontal cuts through the lower (z 23.8 mm) and upper (53.8 mm) impellers, seen from above: one-way vs F |
| `fig_E_f500_in_time.png` | F 500 at 1.2, 1.5 and 1.92 s next to F 300's settled mean: is F 500 still changing? |
| `fig_F_change_vs_single_phase.png` | cell-by-cell change of the liquid caused by the gas: Δ(\|U\|/U_tip) and ε_F/ε_single |

## Why the pictures can be compared

- **One mesh.** All six cases have byte-identical `constant/polyMesh/points` (md5 2423b30f…, checked on every run):
  F 300 and F 500 (`cases/twophase/segment_m071_{300,500}rpm_tube20_2p`), one-way 300 and 500 (`cases/bubble_oneway/…_1way`),
  and single phase 300 and 500 (`cases/twophase_refs/segment_m071_{300,500}rpm_tube20`). The script checks that each plane
  cuts the same triangles in every case, so a difference map such as fig F is a true cell-by-cell comparison.
- **The same planes everywhere.**
  - A vertical plane at 45°/225°. It contains the sparge tube and lies midway between the baffles, so no baffle is cut.
  - Two horizontal planes at the impeller centres.
  - Each triangle shows the value of the cell it cuts; nothing is interpolated.
- **The same colour limits at both speeds, on dimensionless scales.** Velocity is shown as |U|/U_tip (U_tip = πND: 0.41 m/s
  at 300 rpm, 0.69 m/s at 500 rpm) and ε as ε/(N³D²). If the flow pattern did not depend on speed, the two speeds would look
  the same; any visible difference is a real change. α uses one log scale, 1e-5 to 1e-2. The limits are set in the script's
  `LIM` and are never chosen from the data.
- **Time bases are stated in every panel title.**

| set | time base |
|---|---|
| F 300 | mean of the saved times 0.8, 0.9, 1.0, 1.1, 1.2 and 1.28 s, inside its settled window of 0.78–1.28 s |
| F 500 | the single last saved time, 1.92 s; **not settled**, so its gas is a lower bound (`results/f500_lower_bound.md`) |
| matched time | both runs at t = 1.2 s |
| one-way | mean of its last 1 s (5–6 s), as in `oneway_check.py` |
| single phase | iteration 3000, the start fields of both F runs |

## What is not like-for-like (read before comparing)

1. **F 500 is not settled.** Its saved state at 1.92 s gives a lower bound on its gas. Fig E shows the plume and the gas at
   the upper impeller still changing between 1.2 and 1.92 s.
2. **Time-mean vs a single time.**
   - F 300's main panels are a 6-time mean; F 500's are one instant, so F 500 looks noisier for that reason alone.
   - For instant against instant, use the t = 1.2 s panels in fig A.
   - Both one-way panels are time means.
3. **The turbulence model differs between F and single phase.**
   - Single phase uses standard k-ε; F uses LaheyKEpsilon, which adds turbulence induced by the bubbles (case README).
   - The ε difference in figs C and F is therefore the gas and the model change together, not the gas alone.
   - On the 45° plane, mean ε/(N³D²) is 0.188 for F 300 against 0.120 single phase, and 0.117 for F 500 (at 1.92 s) against
     0.114 (`plane_means.json`).
4. **One-way "α" includes the outlet cells.** In the one-way model the sparge-outlet cells can exceed α = 1 (forced inflow).
   They saturate at the top of the colour scale, as they do in F. The holdup comparisons in the reports leave them out.
5. **These are planes, not tank values.** A plane mean is not the holdup or ε of the tank. Use `results/f500_lower_bound.md`,
   `results/bubble_oneway_compare.md` and `results/twophase_refs.json` for tank numbers.

## What the pictures show (model results)

- **Gas path (fig A).**
  - In both F runs and in the one-way model the plume rises beside the tube on the sparge side, up to the free surface.
  - Above the upper impeller the two models differ by speed. At 300 rpm F carries a little gas across to the far side of the
    shaft, where the one-way model has none. At 500 rpm it is the other way round.
  - At 500 rpm the one-way plume is visibly thinner than F's. This matches the holdup ratio of one-way to F, ≤ 0.80 at 500 rpm
    (`results/f500_lower_bound.md`).
- **Gas at the upper impeller (figs A, D, E).**
  - F holds gas (α around 1e-2) under and behind the upper blades near the hub, at both speeds; at 500 rpm the region is larger.
  - This is the trapped gas left out of the holdup numbers (`results/f300_tube20_pocket_diagnosis.md`). The one-way model
    shows only a thin trace there.
- **Liquid flow (figs B, F).**
  - The down-pumping loops are the same in single phase and in F at both speeds: |U|/U_tip changes by about ±0.1 locally.
  - The plane means are 0.152 (F 300) vs 0.161 (single phase) and 0.156 (F 500) vs 0.161.
  - So the gas at 10 mL/min does not reorganise the mean liquid flow in these runs.

## Adding a later two-phase run

Add the case to `CASES` and a time set to `SETS` in `scripts/flow_viz.py`, then run `/opt/miniconda3/bin/python3 scripts/flow_viz.py`.
The planes, limits and normalisation stay fixed, so the new figures match these. The mesh check stops the script if the new
case uses a different mesh. A case on another mesh can still be shown, but it cannot be differenced cell by cell.
