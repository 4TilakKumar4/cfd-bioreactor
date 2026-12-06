### rung4iL_gasOffLaheyKEpsilon: flow pattern vs torque

Source: `cases/rung4iL_gasOffLaheyKEpsilon`; `scripts/post/flowmon.py` (CSV `results/figures/flowmon/rung4iL_gasOffLaheyKEpsilon.csv`). Inflow = downward flow through the r <= D/2 disc 5 mm above each impeller (Fl = Q/(N D^3)); torque = N_p averaged over one revolution around each time. t10/t50/t90: when 10/50/90 % of the change from the first value to the mean of the last 1 s is reached.

Two merging indices are used and never mixed in one table: the **stream-function M** (loops.py, saved fields only) and the **disc-monitor M_disc** = Q_down(32 mm)/Q_down(42 mm) (from the disc monitors, or the same discs evaluated on the saved fields). M_disc reads 0.03-0.14 below M for the same field.

**Table A: stream-function merging index M (saved fields), with flows and torque at the same times**

| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |
|---|---|---|---|---|---|---|---|
| fields | stream-function M (change < 1 %: timing not meaningful) | 0.9649 | 0.9588 | -0.6 % | 0.20 | **0.20** | 0.20 |
| fields | inflow above lower (Fl, z = 22 mm) | 0.5008 | 0.4864 | -2.9 % | 0.10 | **0.20** | 0.30 |
| fields | inflow above upper (Fl, z = 52 mm) | 0.4035 | 0.3888 | -3.6 % | 0.10 | **0.20** | 0.30 |
| fields | mid-gap downflow (Fl, z = 32 mm) (change < 1 %: timing not meaningful) | 0.4919 | 0.4881 | -0.8 % | 0.10 | **0.10** | 0.10 |
| fields | N_p lower | 0.3403 | 0.6834 | +100.8 % | 0.20 | **0.20** | 0.20 |
| fields | N_p upper | 0.3727 | 0.6429 | +72.5 % | 0.20 | **0.20** | 0.20 |

**Table B: disc-monitor merging index M_disc, with flows and torque at the same times**

| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |
|---|---|---|---|---|---|---|---|
| monitors | M_disc | 0.8216 | 0.8121 | -1.2 % | 0.30 | **0.30** | 0.30 |
| monitors | inflow above lower (Fl, z = 22 mm) | 0.4979 | 0.4880 | -2.0 % | 0.30 | **0.30** | 0.30 |
| monitors | inflow above upper (Fl, z = 52 mm) | 0.3938 | 0.3861 | -2.0 % | 0.30 | **0.30** | 0.50 |
| monitors | mid-gap downflow (Fl, z = 32 mm) (change < 1 %: timing not meaningful) | 0.4868 | 0.4878 | +0.2 % | 0.50 | **0.50** | 0.50 |
| monitors | N_p lower | 0.2116 | 0.6334 | +199.4 % | 0.30 | **0.30** | 0.30 |
| monitors | N_p upper | 0.1645 | 0.5837 | +254.7 % | 0.30 | **0.30** | 0.30 |
| fields | M_disc (change < 1 %: timing not meaningful) | 0.8182 | 0.8141 | -0.5 % | 0.20 | **0.20** | 0.20 |
| fields | inflow above lower (Fl, z = 22 mm) | 0.5008 | 0.4864 | -2.9 % | 0.10 | **0.20** | 0.30 |
| fields | inflow above upper (Fl, z = 52 mm) | 0.4035 | 0.3888 | -3.6 % | 0.10 | **0.20** | 0.30 |
| fields | mid-gap downflow (Fl, z = 32 mm) (change < 1 %: timing not meaningful) | 0.4919 | 0.4881 | -0.8 % | 0.10 | **0.10** | 0.10 |
| fields | N_p lower | 0.3403 | 0.6834 | +100.8 % | 0.20 | **0.20** | 0.20 |
| fields | N_p upper | 0.3727 | 0.6429 | +72.5 % | 0.20 | **0.20** | 0.20 |

- fields, lower: corr(N_p, inflow) = **-0.71**, slope dN_p/dFl = -19.571 (11 points; N_p range 266.3 %).
  corr(N_p lower, stream-function M) = -0.46.
  corr(N_p lower, M_disc) = -0.32.
- fields, upper: corr(N_p, inflow) = **-0.79**, slope dN_p/dFl = -23.354 (11 points; N_p range 347.3 %).
  corr(N_p upper, stream-function M) = -0.43.
  corr(N_p upper, M_disc) = -0.30.
- monitors, lower: corr(N_p, inflow) = **-0.94**, slope dN_p/dFl = -37.864 (4 points; N_p range 266.3 %).
  corr(N_p lower, M_disc) = -0.56.
- monitors, upper: corr(N_p, inflow) = **-0.91**, slope dN_p/dFl = -44.216 (4 points; N_p range 344.0 %).
  corr(N_p upper, M_disc) = -0.54.

![rung4iL_gasOffLaheyKEpsilon](figures/flowmon/rung4iL_gasOffLaheyKEpsilon.png)

