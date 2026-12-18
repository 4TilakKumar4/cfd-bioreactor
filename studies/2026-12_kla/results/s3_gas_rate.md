# S3: gas-rate predictions at 450 rpm (6 and 20 mL/min)

Generated 2026-12-09 02:16 by `scripts/s3_gas_rate.py` (results/s3_gas_rate.json). Model results against measurements not used in any calibration (a test, not a validation). Measured: Xu et al. (2017) Fig. 1a duplicates at 450 rpm, 2.12 ± 0.16 h⁻¹ (6 mL/min) and 4.60 ± 0.15 h⁻¹ (20 mL/min) (KLA_PLAN_V2.md). Calibration unchanged from S2 / S2b (300 rpm, 10 mL/min; Table 2 2.0 h⁻¹, separately Fig. 1a 2.18 h⁻¹). S2 (fixed d_b) and S2b (break-up, 4 mm cap) on equal footing.

σ_total = √(u² + (0.06 kLa)²) with u the duplicate spread; flag when |median − measured| > 2σ. Monte Carlo 500 draws (S2 seed), trapped-gas uncertainty 11.6 % on a (F 300). kLa_s at 450 rpm: S1 table, log-log interpolated (400 and 500 rpm sweep values). Simulated measurement with each run's own sparge rate, no headspace flow.

## Predictions (y_h(0) = 5 % of air), median [95 %]

| calibration | model | 6 mL/min (meas. 2.12 ± 0.16) | miss | 20 mL/min (meas. 4.60 ± 0.15) | miss | ratio 20/6 (meas. 2.17 ± 0.26) |
|---|---|---|---|---|---|---|
| Table 2 | S2 fixed d_b | 1.67 [1.56–1.79] | -21 %, -2.2σ **FLAG** | 3.65 [3.05–4.32] | -21 %, -3.0σ **FLAG** | 2.19 [1.92–2.45] |
| Table 2 | S2b break-up, cap 4 mm | 1.81 [1.63–2.03] | -15 %, -1.5σ | 4.12 [3.32–5.16] | -10 %, -1.5σ | 2.27 [2.03–2.57] |
| Fig. 1a | S2 fixed d_b | 1.76 [1.63–1.90] | -17 %, -1.8σ | 4.12 [3.43–4.90] | -10 %, -1.5σ | 2.34 [2.08–2.63] |
| Fig. 1a | S2b break-up, cap 4 mm | 1.97 [1.72–2.23] | -7 %, -0.7σ | 4.82 [3.66–6.00] | +5 %, +0.7σ | 2.45 [2.12–2.73] |

## All y_h(0) (Table 2 calibration)

| model | y_h(0) % | 6 mL/min | 20 mL/min | kLa_b / kLa_s at 6 | kLa_b / kLa_s at 20 |
|---|---|---|---|---|---|
| S2 fixed d_b | 0 | 1.67 (-2.2σ) | 3.67 (-3.0σ) | 0.77 / 2.00 | 2.30 / 2.00 |
| S2 fixed d_b | 5 | 1.67 (-2.2σ) | 3.65 (-3.0σ) | 0.75 / 2.00 | 2.27 / 2.00 |
| S2 fixed d_b | 10 | 1.69 (-2.1σ) | 3.67 (-3.0σ) | 0.74 / 2.00 | 2.24 / 2.00 |
| S2b break-up, cap 4 mm | 0 | 1.80 (-1.6σ) | 4.12 (-1.5σ) | 1.07 / 2.00 | 2.84 / 2.00 |
| S2b break-up, cap 4 mm | 5 | 1.81 (-1.5σ) | 4.12 (-1.5σ) | 1.05 / 2.00 | 2.78 / 2.00 |
| S2b break-up, cap 4 mm | 10 | 1.83 (-1.4σ) | 4.13 (-1.5σ) | 1.02 / 2.00 | 2.72 / 2.00 |

## One-way runs (inputs)

| point | case | holdup | a (m²/m³) | kLa_b at 3 mm (h⁻¹) | gas balance | holdup change (last two halves) | α > 1 cells | mean ε (m²/s³) |
|---|---|---|---|---|---|---|---|---|
| 300 rpm, 10 mL/min | `cases/bubble_oneway/segment_m071_300rpm_tube20_1way` | 2.04e-04 | 0.408 | 0.944 | +0.08 % | +0.18 % | 24 | 0.00682 |
| 450 rpm, 6 mL/min | `cases/bubble_oneway/segment_m071_450rpm_tube20_q6_1way` | 1.14e-04 | 0.228 | 0.720 | +0.08 % | +0.04 % | 1 | 0.0225 |
| 450 rpm, 20 mL/min | `cases/bubble_oneway/segment_m071_450rpm_tube20_q20_1way` | 3.65e-04 | 0.73 | 2.164 | +0.08 % | +0.00 % | 26 | 0.0225 |

Single-phase reference at 450 rpm: `cases/twophase_refs/segment_m071_450rpm_tube20`, N_p 1.623, 160013 cells, checks OK.

## S2b bubble sizes (cap 4 mm, nominal C, y_h(0) 5 %)

| calibration | point | volume-mean d_b (mm) | gas-weighted (mm) | Sauter (mm) | gas at the cap | gas < 2 mm |
|---|---|---|---|---|---|---|
| Table 2 | 300/10 | 3.94 | 3.66 | 3.37 | 77 % | 9 % |
| Table 2 | 450/6 | 3.70 | 3.23 | 2.63 | 47 % | 19 % |
| Table 2 | 450/20 | 3.70 | 3.36 | 2.88 | 50 % | 13 % |
| Fig. 1a | 300/10 | 3.80 | 3.38 | 2.84 | 61 % | 15 % |
| Fig. 1a | 450/6 | 3.21 | 2.69 | 1.96 | 31 % | 29 % |
| Fig. 1a | 450/20 | 3.21 | 2.81 | 2.18 | 33 % | 25 % |

Notes: the one-way transport uses a 3 mm rise velocity at every gas rate (as at 10 mL/min); S2 rescales a at fixed holdup, S2b uses the local size only in a. No bubble-size change with gas rate (coalescence) is modelled. Xu's own correlation is not evaluated here: Table 2 gives P/V only at 300, 400 and 500 rpm.
