# Larger pH-probe test, mesh 1.41 (user 2026-12-05 item 5; probes moved 2026-12-06)

Steady MRF k-ε, **segment** outline (the power gate's choice), baseline heights 23.8/53.8 mm, 250 mL, 441 rpm, down-pumping, water at 37 °C, mesh background scale 1.41. Probe tip at z = 0.45 H_L, azimuth 135°. Model results only.
Generated 2026-12-06 15:14 by `scripts/queue_20261206b.py`. Sources: `results/probe_test_v3.json` (cases `cases/probe_test/`); no-probe and d 5 mm values from `results/v3_checks_m141.json` (the mesh-1.41 gate).

**Finding (recorded 2026-12-07, user decision): Ø8 and Ø10 mm probes add 0.1 to 1.4 % to N_p in the model (table below), against the measured +34 %. Probe size and position do not explain the gap; probe work is stopped.**

Measured probe effect (Miranda et al. 2026, down-pumping, 250 mL): N_p 1.58 -> 2.12, **+34 %**. The paper's probe set includes the sparger line; the model's no-probe case also has the sparge tube, so the model effect is the probe alone.

| case | probe d (mm) | axis r (mm) | nominal clearance to the rotor zone (mm) | N_p total | vs no probe | measured | status |
|---|---|---|---|---|---|---|---|
| no probe (gate) | - | - | - | 1.781 | - | 1.58 | OK |
| d 5 mm (gate) | 5 | 22 | 3.5 | 1.793 | +0.7 % | +34 % | OK |
| d8_r22 (run 2026-12-06 04:44) | 8 | 22.0 | 2.00 | 1.791 | +0.5 % | +34 % | OK |
| d10_r22p1 (moved 0.1 mm outward from r 22 mm (meshed clearance there 0.955 mm < 1 mm)) | 10 | 22.1 | 1.10 | 1.806 | +1.4 % | +34 % | OK |
| d8_r21p1 (moved 0.1 mm outward from r 21 mm (meshed clearance there 0.982 mm < 1 mm); substitute for the requested r 18 mm) | 8 | 21.1 | 1.10 | 1.783 | +0.1 % | +34 % | OK |

Notes:
- First try (2026-12-06 04:50 / 04:56): d 10 mm at r 22 mm and d 8 mm at r 21 mm were nominally at exactly 1 mm clearance; the meshed clearances were 0.955 and 0.982 mm, below the 1 mm rule, so they were not run. Moved 0.1 mm outward (user).
- The requested r 18 mm with d 8 mm is not possible: the probe would cross the upper rotor zone (r 16 mm, z 46.4–61.2 mm).
- N_p from steady MRF on mesh 1.41 (~1–1.5 % mesh uncertainty, results/meshstudy4_report.md).
