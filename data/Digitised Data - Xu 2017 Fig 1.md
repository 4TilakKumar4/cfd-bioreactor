---
title: "Digitised data: Xu et al. (2017), Fig. 1a to 1c"
tags:
  - data
  - xu2017
  - kLa
project: "[[CFD Bioprocess Control]]"
related:
  - "[[Final Plan - Reproducing Xu 2017 kLa with Headspace (Dec 2026)]]"
created: 2026-12-05
---

# Digitised data: Xu et al. (2017), Fig. 1a to 1c

Source: Xu, P. et al. (2017). *Biotechnol. Prog.* 33:478–489, Fig. 1 (page 481) [^xu]. All kLa in h⁻¹; water, 200 mL, 37 °C, pumping down unless stated.

## Method

Page rendered at 400 dpi; axis frames located from the plot borders (panel a: 0 to 700 rpm, 0 to 16 h⁻¹; panels b and c: 0 to 600 rpm, 0 to 4.0 and 0 to 2.5 h⁻¹). Filled markers located by removing the thinner lines (morphological opening) and taking blob centroids; triangle centroids corrected by +h/6 to the marker's centre; overlapping or hollow markers read from zoomed, scaled images. Readings were checked by overlaying them on the original figure (`check_fig1a.png`, `check_fig1b.png`, `check_fig1c.png`). The `reading_unc_h` column gives my estimated reading uncertainty (about ±0.03 for isolated markers, up to ±0.1 to ±0.15 for hidden ones).

## Fig. 1b: headspace only vs sparger only (for S1)

| Gas path, flow | 150 rpm | 350 rpm | 500 rpm |
|---|---|---|---|
| Headspace 2.5 mL/min | 0.64 | 0.80 | 0.87 |
| Headspace 5 mL/min | 0.81 | 0.96 | 1.30 |
| Headspace 10 mL/min | 0.91 | 1.46 | 1.78 |
| Sparger 2.5 mL/min | 0.70 | 0.87 | 1.08 |
| Sparger 5 mL/min | 1.04 | 1.48 | 2.03 |
| Sparger 10 mL/min | 1.56 | 2.33 | 3.78 |

Files: `xu2017_fig1b.csv` (headspace only, in the columns `fit_s1.py` expects: rpm, q_hs_mL_min, kla_h, plus reading_unc_h) and `xu2017_fig1b_all.csv` (both paths).

## Fig. 1a: sparge rate × agitation (for S3 and S4)

Six sparge rates (1.25 to 50 mL/min) at 150 to 650 rpm in 50 rpm steps: `xu2017_fig1a.csv`. The 1.25 and 2.5 mL/min series (open markers under lines) are approximate (±0.1); 10 mL/min at 250 rpm is interpolated (hidden marker).

## Fig. 1c: pumping direction, 5 mL/min

| | 150 | 350 | 500 |
|---|---|---|---|
| Down, sparger | 1.09 | 1.69 | 2.17 |
| Up, sparger | 1.24 | 1.51 | 1.67 |
| Down, headspace | 0.75 | 1.05 | 1.24 |
| Up, headspace | 1.00 | 1.35 | 1.50 |

File: `xu2017_fig1c.csv`.

## Consistency checks

- **Fig. 1a vs Table 2 (10 mL/min):** Fig. 1a gives 2.18 / 2.66 / 3.81 at 300 / 400 / 500 rpm; Table 2 gives 2.0 / 2.4 / 3.7. Differences of 3 to 10 %, within the 10 % reproducibility Xu report. **Use Table 2 as the primary target** and the Fig. 1a values as a second set.
- **Fig. 1a vs the text (450 rpm):** 20 mL/min reads 4.49 against the text's 4.60 ± 0.15.
- **Same condition in two panels:** headspace 5 mL/min (down) reads 0.81 / 0.96 / 1.30 in Fig. 1b and 0.75 / 1.05 / 1.24 in Fig. 1c; sparger 5 mL/min reads 1.04 / 1.48 / 2.03 (1b) and 1.09 / 1.69 / 2.17 (1c). The spread (up to 0.2 h⁻¹) shows the experimental scatter between runs, which the calibration should treat as data uncertainty.

## Suggested S1 calibration point

Headspace 10 mL/min at 350 rpm (1.46 h⁻¹): an isolated, well-resolved marker in the middle of the range. Predict the other eight headspace points.

[^xu]: Xu, P. et al. (2017). Characterization of TAP Ambr 250 disposable bioreactors, as a reliable scale-down model for biologics process development. *Biotechnol. Prog.* 33:478–489. https://doi.org/10.1002/btpr.2417
