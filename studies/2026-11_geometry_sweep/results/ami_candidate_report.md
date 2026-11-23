# AMI (rotating-mesh) run of candidate th30_t1.5_w0.40, 250 mL, 441 rpm (PROVISIONAL)

> **All results here are conditional on the impeller heights of 24 / 54 mm** (config/geometry_v2.yaml, from the best available information, not measured on the vessel). The bridge runs showed the heights alone move N_p by about +15 %; if the real heights differ, these numbers move with them.

Generated 2026-11-22 21:35 by `scripts/ami_candidate_report.py`. Model results only; nothing here has been compared with measured data for this set-up. 1.34, 1.47 and 4.4 s are reference values, not measurements.

**Case.** `cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI`: the steady candidate's geometry (θ 30°, t 1.5 mm, w/D 0.40, shaft, boss, sparge tube; 250 mL, free surface 84.4 mm) with the two rotor zones turning (AMI, pimpleFoam, standard k–ε, 37 °C water ν 6.96e-7 m²/s, ρ 993.3 kg/m³), 282,802 cells, 4 ranks. Record 0 – 26.53 s (195 whole revolutions, 70,348 time steps in three segments: 0 – 6.59 s settle, 6.59 – 16.59 s flow (first tracer attempt, tracer not transported), 16.59 – 26.59 s tracer rerun with the flow still running). Initial flow: the steady MRF candidate's final iteration (3000), copied cell by cell (`scripts/build_ami_v2.py`).

## Comparison with the frozen-flow (steady MRF) results and the targets

| quantity | AMI (this run) | steady MRF + frozen-flow tracer | target | AMI vs target |
|---|---|---|---|---|
| N_p total, settle window 4.63–6.53 s | **1.483** | 1.337 | 1.34 / 1.47 | +10.7 % / +0.9 % |
| N_p total, 6.59–26.53 s (all after settling) | 1.512 | 1.337 | 1.34 / 1.47 | +12.8 % / +2.9 % |
| N_p lower / upper, settle window | 0.820 / 0.663 | 0.743 / 0.594 | – | – |
| θ₉₅ whole volume, Sc_t 0.7 / 0.9 | **8.57 / 8.94 s** | 3.60 / 3.80 s | 4.4 s | +95 % / +103 % |
| N·θ₉₅ (volume, Sc_t 0.7 / 0.9) | 63 / 66 | 26 / 28 | ≈ 30 (Sartorius) | – |
| stream-function M, mean of snapshots after settling (range) | 0.820 (0.69–0.97) | 0.872 | – | – |
| P_ε / P_shaft | 0.619 | 0.644 | ≤ 1 | – |

N_p from the settle window is +11.0 % against the steady MRF value; over everything after settling it is +13.1 %. The whole-volume θ₉₅ is 2.4× (Sc_t 0.7) and 2.4× (0.9) the frozen-flow value, and about twice the 4.4 s target. In the steady model the candidate met both targets; with the impellers turning it is outside ±5 % of 1.34 but within ±5 % of 1.47, and it misses the mixing-time target by about a factor of two.

## Torque per revolution over the whole record

Every revolution: `results/figures/ami/ami_torque_per_rev.csv`; figure `results/figures/ami/ami_overview.png`. Table: means of the per-revolution N_p in consecutive 14-revolution windows (≈ 2 s, the settle-rule window); SD = revolution-to-revolution standard deviation of the total within the window.

| t (s) | revs | N_p lower | N_p upper | N_p total | SD total (%) | M_disc_v2 (monitors) |
|---|---|---|---|---|---|---|
| 0.00–1.90 | 14 | 0.747 | 0.604 | 1.351 | 0.8 | 1.012 |
| 1.90–3.81 | 14 | 0.777 | 0.616 | 1.393 | 2.0 | 0.923 |
| 3.81–5.71 | 14 | 0.860 | 0.686 | 1.546 | 2.0 | 0.565 |
| 5.71–7.62 | 14 | 0.802 | 0.645 | 1.447 | 3.0 | 0.887 |
| 7.62–9.52 | 14 | 0.846 | 0.660 | 1.506 | 2.8 | 0.619 |
| 9.52–11.43 | 14 | 0.850 | 0.661 | 1.511 | 1.1 | 0.647 |
| 11.43–13.33 | 14 | 0.869 | 0.677 | 1.546 | 1.7 | 0.603 |
| 13.33–15.24 | 14 | 0.841 | 0.666 | 1.506 | 2.8 | 0.704 |
| 15.24–17.14 | 14 | 0.858 | 0.664 | 1.522 | 1.7 | 0.629 |
| 17.14–19.05 | 14 | 0.857 | 0.666 | 1.524 | 2.0 | 0.606 |
| 19.05–20.95 | 14 | 0.867 | 0.662 | 1.529 | 1.5 | 0.615 |
| 20.95–22.86 | 14 | 0.845 | 0.653 | 1.497 | 1.7 | 0.676 |
| 22.86–24.76 | 14 | 0.854 | 0.667 | 1.521 | 1.3 | 0.648 |
| 24.76–26.53 | 13 | 0.822 | 0.648 | 1.470 | 1.9 | 0.798 |

**When it settled.** By the rule set for this run (both impellers' per-revolution torque: two consecutive 14-revolution windows within 2 %), the torque settled at **t = 6.59 s** (≈ 48 revolutions from the steady start): window 4.63–6.53 s against the one before, lower 0.04 %, upper 1.41 %.

**After that the torque has no trend but swings slowly.** Total N_p: 1.515 over 6.59–16.59 s, 1.509 over 16.59–26.53 s, 1.495 over the last 5 s; linear trend of the total after settling -0.04 % per s (none to speak of). But the 2 s window means swing between 1.497 and 1.546 (±1.6 %) over several seconds. The settle rule happened to be met in a low phase: the settle-window value 1.483 is below that range, and the **mean over everything after settling, 1.512, is the better estimate** of the time-averaged N_p. (The earlier status note of a slow upward drift, from the 6.59–16.59 s segment alone, does not hold over the whole record.) Revolution-to-revolution scatter of each impeller: lower 5.8 %, upper 3.4 % (settle window).

**The swings follow the flow pattern.** Across the 2 s windows, total N_p and the monitor M_disc_v2 are anti-correlated (r = -0.97, 13 windows): the torque is high when less of the upper impeller's core flow continues down past mid-height (loops more separate), low when the loops merge. The same sign as the project's rung 3f AMI run on the old geometry, where M fell to 0.72 by 4.5 s while the torque rose 20–30 % (results/flowpattern_report.md). There, as here, the merged-loop steady MRF state is not kept once the rotor actually turns.

## Merging index over time

Stream-function M and the disc index M_disc_v2 = Q_down(39 mm) / Q_down(48 mm) from the saved fields (`scripts/loops_v2.py`, impellers 24 / 54 mm, 36 azimuths; every saved time, about 1 s apart), `results/figures/ami/ami_M.csv`. Reading of M: ≥ 0.8 merged (one loop through both impellers), ≤ 0.3 separate. M_disc_v2 is not interchangeable with M (different definition; in the steady candidate M 0.872 vs M_disc_v2 1.009). Fields are instantaneous snapshots (not averaged over a revolution), so single values scatter. Rotation about the axis leaves r and z (and U_z) unchanged, so the azimuthal means do not depend on the rotor position beyond the blade-shaped holes.

| t (s) | stream-function M | M_disc_v2 (fields) |
|---|---|---|
| 0.00 | 0.871 | 1.009 |
| 1.00 | 0.858 | 1.009 |
| 2.00 | 0.860 | 0.974 |
| 3.00 | 0.871 | 0.913 |
| 4.00 | 0.862 | 0.716 |
| 5.00 | 0.569 | 0.426 |
| 6.00 | 0.847 | 1.009 |
| 6.59 | 0.859 | 0.988 |
| 7.59 | 0.775 | 0.650 |
| 8.59 | 0.974 | 0.620 |
| 9.59 | 0.816 | 0.713 |
| 10.59 | 0.865 | 0.553 |
| 11.59 | 0.851 | 0.652 |
| 12.59 | 0.755 | 0.616 |
| 13.59 | 0.824 | 0.798 |
| 14.59 | 0.806 | 0.603 |
| 15.59 | 0.748 | 0.564 |
| 16.59 | 0.856 | 0.677 |
| 17.59 | 0.895 | 0.487 |
| 18.59 | 0.784 | 0.570 |
| 19.59 | 0.816 | 0.551 |
| 20.59 | 0.853 | 0.746 |
| 21.59 | 0.763 | 0.466 |
| 22.59 | 0.863 | 0.830 |
| 23.59 | 0.736 | 0.603 |
| 24.59 | 0.867 | 0.665 |
| 25.59 | 0.831 | 0.886 |
| 26.59 | 0.693 | 0.431 |

After settling (21 snapshots, 6.59–26.59 s): M mean 0.820 (range 0.693–0.974), M_disc_v2 mean 0.651 (range 0.431–0.988). Steady MRF: M 0.872, M_disc_v2 1.009.

## Mixing time per probe (tracer rerun)

Tracer: the same slug as the steady mixing test (C = 1 in a sphere r 4 mm on the axis 3 mm below the surface), injected at t = 16.59 s into the running flow, diffusivity ν/700 + ν_t/Sc_t. θ₉₅ = time after injection from which the probe (or the whole-volume coefficient of variation) stays within 5 % of the final mean. Probe positions are assumed (scripts/mixing_v2.py): floor DO spot r 20 mm, 135°, z 1.5 mm; between the impellers r 8 mm, 0°, z 39 mm; near the surface by the wall r = R − 3 mm, 225°, 3 mm below the surface. Frozen-flow values: `cases/candidates/th30_t1.5_w0.40_250mL_441rpm/mixing.out`.

| location | AMI Sc_t 0.7 | AMI Sc_t 0.9 | held until end (0.7 / 0.9) | frozen flow 0.7 / 0.9 | target |
|---|---|---|---|---|---|
| floor DO spot | 9.40 s | 9.45 s | 0.6 / 0.5 s | 3.86 / 3.92 s | 4.4 s |
| between impellers | 6.89 s | 6.91 s | 3.1 / 3.1 s | 2.80 / 2.62 s | 4.4 s |
| near surface by the wall | 8.83 s | 8.92 s | 1.2 / 1.1 s | 4.18 / 4.18 s | 4.4 s |
| **whole volume (CoV)** | 8.57 s | 8.94 s | 1.4 / 1.1 s | 3.60 / 3.80 s | 4.4 s |

**Caveat: the run ended at the 10.0 s cap before the stop rule was met** (every probe and the CoV inside the 5 % band for 2 s). The floor DO spot and the surface probe entered the band less than 1.2 s before the end, so those values are not confirmed by a 2 s hold: they could be later if the signal left the band again. The whole-volume values held for 1.1–1.4 s. Tracer mass drift -0.05 % (0.7) / -0.05 % (0.9). The order of the probes is the same as in the frozen flow (between impellers first, floor and surface last), but every time is 2.1–2.6× longer.

## Reading

- With the impellers turning, the best steady candidate draws +11 to +13 % more power than in the steady MRF model (N_p 1.483–1.512 against 1.337), which puts it between the two reference values (+11 to +13 % over 1.34, +1 to +3 % over 1.47).
- The time-accurate flow mixes about twice as slowly as the frozen steady flow; θ₉₅ 8.6–8.9 s against 4.4 s. The frozen-flow mixing times of all four candidates (3.3–4.1 s) are therefore probably too short.
- The loops are less merged in the time-accurate flow (M about 0.82 after settling against 0.87 steady), which fits slower top-to-bottom exchange.
- One AMI run of one candidate; no mesh study for the AMI set-up. The steady-to-AMI difference may be similar for the other candidates, but that is not tested.
