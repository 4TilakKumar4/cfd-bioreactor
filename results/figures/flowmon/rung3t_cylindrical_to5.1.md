### rung3t_cylindrical_to5.1: flow pattern vs torque

Source: `cases/rung3t_cylindrical`; `scripts/post/flowmon.py` (CSV `results/figures/flowmon/rung3t_cylindrical_to5.1.csv`). Inflow = downward flow through the r <= D/2 disc 5 mm above each impeller (Fl = Q/(N D^3)); torque = N_p averaged over one revolution around each time. t10/t50/t90: when 10/50/90 % of the change from the first value to the mean of the last 1 s is reached.

Two merging indices are used and never mixed in one table: the **stream-function M** (loops.py, saved fields only) and the **disc-monitor M_disc** = Q_down(32 mm)/Q_down(42 mm) (from the disc monitors, or the same discs evaluated on the saved fields). M_disc reads 0.03-0.14 below M for the same field.

**Table A: stream-function merging index M (saved fields), with flows and torque at the same times**

| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |
|---|---|---|---|---|---|---|---|
| fields | stream-function M (change < 1 %: timing not meaningful) | 0.9820 | 0.9821 | +0.0 % | 0.10 | **0.10** | 0.10 |
| fields | inflow above lower (Fl, z = 22 mm) (change < 1 %: timing not meaningful) | 0.5767 | 0.5793 | +0.4 % | 0.10 | **0.60** | 1.90 |
| fields | inflow above upper (Fl, z = 52 mm) (change < 1 %: timing not meaningful) | 0.3471 | 0.3487 | +0.5 % | 0.10 | **0.20** | 1.50 |
| fields | mid-gap downflow (Fl, z = 32 mm) (change < 1 %: timing not meaningful) | 0.5978 | 0.6005 | +0.5 % | 0.30 | **0.40** | 0.40 |
| fields | N_p lower (change < 1 %: timing not meaningful) | 0.7835 | 0.7795 | -0.5 % | 0.10 | **0.20** | 1.80 |
| fields | N_p upper (change < 1 %: timing not meaningful) | 0.8028 | 0.8064 | +0.5 % | 0.30 | **0.60** | 0.90 |

**Table B: disc-monitor merging index M_disc, with flows and torque at the same times**

| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |
|---|---|---|---|---|---|---|---|
| fields | M_disc (change < 1 %: timing not meaningful) | 0.9406 | 0.9384 | -0.2 % | 0.10 | **0.10** | 0.10 |
| fields | inflow above lower (Fl, z = 22 mm) (change < 1 %: timing not meaningful) | 0.5767 | 0.5793 | +0.4 % | 0.10 | **0.60** | 1.90 |
| fields | inflow above upper (Fl, z = 52 mm) (change < 1 %: timing not meaningful) | 0.3471 | 0.3487 | +0.5 % | 0.10 | **0.20** | 1.50 |
| fields | mid-gap downflow (Fl, z = 32 mm) (change < 1 %: timing not meaningful) | 0.5978 | 0.6005 | +0.5 % | 0.30 | **0.40** | 0.40 |
| fields | N_p lower (change < 1 %: timing not meaningful) | 0.7835 | 0.7795 | -0.5 % | 0.10 | **0.20** | 1.80 |
| fields | N_p upper (change < 1 %: timing not meaningful) | 0.8028 | 0.8064 | +0.5 % | 0.30 | **0.60** | 0.90 |

- fields, lower: corr(N_p, inflow) = **-0.88**, slope dN_p/dFl = -0.874 (52 points; N_p range 0.5 %, too small for the correlation to mean much).
  corr(N_p lower, stream-function M) = +0.55.
  corr(N_p lower, M_disc) = -0.17.
- fields, upper: corr(N_p, inflow) = **+0.68**, slope dN_p/dFl = +2.206 (52 points; N_p range 0.7 %, too small for the correlation to mean much).
  corr(N_p upper, stream-function M) = -0.30.
  corr(N_p upper, M_disc) = +0.19.

![rung3t_cylindrical_to5.1](figures/flowmon/rung3t_cylindrical_to5.1.png)

