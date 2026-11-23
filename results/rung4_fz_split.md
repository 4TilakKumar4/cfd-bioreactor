
### impellerLower

F_z in N (force of the fluid on the surface; > 0 = up, i.e. the surface pushes liquid down). p_rgh: pressure part with the solver's p_rgh (mixture-density hydrostatics removed); water ref: p - rho_w (g.x) (pure-water hydrostatics removed). Viscous part is the same for both.

| t (s) | surface | pressure, p_rgh | pressure, water ref | viscous | total, p_rgh | total, water ref | max alpha.air on surface |
|---|---|---|---|---|---|---|---|
| 0.1 | hub bottom end | +1.227e-02 | +1.323e-02 | -4.303e-06 | +1.227e-02 | +1.322e-02 | 0.397 |
| 0.1 | hub top end | -1.313e-02 | -1.314e-02 | -1.716e-06 | -1.313e-02 | -1.314e-02 | 0.016 |
| 0.1 | hub side | +2.171e-06 | -1.031e-06 | -1.237e-05 | -1.020e-05 | -1.340e-05 | 0.201 |
| 0.1 | blades (both faces) | +3.613e-03 | +4.014e-03 | -1.715e-04 | +3.442e-03 | +3.842e-03 | 0.201 |
| 0.1 | **sum** | | | | **+2.567e-03** | **+3.914e-03** | p_rgh monitor +2.566e-03 at t = 0.1000 |
| 0.2 | hub bottom end | +1.222e-02 | +1.323e-02 | -4.057e-06 | +1.222e-02 | +1.322e-02 | 0.404 |
| 0.2 | hub top end | -1.313e-02 | -1.314e-02 | -1.665e-06 | -1.313e-02 | -1.314e-02 | 0.015 |
| 0.2 | hub side | +1.588e-05 | +9.207e-07 | -1.268e-05 | +3.208e-06 | -1.175e-05 | 0.260 |
| 0.2 | blades (both faces) | +3.058e-03 | +4.029e-03 | -1.745e-04 | +2.884e-03 | +3.854e-03 | 0.260 |
| 0.2 | **sum** | | | | **+1.970e-03** | **+3.926e-03** | p_rgh monitor +1.972e-03 at t = 0.2000 |
| 0.3 | hub bottom end | +1.216e-02 | +1.322e-02 | -3.755e-06 | +1.216e-02 | +1.322e-02 | 0.435 |
| 0.3 | hub top end | -1.314e-02 | -1.315e-02 | -1.668e-06 | -1.314e-02 | -1.315e-02 | 0.019 |
| 0.3 | hub side | +1.484e-05 | +1.123e-06 | -1.274e-05 | +2.100e-06 | -1.161e-05 | 0.290 |
| 0.3 | blades (both faces) | +2.962e-03 | +4.086e-03 | -1.744e-04 | +2.787e-03 | +3.911e-03 | 0.290 |
| 0.3 | **sum** | | | | **+1.805e-03** | **+3.973e-03** | p_rgh monitor +1.804e-03 at t = 0.3000 |
| 0.326947 | hub bottom end | +1.215e-02 | +1.322e-02 | -3.816e-06 | +1.214e-02 | +1.322e-02 | 0.435 |
| 0.326947 | hub top end | -1.314e-02 | -1.315e-02 | -1.685e-06 | -1.314e-02 | -1.315e-02 | 0.018 |
| 0.326947 | hub side | +1.795e-05 | +1.123e-06 | -1.293e-05 | +5.019e-06 | -1.181e-05 | 0.290 |
| 0.326947 | blades (both faces) | +2.964e-03 | +4.108e-03 | -1.747e-04 | +2.790e-03 | +3.934e-03 | 0.290 |
| 0.326947 | **sum** | | | | **+1.794e-03** | **+3.992e-03** | p_rgh monitor +1.787e-03 at t = 0.3269 |

Gas under the hub (cell centres r <= 2.5 mm):

| t (s) | hub z range (mm) | max alpha.air, 0-1 mm below | gas volume 0-2 mm below (m^3) | mean alpha there |
|---|---|---|---|---|
| 0.1 | 14.40-19.60 | 0.397 | 6.157e-09 | 0.137 |
| 0.2 | 14.40-19.60 | 0.404 | 6.380e-09 | 0.142 |
| 0.3 | 14.40-19.60 | 0.435 | 6.585e-09 | 0.147 |
| 0.326947 | 14.40-19.60 | 0.435 | 6.655e-09 | 0.148 |

### impellerUpper

F_z in N (force of the fluid on the surface; > 0 = up, i.e. the surface pushes liquid down). p_rgh: pressure part with the solver's p_rgh (mixture-density hydrostatics removed); water ref: p - rho_w (g.x) (pure-water hydrostatics removed). Viscous part is the same for both.

| t (s) | surface | pressure, p_rgh | pressure, water ref | viscous | total, p_rgh | total, water ref | max alpha.air on surface |
|---|---|---|---|---|---|---|---|
| 0.1 | hub bottom end | +1.293e-02 | +1.293e-02 | -1.698e-06 | +1.293e-02 | +1.293e-02 | 0.000 |
| 0.1 | hub top end | -1.336e-02 | -1.336e-02 | -2.408e-06 | -1.336e-02 | -1.336e-02 | 0.000 |
| 0.1 | hub side | -4.516e-05 | -4.517e-05 | -3.494e-05 | -8.010e-05 | -8.011e-05 | 0.000 |
| 0.1 | blades (both faces) | +3.508e-03 | +3.509e-03 | -1.996e-04 | +3.308e-03 | +3.309e-03 | 0.000 |
| 0.1 | **sum** | | | | **+2.801e-03** | **+2.802e-03** | p_rgh monitor +2.801e-03 at t = 0.1000 |
| 0.2 | hub bottom end | +1.269e-02 | +1.294e-02 | -1.980e-06 | +1.269e-02 | +1.293e-02 | 0.032 |
| 0.2 | hub top end | -1.338e-02 | -1.338e-02 | -2.392e-06 | -1.338e-02 | -1.338e-02 | 0.000 |
| 0.2 | hub side | -4.430e-05 | -4.556e-05 | -3.437e-05 | -7.868e-05 | -7.993e-05 | 0.012 |
| 0.2 | blades (both faces) | +3.446e-03 | +3.544e-03 | -2.016e-04 | +3.244e-03 | +3.342e-03 | 0.012 |
| 0.2 | **sum** | | | | **+2.470e-03** | **+2.814e-03** | p_rgh monitor +2.473e-03 at t = 0.2000 |
| 0.3 | hub bottom end | +1.106e-02 | +1.299e-02 | -4.891e-06 | +1.106e-02 | +1.298e-02 | 0.237 |
| 0.3 | hub top end | -1.336e-02 | -1.336e-02 | -2.474e-06 | -1.336e-02 | -1.336e-02 | 0.002 |
| 0.3 | hub side | -3.263e-05 | -4.711e-05 | -3.378e-05 | -6.641e-05 | -8.089e-05 | 0.088 |
| 0.3 | blades (both faces) | +2.845e-03 | +3.612e-03 | -2.021e-04 | +2.643e-03 | +3.410e-03 | 0.088 |
| 0.3 | **sum** | | | | **+2.752e-04** | **+2.953e-03** | p_rgh monitor +2.766e-04 at t = 0.3000 |
| 0.326947 | hub bottom end | +1.011e-02 | +1.300e-02 | -6.733e-06 | +1.010e-02 | +1.299e-02 | 0.384 |
| 0.326947 | hub top end | -1.335e-02 | -1.335e-02 | -2.489e-06 | -1.335e-02 | -1.335e-02 | 0.003 |
| 0.326947 | hub side | -2.855e-05 | -4.696e-05 | -3.418e-05 | -6.273e-05 | -8.114e-05 | 0.111 |
| 0.326947 | blades (both faces) | +2.687e-03 | +3.622e-03 | -2.024e-04 | +2.484e-03 | +3.419e-03 | 0.111 |
| 0.326947 | **sum** | | | | **-8.280e-04** | **+2.975e-03** | p_rgh monitor -8.326e-04 at t = 0.3269 |

Gas under the hub (cell centres r <= 2.5 mm):

| t (s) | hub z range (mm) | max alpha.air, 0-1 mm below | gas volume 0-2 mm below (m^3) | mean alpha there |
|---|---|---|---|---|
| 0.1 | 44.40-49.60 | 0.000 | 1.762e-13 | 0.000 |
| 0.2 | 44.40-49.60 | 0.032 | 7.127e-10 | 0.017 |
| 0.3 | 44.40-49.60 | 0.237 | 3.830e-09 | 0.094 |
| 0.326947 | 44.40-49.60 | 0.384 | 4.773e-09 | 0.117 |

### Torque, recomputed with the pure-water reference

M_z in N m, summed over hub and blades (pressure + viscous). N_p = 2 pi N |M_z| / (rho_w N^3 D^5), with rho_w = the case's volume-mean water density (thermo:rho.water). Ungassed: rung 3 L1 (same mesh), N_p lower 0.8008, upper 0.7422 (results/ladder.csv).

| t (s) | impeller | M_z, p_rgh | M_z, water ref | change from p_rgh | N_p, water ref | gassed / ungassed N_p |
|---|---|---|---|---|---|---|
| 0.1 | lower | -3.8392e-05 | -3.9791e-05 | +3.64 % | 0.8195 | 1.023 |
| 0.1 | upper | -3.7920e-05 | -3.7916e-05 | -0.01 % | 0.7809 | 1.052 |
| 0.1 | **total** | | | | **1.6003** | **1.037** |
| 0.2 | lower | -3.6257e-05 | -3.9856e-05 | +9.93 % | 0.8208 | 1.025 |
| 0.2 | upper | -3.7778e-05 | -3.8198e-05 | +1.11 % | 0.7867 | 1.060 |
| 0.2 | **total** | | | | **1.6075** | **1.042** |
| 0.3 | lower | -3.6127e-05 | -4.0345e-05 | +11.67 % | 0.8309 | 1.038 |
| 0.3 | upper | -3.5708e-05 | -3.8707e-05 | +8.40 % | 0.7971 | 1.074 |
| 0.3 | **total** | | | | **1.6280** | **1.055** |
| 0.326947 | lower | -3.6278e-05 | -4.0539e-05 | +11.75 % | 0.8349 | 1.043 |
| 0.326947 | upper | -3.5203e-05 | -3.8779e-05 | +10.16 % | 0.7986 | 1.076 |
| 0.326947 | **total** | | | | **1.6335** | **1.059** |

### Water density, viscosity and the N_p normalisation (checked 2026-11-20)

**(1) Where 1027.11 kg/m^3 comes from.** `cases/rung4_ambrBlades2p/constant/thermophysicalProperties.water`:
`heRhoThermo`, `pureMixture`, `transport const` (mu = 1.027e-3 Pa s, Pr 2.289), `thermo eConst`,
`equationOfState perfectFluid` with rho0 = 1027 kg/m^3 and R = 3000 J/(kg K), at T = 310 K (`T.water`, uniform).
v2606 `perfectFluid` gives rho = rho0 + p/(R T) (`perfectFluidI.H`). At p ~ 1e5 Pa that is 1027 + 1e5/(3000 x 310)
= 1027.1075; the hydrostatic range in the tank (~650 Pa) changes it by < 0.001 kg/m^3. The volume mean of
`thermo:rho.water` is 1027.11 at every saved time (`log.postImpellerSplit`, RHOW lines). This set-up comes from the
reference case (rho0 1027, 37 C). It is not pure water at 37 C (~993 kg/m^3).

**Viscosity vs rung 3.** Rung 4: nu = mu / rho = 1.027e-3 / 1027.11 = 0.99989e-6 m^2/s. Rung 3 (L1, L2):
`transportProperties` nu = 1e-6 m^2/s. Same kinematic viscosity to 0.011 %, so Re = N D^2 / nu = 3,380 in both.
Dynamic viscosity is not comparable directly (rung 3 is kinematic), but only nu enters the single-phase flow, and the
rung 4 viscous force uses mu = 1.027e-3 = rho_w nu, consistent with it.

**(2) Each case's own density in the normalisation: yes, so the density difference cancels.**
- Rung 3: simpleFoam pressure is kinematic. The `forces` objects scale by rhoInf = 1000 (`system/controlDict`),
  and `np_from_torque.py` normalises with --rho 1000 (its default, used for the ladder rows). So
  N_p = 2 pi N |M_kin| / (N^3 D^5), independent of any density.
- Rung 4: torque is in real N m for water of 1027.11 kg/m^3 and is normalised with that same rho_w (this table:
  the RHOW value of each time; `rung4_morning.py` and the watchdog: RHO_W = 1027.11).

So N_p,gassed / N_p,ungassed compares like with like, and the ratios above need **no correction**. For scale:
normalising rung 4 with 1000 instead of 1027.11 would inflate every ratio by 2.7 % (e.g. total at 0.327 s:
1.059 -> 1.087). Before 2026-11-20 the morning script used rho_w = 1027.0 (0.011 % off); no ratio was reported with it.

