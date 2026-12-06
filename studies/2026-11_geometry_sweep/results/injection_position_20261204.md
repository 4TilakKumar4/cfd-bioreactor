# Injection-position test: tracer injected low vs at the surface (24/54 mm, AMI)

> Candidate th30_t1.5_w0.40 at 250 mL, 441 rpm, impellers 24/54 mm, rotating mesh (AMI), k-ε. Model results only; nothing is compared with measured data. PROVISIONAL.

Generated 2026-12-04 18:37 by `scripts/inject_report_20261204.py`.

**Set-up.** Both tracers start from the same settled flow (t = 16.5865 s of the AMI run) and use the same slug (C = 1 in a 4 mm sphere), probes, Sc_t 0.7 / 0.9 and stop rule (every probe and the volume CoV within the 5 % band for 2 s, at least 6 s; cap: surface 10 s, low 12 s). Surface: slug centre on the axis 3 mm below the free surface. Low: slug centre at (-0.0056569 -0.0056569 0.016873) m = r 8 mm, 2 mm below the lower impeller's lowest blade point (z 18.87 mm), azimuth 225° (opposite the sparge tube at 45°, so the slug does not overlap it). θ₉₅ = last time the signal leaves the ±5 % band, from the injection. 'Not reached' = still outside the band at the end of the run.

## Sc_t 0.7

| θ₉₅ (s) | surface injection | low injection | low − surface | low vs 4.4 s |
|---|---|---|---|---|
| floor (DO probe) | 9.40 | 5.58 | -3.83 | +27 % |
| between the impellers | 6.89 | 2.70 | -4.19 | -39 % |
| surface, near the wall | 8.83 | 3.33 | -5.50 | -24 % |
| **whole volume (CoV ≤ 5 %)** | 8.57 | 5.56 | -3.02 | +26 % |

Run length after injection: surface 10.00 s, low 7.65 s; tracer mass drift: surface -0.05 %, low +0.18 %.

## Sc_t 0.9

| θ₉₅ (s) | surface injection | low injection | low − surface | low vs 4.4 s |
|---|---|---|---|---|
| floor (DO probe) | 9.45 | 5.57 | -3.89 | +27 % |
| between the impellers | 6.91 | 3.63 | -3.28 | -18 % |
| surface, near the wall | 8.92 | 2.70 | -6.22 | -39 % |
| **whole volume (CoV ≤ 5 %)** | 8.94 | 5.62 | -3.32 | +28 % |

Run length after injection: surface 10.00 s, low 7.65 s; tracer mass drift: surface -0.05 %, low +0.32 %.

Flow during the low-injection run: N_p total 1.4834 (surface run's settled window: 1.4834); FOAM FATAL / NaN in the logs: False.

