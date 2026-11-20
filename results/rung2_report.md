# Rung 2 — bladeless Ambr250, single phase

**Case:** `cases/rung2_ambrBladeless1p`

**Mesh:** the reference case's mesh pipeline, unchanged (`make_target_mesh.py` → blockMesh → topoSet →
createBaffles), giving the tapered 200 mL vessel with 4 baffles.

**Changes from the reference case:**
- the sparge outlet is closed off as a wall;
- the top is a `symmetryPlane`;
- solver: steady `simpleFoam` with k–ε;
- fluid: water, ν = 1×10⁻⁶ m²/s;
- two bladeless MRF zones at 300 rpm (r = 16 mm, z = 9–25 and 39–55 mm).

| | |
|---|---|
| cells | 72,192 (`Mesh OK`, non-orthogonality max 36.1°, skewness max 0.578) |
| iterations / wall time | 6,000 / 6.5 min (0.065 s per iteration) |
| tip speed ωR (R = 13 mm) | 0.41 m/s (0.408 exactly) |

## Convergence

![residuals](figures/rung2_ambrBladeless1p/convergence/residuals.png)

- **Final residuals:** U about 2×10⁻⁶, p 7×10⁻⁷, k 1.0×10⁻⁵, ε 1.0×10⁻⁵. ε stayed just above the
  1×10⁻⁵ stop target, so the run went to the 6,000-iteration limit.
- **Monitors:** volume averages and maxima of |U|, k and ε changed by **< 0.01 %** over the last 20 %
  (target < 0.5 %). The run is iteratively converged.

![monitors](figures/rung2_ambrBladeless1p/convergence/monitor_tankAverage_0_volFieldValue.png)

## Flow

Volume-weighted values at iteration 6000, from `scripts/post/flow_stats.py`. Cell volumes come from
`postProcess -latestTime -func writeCellVolumes`; they total 199.86 mL.

| quantity | value | vs tip speed 0.41 m/s |
|---|---|---|
| mean \|U\| | **0.01365 m/s** | 3.3 % |
| max \|U\| | **0.229 m/s** | 56 % |
| mean ε | 0.0480 m²/s³ | — |
| dissipated power ρ∫ε dV | 9.59 mW (48.0 W/m³) | — |
| Kolmogorov scale (ν³/⟨ε⟩)^¼ | 68 µm | — |
| y+ on `walls` | min 0.51, mean 6.0, max 35 | — |

These match the solver's own monitors (`tankAverage`, `tankMax`) to all printed digits.

![y = 0 slice](figures/rung2_ambrBladeless1p/slice_y0.png)

*Colour ranges are fixed for all rungs: |U| 0–0.45 m/s, log₁₀ ε −5 to 1 (`scripts/post/slices.py`).*

## What the numbers say

- **The bladeless zones barely move the bulk.** The mean speed is 3 % of the tip speed. ε peaks in
  four lobes at the radial edges of the two MRF zones, which is where the rotating frame meets the
  stationary liquid.
- **The maximum speed is a mesh artefact.** The 0.229 m/s maximum is in a single cell at a stair-step
  corner of the MRF zone boundary (r = 16.3 mm, z = 48 mm). Peaks at the zone edge repeat every 90°
  following the O-grid (0.119 / 0.099 / 0.106 m/s at 0°, 30°, 60°), not the baffles.
- **The slice smooths these peaks.** The sampled plane interpolates cell values to points
  (`cellPoint`), so its maximum is 0.055 m/s, while the cells on that plane reach 0.119 m/s.
- **There is dissipation without any power input.** There are no blades, so no shaft power, yet the
  liquid dissipates 9.6 mW. That energy can only come from the MRF zones themselves. This matters for
  rung 3's energy balance.
- **The wall functions are outside their intended range.** The mean wall y+ is 6, well below the
  30–300 range standard wall functions are designed for.

## Files

- Ladder rows in `results/ladder.csv`: `mean_magU`, `max_magU` (single-cell maximum), `mean_epsilon`,
  `P_eps`, and the ratios `mean_magU_over_tip` / `max_magU_over_tip` (U_tip = 0.408 m/s).
- Tip-normalised slice: `figures/rung2_ambrBladeless1p/slice_y0_tipnorm.png`.
- Sampled planes (VTK) and y+: `system/postFunctions` includes `cases/common/functions` and removes the
  forces objects, since rung 2 has no impellers. They were run on the converged result with:
  ```sh
  openfoam -c 'simpleFoam -postProcess -latestTime -dict system/postFunctions'
  ```
