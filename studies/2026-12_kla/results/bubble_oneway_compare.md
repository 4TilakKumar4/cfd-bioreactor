# One-way bubble model vs the two-phase run F at 300 rpm (15 % rule)

Generated 2026-12-07T13:24 by `scripts/oneway_check.py`. Two-phase `studies/2026-12_kla/cases/twophase/segment_m071_300rpm_tube20_2p` (fields 0.8, 0.9, 1, 1.1, 1.2, 1.282653 s; F's averaging window [0.78265253, 1.28265253]); one-way `studies/2026-12_kla/cases/bubble_oneway/segment_m071_300rpm_tube20_1way` (fields 5, 5.25, 5.5, 5.75, 6 s). Same mesh and source flow (`studies/2026-12_kla/cases/twophase_refs/segment_m071_300rpm_tube20`), 10 mL/min. d: F's d.air field (pressure-dependent, 3 mm at 1 bar); one-way fixed 3 mm. Both are model results: F is the reference for the one-way model, not measured data.

Excluded cells (222): one-way outlet cells (time-mean α > 1: 24), F's inlet cells (owner cells of the sparger faces: 24) and F's trapped cells (time-mean α > 0.3, not inlet: 194). They hold 6.5 % of the one-way gas and 10.1 % of F's gas. 'Without' removes the same cells from both models.

## 15 % rule

**one-way PASSES the 15 % rule: holdup whole tank -9 %, a whole tank -9 %, holdup without outlet, inlet and trapped cells -5 %, a without outlet, inlet and trapped cells -6 % -> F 400 rpm not needed.**

Rule (plan, Mon 7: one-way within 15 % of F, otherwise F at 400 rpm is queued), applied conservatively: holdup and a must both agree within 15 %, for the whole tank and without the excluded (outlet, inlet, trapped) cells.

| region | holdup F | holdup one-way | one-way / F | a F (m²/m³) | a one-way (m²/m³) | one-way / F |
|---|---|---|---|---|---|---|
| whole tank | 2.245e-04 | 2.040e-04 | 0.909 | 0.449 | 0.408 | 0.908 |
| without outlet, inlet and trapped cells | 2.018e-04 | 1.908e-04 | 0.945 | 0.404 | 0.382 | 0.945 |

(F holdup from its tank monitor over the window: 2.245e-04; from the fields above the value can differ slightly because only the written times are averaged.)

## By height (2 mm bins)

| z (mm) | α F | α one-way | a F | a one-way | ratio a | α F (excl.) | α one-way (excl.) | a F (excl.) | a one-way (excl.) | ratio a (excl.) | excluded cells |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0–2 | 1.00e-15 | 9.28e-17 | 2e-12 | 1.86e-13 | 0.09 | 1.00e-15 | 9.28e-17 | 2e-12 | 1.86e-13 | 0.09 |  |
| 2–4 | 1.00e-15 | 1.29e-14 | 2e-12 | 2.57e-11 | 12.83 | 1.00e-15 | 1.29e-14 | 2e-12 | 2.57e-11 | 12.83 |  |
| 4–6 | 1.00e-15 | 1.58e-12 | 2e-12 | 3.17e-09 | 1580.65 | 1.00e-15 | 1.58e-12 | 2e-12 | 3.17e-09 | 1580.65 |  |
| 6–8 | 1.11e-15 | 1.83e-10 | 2.23e-12 | 3.66e-07 | 164505.49 | 1.11e-15 | 1.83e-10 | 2.23e-12 | 3.66e-07 | 164505.49 |  |
| 8–10 | 3.22e-15 | 1.84e-08 | 6.45e-12 | 3.68e-05 | 5706299.02 | 3.22e-15 | 1.84e-08 | 6.45e-12 | 3.68e-05 | 5706299.02 |  |
| 10–12 | 6.02e-05 | 1.09e-04 | 0.121 | 0.218 | 1.81 | 6.02e-05 | 1.09e-04 | 0.121 | 0.218 | 1.81 |  |
| 12–14 | 3.86e-04 | 9.33e-04 | 0.774 | 1.87 | 2.41 | 2.54e-04 | 5.33e-04 | 0.509 | 1.07 | 2.09 | 35 |
| 14–16 | 3.43e-04 | 3.15e-04 | 0.688 | 0.63 | 0.92 | 3.02e-04 | 2.60e-04 | 0.606 | 0.521 | 0.86 | 11 |
| 16–18 | 2.06e-04 | 2.13e-04 | 0.412 | 0.427 | 1.04 | 2.06e-04 | 2.13e-04 | 0.412 | 0.427 | 1.04 |  |
| 18–20 | 2.01e-04 | 2.04e-04 | 0.403 | 0.407 | 1.01 | 2.01e-04 | 2.04e-04 | 0.403 | 0.407 | 1.01 |  |
| 20–22 | 2.07e-04 | 2.08e-04 | 0.416 | 0.415 | 1.00 | 2.07e-04 | 2.08e-04 | 0.416 | 0.415 | 1.00 |  |
| 22–24 | 2.17e-04 | 2.09e-04 | 0.435 | 0.419 | 0.96 | 2.17e-04 | 2.09e-04 | 0.435 | 0.419 | 0.96 |  |
| 24–26 | 2.22e-04 | 2.10e-04 | 0.445 | 0.421 | 0.95 | 2.22e-04 | 2.10e-04 | 0.445 | 0.421 | 0.95 |  |
| 26–28 | 2.17e-04 | 2.08e-04 | 0.434 | 0.416 | 0.96 | 2.17e-04 | 2.08e-04 | 0.434 | 0.416 | 0.96 |  |
| 28–30 | 2.12e-04 | 2.04e-04 | 0.424 | 0.407 | 0.96 | 2.12e-04 | 2.04e-04 | 0.424 | 0.407 | 0.96 |  |
| 30–32 | 2.06e-04 | 1.99e-04 | 0.413 | 0.399 | 0.97 | 2.06e-04 | 1.99e-04 | 0.413 | 0.399 | 0.97 |  |
| 32–34 | 2.07e-04 | 1.97e-04 | 0.415 | 0.394 | 0.95 | 2.07e-04 | 1.97e-04 | 0.415 | 0.394 | 0.95 |  |
| 34–36 | 2.05e-04 | 1.93e-04 | 0.41 | 0.386 | 0.94 | 2.05e-04 | 1.93e-04 | 0.41 | 0.386 | 0.94 |  |
| 36–38 | 2.00e-04 | 1.80e-04 | 0.4 | 0.36 | 0.90 | 2.00e-04 | 1.80e-04 | 0.4 | 0.36 | 0.90 |  |
| 38–40 | 1.99e-04 | 1.84e-04 | 0.399 | 0.368 | 0.92 | 1.99e-04 | 1.84e-04 | 0.399 | 0.368 | 0.92 |  |
| 40–42 | 1.99e-04 | 1.83e-04 | 0.399 | 0.367 | 0.92 | 1.99e-04 | 1.83e-04 | 0.399 | 0.367 | 0.92 |  |
| 42–44 | 1.98e-04 | 1.80e-04 | 0.396 | 0.36 | 0.91 | 1.98e-04 | 1.80e-04 | 0.396 | 0.36 | 0.91 |  |
| 44–46 | 1.99e-04 | 1.78e-04 | 0.397 | 0.355 | 0.89 | 1.99e-04 | 1.78e-04 | 0.397 | 0.355 | 0.89 |  |
| 46–48 | 2.06e-04 | 1.88e-04 | 0.413 | 0.376 | 0.91 | 2.06e-04 | 1.88e-04 | 0.413 | 0.376 | 0.91 |  |
| 48–50 | 2.41e-04 | 3.90e-04 | 0.483 | 0.78 | 1.62 | 2.41e-04 | 3.90e-04 | 0.483 | 0.78 | 1.62 |  |
| 50–52 | 5.18e-04 | 3.60e-04 | 1.04 | 0.721 | 0.70 | 4.47e-04 | 3.60e-04 | 0.894 | 0.721 | 0.81 | 27 |
| 52–54 | 9.95e-04 | 3.42e-04 | 1.99 | 0.684 | 0.34 | 6.92e-04 | 3.40e-04 | 1.39 | 0.68 | 0.49 | 95 |
| 54–56 | 6.32e-04 | 2.65e-04 | 1.26 | 0.529 | 0.42 | 4.11e-04 | 2.64e-04 | 0.822 | 0.528 | 0.64 | 54 |
| 56–58 | 2.00e-04 | 1.88e-04 | 0.4 | 0.376 | 0.94 | 2.00e-04 | 1.88e-04 | 0.4 | 0.376 | 0.94 |  |
| 58–60 | 1.84e-04 | 1.69e-04 | 0.368 | 0.339 | 0.92 | 1.84e-04 | 1.69e-04 | 0.368 | 0.339 | 0.92 |  |
| 60–62 | 1.82e-04 | 1.70e-04 | 0.365 | 0.339 | 0.93 | 1.82e-04 | 1.70e-04 | 0.365 | 0.339 | 0.93 |  |
| 62–64 | 1.77e-04 | 1.86e-04 | 0.353 | 0.372 | 1.05 | 1.77e-04 | 1.86e-04 | 0.353 | 0.372 | 1.05 |  |
| 64–66 | 1.83e-04 | 1.81e-04 | 0.366 | 0.362 | 0.99 | 1.83e-04 | 1.81e-04 | 0.366 | 0.362 | 0.99 |  |
| 66–68 | 1.77e-04 | 1.86e-04 | 0.355 | 0.372 | 1.05 | 1.77e-04 | 1.86e-04 | 0.355 | 0.372 | 1.05 |  |
| 68–70 | 2.47e-04 | 1.85e-04 | 0.495 | 0.371 | 0.75 | 2.47e-04 | 1.85e-04 | 0.495 | 0.371 | 0.75 |  |

Notes:
- The one-way model has no gas-liquid momentum coupling and a fixed d_b; F (two-way, Euler-Euler) also changes the liquid flow. A pass means the one-way model can stand in for F at the other conditions within 15 % on these quantities.
- The outlet cells are defined from the one-way field; F has no α > 1 cells (its α ≤ 1 by construction).
