# Two-phase isolation tests for the rung 4 torque / nu_t rise (PROVISIONAL)

Generated 2026-11-23 01:47 by `scripts/post/twophase_isolation.py` (user request 2026-11-22). No measured data involved.

**Question.** The gas-off control (reactingTwoPhaseEulerFoam, no gas) shows the rung 4 torque rise and nu_t growth; rung 3t staircase (pimpleFoam, single phase) does not (`results/rung4c_control.md`). Both use the same staircase MRF zones, rung 3 L1 cells, 300 rpm and rung 3 L1 start. Four set-up differences are tested:

| # | difference | rung 3t staircase | test A | test B | gas-off control |
|---|---|---|---|---|---|
| 1 | velocity scheme | linearUpwind grad(U) | limitedLinearV 1 | limitedLinearV 1 | limitedLinearV 1 |
| 2 | top boundary | symmetryPlane | slip, p fixed | slip, p_rgh prghPressure | slip, p_rgh prghPressure |
| 3 | maxCo | 1 | 0.5 | 0.5 | 0.5 |
| 4 | turbulence model | standard k-epsilon | standard k-epsilon | standard k-epsilon (water), laminar air | mixtureKEpsilon |
| – | solver | pimpleFoam | pimpleFoam | reactingTwoPhaseEulerFoam | reactingTwoPhaseEulerFoam |

Test A also uses the control's mesh file (rung 3t's cells with the closed 16-face sparger patch). Sources: each case's `postProcessing/` (impeller*Forces, tankAverage) and `results/figures/flowmon/<case>.csv` (flowmon.py on the 0.1 s saved fields). Bins: one revolution (0.2 s).

## Which difference the evidence points to

Test A (single phase with the control's velocity scheme, top BC and maxCo) reproduces the rise: **no**. Test B (the control with standard k-epsilon for water) reproduces the rise: **no** (judged on total N_p and nu_t; M is reported alongside). **Evidence points to mixtureKEpsilon** (difference 4): the three numerical settings do not produce the rise in the single-phase solver, and replacing mixtureKEpsilon by standard k-epsilon removes it from the two-phase solver.

Share f = (test - 3t) / (control - 3t) at the test's last revolution; f >= 0.75 reproduces, <= 0.25 does not (thresholds set for this report).

**Caveat on test B.** B does not just lack the rise: its total N_p is already -7.7 % against rung 3t in the first revolution (1.4823 vs 1.6068), and k drops below its start value, while its change from 0.2-0.4 s to 0.8-1.0 s is +1.4 % (control +9.8 %, 3t +0.1 %). So standard k-epsilon in the two-phase solver removes the growth but does not reproduce the single-phase level; the offset is not explained by these tests (candidates: wall-function / near-wall treatment of the phase k-epsilon, or how the two-phase solver initialises k and epsilon from the mapped start). B ran to 1.0 s only; the control's rise is clear by then (+9.8 %).

## test A (`cases/rung4iA_singlePhaseGasOffNumerics`), 0-2.8 s

Simulated to t = 2.800 s (planned 2.8 s).

### Torque per impeller and total (N_p, pressure + viscous)

| t (s) | lower: 3t | lower: A | lower: control | upper: 3t | upper: A | upper: control | total: 3t | total: A | total: control |
|---|---|---|---|---|---|---|---|---|---|
| 0.0-0.2 | 0.8297 | 0.8317 | 0.8302 | 0.7771 | 0.7823 | 0.7905 | 1.6068 | 1.6140 | 1.6206 |
| 0.2-0.4 | 0.8281 | 0.8338 | 0.8258 | 0.7781 | 0.7963 | 0.7911 | 1.6062 | 1.6302 | 1.6170 |
| 0.4-0.6 | 0.8281 | 0.8373 | 0.8579 | 0.7757 | 0.7953 | 0.8025 | 1.6037 | 1.6326 | 1.6604 |
| 0.6-0.8 | 0.8291 | 0.8385 | 0.8937 | 0.7757 | 0.7942 | 0.8218 | 1.6048 | 1.6327 | 1.7154 |
| 0.8-1.0 | 0.8307 | 0.8395 | 0.9238 | 0.7766 | 0.7967 | 0.8524 | 1.6073 | 1.6362 | 1.7761 |
| 1.0-1.2 | 0.8322 | 0.8408 | 0.9479 | 0.7774 | 0.8000 | 0.8900 | 1.6096 | 1.6408 | 1.8380 |
| 1.2-1.4 | 0.8332 | 0.8415 | 0.9673 | 0.7779 | 0.8031 | 0.9293 | 1.6112 | 1.6446 | 1.8966 |
| 1.4-1.6 | 0.8340 | 0.8417 | 0.9830 | 0.7781 | 0.8052 | 0.9644 | 1.6120 | 1.6469 | 1.9474 |
| 1.6-1.8 | 0.8344 | 0.8418 | 0.9957 | 0.7780 | 0.8061 | 0.9914 | 1.6124 | 1.6479 | 1.9871 |
| 1.8-2.0 | 0.8348 | 0.8418 | 1.0064 | 0.7779 | 0.8061 | 1.0108 | 1.6126 | 1.6479 | 2.0172 |
| 2.0-2.2 | 0.8350 | 0.8419 | 1.0151 | 0.7777 | 0.8054 | 1.0245 | 1.6127 | 1.6473 | 2.0396 |
| 2.2-2.4 | 0.8352 | 0.8421 | 1.0221 | 0.7775 | 0.8043 | 1.0342 | 1.6127 | 1.6464 | 2.0563 |
| 2.4-2.6 | 0.8354 | 0.8422 | 1.0275 | 0.7773 | 0.8032 | 1.0411 | 1.6127 | 1.6454 | 2.0686 |
| 2.6-2.8 | 0.8356 | 0.8423 | 1.0316 | 0.7771 | 0.8025 | 1.0460 | 1.6126 | 1.6448 | 2.0776 |

### Turbulence relative to the shared rung 3 L1 start (nu_t 3.9103e-05 m^2/s, k 2.9519e-03 m^2/s^2)

| t (s) | nu_t/start: 3t | nu_t/start: A | nu_t/start: control | k/start: 3t | k/start: A | k/start: control |
|---|---|---|---|---|---|---|
| 0.0-0.2 | 1.020 | 1.018 | 1.074 | 1.112 | 1.154 | 0.984 |
| 0.2-0.4 | 1.044 | 1.028 | 1.379 | 1.180 | 1.228 | 1.105 |
| 0.4-0.6 | 1.064 | 1.036 | 1.723 | 1.202 | 1.244 | 1.244 |
| 0.6-0.8 | 1.077 | 1.042 | 2.040 | 1.215 | 1.254 | 1.366 |
| 0.8-1.0 | 1.088 | 1.048 | 2.321 | 1.223 | 1.260 | 1.470 |
| 1.0-1.2 | 1.095 | 1.052 | 2.567 | 1.229 | 1.265 | 1.554 |
| 1.2-1.4 | 1.100 | 1.055 | 2.771 | 1.232 | 1.268 | 1.622 |
| 1.4-1.6 | 1.104 | 1.058 | 2.930 | 1.235 | 1.270 | 1.675 |
| 1.6-1.8 | 1.107 | 1.060 | 3.050 | 1.236 | 1.272 | 1.717 |
| 1.8-2.0 | 1.109 | 1.061 | 3.141 | 1.237 | 1.273 | 1.749 |
| 2.0-2.2 | 1.110 | 1.062 | 3.210 | 1.238 | 1.273 | 1.774 |
| 2.2-2.4 | 1.111 | 1.063 | 3.262 | 1.238 | 1.273 | 1.793 |
| 2.4-2.6 | 1.111 | 1.064 | 3.301 | 1.239 | 1.273 | 1.807 |
| 2.6-2.8 | 1.111 | 1.066 | 3.332 | 1.239 | 1.274 | 1.819 |

### Merging index (stream-function M: >= 0.8 merged, <= 0.3 separate; disc index M_disc reads 0.03-0.14 lower)

| t (s) | M: 3t | M: A | M: control | M_disc: 3t | M_disc: A | M_disc: control |
|---|---|---|---|---|---|---|
| 0.0-0.2 | 0.963 | 0.967 | 0.955 | 0.818 | 0.820 | 0.818 |
| 0.2-0.4 | 0.961 | 0.957 | 0.887 | 0.823 | 0.818 | 0.766 |
| 0.4-0.6 | 0.951 | 0.953 | 0.830 | 0.815 | 0.815 | 0.730 |
| 0.6-0.8 | 0.943 | 0.954 | 0.804 | 0.806 | 0.816 | 0.711 |
| 0.8-1.0 | 0.938 | 0.953 | 0.808 | 0.801 | 0.816 | 0.699 |
| 1.0-1.2 | 0.935 | 0.954 | 0.805 | 0.798 | 0.819 | 0.692 |
| 1.2-1.4 | 0.933 | 0.956 | 0.798 | 0.796 | 0.822 | 0.687 |
| 1.4-1.6 | 0.931 | 0.958 | 0.789 | 0.795 | 0.824 | 0.681 |
| 1.6-1.8 | 0.930 | 0.958 | 0.779 | 0.793 | 0.824 | 0.673 |
| 1.8-2.0 | 0.929 | 0.957 | 0.770 | 0.792 | 0.823 | 0.663 |
| 2.0-2.2 | 0.928 | 0.955 | 0.763 | 0.791 | 0.820 | 0.654 |
| 2.2-2.4 | 0.927 | 0.953 | 0.758 | 0.790 | 0.817 | 0.647 |
| 2.4-2.6 | 0.926 | 0.950 | 0.755 | 0.789 | 0.814 | 0.641 |
| 2.6-2.8 | 0.926 | 0.948 | 0.753 | 0.788 | 0.812 | 0.637 |

### Share of the control's excess over rung 3t reproduced by A, at 2.6-2.8 s

| quantity | 3t | A | control | share f | reading |
|---|---|---|---|---|---|
| total N_p | 1.6126 | 1.6448 | 2.0776 | 0.07 | does not |
| nu_t / start | 1.1111 | 1.0655 | 3.3318 | -0.02 | does not |
| stream-function M | 0.9255 | 0.9482 | 0.7527 | -0.13 | does not |

## test B (`cases/rung4iB_gasOffKEpsilon`), 0-2.8 s

Simulated to t = 2.800 s (planned 2.8 s).

### Torque per impeller and total (N_p, pressure + viscous)

| t (s) | lower: 3t | lower: B | lower: control | upper: 3t | upper: B | upper: control | total: 3t | total: B | total: control |
|---|---|---|---|---|---|---|---|---|---|
| 0.0-0.2 | 0.8297 | 0.7705 | 0.8302 | 0.7771 | 0.7118 | 0.7905 | 1.6068 | 1.4823 | 1.6206 |
| 0.2-0.4 | 0.8281 | 0.7527 | 0.8258 | 0.7781 | 0.6965 | 0.7911 | 1.6062 | 1.4492 | 1.6170 |
| 0.4-0.6 | 0.8281 | 0.7536 | 0.8579 | 0.7757 | 0.7052 | 0.8025 | 1.6037 | 1.4588 | 1.6604 |
| 0.6-0.8 | 0.8291 | 0.7545 | 0.8937 | 0.7757 | 0.7112 | 0.8218 | 1.6048 | 1.4657 | 1.7154 |
| 0.8-1.0 | 0.8307 | 0.7536 | 0.9238 | 0.7766 | 0.7156 | 0.8524 | 1.6073 | 1.4692 | 1.7761 |
| 1.0-1.2 | 0.8322 | 0.7522 | 0.9479 | 0.7774 | 0.7187 | 0.8900 | 1.6096 | 1.4708 | 1.8380 |
| 1.2-1.4 | 0.8332 | 0.7510 | 0.9673 | 0.7779 | 0.7204 | 0.9293 | 1.6112 | 1.4715 | 1.8966 |
| 1.4-1.6 | 0.8340 | 0.7502 | 0.9830 | 0.7781 | 0.7212 | 0.9644 | 1.6120 | 1.4714 | 1.9474 |
| 1.6-1.8 | 0.8344 | 0.7497 | 0.9957 | 0.7780 | 0.7213 | 0.9914 | 1.6124 | 1.4710 | 1.9871 |
| 1.8-2.0 | 0.8348 | 0.7493 | 1.0064 | 0.7779 | 0.7213 | 1.0108 | 1.6126 | 1.4706 | 2.0172 |
| 2.0-2.2 | 0.8350 | 0.7491 | 1.0151 | 0.7777 | 0.7209 | 1.0245 | 1.6127 | 1.4700 | 2.0396 |
| 2.2-2.4 | 0.8352 | 0.7489 | 1.0221 | 0.7775 | 0.7205 | 1.0342 | 1.6127 | 1.4694 | 2.0563 |
| 2.4-2.6 | 0.8354 | 0.7488 | 1.0275 | 0.7773 | 0.7201 | 1.0411 | 1.6127 | 1.4688 | 2.0686 |
| 2.6-2.8 | 0.8356 | 0.7487 | 1.0316 | 0.7771 | 0.7196 | 1.0460 | 1.6126 | 1.4683 | 2.0776 |

### Turbulence relative to the shared rung 3 L1 start (nu_t 3.9103e-05 m^2/s, k 2.9519e-03 m^2/s^2)

| t (s) | nu_t/start: 3t | nu_t/start: B | nu_t/start: control | k/start: 3t | k/start: B | k/start: control |
|---|---|---|---|---|---|---|
| 0.0-0.2 | 1.020 | 0.990 | 1.074 | 1.112 | 0.922 | 0.984 |
| 0.2-0.4 | 1.044 | 0.985 | 1.379 | 1.180 | 0.885 | 1.105 |
| 0.4-0.6 | 1.064 | 0.981 | 1.723 | 1.202 | 0.879 | 1.244 |
| 0.6-0.8 | 1.077 | 0.977 | 2.040 | 1.215 | 0.876 | 1.366 |
| 0.8-1.0 | 1.088 | 0.973 | 2.321 | 1.223 | 0.875 | 1.470 |
| 1.0-1.2 | 1.095 | 0.970 | 2.567 | 1.229 | 0.874 | 1.554 |
| 1.2-1.4 | 1.100 | 0.967 | 2.771 | 1.232 | 0.873 | 1.622 |
| 1.4-1.6 | 1.104 | 0.964 | 2.930 | 1.235 | 0.873 | 1.675 |
| 1.6-1.8 | 1.107 | 0.961 | 3.050 | 1.236 | 0.873 | 1.717 |
| 1.8-2.0 | 1.109 | 0.958 | 3.141 | 1.237 | 0.872 | 1.749 |
| 2.0-2.2 | 1.110 | 0.957 | 3.210 | 1.238 | 0.872 | 1.774 |
| 2.2-2.4 | 1.111 | 0.955 | 3.262 | 1.238 | 0.871 | 1.793 |
| 2.4-2.6 | 1.111 | 0.954 | 3.301 | 1.239 | 0.871 | 1.807 |
| 2.6-2.8 | 1.111 | 0.954 | 3.332 | 1.239 | 0.871 | 1.819 |

### Merging index (stream-function M: >= 0.8 merged, <= 0.3 separate; disc index M_disc reads 0.03-0.14 lower)

| t (s) | M: 3t | M: B | M: control | M_disc: 3t | M_disc: B | M_disc: control |
|---|---|---|---|---|---|---|
| 0.0-0.2 | 0.963 | 0.966 | 0.955 | 0.818 | 0.822 | 0.818 |
| 0.2-0.4 | 0.961 | 0.950 | 0.887 | 0.823 | 0.800 | 0.766 |
| 0.4-0.6 | 0.951 | 0.950 | 0.830 | 0.815 | 0.800 | 0.730 |
| 0.6-0.8 | 0.943 | 0.959 | 0.804 | 0.806 | 0.814 | 0.711 |
| 0.8-1.0 | 0.938 | 0.965 | 0.808 | 0.801 | 0.826 | 0.699 |
| 1.0-1.2 | 0.935 | 0.970 | 0.805 | 0.798 | 0.834 | 0.692 |
| 1.2-1.4 | 0.933 | 0.975 | 0.798 | 0.796 | 0.841 | 0.687 |
| 1.4-1.6 | 0.931 | 0.979 | 0.789 | 0.795 | 0.845 | 0.681 |
| 1.6-1.8 | 0.930 | 0.981 | 0.779 | 0.793 | 0.847 | 0.673 |
| 1.8-2.0 | 0.929 | 0.982 | 0.770 | 0.792 | 0.849 | 0.663 |
| 2.0-2.2 | 0.928 | 0.983 | 0.763 | 0.791 | 0.850 | 0.654 |
| 2.2-2.4 | 0.927 | 0.984 | 0.758 | 0.790 | 0.851 | 0.647 |
| 2.4-2.6 | 0.926 | 0.984 | 0.755 | 0.789 | 0.851 | 0.641 |
| 2.6-2.8 | 0.926 | 0.984 | 0.753 | 0.788 | 0.851 | 0.637 |

### Share of the control's excess over rung 3t reproduced by B, at 2.6-2.8 s

| quantity | 3t | B | control | share f | reading |
|---|---|---|---|---|---|
| total N_p | 1.6126 | 1.4683 | 2.0776 | -0.31 | does not |
| nu_t / start | 1.1111 | 0.9536 | 3.3318 | -0.07 | does not |
| stream-function M | 0.9255 | 0.9840 | 0.7527 | -0.34 | does not |

## Test B continued to 2.8 s: is standard k-epsilon stable, and does the offset persist?

**Stability** (rule set for this report: total N_p, nu_t and k each change by less than 2 % between 1.8-2.0 s and 2.6-2.8 s, and the stream-function M stays merged, >= 0.8, after 1.0 s):

| quantity | 0.8-1.0 s | 1.8-2.0 s | 2.6-2.8 s | change 1.8-2.0 -> 2.6-2.8 s |
|---|---|---|---|---|
| total N_p | 1.469 | 1.471 | 1.468 | -0.2 % |
| nu_t / start | 0.973 | 0.958 | 0.954 | -0.5 % |
| k / start | 0.875 | 0.872 | 0.871 | -0.2 % |
| stream-function M | 0.965 | 0.982 | 0.984 | range after 1.0 s 0.970-0.984 |

Standard k-epsilon in the two-phase solver **stays stable** to 2.8 s.

**Offset against rung 3t** (B / 3t − 1, per revolution):

| t (s) | lower | upper | total |
|---|---|---|---|
| 0.0-0.2 | -7.1 % | -8.4 % | -7.7 % |
| 0.8-1.0 | -9.3 % | -7.9 % | -8.6 % |
| 1.8-2.0 | -10.2 % | -7.3 % | -8.8 % |
| 2.6-2.8 | -10.4 % | -7.4 % | -9.0 % |

The offset **persists**: -7.7 % in the first revolution, -9.0 % at 2.6-2.8 s (rule set for this report: persists if still <= -5 %, gone if within ±2 %). nu_t / start at 2.6-2.8 s: B 0.954, 3t 1.111; k / start: B 0.871, 3t 1.239.

## Recommendation

**Proposed default for future two-phase runs: standard `kEpsilon` for the water phase with laminar air (`simulationType laminar; laminar { model Stokes; }`), instead of `mixtureKEpsilon`** — conditional on the 2.8 s result above.

- Why: with mixtureKEpsilon the gas-off control's torque rises +28.5 % and nu_t grows 3.3× over 2.8 s with no gas at all; the single-phase solver with the same numerics (test A) and the two-phase solver with standard k-epsilon (test B) do not. A turbulence model that drifts this way without gas cannot be trusted to give the gas's effect.
- Open point: B sits about 8 % below rung 3t in torque from the first revolution. Until that offset is explained, absolute N_p from the two-phase solver should be quoted against its own gas-off run (same solver, same model), not against the single-phase rungs.
- With gas, standard k-epsilon for water has no bubble-induced turbulence. v2606 offers `LaheyKEpsilon` (standard k-epsilon for the liquid plus a bubble-induced source) for that; it reduces to standard k-epsilon when there is no gas, so it fits the same gas-off check. Choosing between the two is a model decision for you.
- **The professor's reference case (`cases/reference/stirredTank_aeration_Ambr250_target`) uses `mixtureKEpsilon` for both phases** (constant/turbulenceProperties.water and .air), with `LaheyKEpsilon` (water) and `continuousGasKEpsilon` (air) left commented out as alternatives. Changing the model departs from the reference set-up, so it should be agreed with the professor; this is not changed in any case without your word.

