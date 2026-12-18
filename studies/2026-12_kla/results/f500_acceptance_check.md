# F 500: acceptance check (user rule 2026-12-08) — NOT usable

Generated 2026-12-08 11:15 by hand from a reconstructed copy of `cases/twophase/segment_m071_500rpm_tube20_2p` (saved times 1.0–1.9 s;
running case untouched until the stop). Analysis: `scripts/twophase_v3.py` `trapped()` unchanged (the 300 rpm method: cells with
α > 0.3, excluding the sparger's own face cells). Model results only.

**Rule set by the user in advance:** accept and stop if (a) the free-gas holdup (without trapped and inlet cells) changes by < 2 %
between the last two 0.25 s windows and (b) the trapped cells account for ≥ 80 % of the continuing gas build-up; otherwise stop now and
mark 500 rpm two-phase not usable.

## Result: both conditions fail → F 500 stopped at t ≈ 1.9 s (stopAt writeNow, 11:13), 500 rpm two-phase NOT usable

- (a) free-gas holdup, windows {1.5, 1.6} s → {1.7, 1.8, 1.9} s: 2.035e-4 → 2.126e-4, **+4.5 %** (> 2 %). With 1.4 s in the first
  window: +4.9 %. Free-gas a changes by the same amount.
- (b) build-up rates (linear fit), last 0.5 s (1.4–1.9 s): whole tank +4.35e-5 /s, trapped +1.26e-5 /s, free +3.09e-5 /s →
  trapped cells **29 %** of the build-up (< 80 %). From 1.0 s: 36 %.
- Reason: the build-up is mostly in the free gas, not in the pocket: the dispersed gas inventory itself keeps rising
  (about 15 % per second of its value over the last 0.5 s), so the run had not settled. Gas balance from the monitors: in 10.0 mL/min,
  out through the surface 9.5 mL/min at 1.88 s (topGas), the difference accumulating.

| t (s) | trapped share | trapped cells | holdup whole | holdup free | trapped holdup | a whole (m²/m³) | a free (m²/m³) |
|---|---|---|---|---|---|---|---|
| 1.0 | 7.3 % | 127 | 2.075e-4 | 1.903e-4 | 1.51e-5 | 0.416 | 0.381 |
| 1.1 | 7.0 % | 128 | 2.116e-4 | 1.947e-4 | 1.47e-5 | 0.424 | 0.390 |
| 1.2 | 7.3 % | 148 | 2.149e-4 | 1.972e-4 | 1.55e-5 | 0.430 | 0.395 |
| 1.3 | 9.8 % | 177 | 2.191e-4 | 1.957e-4 | 2.13e-5 | 0.439 | 0.392 |
| 1.4 | 9.1 % | 179 | 2.231e-4 | 2.007e-4 | 2.02e-5 | 0.447 | 0.402 |
| 1.5 | 9.7 % | 181 | 2.274e-4 | 2.034e-4 | 2.19e-5 | 0.455 | 0.407 |
| 1.6 | 11.3 % | 207 | 2.316e-4 | 2.036e-4 | 2.59e-5 | 0.464 | 0.408 |
| 1.7 | 10.4 % | 209 | 2.360e-4 | 2.094e-4 | 2.44e-5 | 0.472 | 0.419 |
| 1.8 | 10.8 % | 209 | 2.404e-4 | 2.126e-4 | 2.56e-5 | 0.481 | 0.426 |
| 1.9 | 11.1 % | 231 | 2.449e-4 | 2.157e-4 | 2.71e-5 | 0.490 | 0.432 |

Inlet face cells hold 2.2e-6 (about 1 % of the gas) at every time. Trapped share = share of the gas outside the inlet cells.

## Where the high-α cells are (t = 1.9 s)

- 213 cells (10.0 % of the gas) at the upper impeller's blade roots: centroid r 3.8 mm, z 52.3 mm (r 2.4–5.8 mm, z 50.9–53.5 mm),
  α max 0.75. Same place as the F 300 pocket (centroid r 4.6 mm, z 53.5 mm; results/hub_pocket_geometry_check.md).
- 18 cells (1.2 %) beside the sparge-tube outlet (r 19.9 mm, z 13.2 mm), α max 0.46, as at 300 rpm.
- The pocket grew from 127 to 231 cells between 1.0 and 1.9 s (about 50–70 % per second of its own volume); at 300 rpm it levelled
  off at 10.4–11 % from 0.8 s.

## Not done

No 500 rpm two-phase comparison: the holdup ratio 500/300, F vs one-way, stays open (the one-way trend is untested by two-phase at
500 rpm). F 300 (accepted with caveat) is unchanged.

## F 400: deliberately not run (user 2026-12-09)

The queue rule (start F 400 when the 500 rpm check fails) was overridden on purpose: S2b already matches 400 rpm (+0.1 σ against
Table 2, `results/s2b_breakup.md`), F 400 would probably not settle in the time left (F 500 did not), and a 400 rpm run would not
test the 500 rpm gap. F 500's last fields are used only as a lower bound (`results/f500_lower_bound.md`) and in a lower-bound
what-if for the 500 rpm kLa (`results/f500_whatif.md`; not a calibrated prediction).
