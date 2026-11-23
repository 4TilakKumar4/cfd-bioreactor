# Ambr 250 blade-geometry sweep: summary (provisional)

2026-11-21. Single-phase steady RANS (MRF, standard k–ε, 37 °C water). Full report with all tables, sources and
assumptions: `results/geometry_sweep_report.md`. These are model results only; none has been compared with
measurements for this set-up.

## What was done

1. **Geometry corrected** to the best available information: impellers at 24 / 54 mm, a Ø4 mm shaft, hub collars,
   the bearing boss, and the sparge tube (route assumed from photos). The free surface is set per case so that each
   holds 200 mL.
2. **Bridge runs** isolated each change. Going from rung 3e to the corrected hardware (with the old rectangular
   blades) raises the total N_p from 1.561 to 1.788 (+14.6 %). Almost all of it (+99 % of the lower-impeller change)
   comes from the **impeller heights**. Adding the sparge tube accounts for about 5 % of that lower-impeller change,
   and the shaft with the boss for about −4 %.
3. **Blade sweep:** elephant-ear blades, pitch θ 30–45°, thickness t 1.0–1.5 mm, width w/D 0.30–0.50: 36 steady
   runs at 200 mL and 300 rpm. All 36 converged and passed the mesh, energy-balance and volume checks.

## Main findings

- **θ dominates.** N_p rises 4–6 % per degree of pitch near θ = 30°. The effect of width is 3–6 % per 0.1 w/D at
  θ = 30° and 6–15 % at 45°. Thickness has the smallest effect (≤ 3 % per 0.1 mm).
- **Matching 1.34 (both impellers):** five geometries lie within ±5 %, **all at θ = 30°**, the lowest pitch in the
  sweep. The fitted surfaces put the matching band at θ 30–34.5°. N_p alone does not pick one geometry: a steeper,
  narrower blade gives the same N_p as a shallower, wider one.
- **A 45° blade does not fit.** At 45° the simulated N_p is 2.16–2.75. If the real blade were 45°, the model would
  over-predict N_p by 61–105 % against 1.34 (47–87 % against 1.47). That gap is far larger than any geometry
  correction found here.
- **Candidates at 250 mL, 441 rpm** (frozen-flow passive tracer, slug at the surface):

  | candidate (θ, t, w/D) | N_p total | θ₉₅ whole volume, Sc_t 0.7 / 0.9 | θ₉₅ floor DO spot | slowest probe |
  |---|---|---|---|---|
  | **30°, 1.5 mm, 0.40** (best overall) | 1.337 | 3.6 / 3.8 s | 3.9 s | 4.2 s (near the surface by the wall) |
  | 30°, 1.5 mm, 0.30 | 1.300 | 3.7 / 4.1 s | 2.8–3.2 s | 3.8 s |
  | 30°, 1.2 mm, 0.50 | 1.280 | 3.4 / 3.6 s | 2.4 s | 3.9 s |
  | 30°, 1.0 mm, 0.50 | 1.239 | 3.3 / 3.6 s | 2.2–2.3 s | 3.7 s |

  Every mixing time at every probe is below the 4.4 s target (2.2–4.2 s). The probe positions are assumed.
- **Single impeller (117.5 mL, 441 rpm):** the lower impeller's N_p is 0.63–0.67 for all four candidates, 10–17 %
  under the ~0.75 target. The shortfall is similar for every blade, so its cause probably lies in something they
  share rather than in the blade choice. It has not been investigated.

## Questions that decide the next step

1. **Impeller heights:** are 24 mm and 54 mm correct? They account for nearly all of the hardware effect on N_p.
2. **Blade geometry:** can the real blade's pitch, width and thickness be measured? Is a pitch below 30° plausible?
   All of the matches sit at the edge of the sweep, so if it is, the sweep should be extended downward.
3. **Sparge-tube route:** it is assumed from photos. Its effect on N_p is small (about 5 %), but it matters for the
   later two-phase runs.
