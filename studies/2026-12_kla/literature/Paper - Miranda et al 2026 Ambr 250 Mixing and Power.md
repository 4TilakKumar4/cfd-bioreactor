---
title: "Paper summary: Miranda et al. (2026), mixing and power in the ambr 250"
tags:
  - paper
  - ambr250
  - power-number
  - mixing-time
  - validation-data
project: "[[CFD Bioprocess Control]]"
related:
  - "[[Final Plan - Reproducing Xu 2017 kLa with Headspace (Dec 2026)]]"
  - "[[Project Narrative - Ambr 250 CFD (Nov 2026)]]"
  - "[[Concept - Calibrating Ambr 250 Geometry Under Uncertainty]]"
created: 2026-12-04
---

# Miranda et al. (2026): mixing performance and power consumption in the ambr 250

**Citation.** Miranda, L., Rodriguez-Conde, S., Daramola, O., Ducci, A., & Micheletti, M. (2026). Assessing mixing performance and power consumption in the ambr® 250 bioreactor. *Chemical Engineering Research and Design* 226:597–610. https://doi.org/10.1016/j.cherd.2026.01.030 (open access, CC BY). UCL Biochemical and Mechanical Engineering with AstraZeneca.

**Research question.** How do speed, impeller design, pumping direction, baffles and internals, working volume and feed height affect the power number and mixing number in the ambr 250 with elephant-ear (EE) impellers?

**System.** ambr 250 vessel, T = 61 mm, H = 128 mm; six EE impellers (five dual, one single); water and water–glycerol, Re 1 to 11,000; baffled and unbaffled; with and without pH probe and sparger line ("PL").

**Methods.** Power by torque on a **frictionless air bearing** with a digital force gauge (P = 2πN·T_q), averaged over 1 min after a 3 min settling period. Mixing by the **dual-indicator colorimetric method (DISMT)**: acid then base added at the surface from the liquid-handler port; mixing complete when **95 % of pixels reach 95 %** of their final intensity; camera at 25 Hz; 5 replicates; pixel-wise mixing maps (3 replicates).

---

## Data relevant to this project

### Geometry of the commercial dual EE impeller (EED, Fig. 1c)

| Quantity | Ratio | Value for T = 61 mm | My model |
|---|---|---|---|
| Impeller diameter D/T | 0.43 | **26.2 mm** | 26 mm ✅ |
| Bottom clearance C/T | 0.39 | **23.8 mm** | 17 mm (manual) or 24 mm (spec drawing) |
| Impeller height W/D (vertical extent of the impeller, Fig. 1b) | 0.45 | **11.8 mm** | 4.8 to 6.6 mm in the sweep ❌ |
| Blade angle α | 30° | | 30 to 45° in the sweep |
| Baffle width B_W | | 6.35 mm | 6.25 mm ✅ |

Impeller spacing S is defined in the nomenclature but not given in Fig. 1c (possibly in the supplementary material).

### Power numbers, turbulent plateau, 250 mL (Fig. 2, Fig. 5)

| Configuration | Up-pumping | **Down-pumping** |
|---|---|---|
| Baffled, no probe or line (B-STR) | **1.34** | **1.58** (EED in Fig. 2: 1.57) |
| Baffled + pH probe + sparger line | 1.90 | **2.12** |
| Unbaffled, no internals | 0.89 (declining) | 1.01 (declining) |
| Unbaffled + pH probe + sparger line | 1.32 | 1.40 |

- N_p reaches a **plateau for Re > 2000** (early transition to turbulence).
- Down-pumping gives **14 to 33 % higher N_p** than up-pumping, and lower mixing numbers.
- Rotondi et al. (2021) reported N_p(DP) = 1.37 for the same impeller at 200 mL with probes (cited in the paper).

### Mixing numbers N·t_m, turbulent plateau (Re > 3000), 250 mL, surface addition (Fig. 5)

| Configuration | Up-pumping | **Down-pumping** |
|---|---|---|
| Baffled, no internals | 52.5 | **37.8** |
| Baffled + pH probe + sparger line | 64.8 | **57.6** |
| Unbaffled | 60.3 | 50.2 |
| Unbaffled + pH probe + sparger line | 67.1 | 63.3 |

### Flow structure and spatial mixing

- At **H_L/T > 1 (200 and 250 mL)** the mixing pattern **bifurcates**: the upper region mixes more slowly than the lower region; the authors place a single-loop to dual-loop transition between H_L/T 0.83 and 1.11 (Fig. 10).
- Baffles confine the slow region to the **top of the vessel**; adding the probe and line lengthens mixing, especially near the probe and walls (Fig. 7).
- Feed height matters: additions from higher above the surface mix faster (jet momentum), by up to about 30 % (Fig. 8).
- Measurement limits: below about 5 s the indicator reaction time limits accuracy; above 600 rpm a vortex brings air to the upper impeller in some configurations.

---

## What it changes for this project (my reading)

1. **The power-number target depends on pumping direction and internals.** My model pumps down (as Xu), is baffled, and has a sparge tube but no pH probe. The matching measured values are **1.58** (no internals) to **2.12** (pH probe and sparger line). The spec's 1.34 equals UCL's **up-pumping** baffled value; it may come from a different protocol, so I treat it as a reference, not the target for a down-pumping model.
2. **The real blades are larger than my sweep covered.** W/D = 0.45 means the impeller is about 11.8 mm tall; my widest blade (w/D 0.50 at 30°) is about 6.6 mm. Since N_p rises with blade width, a full-size blade at 30° would give a higher N_p than my sweep's 1.27 average at 30°, plausibly toward the measured 1.58 (an extrapolation to check with a run, not a result).
3. **The impeller heights may be 24/54 mm after all.** C/T = 0.39 gives 23.8 mm. In Fig. 1a, C runs from the vessel bottom to the lower impeller. If the Ambr manual's 17 mm is measured to the **bottom of the blades**, the centre would be at 17 + W/2 ≈ 17 + 5.9 ≈ 23 mm, which reconciles all three sources. This is a hypothesis to confirm with the manual's definition.
4. **The time-accurate mixing result is in the measured range.** Against UCL's down-pumping values (37.8 without internals, 57.6 with probe and line), my AMI result (N·θ 63 to 66, with a sparge tube) is about 10 to 15 % above the with-internals value; my steady result (26 to 28) is well below both. Sartorius's ≈ 30 is the outlier and below this method's reliable range.
5. **The flow structure matches the time-accurate model.** Dual loops and a slow upper region at 200 and 250 mL are what the AMI runs show, and the opposite of the steady MRF's single merged loop.
6. **Internals matter for kLa.** The pH probe and sparger line raise N_p by 40 to 50 % and lengthen mixing; Xu's vessels would have contained them, so the kLa model should include a pH probe.

## Limitations of the data

- Water at room temperature (not 37 °C); glycerol solutions for low Re.
- Mixing measured as a 2D projected image, not volume-resolved.
- Impeller spacing and hub dimensions not stated in the main text.

## Open questions it raises

- How is the manual's H_mi = 17 mm defined (to the blade bottom or the impeller centre)?
- Is the spec's N_p = 1.34 an up-pumping value?
- What is the impeller spacing S (supplementary material)?
