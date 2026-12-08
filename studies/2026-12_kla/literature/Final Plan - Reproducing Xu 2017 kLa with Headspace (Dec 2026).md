---
title: "Final plan: reproducing Xu et al. (2017) kLa with a headspace model"
tags:
  - plan
  - kLa
  - xu2017
  - headspace
  - ambr250
project: "[[CFD Bioprocess Control]]"
related:
  - "[[Meeting Brief - Reproducing Xu 2017]]"
  - "[[Project Narrative - Ambr 250 CFD (Nov 2026)]]"
  - "[[Insights and Plan - Ambr 250 CFD (Tilak, 27 Nov 2026)]]"
  - "[[Concept - Calibrating Ambr 250 Geometry Under Uncertainty]]"
  - "[[Paper - Miranda et al 2026 Ambr 250 Mixing and Power]]"
created: 2026-12-04
updated: 2026-12-05 (schedule revised: gate on mesh 1.41, two-phase on mesh 0.71, F at 400 rpm conditional)
deadline: 2026-12-13
---

# Final plan: reproducing Xu et al. (2017) kLa with a headspace model

> [!abstract] The plan in one paragraph
> Reproduce Xu's measured kLa by simulating **the measurement itself**, not a steady "kLa". CFD supplies the transfer coefficients (bubbles and free surface) at each operating point; a small ODE model then reproduces Xu's 30-minute gassing-in experiment, with the **headspace oxygen rising from a nitrogen-rich start**; the simulated DO curve is fitted exactly as Xu fitted theirs (20 to 80 % DO). The **surface coefficient is calibrated on Xu's headspace-only data** (no bubbles) and the **bubble part on one sparged point**, and everything else is predicted. To fit before 13 December, bubble statistics come from one-way-coupled runs on the single-phase flow, checked against one full two-phase run.

---

## 1. What has to be reproduced

All from Xu et al. (2017) [^xu]: water, 200 mL, 37 °C, pumping down; dynamic method (nitrogen until DO < 5 %, then air), DO logged every 12 s by a fluorescence spot on the vessel base, kLa = slope of ln(DO_sat − DO) between **20 and 80 % DO**; reproducibility within 10 %.

| Target | Conditions | Measured | Role in this plan |
|---|---|---|---|
| **Table 2, "kLa model"** | 0.04 vvm sparge (10 mL/min), **no headspace flow**; 300 / 400 / 500 rpm | **2.0 / 2.4 / 3.7 h⁻¹** | Main target: calibrate bubbles at 300 rpm, predict 400 and 500 |
| **Fig. 1b** | Headspace air only (2.5, 5, 10 mL/min), no sparging, several speeds | read from figure | Calibrate and test the **surface** model, with no bubbles |
| **Fig. 1a** | Sparge 6 and 20 mL/min at 450 rpm (duplicates) | 2.12 ± 0.16 and 4.60 ± 0.15 h⁻¹ | Extra predictions (gas-rate dependence) |
| **Fig. 1d** | kLa = 0.31 (P/V)^0.25 G_g^0.61 | regression | Check the predicted exponents |

**Data step:** digitise Fig. 1a and 1b (e.g. with WebPlotDigitizer) into `data/xu2017_fig1a.csv` and `fig1b.csv`, recording the reading uncertainty.

---

## 2. Why a hybrid model, and why it is justified

| Timescale | Value | Source |
|---|---|---|
| CFD run length that is affordable | seconds | my runs |
| Liquid mixing time | 4 to 9 s | Sartorius [^sart]; my AMI runs |
| Headspace refresh at 10 mL/min (150 mL headspace) | **15 min** | 350 mL total [^sart] − 200 mL liquid |
| Oxygen transfer time 1/kLa at 2 h⁻¹ | **30 min** | Xu [^xu] |

Three consequences (my calculations):
1. **The liquid is well mixed for DO.** Mixing (seconds) is about 200 × faster than transfer (half an hour), so one DO value represents the liquid; the base-mounted probe position and its < 2 s response do not matter.
2. **The headspace changes during the measurement.** It refreshes on the same timescale as the measurement, starting nitrogen-rich, so the surface driving force grows during the fit window. A model with the headspace fixed at air would over-predict the surface part.
3. **Bubbles hardly lose oxygen.** At kLa ≈ 2 h⁻¹ the liquid absorbs under 1 % of the sparged oxygen, so bubble gas can be taken as air.

So the slow dynamics (headspace, DO) go in an ODE, and the CFD only needs to deliver steady transfer coefficients. A full CFD of the 30-minute experiment is neither affordable nor necessary.

---

## 3. The model

### 3.1 Liquid dissolved oxygen

$$
\frac{dC}{dt} = k_La_b\,\big(C^*_{\text{air}} - C\big) + k_La_s\,\big(C^*_h(t) - C\big)
$$

- k_La_b: bubble contribution; k_La_s = k_{L,s} A_s / V_L: surface contribution (A_s surface area, V_L 200 mL).
- C*: saturation concentrations from Henry's law at 37 °C [^sander], corrected for water vapour (about 6.3 kPa at 37 °C, standard tables), with C*_h(t) from the headspace oxygen fraction.

### 3.2 Headspace (well mixed, V_h = 150 mL)

$$
V_h \frac{dy_h}{dt} = Q_b\,y_b + Q_{hs}\,y_{hs} - (Q_b + Q_{hs})\,y_h \;-\; \text{(O}_2\text{ absorbed at the surface, small)}
$$

- y_h: headspace O₂ fraction; Q_b, y_b: gas leaving the liquid from the bubbles (≈ sparge flow, ≈ air); Q_hs, y_hs: headspace inlet (Fig. 1b only).
- **Initial state** after the nitrogen step: liquid DO < 5 %, headspace y_h(0) **unknown, near zero**. This is an uncertain input: run y_h(0) = 0, 5 and 10 % of air as a sensitivity, and ask the professor how Xu's protocol handled the headspace.

### 3.3 Coefficients from CFD

| Coefficient | From | Formula |
|---|---|---|
| k_La_b | two-phase or one-way bubble field | Σ over cells of k_L·a, with a = 6α/d_b and k_L from the Higbie / Kolmogorov form used by Xing et al. (Eq. 5), D_O₂ = 3.05 × 10⁻⁹ m²/s at 37 °C [^xing] |
| k_{L,s} | single-phase ε in the cells just under the surface | eddy-cell (surface-renewal) form k_{L,s} = c_s √D (ε/ν)^{1/4}, averaged over the surface, with one constant c_s [^lamont] |

**Two calibrated constants only:** c_s (surface) and d_b (bubble size). Starting value for d_b from the orifice estimate (2.8 to 4.4 mm for a 0.5 to 2 mm opening) [^xing].

### 3.4 Simulated measurement

Integrate the ODEs for 30 to 45 minutes, sample DO every 12 s, fit ln(DO_sat − DO) between 20 and 80 % DO, exactly as Xu. The output is the **apparent kLa**, comparable with Xu's numbers. Report also the "true" k_La_b + k_La_s, to show how much the headspace dynamics bias the measurement.

---

## 4. CFD set-up

| Item | Choice | Note |
|---|---|---|
| Geometry | Ambr 250 at 200 mL, baffled (6.35 mm), two EE impellers D = 26.2 mm (D/T 0.43), shaft, boss, off-axis sparge tube, **plus a pH probe** for the kLa runs | From Miranda et al. 2026 [^miranda]: internals raise N_p by 40 to 50 % and lengthen mixing, and Xu's vessels contained them |
| Impeller heights | **Baseline: lower impeller centre at 23.8 mm** (C/T 0.39 [^miranda]), upper at about 54 mm (30 mm spacing, spec); **sensitivity: 17/47 mm** | C/T 0.39 matches the spec drawing; the manual's 17 mm may be measured to the blade bottom (17 + W/2 ≈ 23 mm), to confirm |
| Blade | **EE blade, α = 30°, impeller height W = 0.45 D = 11.8 mm** [^miranda]. A short family of blades with this W (thickness 1.0 to 1.5 mm, two planform variants) replaces the sweep candidate, whose height is only about 6 mm | The sweep did not cover full-size blades |
| Fluid | Water at 37 °C: ρ 993.3 kg/m³, ν 6.96 × 10⁻⁷ m²/s, σ 0.070 N/m | |
| Top | Rigid flat lid (Froude number 0.07 to 0.18 at 300 to 500 rpm: surface nearly flat) | Lid turbulence treatment tested (section 6) |
| Rotation | Steady MRF for maps; ε near the surface checked against the AMI runs | AMI changed near-surface mixing strongly |
| Turbulence | Single phase: k-ε. Two phase: `LaheyKEpsilon` water + laminar air | `mixtureKEpsilon` ruled out by my tests |
| Bubbles | **One-way coupled** dispersed gas on the frozen single-phase flow for all conditions; **one two-way two-phase run at 300 rpm** to check it | Holdup is only ~3 × 10⁻⁴, so the gas barely changes the liquid flow; the check confirms or refutes this |

The one-way approach turns each sparged condition from ~30 hours into under an hour, which is what makes the schedule possible.

---

## 5. Calibration and validation protocol

| Step | Data | Calibrates | Then predicts |
|---|---|---|---|
| **S1 surface** | Fig. 1b, one headspace flow at one speed | c_s | the other Fig. 1b points |
| **S2 bubbles** | Table 2 at 300 rpm (2.0 h⁻¹) | d_b | 400 and 500 rpm (2.4, 3.7 h⁻¹) |
| **S3 gas rate** | Fig. 1a, 450 rpm, 6 and 20 mL/min | nothing | 2.12 and 4.60 h⁻¹ |
| **S4 trends** | Fig. 1d | nothing | exponents on P/V and G_g |

**Gate before S1 (power number):** measured, friction-free, down-pumping values [^miranda]: **1.58** (baffled, no internals) and **2.12** (with pH probe and sparger line). Check the model without internals against 1.58 and with them against 2.12, within ±10 %, stating steady or AMI-corrected. The spec's 1.34 equals the measured **up-pumping** value and stays as a secondary reference. ε, and so both transfer coefficients, scale with the power input (k_L ∝ ε^1/4: a 10 % power error moves k_L by about 2 to 3 %).

**Mixing check (new, like-for-like):** the same surface addition and the same criterion as Miranda et al.: N·t_m = **37.8** (baffled, down-pumping) and **57.6** (with probe and line) at 250 mL; and the qualitative pattern (slow upper region at 200 and 250 mL).

**Acceptance:** predictions within Xu's ±10 % plus the model uncertainty (geometry heights, y_h(0), lid treatment), with no retuning after S1 and S2.

---

## 6. Run queue and schedule (revised 5 Dec)

> [!note] Revised 5 Dec
> The original schedule is kept below for reference. The power gate stopped Saturday's runs, a mesh study showed the production mesh reads about 6 % low, and the two-phase cost estimates moved the two-phase runs to the coarse mesh. The plan still ends on 13 December, with no remaining buffer.

| Day | Computer (4 cores, plus the fifth core for light jobs) | Analysis and code | Status / done when |
|---|---|---|---|
| **Fri 4** | Geometry v3 checks (full-size blade, pH probe), 3 Dec sensitivities | ODE + simulated measurement written and tested; Miranda et al. read; full-size EE blade and probe built | ✅ Done (ODE self-test within 0.001 %). ❌ Digitising Fig. 1a, 1b still open |
| **Sat 5** | Four-mesh study (✅: mesh 1.0 reads ~6 % low); power gate re-run on mesh 1.41; **C:** speed sweep at 200 mL, 6 speeds × 2 heights, baseline outline, with probe, mesh 1.41 (overnight) | Surface-model and S1 scripts written (tested on made-up inputs); one-way bubble model written (smoke test passed) | Gate result in `gate_v3.md`; C overnight |
| **Sun 6** | **D:** AMI at 200 mL, 300 rpm, to settling; timing test; **F at 300 rpm** starts (mesh 0.71, 2 % stop rule). Fifth core: mesh-0.71 references, one-way test, probe tests | Surface coefficients from C (with the AMI correction); **S1:** calibrate c_s on one Fig. 1b point, predict the rest (**needs the digitised Fig. 1b**) | Surface model validated or rejected |
| **Mon 7** | F at 300 rpm finishes; **F at 500 rpm** starts | One-way vs two-phase at 300 rpm (holdup, a, with and without the outlet cells); one-way runs at 300, 400, 500 rpm and the Fig. 1a gas rates (fifth core) | One-way validated (within 15 %) or not; if not, F at 400 rpm is queued |
| **Tue 8** | F at 500 rpm finishes; F at 400 rpm **only if** the one-way check failed; otherwise reruns | **S2:** calibrate d_b at 300 rpm; simulated measurements at all speeds | Predicted Table 2 values |
| **Wed 9** | Spare (reruns; deferred items if time: lid test, second outline) | One-way vs two-phase at 500 rpm (second check); S3 (Fig. 1a), S4 (exponents) | Predictions checked at two speeds |
| **Thu 10** | Spare | Sensitivities: heights, y_h(0), d_b, mesh, probe | Uncertainty table |
| **Fri 11 to Sat 12** | (none) | Write-up: methods, results, uncertainty | Draft report |
| **Sun 13** | | Final report and figures | Deliverable |

**Changes from the original schedule:** the speed sweep moved to mesh 1.41 and the baseline outline only; the two-phase runs moved to mesh 0.71 with an automatic stop rule, and now cover 300 and 500 rpm (400 rpm only if the one-way model fails its check); the lid-sensitivity test is deferred; the one-way model was written two days early.

<details><summary>Original schedule (4 Dec)</summary>

| Day | Runs | Analysis and code |
|---|---|---|
| Fri 4 | Finish the 3 Dec queue | Digitise Fig. 1a, 1b; ODE code; read Miranda et al.; full-size blade and probe |
| Sat 5 | Steady speed sweep at 200 mL, 6 speeds × 2 heights | Power gate; surface coefficients |
| Sun 6 | Lid sensitivity AMI tracer | S1 |
| Mon 7 | Two-phase reference at 300 rpm (overnight) | Build the one-way bubble model |
| Tue 8 | One-way runs (10) | One-way vs two-way at 300 rpm |
| Wed 9 | Spare | S2 |
| Thu 10 | Spare | S3, S4, sensitivities |
| Fri 11 to Sun 13 | | Write-up |

</details>

---

## 7. Risks and fallbacks

| Risk | Effect | Fallback |
|---|---|---|
| Heights not confirmed | Two answers instead of one | Baseline 23.8/54 mm (C/T 0.39), 17/47 mm as sensitivity; if time runs short, drop the 17/47 mm sparged runs first |
| Full-size blade shape uncertain (only W, D, α published) | N_p and ε | Two planform variants with the same W; the spread is reported |
| One-way coupling inaccurate | Biased k_La_b | Correct with the 300 rpm two-way ratio, stated as an assumption |
| Surface model fails S1 | Surface part unreliable | Calibrate c_s per speed and report the trend as empirical |
| Headspace initial state unknown | Shifts the apparent kLa | Sensitivity band y_h(0) = 0 to 10 % |
| Bubble size unknown (tube ID) | Main calibration knob | Calibrated once at 300 rpm, then held fixed |
| Steady vs time-accurate near-surface ε | Biases k_{L,s} | Ratio from the existing AMI runs at 441 rpm as a correction, stated |

---

## 8. Questions for the professor (send today)

1. **Impeller heights:** your case uses 17/47 mm from the Ambr manual (Table 2-1); the spec drawing shows 24/54 mm, and Miranda et al. (2026) give C/T = 0.39 (23.8 mm). Could you share the manual table, to check whether H_mi is measured to the blade bottom (17 + W/2 ≈ 23 mm would reconcile all three)?
2. In Xu's protocol (or his own experience), what was in the **headspace** at the start of the air step: was it purged with nitrogen too?
3. How was his surface share (about 64 %) derived, and may I use his `surface_kla.json` approach as a comparison?
4. Agreement to use `LaheyKEpsilon` for the two-phase runs.

---

## 9. First prompt for Claude Code (today)

> Read `Final Plan - Reproducing Xu 2017 kLa with Headspace` (copy in the study folder as `KLA_PLAN_V2.md`). After tonight's queue: (1) create `studies/2026-12_kla/` with the usual structure; (2) write `scripts/kla_ode.py`: the liquid DO and headspace ODEs of section 3, the simulated measurement (12 s sampling, 20 to 80 % fit), with inputs k_La_b, k_La_s, Q_b, Q_hs, V_h, y_h(0); test that with the headspace fixed at air it returns the input kLa within 1 %; (3) prepare (don't run yet) the 12 steady single-phase cases of the Sat 5 row, through the volume wrapper, both heights. Report the test and the case list.

---

[^xu]: Xu, P. et al. (2017). Characterization of TAP Ambr 250 disposable bioreactors, as a reliable scale-down model for biologics process development. *Biotechnol. Prog.* 33:478–489. https://doi.org/10.1002/btpr.2417 (Table 2; Fig. 1a, 1b, 1d; methods.)
[^sart]: Sartorius (2022). *Ambr 250 Modular: Technical Specification* (total volume 350 mL; mixing times).
[^xing]: Xing, Z. et al. (2024). Validation of a CFD model for cell culture bioreactors at large scale and its application in scale-up. *J. Biotechnol.* 387:79–88. https://doi.org/10.1016/j.jbiotec.2024.02.006 (Eq. 1 bubble size from orifice; Eq. 5 kLa from ε; D_O₂ at 37 °C.)
[^lamont]: Lamont, J. C., & Scott, D. S. (1970). An eddy cell model of mass transfer into the surface of a turbulent liquid. *AIChE J.* 16(4):513–519. https://doi.org/10.1002/aic.690160403
[^sander]: Sander, R. (2015). Compilation of Henry's law constants (version 4.0) for water as solvent. *Atmos. Chem. Phys.* 15:4399–4981. https://doi.org/10.5194/acp-15-4399-2015
[^miranda]: Miranda, L., Rodriguez-Conde, S., Daramola, O., Ducci, A., & Micheletti, M. (2026). Assessing mixing performance and power consumption in the ambr® 250 bioreactor. *Chem. Eng. Res. Des.* 226:597–610. https://doi.org/10.1016/j.cherd.2026.01.030 (Fig. 1c geometry; Figs. 2 and 5 power and mixing numbers; Figs. 7 and 10 mixing maps).
