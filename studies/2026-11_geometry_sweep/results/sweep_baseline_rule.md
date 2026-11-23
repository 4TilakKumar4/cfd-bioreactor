## Sweep baseline: which sparge-tube position, and why (decided 2026-11-20 23:42 by `scripts/tube_rule.py`)

Lower-impeller N_p, B1 0.7569 -> B2 1.0235: change **+0.2666** (+35.2 %). Steps (`cases/bridge/*/checks.json`; the B2 step is the run now kept as `cases/bridge/B2_clear1.00`, same tube height as the splits):

| step | ΔN_p lower | share of the change |
|---|---|---|
| heights (B1 -> B2b) | +0.2651 | +99 % |
| shaft and boss (B2b -> B2a) | -0.0118 | -4 % |
| tube, outlet r = 15 mm (B2a -> B2c) | +0.0144 | +5 % |
| tube outlet r = 15 -> 8 mm (B2c -> B2) | -0.0011 | -0 % |

Geometry steps (heights + shaft/boss): **95 %** of the change; tube steps by size (|tube in| + |tube length|): **6 %** of |change|.

**Rule applied: geometry effect.** At least two-thirds of the change comes from the heights and the shaft/boss, and the tube steps carry at most one-third. So the change isn't tied to the assumed tube position, and the sweep runs on the **B2 hardware as specified** (sparge outlet at r = 8 mm, under the blades).

