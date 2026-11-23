# Rung 4 viscous torque offset: check of the coded two-phase force object (2026-11-20)

**Question.** From the first step, rung 4's viscous impeller torque is about 1.5× that of rung 3 L1 (`results/rung4_torque_turb.md`). Is the coded force object `impellerForces2p` (`cases/common/functions.twoPhase`) wrong?

**Recorded conclusion (2026-11-20).** The ~1.5× viscous offset of rung 4 relative to rung 3 L1 is a **flow difference, not a force-object error**. The two-phase solver's near-wall water velocity gradient is about 45 % steeper on the same cells, with or without gas. **Its cause is open.**

**Answer.** No. The object's viscous formula is the stock one. The extra viscous torque is in the flow: the two-phase solver's near-wall water velocity is steeper, with or without gas.

## Checks (all on the same L1 cells; impeller patches have the same faces and deltaCoeffs)

1. **Formula against the stock `forces` object, rung 3 L1 single phase, iteration 3000** (`simpleFoam -postProcess` on a scratch copy):
   - The coded form, S_f · [−μ_eff dev(twoSymm(∇U))_b], gives viscous M_z lower −1.3918267e-06 and upper −1.427972e-06 N m. The stock forces object gives exactly these values.
   - Replacing the wall-normal part of the boundary gradient by snGrad(U) changes nothing (|Δ∇U_b| ≤ 4e-13). In v2606 `fvc::grad` already applies that correction on boundaries.
   - μ_eff uses the wall-function ν_t (nutkWallFunction) in both. The plain wall shear −μ_eff |S_f| snGrad(U) gives 3.5 % less, because it omits the tangential-gradient terms.
2. **The same integral, with rung 3's inputs (ν = 1e-6, ρ = 1000, α = 1, ν_t = 0), on two-phase fields:**

   | field | viscous M_z lower (ν only) | / rung 3 L1 (ν only, −1.354e-06) |
   |---|---|---|
   | rung 3 L1, iteration 3000 | −1.354e-06 | 1 |
   | rung 4 gassed, 0.1 s | −1.954e-06 | 1.44 |
   | rung 4 gassed, 2.767 s | −1.922e-06 | 1.42 |
   | rung 4c gas-off control, 0.0506 s | −1.987e-06 | 1.47 |

   So (U_wall − U_cell)/d is about 45 % larger in the two-phase solver, with no gas present.
   - The wall velocity (ω×r, from MRF) is the same: mean |U_b| on the blades is 0.2422 m/s in both.
   - Wall ν_t.water is higher than rung 3's (blades 5.5e-8 at 0.1 s, 1.6e-7 at 2.77 s, against 2.2e-8), but it is only 2–16 % of ν, so it adds at most 3–16 % to μ_eff.
   - The coded object reads −2.23e-06 at the control's first step (t = 1.2e-5 s), so the offset is there from the start-up pressure transient onwards.
3. **Transient single-phase MRF on the same cells keeps the steady value.** rung3t_staircase (pimpleFoam, stock forces) gives a lower viscous M_z of −1.36e-06 to −1.38e-06 from 0 to 2.8 s, against −1.39e-06 steady. So running transient isn't the cause; something in the two-phase solver is (`postProcessing/impeller*Forces/0/moment.dat`).
4. **Recomputing rung 4 with the edited object** (`reactingTwoPhaseEulerFoam -postProcess` on the saved fields 0.1–0.327 s and 2.43–2.77 s): the viscous M_z matches the in-run record to 7 digits. At 2.767 s the lower impeller gives −2.19700935e-06 against −2.19700977e-06 in the run. The total differs by ≤ 0.04 %, because the run record is one step later.

## What was changed

- `cases/common/functions.twoPhase`: the wall-normal part of the boundary gradient is now set to snGrad explicitly, as forces.C gets it. The result is identical today, but the object no longer depends on the gradient scheme's boundary treatment. There's a comment with this check.
- The gas-off control resumes with this object, and its first 0.05 s needs no recomputation: the numbers can't differ (check 4). The force record has no switch point to mark.

## Consequences

- **Gassed against gas-off control:** the offset is the same in both, so it cancels. This is the comparison that isolates the gas.
- **Rung 4 against rung 3 L1:** the viscous part carries a +45 % offset from the solver. Viscous torque is 4–5 % of the total, so that is about 2 % of total N_p. The rung 4 torque rise is 93–95 % pressure.
- **Not resolved:** why the two-phase solver's near-wall water velocity is steeper. Candidates are its momentum and pressure coupling at walls, the mixtureKEpsilon near-wall k, and the start-up transient. Which one it is doesn't change the gassed/control comparison.
