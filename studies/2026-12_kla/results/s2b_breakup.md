# S2b: turbulence-dependent bubble size (break-up scaling) on the one-way fields

Generated 2026-12-08T11:17 by `scripts/s2b_breakup.py` (`results/s2b_breakup.json`). No new runs. Model results compared with Xu et al. (2017): one point is fitted (C at 300 rpm), the others are predictions (a test, not a validation).

**Framing (user 2026-12-07):** S2 (fixed bubble size, the baseline) and S2b (break-up model, 4 mm cap) are reported on equal footing; the 3 mm cap is a sensitivity note only (a third of its draws cannot match the 300 rpm calibration point). Xu et al.'s own correlation is given as a third comparison. Neither model brings 500 rpm within 2 σ of Table 2; S2b narrows the miss.

## Set-up

- Local bubble size d_b = min(C · ε^-0.4, d_cap) (Hinze-type break-up scaling; ε = local liquid dissipation from the single-phase reference at each speed, m²/s³). Cap = detachment size, **4 mm (main)** and 3 mm (sensitivity). a = 6α/d_b cell by cell; k_L as S2 (Higbie / Kolmogorov, local ε).
- α from the one-way runs (`cases/bubble_oneway/segment_m071_<rpm>rpm_tube20_1way`, mean of the last 1 s), unchanged. **Assumption:** the holdup is roughly independent of bubble size for 2–5 mm bubbles in water (near-constant rise velocity), so α is kept while d_b varies. Below about 2 mm this weakens (slower rise, higher holdup); the share of gas in such cells is given below.
- C calibrated at 300 rpm against Table 2 (2.0 h⁻¹) and, separately, Fig. 1a (2.18 h⁻¹), through the same simulated measurement as S2 (10 mL/min, no headspace flow, DO to 90 %, fit 20–80 %, y_h(0) = 0 / 5 / 10 %); surface part as S2 (c_s from S1, refitted per draw).
- Monte Carlo as S2: 500 draws, seed 20261207, same draws as S2 (S2's fixed-d_b predictions reproduced here to 4.4e-16 h⁻¹); trapped-gas uncertainty on a 11.6 % as S2. Draws where no C can reach the needed kLa_b (the all-capped value is already too high) are dropped and counted; they are the draws with a low 300 rpm value, so dropping them biases C low and the predictions high (mostly the 3 mm cap). Flag: |median − measured| > 2 σ_total.

## Side by side: S2, S2b and Xu's correlation

**Table 2, y_h(0) = 5 % of air** (median [95 %], miss in σ_total; Xu's correlation: miss in % and σ_total):

| rpm | measured | S2 fixed d_b (2.86 mm) | S2b break-up, cap 4 mm (C 0.000798) | Xu correlation, 0.31 (P/V)^0.25 G_g^0.61 |
|---|---|---|---|---|
| 300 | 2.00 | 2.00 [1.76–2.23] (fit) | 2.01 [1.80–2.24] (fit) | 2.12, +6 %, +1.0 σ |
| 400 | 2.40 | 2.25 [1.99–2.51], -1.0 σ | 2.42 [2.09–2.84], +0.1 σ | 2.63, +10 %, +1.6 σ |
| 500 | 3.70 | 2.44 [2.17–2.72], -5.6 σ **FLAG** | 2.78 [2.33–3.35], -4.1 σ **FLAG** | 3.11, -16 %, -2.6 σ |

**Fig. 1a, y_h(0) = 5 % of air** (median [95 %], miss in σ_total; Xu's correlation: miss in % and σ_total):

| rpm | measured | S2 fixed d_b (2.22 mm) | S2b break-up, cap 4 mm (C 0.000548) | Xu correlation, 0.31 (P/V)^0.25 G_g^0.61 |
|---|---|---|---|---|
| 300 | 2.18 | 2.18 [1.90–2.45] (fit) | 2.18 [1.91–2.45] (fit) | 2.12, -3 %, -0.4 σ |
| 400 | 2.66 | 2.43 [2.13–2.76], -1.3 σ | 2.70 [2.25–3.18], +0.2 σ | 2.63, -1 %, -0.2 σ |
| 500 | 3.81 | 2.63 [2.31–2.96], -5.0 σ **FLAG** | 3.15 [2.52–3.81], -2.8 σ **FLAG** | 3.11, -18 %, -3.0 σ |

Xu's correlation (Xu et al. 2017, Fig. 1d; P/V from their Table 2; values 2.12 / 2.63 / 3.11 h⁻¹ as given by the user, not recomputed here) also under-predicts 500 rpm (−16 % against Table 2), consistent with the scatter about the fit in Xu's Fig. 1d: a single power law in P/V and G_g does not follow the rise from 400 to 500 rpm either.

## Table 2: details per y_h(0)

**y_h(0) = 0 % of air**

| model | fitted parameter | rpm | measured | predicted median [95 %] | miss / σ | kLa_b | kLa_s | bubble share | flag |
|---|---|---|---|---|---|---|---|---|---|
| S2 fixed d_b | d_b 2.82 mm | 300 | 2.00 (fit) | 2.00 [1.75–2.24] | - | 1.00 | 1.49 | 40 % |  |
| S2 fixed d_b |  | 400 | 2.40 | 2.24 [1.99–2.49] | -1.1 | 1.16 | 1.83 | 39 % |  |
| S2 fixed d_b |  | 500 | 3.70 | 2.43 [2.18–2.67] | -5.7 | 1.27 | 2.17 | 37 % | **FLAG** |
| S2b break-up, cap 4 mm | C 0.000778 (95 % 0.000444–0.00152; 459/500 draws) | 300 | 2.00 (fit) | 2.01 [1.82–2.24] | - | 1.00 | 1.49 | 40 % |  |
| S2b break-up, cap 4 mm |  | 400 | 2.40 | 2.41 [2.12–2.79] | +0.1 | 1.41 | 1.83 | 43 % |  |
| S2b break-up, cap 4 mm |  | 500 | 3.70 | 2.76 [2.37–3.27] | -4.2 | 1.83 | 2.17 | 46 % | **FLAG** |

**y_h(0) = 5 % of air**

| model | fitted parameter | rpm | measured | predicted median [95 %] | miss / σ | kLa_b | kLa_s | bubble share | flag |
|---|---|---|---|---|---|---|---|---|---|
| S2 fixed d_b | d_b 2.86 mm | 300 | 2.00 (fit) | 2.00 [1.76–2.23] | - | 0.99 | 1.49 | 40 % |  |
| S2 fixed d_b |  | 400 | 2.40 | 2.25 [1.99–2.51] | -1.0 | 1.14 | 1.83 | 38 % |  |
| S2 fixed d_b |  | 500 | 3.70 | 2.44 [2.17–2.72] | -5.6 | 1.25 | 2.17 | 37 % | **FLAG** |
| S2b break-up, cap 4 mm | C 0.000798 (95 % 0.00045–0.00169; 465/500 draws) | 300 | 2.00 (fit) | 2.01 [1.80–2.24] | - | 0.99 | 1.49 | 40 % |  |
| S2b break-up, cap 4 mm |  | 400 | 2.40 | 2.42 [2.09–2.84] | +0.1 | 1.38 | 1.83 | 43 % |  |
| S2b break-up, cap 4 mm |  | 500 | 3.70 | 2.78 [2.33–3.35] | -4.1 | 1.79 | 2.17 | 45 % | **FLAG** |

**y_h(0) = 10 % of air**

| model | fitted parameter | rpm | measured | predicted median [95 %] | miss / σ | kLa_b | kLa_s | bubble share | flag |
|---|---|---|---|---|---|---|---|---|---|
| S2 fixed d_b | d_b 2.90 mm | 300 | 2.00 (fit) | 2.01 [1.78–2.23] | - | 0.98 | 1.49 | 40 % |  |
| S2 fixed d_b |  | 400 | 2.40 | 2.26 [2.03–2.52] | -0.9 | 1.12 | 1.83 | 38 % |  |
| S2 fixed d_b |  | 500 | 3.70 | 2.45 [2.22–2.73] | -5.6 | 1.23 | 2.17 | 36 % | **FLAG** |
| S2b break-up, cap 4 mm | C 0.000819 (95 % 0.00045–0.00157; 474/500 draws) | 300 | 2.00 (fit) | 2.01 [1.81–2.24] | - | 0.98 | 1.49 | 40 % |  |
| S2b break-up, cap 4 mm |  | 400 | 2.40 | 2.42 [2.12–2.87] | +0.2 | 1.35 | 1.83 | 42 % |  |
| S2b break-up, cap 4 mm |  | 500 | 3.70 | 2.79 [2.37–3.37] | -4.1 | 1.75 | 2.17 | 45 % | **FLAG** |

**Bubble size at the nominal C** (Table 2, y_h(0) = 5 %; S2 fixed d_b = 2.86 mm at every speed):

| model | rpm | d_b volume-mean (mm) | d_b gas-weighted (mm) | Sauter, gas-weighted (mm) | smallest (mm) | volume at cap | gas at cap | gas in d_b < 2 mm |
|---|---|---|---|---|---|---|---|---|
| S2b break-up, cap 4 mm | 300 | 3.94 | 3.66 | 3.37 | 0.34 | 94 % | 77 % | 9 % |
| S2b break-up, cap 4 mm | 400 | 3.82 | 3.42 | 2.94 | 0.27 | 80 % | 64 % | 14 % |
| S2b break-up, cap 4 mm | 500 | 3.55 | 3.13 | 2.54 | 0.23 | 57 % | 42 % | 19 % |

## Fig. 1a: details per y_h(0)

**y_h(0) = 0 % of air**

| model | fitted parameter | rpm | measured | predicted median [95 %] | miss / σ | kLa_b | kLa_s | bubble share | flag |
|---|---|---|---|---|---|---|---|---|---|
| S2 fixed d_b | d_b 2.19 mm | 300 | 2.18 (fit) | 2.18 [1.89–2.46] | - | 1.29 | 1.49 | 46 % |  |
| S2 fixed d_b |  | 400 | 2.66 | 2.43 [2.13–2.73] | -1.4 | 1.49 | 1.83 | 45 % |  |
| S2 fixed d_b |  | 500 | 3.81 | 2.62 [2.33–2.91] | -5.0 | 1.63 | 2.17 | 43 % | **FLAG** |
| S2b break-up, cap 4 mm | C 0.000537 (95 % 0.000355–0.00113; 495/500 draws) | 300 | 2.18 (fit) | 2.18 [1.91–2.46] | - | 1.29 | 1.49 | 46 % |  |
| S2b break-up, cap 4 mm |  | 400 | 2.66 | 2.68 [2.23–3.11] | +0.1 | 1.93 | 1.83 | 51 % |  |
| S2b break-up, cap 4 mm |  | 500 | 3.81 | 3.13 [2.49–3.71] | -2.9 | 2.58 | 2.17 | 54 % | **FLAG** |

**y_h(0) = 5 % of air**

| model | fitted parameter | rpm | measured | predicted median [95 %] | miss / σ | kLa_b | kLa_s | bubble share | flag |
|---|---|---|---|---|---|---|---|---|---|
| S2 fixed d_b | d_b 2.22 mm | 300 | 2.18 (fit) | 2.18 [1.90–2.45] | - | 1.27 | 1.49 | 46 % |  |
| S2 fixed d_b |  | 400 | 2.66 | 2.43 [2.13–2.76] | -1.3 | 1.47 | 1.83 | 44 % |  |
| S2 fixed d_b |  | 500 | 3.81 | 2.63 [2.31–2.96] | -5.0 | 1.61 | 2.17 | 43 % | **FLAG** |
| S2b break-up, cap 4 mm | C 0.000548 (95 % 0.000354–0.0011; 497/500 draws) | 300 | 2.18 (fit) | 2.18 [1.91–2.45] | - | 1.27 | 1.49 | 46 % |  |
| S2b break-up, cap 4 mm |  | 400 | 2.66 | 2.70 [2.25–3.18] | +0.2 | 1.89 | 1.83 | 51 % |  |
| S2b break-up, cap 4 mm |  | 500 | 3.81 | 3.15 [2.52–3.81] | -2.8 | 2.53 | 2.17 | 54 % | **FLAG** |

**y_h(0) = 10 % of air**

| model | fitted parameter | rpm | measured | predicted median [95 %] | miss / σ | kLa_b | kLa_s | bubble share | flag |
|---|---|---|---|---|---|---|---|---|---|
| S2 fixed d_b | d_b 2.26 mm | 300 | 2.18 (fit) | 2.19 [1.93–2.45] | - | 1.25 | 1.49 | 46 % |  |
| S2 fixed d_b |  | 400 | 2.66 | 2.45 [2.17–2.76] | -1.2 | 1.44 | 1.83 | 44 % |  |
| S2 fixed d_b |  | 500 | 3.81 | 2.65 [2.37–2.98] | -4.9 | 1.58 | 2.17 | 42 % | **FLAG** |
| S2b break-up, cap 4 mm | C 0.00056 (95 % 0.000358–0.000968; 498/500 draws) | 300 | 2.18 (fit) | 2.19 [1.94–2.45] | - | 1.25 | 1.49 | 46 % |  |
| S2b break-up, cap 4 mm |  | 400 | 2.66 | 2.71 [2.31–3.21] | +0.3 | 1.86 | 1.83 | 50 % |  |
| S2b break-up, cap 4 mm |  | 500 | 3.81 | 3.18 [2.60–3.83] | -2.7 | 2.47 | 2.17 | 53 % | **FLAG** |

**Bubble size at the nominal C** (Fig. 1a, y_h(0) = 5 %; S2 fixed d_b = 2.22 mm at every speed):

| model | rpm | d_b volume-mean (mm) | d_b gas-weighted (mm) | Sauter, gas-weighted (mm) | smallest (mm) | volume at cap | gas at cap | gas in d_b < 2 mm |
|---|---|---|---|---|---|---|---|---|
| S2b break-up, cap 4 mm | 300 | 3.80 | 3.38 | 2.84 | 0.23 | 78 % | 61 % | 15 % |
| S2b break-up, cap 4 mm | 400 | 3.41 | 2.94 | 2.27 | 0.18 | 50 % | 36 % | 24 % |
| S2b break-up, cap 4 mm | 500 | 3.01 | 2.57 | 1.88 | 0.16 | 37 % | 28 % | 31 % |

**Sensitivity: 3 mm cap.** Table 2: 400 rpm 2.41 (+0.1 σ), 500 rpm 2.71 (-4.4 σ), 333/500 draws fitted; Fig. 1a: 400 rpm 2.64 (-0.1 σ), 500 rpm 3.05 (-3.2 σ), 468/500 draws fitted (y_h(0) 5 %). Not used further: a third of its Table 2 draws cannot match the 300 rpm calibration point (even all-capped bubbles give too much kLa_b), and dropping them biases its predictions high.

## Bubble / surface split: data-implied (Fig. 1b) vs the models

Data: bubble part ≈ sparger only (10 mL/min, no headspace flow) − headspace only (10 mL/min, no sparging), Fig. 1b (`data/xu2017_fig1b_all.csv`). **Additivity approximation:** it assumes the surface transfer is the same in both experiments, although the headspace composition differs (flushed with air vs fed only by the bubbles' outflow), and that the two paths add. σ = √(σ_sparger² + σ_headspace²), each σ_total as S2.

Models: the same estimator applied to each model (simulated sparger-only measurement minus simulated headspace-only measurement with the S1 surface model), Table 2 calibration, y_h(0) 5 %. 350 rpm: kLa_b interpolated log-linearly between the 300 and 400 rpm one-way runs; 150 rpm is below the one-way runs (data only).

Model cells: estimate (simulated sparger only / headspace only; true kLa_b).

| rpm | sparger only | headspace only | data bubble part ± σ | data bubble share | S2 estimate | S2b estimate | S2 vs data | S2b vs data |
|---|---|---|---|---|---|---|---|---|
| 150 | 1.56 | 0.91 | 0.65 ± 0.12 | 42 % | - | - | - | - |
| 350 | 2.33 | 1.46 | 0.87 ± 0.17 | 37 % | 0.67 (2.13 / 1.46; 1.06) | 0.73 (2.19 / 1.46; 1.17) | -1.2 σ | -0.8 σ |
| 500 | 3.78 | 1.78 | 2.00 ± 0.25 | 53 % | 0.67 (2.44 / 1.77; 1.25) | 0.96 (2.72 / 1.77; 1.79) | -5.2 σ | -4.1 σ |

Data rise of the bubble part from 350 to 500 rpm: +130 % (headspace only +22 %, sparger only +62 %); S2 +1 %, S2b +31 % (estimates). The models' simulated headspace-only values match Fig. 1b (surface part: S1 calibrated at 350 rpm, predicted at 500 rpm 1.77 vs 1.78), so under additivity the 500 rpm shortfall lies in the bubble part.

## Two-phase F 500: holdup ratio 500/300, F vs one-way (headline check)

**Hypothesis tested:** at higher speed the impellers capture and recirculate bubbles, raising the holdup more (or lowering it less) than the one-way model, which has a fixed slip and no momentum coupling, can show. If F's holdup ratio 500/300 is clearly above the one-way ratio, the one-way model under-predicts the speed trend of the bubble part, for S2 and S2b alike (both use the one-way α).

F 500 (500 rpm two-phase): not usable: acceptance rule (user 2026-12-08) failed: (a) free-gas holdup +4.5 % between the last two 0.25 s windows (limit 2 %); (b) trapped cells only 29 % of the continuing build-up over the last 0.5 s (limit 80 %); stopped at t = 1.92 s (writeNow). results/f500_acceptance_check.md

## Notes

- The exponent −0.4 is the Hinze scaling for break-up in isotropic turbulence (d_max ∝ (σ/ρ)^0.6 ε^−0.4); C lumps surface tension, density and the ratio of mean to maximum size, and is fitted. The cap stands for the detachment size at the sparge outlet in low-ε regions.
- ε is the single-phase RANS dissipation on mesh 0.71, which reads N_p about 10 % low (results/meshstudy4_report.md); an overall scale error in ε is absorbed by C, a spatial one is not.
- Bubble and surface parts are the nominal values that enter the simulated measurement; their sum is the 'true' kLa, the measurement reads lower because the headspace starts low in oxygen (S2).
- Model results vs digitised and tabulated measurements; nothing here is validated.
