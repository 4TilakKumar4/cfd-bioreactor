### rung4iB_gasOffKEpsilon: flow pattern vs torque

Source: `cases/rung4iB_gasOffKEpsilon`; `scripts/post/flowmon.py` (CSV `results/figures/flowmon/rung4iB_gasOffKEpsilon.csv`). Inflow = downward flow through the r <= D/2 disc 5 mm above each impeller (Fl = Q/(N D^3)); torque = N_p averaged over one revolution around each time. t10/t50/t90: when 10/50/90 % of the change from the first value to the mean of the last 1 s is reached.

Two merging indices are used and never mixed in one table: the **stream-function M** (loops.py, saved fields only) and the **disc-monitor M_disc** = Q_down(32 mm)/Q_down(42 mm) (from the disc monitors, or the same discs evaluated on the saved fields). M_disc reads 0.03-0.14 below M for the same field.

**Table A: stream-function merging index M (saved fields), with flows and torque at the same times**

| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |
|---|---|---|---|---|---|---|---|
| fields | stream-function M | 0.9649 | 0.9834 | +1.9 % | 0.10 | **1.30** | 1.80 |
| fields | inflow above lower (Fl, z = 22 mm) | 0.5008 | 0.5106 | +2.0 % | 1.50 | **1.70** | 2.10 |
| fields | inflow above upper (Fl, z = 52 mm) | 0.4035 | 0.3879 | -3.9 % | 0.10 | **0.20** | 0.40 |
| fields | mid-gap downflow (Fl, z = 32 mm) | 0.4919 | 0.5215 | +6.0 % | 0.80 | **1.10** | 1.70 |
| fields | N_p lower | 0.3403 | 0.7693 | +126.0 % | 0.20 | **0.20** | 0.20 |
| fields | N_p upper | 0.3727 | 0.7400 | +98.5 % | 0.20 | **0.20** | 0.20 |

**Table B: disc-monitor merging index M_disc, with flows and torque at the same times**

| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |
|---|---|---|---|---|---|---|---|
| monitors | M_disc | 0.8216 | 0.8517 | +3.7 % | 0.90 | **1.10** | 1.70 |
| monitors | inflow above lower (Fl, z = 22 mm) | 0.4979 | 0.5126 | +3.0 % | 1.30 | **1.50** | 1.90 |
| monitors | inflow above upper (Fl, z = 52 mm) | 0.3938 | 0.3838 | -2.6 % | 0.30 | **0.30** | 0.50 |
| monitors | mid-gap downflow (Fl, z = 32 mm) | 0.4868 | 0.5252 | +7.9 % | 0.70 | **0.90** | 1.50 |
| monitors | N_p lower | 0.2116 | 0.7697 | +263.8 % | 0.30 | **0.30** | 0.30 |
| monitors | N_p upper | 0.1645 | 0.7404 | +350.0 % | 0.30 | **0.30** | 0.30 |
| fields | M_disc | 0.8182 | 0.8504 | +3.9 % | 0.10 | **1.10** | 1.70 |
| fields | inflow above lower (Fl, z = 22 mm) | 0.5008 | 0.5106 | +2.0 % | 1.50 | **1.70** | 2.10 |
| fields | inflow above upper (Fl, z = 52 mm) | 0.4035 | 0.3879 | -3.9 % | 0.10 | **0.20** | 0.40 |
| fields | mid-gap downflow (Fl, z = 32 mm) | 0.4919 | 0.5215 | +6.0 % | 0.80 | **1.10** | 1.70 |
| fields | N_p lower | 0.3403 | 0.7693 | +126.0 % | 0.20 | **0.20** | 0.20 |
| fields | N_p upper | 0.3727 | 0.7400 | +98.5 % | 0.20 | **0.20** | 0.20 |

- fields, lower: corr(N_p, inflow) = **+0.03**, slope dN_p/dFl = +0.316 (29 points; N_p range 266.3 %).
  corr(N_p lower, stream-function M) = +0.12.
  corr(N_p lower, M_disc) = +0.16.
- fields, upper: corr(N_p, inflow) = **-0.77**, slope dN_p/dFl = -22.870 (29 points; N_p range 350.3 %).
  corr(N_p upper, stream-function M) = +0.19.
  corr(N_p upper, M_disc) = +0.23.
- monitors, lower: corr(N_p, inflow) = **+0.08**, slope dN_p/dFl = +1.033 (13 points; N_p range 266.3 %).
  corr(N_p lower, M_disc) = +0.23.
- monitors, upper: corr(N_p, inflow) = **-0.85**, slope dN_p/dFl = -37.526 (13 points; N_p range 350.3 %).
  corr(N_p upper, M_disc) = +0.28.

![rung4iB_gasOffKEpsilon](figures/flowmon/rung4iB_gasOffKEpsilon.png)

