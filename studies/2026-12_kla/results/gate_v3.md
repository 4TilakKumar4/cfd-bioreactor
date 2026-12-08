# Power gate on mesh 1.41 (geometry v3)

> Evaluated 2026-12-05 23:02 by `scripts/queue_20261205.py` from `results/v3_checks_m141.json` (cases `cases/v3_checks_m141/`): steady MRF, standard k-ε, 250 mL, 441 rpm, impellers at 23.8/53.8 mm, down-pumping, water at 37 °C, mesh background scale 1.41 (within ~1 % of mesh 2.0, `results/meshstudy4_report.md`). Targets: Miranda et al. (2026), measured: **1.58** baffled without internals, **2.12** with pH probe and sparger line. Nothing was tuned to these values. The model always has the sparge tube. Model results only.

## N_p against the targets

| outline | pH probe | N_p lower | N_p upper | **N_p total** | target | error | cells | checks | mesh 1.0 raw / scaled ×1.066 (estimate) |
|---|---|---|---|---|---|---|---|---|---|
| ellipse | no | 0.814 | 0.672 | **1.485** | 1.58 | -6.0 % | 798710 | OK | 1.414 / 1.508 |
| ellipse | yes | 0.820 | 0.685 | **1.505** | 2.12 | -29.0 % | 858053 | OK | 1.434 / 1.529 |
| segment | no | 1.010 | 0.771 | **1.781** | 1.58 | +12.7 % | 802160 | OK | 1.677 / 1.788 |
| segment | yes | 1.023 | 0.771 | **1.793** | 2.12 | -15.4 % | 871482 | OK | 1.686 / 1.798 |

The mesh-1.0 column repeats the 2026-12-04 gate values (`results/power_gate.md`). The scaled value uses the factor 1.906/1.788 measured at 200 mL and 300 rpm, so at 250 mL and 441 rpm it is an estimate; the mesh-1.41 values are the ones the gate uses.

## Gate decision

| outline | within 10 % on both | within 20 % on both | largest error | mean error |
|---|---|---|---|---|
| ellipse | no | no | 29.0 % | 17.5 % |
| segment | no | yes | 15.4 % | 14.1 % |

**Decision: CONTINUE, FLAGGED: no outline within 10 %; the better one is within 20 %.** Flag (carried into every report): power gate (mesh 1.41): best outline 'segment' is 15.4 % off (between 10 and 20 %).

**Baseline outline from here on: segment.**

## Effect of the pH probe on N_p

| outline | N_p without probe | N_p with probe | model probe effect | measured (paper) |
|---|---|---|---|---|
| ellipse | 1.485 | 1.505 | +1.3 % | +34 % (1.58 → 2.12) |
| segment | 1.781 | 1.793 | +0.7 % | +34 % (1.58 → 2.12) |

**Finding: the model's probe effect stays far below the measured +34 %** (ellipse, segment). Likely causes:
- the assumed probe dimensions and position (d 5 mm, axis at r 22 mm, azimuth 135°, tip at 0.45 H_L; all assumed in `config/geometry_v3.yaml`, not taken from the paper), and the 'sparger line' of the paper, which the model treats as always present;
- the steady k-ε MRF model's limited response to internals: a slender baffle-like obstacle mostly adds unsteady wake and vortex-shedding losses, which a steady RANS solution captures only partly.
Consequence: ε, and so k_L, may be under-predicted for the real vessel with its probe. The bubble-size calibration at 300 rpm will partly absorb this (it fits the overall k_La), but not its change with speed.
