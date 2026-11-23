### rung4iA_singlePhaseGasOffNumerics: flow pattern vs torque

Source: `cases/rung4iA_singlePhaseGasOffNumerics`; `scripts/post/flowmon.py` (CSV `results/figures/flowmon/rung4iA_singlePhaseGasOffNumerics.csv`). Inflow = downward flow through the r <= D/2 disc 5 mm above each impeller (Fl = Q/(N D^3)); torque = N_p averaged over one revolution around each time. t10/t50/t90: when 10/50/90 % of the change from the first value to the mean of the last 1 s is reached.

Two merging indices are used and never mixed in one table: the **stream-function M** (loops.py, saved fields only) and the **disc-monitor M_disc** = Q_down(32 mm)/Q_down(42 mm) (from the disc monitors, or the same discs evaluated on the saved fields). M_disc reads 0.03-0.14 below M for the same field.

**Table A: stream-function merging index M (saved fields), with flows and torque at the same times**

| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |
|---|---|---|---|---|---|---|---|
| fields | stream-function M | 0.9649 | 0.9523 | -1.3 % | 0.20 | **0.30** | 0.30 |
| fields | inflow above lower (Fl, z = 22 mm) | 0.5008 | 0.5123 | +2.3 % | 0.40 | **0.50** | 0.80 |
| fields | inflow above upper (Fl, z = 52 mm) | 0.4035 | 0.4422 | +9.6 % | 0.10 | **0.30** | 0.50 |
| fields | mid-gap downflow (Fl, z = 32 mm) (change < 1 %: timing not meaningful) | 0.4919 | 0.4955 | +0.7 % | 0.40 | **0.50** | 0.50 |
| fields | N_p lower | 0.8289 | 0.8421 | +1.6 % | 0.10 | **0.40** | 1.10 |
| fields | N_p upper | 0.7765 | 0.8043 | +3.6 % | 0.10 | **0.20** | 1.20 |

**Table B: disc-monitor merging index M_disc, with flows and torque at the same times**

| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |
|---|---|---|---|---|---|---|---|
| monitors | M_disc (change < 1 %: timing not meaningful) | 0.8225 | 0.8208 | -0.2 % | 0.30 | **0.30** | 0.30 |
| monitors | inflow above lower (Fl, z = 22 mm) | 0.5017 | 0.5176 | +3.2 % | 0.30 | **0.50** | 1.10 |
| monitors | inflow above upper (Fl, z = 52 mm) | 0.4068 | 0.4390 | +7.9 % | 0.30 | **0.30** | 0.50 |
| monitors | mid-gap downflow (Fl, z = 32 mm) | 0.4930 | 0.5037 | +2.2 % | 0.50 | **0.50** | 0.70 |
| monitors | N_p lower | 0.8317 | 0.8419 | +1.2 % | 0.30 | **0.50** | 1.30 |
| monitors | N_p upper | 0.7823 | 0.8050 | +2.9 % | 0.30 | **0.30** | 1.30 |
| fields | M_disc (change < 1 %: timing not meaningful) | 0.8182 | 0.8165 | -0.2 % | 0.30 | **0.30** | 0.30 |
| fields | inflow above lower (Fl, z = 22 mm) | 0.5008 | 0.5123 | +2.3 % | 0.40 | **0.50** | 0.80 |
| fields | inflow above upper (Fl, z = 52 mm) | 0.4035 | 0.4422 | +9.6 % | 0.10 | **0.30** | 0.50 |
| fields | mid-gap downflow (Fl, z = 32 mm) (change < 1 %: timing not meaningful) | 0.4919 | 0.4955 | +0.7 % | 0.40 | **0.50** | 0.50 |
| fields | N_p lower | 0.8289 | 0.8421 | +1.6 % | 0.10 | **0.40** | 1.10 |
| fields | N_p upper | 0.7765 | 0.8043 | +3.6 % | 0.10 | **0.20** | 1.20 |

- fields, lower: corr(N_p, inflow) = **+0.81**, slope dN_p/dFl = +0.492 (29 points; N_p range 1.6 %, too small for the correlation to mean much).
  corr(N_p lower, stream-function M) = -0.59.
  corr(N_p lower, M_disc) = +0.04.
- fields, upper: corr(N_p, inflow) = **+0.80**, slope dN_p/dFl = +0.539 (29 points; N_p range 3.8 %).
  corr(N_p upper, stream-function M) = -0.52.
  corr(N_p upper, M_disc) = +0.15.
- monitors, lower: corr(N_p, inflow) = **+0.91**, slope dN_p/dFl = +0.513 (13 points; N_p range 1.3 %, too small for the correlation to mean much).
  corr(N_p lower, M_disc) = +0.16.
- monitors, upper: corr(N_p, inflow) = **+0.74**, slope dN_p/dFl = +0.508 (13 points; N_p range 3.0 %).
  corr(N_p upper, M_disc) = +0.21.

![rung4iA_singlePhaseGasOffNumerics](figures/flowmon/rung4iA_singlePhaseGasOffNumerics.png)

