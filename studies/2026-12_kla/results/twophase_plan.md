# Step F plan: two-phase reference run (NOT started; waits for the user's go-ahead)

Written 2026-12-05 21:30. Script: `scripts/twophase_v3.py all SRC` (built and tested on 4 Dec: 43 steps, inflow 10.00 mL/min,
no NaN). Set-up as in the script docstring: reactingTwoPhaseEulerFoam, water at 37 °C with LaheyKEpsilon, laminar air,
10 mL/min through the off-axis tube, degassing top, pure-water torque reference, cylindrical MRF zones, 4 ranks.

## Stop rule (user 2026-12-05, now in the script)
First 0.2 s, then the checks (gas balance < 10 %, inflow within 5 %, alpha ≤ 1.001, |U| < 5 × tip speed, no NaN). Then it
continues until holdup (volume-mean alpha.air) **and** gassed N_p (lower + upper) each change by **< 2 %** between the last
two 0.25 s windows. Minimum 1.0 s, cap 3 s; checked every 5 min. Results are averaged over those two windows.

Applied to the gassed rung 4 run (`cases/rung4_ambrBlades2p`), the rule would have been met at about **2.25 s**. Holdup was
within 2 % from 1.0 s, but gassed torque kept drifting by 2–4 % per window until about 2.0–2.25 s. Rung 4 started from a
mapped single-phase field, as F will. So expect the stop between 1.0 s and about 2.25 s, and the 3 s cap as the worst case.

## One-way reference (same mesh as F)

| F mesh | source case (single phase, segment, probe, 200 mL, 300 rpm) | cells | steady N_p |
|---|---|---|---|
| 0.71 | `cases/uncertainty/mesh4_s071` (four-mesh study) | 163,300 | 1.707 (raw); 1.906/1.707 scaling not measured, mesh 0.71 reads ~10 % low |
| 1.0 | `cases/uncertainty/mesh_medium` (step E production case) | 344,712 | 1.788 raw / 1.906 scaled (×1.066) |

Both sources use the **segment** outline. If the gate on mesh 1.41 picks ellipse, F would need a new single-phase source
case for ellipse on the chosen mesh first (~0.3 h on mesh 0.71, ~0.8 h on mesh 1.0).

## Wall-time estimates (4 ranks; to be replaced by the timing test)
Basis: rung 4 measured 0.75 s per step on 169,576 cells at a median dt of 6.7e-5 s (13,085 wall s per simulated second;
`cases/rung4_ambrBlades2p/log.reactingTwoPhaseEulerFoam*`). Scaled by cell count; the range covers dt equal to rung 4
(low end) or half of it (high end), because the v3 blade cells may be smaller.

| mesh | cells | wall s per simulated s | stop at 1.0 s | stop at ~2.25 s (rung 4 behaviour) | cap 3 s |
|---|---|---|---|---|---|
| **0.71** | 163k | ~10,700–21,000 | **3–6 h** | **7–13 h** | 9–18 h |
| **1.0** | 345k | ~23,000–46,000 | **6.5–13 h** | **14–29 h** | 19–38 h |
| 1.41 (for comparison) | 801k | ~74,000–150,000 | 21–42 h | 46–94 h | 62–125 h |

Mesh 0.71 reads N_p about 10 % low against the extrapolated limit in single phase (`results/meshstudy4_report.md`), so
gassed N_p on mesh 0.71 should be compared with its own one-way value (ratio gassed/gas-free), not with the targets.

## Timing test plan (needs the 4 cores; after D or when you say)
1. Build the F case on each candidate mesh (`twophase_v3.py build SRC`; ~1 min each, no run).
2. Run each for 0.03 s of simulated time on 4 ranks (the dt ramp from 1e-5 settles within ~0.01 s at maxCo 0.5). Expect
   ~10 min on mesh 0.71 and ~20 min on mesh 1.0, plus ~1 min compiling the torque monitor.
3. From the second half of each log: seconds per step and settled dt -> wall s per simulated s -> the three columns above.
4. Then the test cases are moved aside (not deleted) and F, if you approve, starts from a fresh build.
Total about 35–45 min, with nothing else running on the 4 cores.

## Timing test result (2026-12-06 05:33; replaces the estimates above)

Source: `results/twophase_timing.json` (cases in `cases/twophase/_timing/`, 0.03 s each on 4 ranks, second half of the steps). Mesh 1.0 timing uses the segment case `cases/uncertainty/mesh_medium` (cost only).

| mesh | cells | steps | s per step | settled dt (median, s) | wall s per simulated s | stop at 1.0 s | stop at ~2.25 s | cap 3 s |
|---|---|---|---|---|---|---|---|---|
| 0.71 | 163300 | 780 | 0.81 | 3.57e-05 | 22944 | 6.4 h | 14.3 h | 19.1 h |
| 1.0 | 344712 | 1804 | 1.87 | 1.37e-05 | 118984 | 33.1 h | 74.4 h | 99.2 h |

The 0.2 s checks add the restart overhead (~1 min). dt may drift once the bubble plume develops; the 0.2 s check re-measures the rate.
