# Power gate (night queue step B, automatic)

Evaluated 2026-12-04 19:25 by `scripts/queue_night_20261204.py` from `results/v3_checks.json` (steady MRF, k-ε, 250 mL, 441 rpm, baseline heights 23.8/53.8 mm, down-pumping). Targets: paper (Miranda et al. 2026) 1.58 without internals, 2.12 with pH probe and sparger line. The model always has the sparge tube.

| outline | N_p no probe | error vs 1.58 | N_p with probe | error vs 2.12 | within 10 % | within 20 % |
|---|---|---|---|---|---|---|
| ellipse | 1.414 | -10.5 % | 1.434 | -32.3 % | no | no |
| segment | 1.677 | 6.2 % | 1.686 | -20.5 % | no | no |

**Decision: STOP C, D, F: no outline within 20 % (or no trusted results); only E runs. Outline used from here on: segment.** Flag: power gate failed: best outline 'segment' 20.5 % off.
