### rung3t_staircase: flow pattern vs torque

Source: `cases/rung3t_staircase`; `scripts/post/flowmon.py` (CSV `results/figures/flowmon/rung3t_staircase.csv`). Inflow = downward flow through the r <= D/2 disc 5 mm above each impeller (Fl = Q/(N D^3)); torque = N_p averaged over one revolution around each time. t10/t50/t90: when 10/50/90 % of the change from the first value to the mean of the last 1 s is reached.

Two merging indices are used and never mixed in one table: the **stream-function M** (loops.py, saved fields only) and the **disc-monitor M_disc** = Q_down(32 mm)/Q_down(42 mm) (from the disc monitors, or the same discs evaluated on the saved fields). M_disc reads 0.03-0.14 below M for the same field.

**Table A: stream-function merging index M (saved fields), with flows and torque at the same times**

| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |
|---|---|---|---|---|---|---|---|
| fields | stream-function M | 0.9649 | 0.9249 | -4.1 % | 0.30 | **0.60** | 1.90 |
| fields | inflow above lower (Fl, z = 22 mm) | 0.5008 | 0.4911 | -1.9 % | 1.10 | **1.80** | 2.70 |
| fields | inflow above upper (Fl, z = 52 mm) | 0.4035 | 0.4219 | +4.6 % | 0.10 | **0.40** | 0.70 |
| fields | mid-gap downflow (Fl, z = 32 mm) | 0.4919 | 0.4671 | -5.1 % | 0.40 | **0.80** | 2.10 |
| fields | N_p lower (change < 1 %: timing not meaningful) | 0.8299 | 0.8359 | +0.7 % | 0.90 | **1.30** | 2.40 |
| fields | N_p upper (change < 1 %: timing not meaningful) | 0.7748 | 0.7765 | +0.2 % | 0.10 | **0.10** | 0.10 |

**Table B: disc-monitor merging index M_disc, with flows and torque at the same times**

| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |
|---|---|---|---|---|---|---|---|
| monitors | M_disc (change < 1 %: timing not meaningful) | 0.7884 | 0.7881 | -0.0 % | 3.10 | **3.10** | 3.30 |
| monitors | inflow above lower (Fl, z = 22 mm) (change < 1 %: timing not meaningful) | 0.4948 | 0.4943 | -0.1 % | 3.10 | **3.30** | 3.50 |
| monitors | inflow above upper (Fl, z = 52 mm) (change < 1 %: timing not meaningful) | 0.4190 | 0.4190 | -0.0 % | 3.10 | **3.10** | 3.10 |
| monitors | mid-gap downflow (Fl, z = 32 mm) (change < 1 %: timing not meaningful) | 0.4712 | 0.4712 | -0.0 % | 3.10 | **3.10** | 3.10 |
| monitors | N_p lower (change < 1 %: timing not meaningful) | 0.8357 | 0.8359 | +0.0 % | 3.10 | **3.30** | 3.90 |
| monitors | N_p upper (change < 1 %: timing not meaningful) | 0.7769 | 0.7766 | -0.0 % | 3.10 | **3.30** | 4.50 |
| fields | M_disc | 0.8182 | 0.7871 | -3.8 % | 0.50 | **0.80** | 2.20 |
| fields | inflow above lower (Fl, z = 22 mm) | 0.5008 | 0.4911 | -1.9 % | 1.10 | **1.80** | 2.70 |
| fields | inflow above upper (Fl, z = 52 mm) | 0.4035 | 0.4219 | +4.6 % | 0.10 | **0.40** | 0.70 |
| fields | mid-gap downflow (Fl, z = 32 mm) | 0.4919 | 0.4671 | -5.1 % | 0.40 | **0.80** | 2.10 |
| fields | N_p lower (change < 1 %: timing not meaningful) | 0.8299 | 0.8359 | +0.7 % | 0.90 | **1.30** | 2.40 |
| fields | N_p upper (change < 1 %: timing not meaningful) | 0.7748 | 0.7765 | +0.2 % | 0.10 | **0.10** | 0.10 |

- fields, lower: corr(N_p, inflow) = **-0.99**, slope dN_p/dFl = -0.487 (61 points; N_p range 1.0 %, too small for the correlation to mean much).
  corr(N_p lower, stream-function M) = -0.92.
  corr(N_p lower, M_disc) = -0.95.
- fields, upper: corr(N_p, inflow) = **+0.15**, slope dN_p/dFl = +0.029 (61 points; N_p range 0.6 %, too small for the correlation to mean much).
  corr(N_p upper, stream-function M) = +0.02.
  corr(N_p upper, M_disc) = +0.07.
- monitors, lower: corr(N_p, inflow) = **-0.97**, slope dN_p/dFl = -0.480 (15 points; N_p range 0.0 %, too small for the correlation to mean much).
  corr(N_p lower, M_disc) = -0.84.
- monitors, upper: corr(N_p, inflow) = **-0.32**, slope dN_p/dFl = -2.119 (15 points; N_p range 0.0 %, too small for the correlation to mean much).
  corr(N_p upper, M_disc) = +0.75.

![rung3t_staircase](figures/flowmon/rung3t_staircase.png)

