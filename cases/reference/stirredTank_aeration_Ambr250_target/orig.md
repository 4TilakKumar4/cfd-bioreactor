# `0.orig/` — every initial and boundary value, explained

`0.orig/` holds the **initial conditions and boundary conditions** of `stirredTank_aeration_Ambr250_target`
(the source; `Allmesh` copies it to `0/` after meshing, because `createBaffles -overwrite` rewrites any field
files in `0/`). This file explains each of its 22 field files: what the field is, its units, the value
inside the vessel at t = 0 (`internalField`), what happens on each of the three boundaries, where the number
comes from, and whether it matters for the kLa result.

It lives at the case root rather than inside `0.orig/`, so OpenFOAM utilities never mistake it for a field.

---

## 1. How to read an OpenFOAM field file

Each file has three parts:

- **`dimensions [kg m s K mol A cd]`** — exponents of the SI base units. `[0 1 -1 0 0 0 0]` is m/s;
  `[0 0 0 0 0 0 0]` is dimensionless.
- **`internalField`** — the value in every cell at t = 0. `uniform x` means the same value everywhere.
- **`boundaryField`** — one entry per boundary patch. This case has three:

| patch | where | what it represents |
|---|---|---|
| `walls` | tapered side wall, flat floor, the 4 baffles (both faces), and the downward face of the sparge-tube end | solid, no-slip surfaces |
| `sparger` | 4 faces forming a 2.14 mm square on the axis at z = 10.16 mm, facing up (area 4.564×10⁻⁶ m²) | the open end of the sparge tube: gas inlet |
| `freeSurface` | the flat top of the liquid at z = 67.52 mm (area ≈ 3.1×10⁻³ m²) | the liquid surface: gas leaves here (degassing) |

Common boundary-condition types used below:

| type | meaning |
|---|---|
| `fixedValue` | the boundary value is fixed (a Dirichlet condition) |
| `zeroGradient` | the boundary takes the value of the adjacent cell: no gradient, so no diffusive flux through it |
| `inletOutlet` | `zeroGradient` where flow leaves; switches to the fixed `inletValue` where flow comes back in (or the flux is zero) |
| `calculated` | computed by the solver from other fields; the stored value is only a placeholder |
| `$internalField` | "use the same number as the internal field" |
| wall functions (`kqRWallFunction`, `epsilonWallFunction`, `nutkWallFunction`, `alphatWallFunction`) | model the thin near-wall layer that the mesh does not resolve |

**Two phases, two sets of fields.** The solver (`reactingTwoPhaseEulerFoam`) treats air and water as two
interpenetrating continua, so most quantities exist twice: `.air` and `.water`.

---

## 2. Summary table

| file | quantity | units | internal (t = 0) | `sparger` | `freeSurface` | `walls` | matters for kLa? |
|---|---|---|---|---|---|---|---|
| `alpha.air` | gas volume fraction | – | 0 | fixed 0.5 | inletOutlet, inlet 1 | zeroGradient | **yes** (holdup → area) |
| `U.air` | gas velocity | m/s | (0 0 0) | **fixed (0 0 0.07304)** | pressureInletOutletVelocity | fixed (0 0 0) | **yes** (gas flow) |
| `U.water` | liquid velocity | m/s | (0 0 0) | fixed (0 0 0) | pressureInletOutletVelocity | fixed (0 0 0) | indirectly |
| `p` | absolute pressure | Pa | 1×10⁵ | calculated | calculated | calculated | via gas density |
| `p_rgh` | pressure minus hydrostatic part | Pa | 1×10⁵ | fixedFluxPressure | prghPressure, p = 1×10⁵ | fixedFluxPressure | via gas density |
| `T.air`, `T.water` | temperature | K | 310 | fixed 310 | inletOutlet 310 | zeroGradient | sets C*, D (constants) |
| `O2.air` | O₂ mass fraction in the gas | – | 0.233 | **fixed 0.233** | inletOutlet 0.233 | zeroGradient | sets C* |
| `N2.air` | N₂ mass fraction in the gas | – | 0.767 | fixed 0.767 | inletOutlet 0.767 | zeroGradient | no (inert) |
| `O2.water` | **dissolved O₂** mass fraction | – | 0 | zeroGradient | **zeroGradient** (Phase 0 fix) | zeroGradient | **yes — the measured quantity** |
| `water.water` | water mass fraction in the liquid | – | 1 | zeroGradient | inletOutlet 1 | zeroGradient | no (inert) |
| `k.air`, `k.water`, `km` | turbulent kinetic energy | m²/s² | 3.75×10⁻⁵ | fixed (= internal) | inletOutlet | wall fn (`km`: zeroGradient) | weakly |
| `epsilon.air`, `epsilon.water`, `epsilonm` | turbulent dissipation ε | m²/s³ | 1.5×10⁻⁴ | fixed (= internal) | inletOutlet | wall fn (`epsilonm`: zeroGradient) | weakly (Frössling uses slip, not ε) |
| `nut.air`, `nut.water` | turbulent (eddy) viscosity | m²/s | 1×10⁻⁸ | calculated | calculated | nutkWallFunction | weakly |
| `alphat.air`, `alphat.water` | turbulent thermal diffusivity | kg/(m·s) | 0 | calculated | calculated | alphatWallFunction, Prt 0.85 | no (isothermal) |
| `Theta` | granular temperature | m²/s² | 0 | fixed 1×10⁻⁷ | inletOutlet 1×10⁻⁷ | zeroGradient | **no — not used** |

---

## 3. Field by field

### 3.1 Phase fraction

#### `alpha.air` — gas volume fraction α_g (dimensionless)

- **Internal 0:** the vessel starts full of liquid, with no bubbles.
- **`sparger` fixedValue 0.5:** half the inlet face's volume flux is gas. This is a numerical convention
  shared by the whole Euler–Euler family here (it eases start-up); the injected gas flow is
  α·U·A = 0.5 × 0.07304 × 4.564×10⁻⁶ = 1.667×10⁻⁷ m³/s = **10 mL/min**. Gate G2 confirmed this
  from the solver (`spargerGas` monitor).
- **`freeSurface` inletOutlet, inletValue 1:** gas leaves freely; anything flowing *back in* through the top is
  pure gas. This makes the top act as a degassing boundary.
- **`walls` zeroGradient:** no gas source or sink at walls.
- **Why it matters:** α_g sets the interfacial area a = 6 α_g / d_b, so kLa is proportional to it. In the
  first solve the volume-average α_g settled at 1.64×10⁻⁴.
- The water fraction is not stored: α_water = 1 − α_air.

### 3.2 Velocities

#### `U.air` — gas velocity (m/s)

- **Internal (0 0 0):** gas at rest (there is essentially no gas at t = 0 anyway).
- **`sparger` fixedValue (0 0 0.07304):** gas leaves the tube upward at 0.07304 m/s. The value comes from
  U = Q / (α A) = 1.6667×10⁻⁷ / (0.5 × 4.564×10⁻⁶) for Q = 10 mL/min (Xu's calibration point). For
  20 mL/min use 0.14608. The face's outward normal points down (−z), so a +z velocity is an inflow.
- **`freeSurface` pressureInletOutletVelocity:** velocity follows from the pressure at the open top; outflow
  takes the cell value, inflow takes the normal component from the flux.
- **`walls` fixedValue (0 0 0):** no-slip.
- **Why it matters:** with `alpha.air` it sets the gas flow, the single strongest kLa lever in Xu's data
  (kLa ∝ Gg^0.61).

#### `U.water` — liquid velocity (m/s)

- **Internal (0 0 0):** liquid at rest at t = 0; the MRF zones spin it up within the first seconds.
- **`sparger` fixedValue (0 0 0):** no liquid enters through the tube.
- **`freeSurface` pressureInletOutletVelocity:** liquid may cross the top in either direction as the surface
  "breathes"; net liquid flux measured ≈ 0.16 mL/min in the base case.
- **`walls` fixedValue (0 0 0):** no-slip. The impellers are bladeless MRF zones, so there is no moving-wall
  condition here; rotation enters through `constant/MRFProperties`.

### 3.3 Pressure

#### `p` — absolute pressure (Pa)

- **Internal 1×10⁵ Pa (1 bar):** atmospheric.
- **All patches `calculated`:** the solver computes p from p_rgh and the hydrostatic term, p = p_rgh + ρ g·h.
- **Why it matters:** the gas density follows the ideal-gas law, ρ_g = p M / (R T) ≈ 1.12 kg/m³ at
  1 bar, 310 K, and C* uses ρ_g (§3.5).

#### `p_rgh` — pressure without the hydrostatic part (Pa)

- **Internal 1×10⁵ Pa.**
- **`sparger` and `walls` fixedFluxPressure:** the pressure gradient adjusts so the boundary flux matches the
  velocity condition (standard partner of a fixed-velocity boundary).
- **`freeSurface` prghPressure, p = 1×10⁵:** the top is held at 1 bar absolute; this is the pressure reference
  of the whole case, so no reference cell is needed.

### 3.4 Temperature

#### `T.air`, `T.water` — temperature (K)

- **Internal 310 K (37 °C):** cell-culture temperature; the run is isothermal.
- **`sparger` fixedValue 310, `freeSurface` inletOutlet 310, `walls` zeroGradient.**
- **Why it matters:** only through constants chosen for 37 °C — Henry k = 0.026, D_O₂ = 3.05×10⁻⁹ m²/s
  (from Le = 143), and the 1.12 kg/m³ gas density. Temperature itself does not evolve.

### 3.5 Species (gas and dissolved)

The two phases each carry species as mass fractions that sum to 1 within the phase.

#### `O2.air` — O₂ mass fraction in the gas

- **Internal and all inlets 0.233:** air. 20.9 mol% O₂ corresponds to 0.233 by mass.
- **`sparger` fixedValue 0.233:** air is sparged. Raising this toward 1.0 models O₂ enrichment (the Tigr24
  runs used 45–70 % inlet O₂); it raises C* proportionally but **does not change kLa**, so all kLa
  calibration runs stay on air.
- **Why it matters:** it sets the saturation value through Henry's law,
  Y*_O₂ = k · Y_O₂,gas · ρ_g / ρ_l = 0.026 × 0.233 × 1.13 / 1027 = **6.67×10⁻⁶**,
  i.e. C* = 6.85 mg/L of dissolved O₂ in equilibrium with air at 37 °C.

#### `N2.air` — N₂ mass fraction in the gas

- **0.767 everywhere** = 1 − 0.233. N₂ is the inert balance species of the gas (`inertSpecie N2`), so it only
  closes the sum; its boundary values are kept consistent with `O2.air`.

#### `O2.water` — **dissolved O₂** mass fraction (the measured quantity)

- **Internal 0:** the liquid starts fully deoxygenated, mirroring Xu's dynamic method (strip with N₂, then
  gas with air). The kLa is read from how fast this rises:
  kLa(t) = (d⟨Y⟩/dt) / (Y* − ⟨Y⟩) (`postprocess_do.py --kla-window`).
- **`sparger` zeroGradient:** no liquid enters through the tube, so no dissolved-O₂ flux there.
- **`freeSurface` zeroGradient (Phase 0 fix, 2026-10-19):** previously `inletOutlet` with `inletValue 0`,
  which acted as an O₂ = 0 boundary wherever liquid was not leaving and let turbulent diffusion drain O₂
  out of the top (an artificial sink up to −28 /h). `zeroGradient` means **no O₂ exchange through the
  surface**; real surface aeration is to be added explicitly (KLA_PLAN.md Phase 4).
- **`walls` zeroGradient:** walls neither absorb nor release O₂.
- **Units:** multiply by the liquid density (1027 kg/m³) and 1000 to get mg/L; divide by 6.67×10⁻⁶ and
  multiply by 100 for % air saturation. At t = 8 s it was 0.025 % air-sat.

#### `water.water` — water mass fraction in the liquid

- **1 everywhere:** water is the inert solvent (`inertSpecie water`); the solver computes it as
  1 − Y_O₂, which stays ≈ 1 because dissolved O₂ is ~10⁻⁵ by mass.

### 3.6 Turbulence (k–ε, `mixtureKEpsilon`)

The liquid and gas turbulence are solved as one **mixture** k–ε model (`constant/turbulenceProperties.*`);
`km` and `epsilonm` are the mixture fields, `k.*` and `epsilon.*` the per-phase ones.

#### `k.air`, `k.water`, `km` — turbulent kinetic energy (m²/s²)

- **Internal 3.75×10⁻⁵:** a small seed value, identical to the OpenFOAM `reactingTwoPhaseEulerFoam/RAS/bubbleColumn`
  tutorial (checked in the local v2606 tutorials). It corresponds to a velocity fluctuation of
  √(2k/3) ≈ 5 mm/s. The stirred flow overwrites it within the first second.
- **`sparger` fixedValue (= internal):** the incoming gas carries this low turbulence.
- **`freeSurface` inletOutlet (= internal on backflow).**
- **`walls` kqRWallFunction** for the phases (zero-gradient-like near-wall treatment); `km` zeroGradient.

#### `epsilon.air`, `epsilon.water`, `epsilonm` — turbulent dissipation rate ε (m²/s³)

- **Internal 1.5×10⁻⁴:** tutorial seed value (same source as k). In the first solve the volume-average ε
  rose to 4.3×10⁻² by t = 8 s, about 300× the seed, so the initial value is quickly forgotten.
- **`walls` epsilonWallFunction** for the phases; `epsilonm` zeroGradient. Other patches as for k.
- **Why it matters (weakly):** the solver's mass transfer (Frössling) depends on bubble slip, not on ε; the
  post-hoc Higbie estimate does use ε (k_L ∝ ε^¼). ε also controls the turbulent diffusion of dissolved O₂.

#### `nut.air`, `nut.water` — turbulent (eddy) viscosity ν_t (m²/s)

- **Internal 1×10⁻⁸:** placeholder; the turbulence model computes ν_t = C_μ k²/ε every step.
- **`walls` nutkWallFunction:** near-wall eddy viscosity from the wall function; other patches calculated.

#### `alphat.air`, `alphat.water` — turbulent thermal diffusivity (kg/(m·s))

- **Internal 0, `walls` alphatWallFunction with Prt = 0.85** (turbulent Prandtl number). Needed by the
  energy equation; the case is isothermal, so these have no practical effect.

### 3.7 Unused

#### `Theta` — granular temperature (m²/s²)

- **Internal 0, inlets 1×10⁻⁷.** Granular temperature belongs to the kinetic-theory model for particle
  phases. This case has no kinetic-theory or phase-pressure model (nothing in `constant/` refers to it), so
  the file is carried over from the `bubbleColumn` tutorial and **not used**. It is harmless and kept so the
  case matches its lineage.

---

## 4. Which values to change for the planned runs

| run (KLA_PLAN.md) | file | change |
|---|---|---|
| 20 mL/min test point | `U.air`, `sparger` | `(0 0 0.07304)` → `(0 0 0.14608)` |
| bubble-size calibration | *not here* | `constant/phaseProperties`, `air.isothermalCoeffs.d0` (now 3×10⁻³ m) |
| 400 rpm test points | *not here* | `constant/MRFProperties`, `omega` 31.416 → 41.888 rad/s |
| sparger position sensitivity | *not here* | `make_target_mesh.py` (`Z_SPARGE`), then `./Allmesh` |
| O₂ enrichment (Tigr24 comparisons only) | `O2.air`, `sparger` (and `N2.air` = 1 − O₂) | 0.233 → up to 1.0 |

After editing `0.orig/`, re-run `./Allmesh` (or copy `0.orig` to `0`) so the solver sees the change; editing
`0.orig/` alone does not affect a run whose `0/` was already created.
