# S4: the exponent check, kLa = K (P/V)^a G_g^b (user 2026-12-09)

Generated 2026-12-09T09:36 by `scripts/s4_exponents.py` (`results/s4_exponents.json`). No new runs; model predictions from `results/s2b_breakup.json` (300 / 400 / 500 rpm, 10 mL/min; it reproduces S2's values) and `results/s3_gas_rate.json` (450 rpm, 6 and 20 mL/min), y_h(0) = 5 % of air unless stated. Compared with Xu et al. (2017, Fig. 1d): **a = 0.25, b = 0.61** (their fit over their whole data set). Model results; the measured values at the 300 rpm calibration point were used to fit each model, the others were not.

## Inputs

P/V = ungassed single-phase shaft power of the reference flow each one-way run was built on (`results/twophase_refs.json`, P_shaft = 2πN·M from the impeller torques, mesh 0.71, moved sparge outlet) over V_L = 200 mL. G_g = sparge rate (mL/min; vvm = Q / 200 mL); units change only K.

| rpm | N_p (single phase) | P/V (W/m³) |
|---|---|---|
| 300 | 1.697 | 13.0 |
| 400 | 1.641 | 29.8 |
| 450 | 1.623 | 42.0 |
| 500 | 1.609 | 57.1 |

Design: speed varies at 10 mL/min (300 / 400 / 500 rpm) and gas rate at 450 rpm (6 / 20 mL/min), 5 points, 3 parameters (2 degrees of freedom). So b is set almost entirely by the 450 rpm pair (b ≈ ln(kLa₂₀/kLa₆) / ln(20/6)) and a mostly by the speed series; both are given separately as a check. Gassed power is not used (F 300 gives gassed N_p only at 300 rpm; F 500 not usable), so a is the exponent on ungassed P/V.

## Result (y_h(0) = 5 %)

| calibration | model | **a** (Xu 0.25) | **b** (Xu 0.61) | a, nominal fit | b, nominal fit | a, 95 % (indep. bootstrap) | b, 95 % (indep. bootstrap) | a, speed series only | b, 450 pair only | rms residual |
|---|---|---|---|---|---|---|---|---|---|---|
| Table 2 | S2 fixed d_b | **0.132** | **0.646** | 0.134 | 0.652 | 0.03–0.23 | 0.49–0.81 | 0.134 | 0.646 | 0.3 % |
| Table 2 | S2b break-up, cap 4 mm | **0.214** | **0.682** | 0.206 | 0.675 | 0.09–0.32 | 0.47–0.90 | 0.220 | 0.684 | 0.6 % |
| Fig. 1a | S2 fixed d_b | **0.127** | **0.707** | 0.128 | 0.712 | 0.02–0.24 | 0.54–0.87 | 0.128 | 0.707 | 0.2 % |
| Fig. 1a | S2b break-up, cap 4 mm | **0.244** | **0.739** | 0.243 | 0.745 | 0.11–0.38 | 0.51–0.98 | 0.250 | 0.741 | 0.7 % |
| measured | Xu Fig. 1a (same 5 conditions) | **0.334** | **0.631** | – | – | – | – | 0.371 | 0.643 | 6.1 % |
| measured | Xu Table 2 (speed series only) | – | – | – | – | – | – | 0.407 | – | – |

Sensitivity to the initial headspace oxygen y_h(0) (median fit):

| calibration | model | a (0 %) | a (5 %) | a (10 %) | b (0 %) | b (5 %) | b (10 %) |
|---|---|---|---|---|---|---|---|
| Table 2 | S2 fixed d_b | 0.131 | 0.132 | 0.134 | 0.655 | 0.646 | 0.644 |
| Table 2 | S2b break-up, cap 4 mm | 0.210 | 0.214 | 0.217 | 0.688 | 0.682 | 0.675 |
| Fig. 1a | S2 fixed d_b | 0.124 | 0.127 | 0.128 | 0.717 | 0.707 | 0.703 |
| Fig. 1a | S2b break-up, cap 4 mm | 0.241 | 0.244 | 0.248 | 0.757 | 0.739 | 0.735 |

Residuals of the median fit, y_h(0) = 5 % (model value / fitted − 1):

| calibration | model | 300/10 | 400/10 | 500/10 | 450/6 | 450/20 |
|---|---|---|---|---|---|---|
| Table 2 | S2 fixed d_b | -0.1 % | +0.6 % | +0.1 % | -0.3 % | -0.2 % |
| Table 2 | S2b break-up, cap 4 mm | +0.1 % | +0.6 % | +0.8 % | -0.8 % | -0.6 % |
| Fig. 1a | S2 fixed d_b | -0.1 % | +0.5 % | -0.0 % | -0.2 % | -0.1 % |
| Fig. 1a | S2b break-up, cap 4 mm | -0.1 % | +0.9 % | +0.7 % | -0.9 % | -0.6 % |
| measured | Xu Fig. 1a | +3.9 % | -3.9 % | +10.8 % | -5.7 % | -4.2 % |

## Reading

- **b (gas rate): 0.65–0.74 from the models vs Xu's 0.61** (0.64 from the measured 450 rpm pair alone). All four are close to both and inside their bootstrap intervals. The bubble part scales with α, which is nearly proportional to Q in the one-way runs (holdup 6 → 20 mL/min ×3.20 for Q ×3.33), and the surface part does not depend on Q, so the blend gives b below 1. The models sit 0.03–0.13 above Xu's b, because they put a little more of kLa in (their 20/6 ratios, 2.19–2.45 in results/s3_gas_rate.md, are above the measured 2.17).
- **a (power): S2 0.13, S2b 0.21–0.24, vs Xu's 0.25.** S2b is close to Xu's exponent; S2 is about half of it (Xu's 0.25 lies at the top of S2's bootstrap ranges, 0.23 and 0.24, inside S2b's). Against the measured values at these same 5 conditions the picture is less kind: a = 0.33 (Fig. 1a, 5 points) and 0.41 (Table 2, speed series), so every model rises too slowly with P/V here, and Xu's own 0.25 does too (it under-predicts 500 rpm by 16 %, results/s2b_breakup.md). In S2 the rise comes only from k_L ∝ ε^¼ and from the surface part, because the one-way holdup falls from 300 to 500 rpm (results/f500_lower_bound.md: one-way 500/300 0.91, F ≥ 1.07). S2b adds smaller bubbles at higher ε. Neither has more gas at higher speed, which F 500 suggests is missing.
- Each model's 5 points follow a single power law closely (rms residual ≤ 0.7 %). The measured 5 points do not (rms 6.1 %, +11 % at 500 rpm): the steep rise from 400 to 500 rpm, also visible as scatter about Xu's Fig. 1d fit, is not in the models.
- The bootstrap intervals treat the points as independent, so they are wider than the real ones (the errors are shared through the calibration draw and mostly move K). The fit to the nominal values gives the same a and b to ±0.01.

## Notes

- Xu's exponents come from their full data set (several speeds, gas rates and fills); this check uses the 5 conditions computed here, so it tests the trends, not the regression itself.
- 450 rpm uses the moved-outlet single-phase reference at 450 rpm (N_p 1.623, results/s3_gas_rate.md); the other speeds use their own references, all mesh 0.71.
