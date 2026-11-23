### rung4c_gasOff: flow pattern vs torque

Source: `cases/rung4c_gasOff`; `scripts/post/flowmon.py` (CSV `results/figures/flowmon/rung4c_gasOff.csv`). Inflow = downward flow through the r <= D/2 disc 5 mm above each impeller (Fl = Q/(N D^3)); torque = N_p averaged over one revolution around each time. t10/t50/t90: when 10/50/90 % of the change from the first value to the mean of the last 1 s is reached.

Two merging indices are used and never mixed in one table: the **stream-function M** (loops.py, saved fields only) and the **disc-monitor M_disc** = Q_down(32 mm)/Q_down(42 mm) (from the disc monitors, or the same discs evaluated on the saved fields). M_disc reads 0.03-0.14 below M for the same field.

**Table A: stream-function merging index M (saved fields), with flows and torque at the same times**

| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |
|---|---|---|---|---|---|---|---|
| fields | stream-function M | 0.9649 | 0.7597 | -21.3 % | 0.15 | **0.45** | 1.75 |
| fields | inflow above lower (Fl, z = 22 mm) | 0.5008 | 0.4147 | -17.2 % | 0.25 | **0.55** | 1.85 |
| fields | inflow above upper (Fl, z = 52 mm) | 0.4035 | 0.3703 | -8.2 % | 1.25 | **1.45** | 1.95 |
| fields | mid-gap downflow (Fl, z = 32 mm) | 0.4919 | 0.3331 | -32.3 % | 0.15 | **0.75** | 1.95 |
| fields | N_p lower | 0.2215 | 1.0481 | +373.2 % | 0.15 | **0.15** | 1.05 |
| fields | N_p upper | 0.2422 | 1.0592 | +337.3 % | 0.15 | **0.15** | 1.45 |

**Table B: disc-monitor merging index M_disc, with flows and torque at the same times**

| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |
|---|---|---|---|---|---|---|---|
| monitors | M_disc | 0.8178 | 0.6607 | -19.2 % | 0.30 | **0.50** | 1.70 |
| monitors | inflow above lower (Fl, z = 22 mm) | 0.4991 | 0.4222 | -15.4 % | 0.30 | **0.50** | 1.70 |
| monitors | inflow above upper (Fl, z = 52 mm) | 0.4011 | 0.3711 | -7.5 % | 1.30 | **1.50** | 1.90 |
| monitors | mid-gap downflow (Fl, z = 32 mm) | 0.4794 | 0.3484 | -27.3 % | 0.30 | **0.90** | 1.70 |
| monitors | N_p lower | 0.3063 | 1.0356 | +238.2 % | 0.30 | **0.30** | 1.10 |
| monitors | N_p upper | 0.2775 | 1.0385 | +274.3 % | 0.30 | **0.30** | 1.50 |
| fields | M_disc | 0.8182 | 0.6486 | -20.7 % | 0.25 | **0.55** | 1.95 |
| fields | inflow above lower (Fl, z = 22 mm) | 0.5008 | 0.4147 | -17.2 % | 0.25 | **0.55** | 1.85 |
| fields | inflow above upper (Fl, z = 52 mm) | 0.4035 | 0.3703 | -8.2 % | 1.25 | **1.45** | 1.95 |
| fields | mid-gap downflow (Fl, z = 32 mm) | 0.4919 | 0.3331 | -32.3 % | 0.15 | **0.75** | 1.95 |
| fields | N_p lower | 0.2215 | 1.0481 | +373.2 % | 0.15 | **0.15** | 1.05 |
| fields | N_p upper | 0.2422 | 1.0592 | +337.3 % | 0.15 | **0.15** | 1.45 |

- fields, lower: corr(N_p, inflow) = **-0.82**, slope dN_p/dFl = -6.638 (29 points; N_p range 700.5 %).
  corr(N_p lower, stream-function M) = -0.87.
  corr(N_p lower, M_disc) = -0.83.
- fields, upper: corr(N_p, inflow) = **-0.59**, slope dN_p/dFl = -7.401 (29 points; N_p range 913.8 %).
  corr(N_p upper, stream-function M) = -0.89.
  corr(N_p upper, M_disc) = -0.87.
- monitors, lower: corr(N_p, inflow) = **-0.88**, slope dN_p/dFl = -6.880 (13 points; N_p range 244.6 %).
  corr(N_p lower, M_disc) = -0.90.
- monitors, upper: corr(N_p, inflow) = **-0.62**, slope dN_p/dFl = -7.189 (13 points; N_p range 285.4 %).
  corr(N_p upper, M_disc) = -0.94.

![rung4c_gasOff](figures/flowmon/rung4c_gasOff.png)

