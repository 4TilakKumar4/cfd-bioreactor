## Bridge control B2b_zones: heights or zone extents and collars?

User 2026-11-21. **B2b_zones** = B2b (impellers at 24 / 54 mm, old rectangular blades, no shaft, boss or tube) with rung 3e-size rotor zones (impeller centre ± 8 mm, r 16 mm: z 16–32 and 46–62 mm, against B2b's fixed 17.37–30.63 and 47.37–60.63 mm) and rung 3e's hubs (`scripts/make_pbt_stl.py`: r 2.5 mm × 5.2 mm, against the 5 mm collars). Everything else is as B2b: mesh pipeline, surface set for 200 mL, schemes, 3,000 iterations (`scripts/build_case_v2.py --zone-half 0.008 --pbt-hubs`, `scripts/run_b2b_zones.sh`). B1 is rung 3e's mesh (impellers at 17 / 47 mm) with 37 °C water. Sources: `cases/bridge/*/checks.json`.

| | B1 (17 / 47 mm, rung 3e zones and hubs) | B2b (24 / 54 mm, v2 zones, collars) | **B2b_zones** (24 / 54 mm, rung 3e-size zones and hubs) | B2b_zones vs B2b | B2b_zones vs B1 |
|---|---|---|---|---|---|
| N_p lower | 0.7569 | 1.0220 | 1.0342 | +1.2 % | +36.6 % |
| N_p upper | 0.8019 | 0.7606 | 0.7698 | +1.2 % | -4.0 % |
| **N_p total** | 1.5588 | 1.7826 | 1.8040 | +1.2 % | +15.7 % |
| discharge angle, lower (° from straight down) | 30.0 | 63.3 | 64.6 | +1.3° | +34.6° |
| discharge angle, upper (°) | -3.5 | -3.1 | -4.1 | -1.0° | -0.7° |
| stream-function M | 0.982 | 0.989 | 0.991 | +0.002 | +0.009 |
| downward flow number 6 mm below the lower impeller (disc monitor) | 0.435 (z 11 mm) | 0.038 (z 18 mm) | 0.026 (z 18 mm) | -0.012 | -0.409 |
| P_ε / P_shaft | 0.765 | 0.724 | 0.720 | | |
| cells / mesh flag / checks | 249709 / WARN / OK-WARN | 222895 / PASS / OK | 239385 / PASS / OK | | |

(The disc-monitor merging index M_disc is kept out of this table: B1 0.948, B2b 0.998, B2b_zones 0.995; B1's discs sit at the rung 3 heights.)

**Result:** going back to rung 3e-size zones and hubs at the new heights changes the lower-impeller N_p by +1.2 % and the lower discharge angle by +1.3°. That is 5 % of the B1 → B2b change in N_p lower (+35 %). The near-radial discharge (65° against B1's 30°) and the almost-zero downward flow below the lower impeller remain. **The heights themselves cause the +35 % and the 63° discharge; the zone extents and the collars do not.** The remaining zone/collar effect of about 1 % is larger than the run-to-run differences seen between the two B2 runs (0.1 %), so it is small but real.

