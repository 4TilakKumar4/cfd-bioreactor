# LaheyKEpsilon gas-off check (test case `cases/rung4iL_gasOffLaheyKEpsilon`, PROVISIONAL)

Generated 2026-12-04 07:52 by `scripts/post/lahey_check.py`. Model results only; nothing is compared with measured data.

**Set-up.** Test B (`cases/rung4iB_gasOffKEpsilon`: reactingTwoPhaseEulerFoam, sparger closed, no gas, laminar Stokes air, water kEpsilon, rung 3 L1 start, staircase MRF zones, 300 rpm) with only the water model changed to LaheyKEpsilon (default coefficients), run 0–1.0 s. Floating-point trapping is off for this case: LaheyKEpsilon divides the gas phase's ε by its k (0/0 with laminar air) in a term that is multiplied by max(0.3 − α_water, 0) = 0 without gas (see the case README).

Simulated to t = 1.000 s (planned 1.0 s).

| t (s) | N_p total: 3t | B | Lahey | Lahey/B − 1 | ν_t/start: 3t | B | Lahey | k/start: 3t | B | Lahey | M: 3t | B | Lahey |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0-0.2 | 1.6068 | 1.4823 | 1.4823 | 0.999997412497127 | 1.020 | 0.990 | 0.990 | 1.112 | 0.922 | 0.922 | 0.963 | 0.966 | 0.966 |
| 0.2-0.4 | 1.6062 | 1.4492 | 1.4492 | 0.9999992873989254 | 1.044 | 0.985 | 0.985 | 1.180 | 0.885 | 0.885 | 0.961 | 0.950 | 0.950 |
| 0.4-0.6 | 1.6037 | 1.4588 | 1.4588 | 0.9999996532361412 | 1.064 | 0.981 | 0.981 | 1.202 | 0.879 | 0.879 | 0.951 | 0.950 | 0.950 |
| 0.6-0.8 | 1.6048 | 1.4657 | 1.4657 | 0.9999997170914584 | 1.077 | 0.977 | 0.977 | 1.215 | 0.876 | 0.876 | 0.943 | 0.959 | 0.959 |
| 0.8-1.0 | 1.6073 | 1.4692 | 1.4692 | 0.9999997312456383 | 1.088 | 0.973 | 0.973 | 1.223 | 0.875 | 0.875 | 0.938 | 0.965 | 0.965 |

Largest difference from test B over the bins: total N_p 0.00 %, ν_t 0.00 %, k 0.00 %, M 0.000.

Verdict (rule: every bin within 1 % for N_p, ν_t, k and 0.01 for M): without gas, LaheyKEpsilon **behaves like test B**.

Both runs sit below rung 3t in the same way if test B's offset (−7.7 % in the first revolution, `results/twophase_isolation.md`) carries over; the comparison that matters here is Lahey against B.
