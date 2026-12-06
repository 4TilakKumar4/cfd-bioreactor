# Local mixing-time map from the saved tracer fields (24/54 and 17/47 mm AMI runs)

> Impeller heights 17/47 mm are a **sensitivity test**, not a geometry estimate; 24/54 mm results are conditional on those heights. Model results only (nothing compared with measured data); 4.4 s is the reference value. PROVISIONAL.

Generated 2026-12-03 23:18 by `scripts/mixmap.py` from the saved fields (no new runs).

**Method.** Deviation d = C/C∞ − 1 (C∞ the conserved volume mean); mixed = |d| ≤ 5 %. θ95 = the last saved time with |d| > 5 %, moved to the interpolated crossing with the next save. r–z map: volume-weighted azimuthal means in 2 mm × 2 mm bins (a bin's θ95 is a lower bound for its cells, because the azimuthal mean hides azimuthal non-uniformity). Region θ95: the last time the region's volume-weighted RMS of d exceeds 5 % (equal to the CoV criterion for the whole volume). **Time resolution is the save interval**: 1.0 s at 24/54 mm, 0.5 s at 17/47 mm; the whole-volume value from the saves is shown beside the time-resolved value (ami.json) as a check.

## Summary

| quantity | 24/54 mm Sc_t 0.7 | 24/54 mm Sc_t 0.9 | 17/47 mm Sc_t 0.7 | 17/47 mm Sc_t 0.9 |
|---|---|---|---|---|
| saves after injection (interval) | 11 (1.0 s), to 10.0 s | 11 (1.0 s), to 10.0 s | 23 (0.5 s), to 10.8 s | 23 (0.5 s), to 10.8 s |
| θ95 whole volume, time-resolved (ami.json) | 8.57 s | 8.94 s | 8.48 s | 8.82 s |
| θ95 whole volume, from the saves | 8.59 s | 8.94 s | 8.48 s | 8.82 s |
| θ95 layer above the upper impeller | 8.95 s | 9.30 s | 9.02 s | 9.52 s |
| θ95 rest (below the top of the upper blades) | 8.05 s | 8.58 s | 7.42 s | 7.39 s |
| layer: z from / share of volume | 57.25 mm / 34 % | 57.25 mm / 34 % | 50.25 mm / 42 % | 50.25 mm / 42 % |
| **volume mixed from 4.4 s on** (cell θ95 ≤ 4.4 s) | 1 % | 1 % | 0 % | 0 % |
| volume within ±5 % at 4.4 s (instantaneous) | 8 % | 6 % | 4 % | 3 % |
| cell θ95 reached by 50 / 90 / 99 % of the volume | 7.3 / 9.3 / > end s | 7.4 / 9.6 / > end s | 7.2 / 9.4 / 10.7 s | 7.2 / 10.0 / > end s |
| volume not mixed at the last save | 2.8 % | 4.5 % | 0.8 % | 3.4 % |

![r–z map](figures/mixmap/mixmap_rz.png)

Per-bin values: `results/figures/mixmap/mixmap_z<heights>_<C>.csv` (r, z bin centres in mm, θ95 in s; empty = not mixed by the last save).
