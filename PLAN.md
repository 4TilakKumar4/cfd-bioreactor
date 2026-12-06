---
title: Model ladder plan, CFD bioreactor project
tags:
  - plan
  - openfoam
  - ambr250
  - claude-code
project: "[[CFD Bioprocess Control]]"
created: 2026-11-13
horizon: Fall 2026 (stage one model) into thesis (stage two control)
status: draft, review with professor
---

# Model ladder plan

Each **rung** is a model one step more realistic than the last. Every rung has a fixed acceptance **gate**, a validation target where one exists, and a ready-to-paste **Claude Code task**. Progress is shown by one table (`results/ladder.csv`) that grows by a row per rung, so improvement is visible as numbers, not adjectives.

> [!abstract] The story this plan tells
> Rungs 1 to 3 build a **validated single-phase Ambr 250** (power number). Rungs 4 and 5 add **gas** and then **dissolved O₂** (kLa against Xu et al.). Rung 6 turns the validated model into the **first surrogate**, which is the bridge to stage two (control).

> [!success] Status (2026-11-13)
> - **Rung 1:** done (tooling check; toy N_p not mesh-converged, not pursued).
> - **Rung 2:** done. Null test **failed**: bladeless MRF moves liquid (3.3 % of tip speed) and dissipates 9.6 mW with no power input.
> - **Rung 2b (ω = 0 control):** done, **passed**: dissipation drops to zero, so the artifact is caused by the zone rotation. Conforming-boundary test (rung 2e/3e) next.
> - **Rung 3:** numerics done. Mesh gate **passed** (L2 → L3 +1.4 %, GCI 0.6 %, extrapolated total N_p 1.653); N_p flat from 300 to 500 rpm (−0.6 %). Validation **fails the ±15 % gate**: the professor confirmed N_p = 1.34 is for **both impellers together**, so total CFD N_p 1.653 is **+23 %** (L2: +21 %). Energy balance 2.51.
> - **Rung 4 (2026-11-19):** two-way coupled run **running** on the rung 3 L1 mesh with the degassing top (provisional, staircase MRF). Phase A: L1 costs 13,000 s wall per simulated second vs ~49,000 on L2 (Δt Ur-limited, 3× larger), so ~2.5 s per night. Gates G-top/G-pump watched every 10 min (`scripts/post/rung4_watchdog.py`). See `cases/rung4_ambrBlades2p/STATUS.md`.
> - **Rung 3e (2026-11-20), conforming MRF** (snapped cylindrical zones, same blades; `results/rung3e_report.md`): both gates **passed**. Bladeless null test: P_ε 8.0e-5 mW vs rung 2's 9.6 mW. Bladed: **P_ε / P_shaft 0.76** (rung 3: 2.51). Total N_p **1.561** (rung 3 L2 1.623; **+16.5 % vs 1.34**). The staircase zone boundary caused the energy injection. Lower impeller −8.8 %, upper +1.5 %.
> - **Rung 3f (AMI, rotating mesh):** prepared on the same cells. Mac 0.05 s test passed (AMI weights average 1.000–1.001, torque sign as rung 3, Co max 2.3). 6 s run ≈ 1.5–2 h on the 6-rank Windows PC: `cases/rung3f_ambrBladesAMI/rung3f_for_windows.tgz` (46 MB) and `RUN_ON_WINDOWS.md`. Analysis script `scripts/post/rung3f_ami.py` is ready.
> - **Rung 4c gas-off control:** paused at t = 0.0506 s for rung 3e/3f; restart per `cases/rung4c_gasOff/STATUS.md`. Rung 4 (gassed and control) still uses staircase MRF zones, so its energy numbers carry the rung 3 artefact.
> - **Running on this Mac (2026-11-20, from 11:35, driver `scripts/night_rung3_20261120.sh`, log `cases/night_rung3.log`):** (1) rung 3f AMI full run, 6 s, 4 ranks (~2.1 h); then (2) `rung3t_staircase` and (3) `rung3t_cylindrical`: transient MRF (pimpleFoam, k-ε) from the steady solutions to 2.8 s, to test whether transient MRF drifts like rung 4 (ν_t 3.4×, torque +34 %) without gas. Reports: `results/rung3f_report.md`, `results/rung3t_report.md`.
> - **Rung 3f result (2026-11-20 13:42, PROVISIONAL, not converged):** the 6 s Mac run ended normally (2.1 h). Window revs 21-29: N_p 1.92 (+43 % vs 1.34), P_eps/P_shaft 0.69. But the torque was flat for 10 revs at the 3e value (N_p ~1.5), then rose 20-30 % and had not settled by 6 s. nut fell 17 % (rung 4 had 3.4x more). See the caveat in `results/rung3f_report.md`. To converge it: restart from 6 s, ~0.7 h per extra 2 s (not started).
> - **2026-11-20 14:15, sequence changed (driver `scripts/night_rung3_20261120b.sh`, same log):** rung3t_cylindrical extended to 6 s while running; rung3t_staircase restarted 2.8 -> 6 s; then rung 3f 6 -> 16 s (~3.5 h, ends ~19:15). Drift test now over the last 2 s; torque per revolution over the whole record. Long-record analysis `scripts/post/rung3f_long.py` (settles / oscillates / keeps rising; period-averaged N_p).
> - **Flow pattern (2026-11-20, `results/flowpattern_report.md`):** rung 3f (no gas, AMI) and rung 4 (gassed, MRF) both go from the merged single loop of their steady start (stream-function M 0.96-0.98) to partly merged (stream-function M 0.68-0.75; disc-monitor M_disc 0.60-0.70), with core downflow between the impellers 35-45 % lower. Hypothesis: the steady MRF solutions sit in a merged-loop state that a transient run does not keep; rung 3t will test it.
> - **2026-11-20 ~14:45, second change of sequence** (part b continues; part c `scripts/night_rung3_20261120c.sh` waits for it): rung 3f 6 -> 16 s now writes every revolution (purgeWrite 0, ~9.3 GB) with flow-pattern monitors (`cases/common/flowPattern`, now in common/functions and functions.twoPhase: disc flows r <= 13 mm at z = 12/22/32/42/52 mm, gap probes; M_disc = Q_down(32)/Q_down(42) tracks the stream-function M, 0.03-0.14 lower). After 3f: controls `rung2s_noPlate` (rung 2 without sparge plate) and `rung3e_plate` (3e with plate, non-rotating, at z = 10.41 mm), report `results/controls_20261120.md`; then rung4c gas-off resumed to 2.8 s (~9.3 h, purgeWrite 0), report script `scripts/post/rung4c_report.py`. Blade-angle tests dropped.
> - **Viscous torque offset (rung 4 vs 3 L1, 1.5x) explained** (`results/rung4_viscous_check.md`): the coded force object equals stock forces exactly; the two-phase solver's near-wall water velocity is ~45 % steeper, also without gas, so it cancels in gassed vs control.
> - **First rung 3t flow-pattern result:** transient MRF on the staircase mesh (no gas) stays merged to 2.8 s (stream-function M 0.96 -> 0.93, torque +0.6 %), unlike rung 3f (AMI) and rung 4 (gassed MRF), which both reach stream-function M ~0.71. Rung 3t cylindrical (same cells as 3f) stays merged to 5.1 s (stream-function M 0.982 constant, torque within 0.5 %). Interpretation table in `results/flowpattern_report.md`.
> - **Housekeeping 2026-11-20:** rung3_report per-impeller errors vs 1.34 removed (1.34 = both impellers); `results/rung2b_omega0_report.md` written; CLAUDE.md ladder columns now match the file.
> - **Rung 3t result (2026-11-20 15:30, PROVISIONAL):** both transient-MRF runs reached 6 s and stay merged (stream-function M staircase 0.925, cylindrical 0.982; flat after 2.8 s). Torque vs steady: staircase +4.5 % (a step in the first 2 s, then flat), cylindrical +1.6 %; nu_t +11 % / +1 %. No rung-4-like growth. On the same cells as 3f, transient MRF does not leave the merged state; AMI does. Interpretation: row 3 ruled out to 6 s; rows 1/2 wait for the gas-off control. `results/rung3t_report.md`.
> - **Geometry sweep (rung G, from 2026-11-20):** corrected Ambr 250 geometry + 36-case elephant-ear blade sweep, all in `studies/2026-11_geometry_sweep/` (see its README, STATUS and CLAUDE.md). Gas-off control postponed until it is done.
> - **kLa study (from 2026-12-04):** geometry v3 from Miranda et al. (2026) (D 26.2 mm, W 11.8 mm, C/T 0.39, pH probe), power and mixing checks, then the Xu (2017) kLa plan, all in `studies/2026-12_kla/` (see its README, STATUS, CLAUDE.md and KLA_PLAN_V2.md).
> - **Next:** rung 3f / 3t results; decide whether rung 4 moves to conforming zones; k-ω SST sensitivity.

> [!warning] Check with the professor before rung 3
> His `_blades` and `_blades_dbSweep` cases already cover meshed blades and bubble-size calibration [^case]. Ask for them and for `KLA_PLAN.md`. The value you add is likely **reproduction with rigor** (mesh study, hold-out validation, uncertainty) plus the **surrogate and decision layer**, not rebuilding what exists.

---

## 0. Ground rules for Claude Code

Add this to the project `CLAUDE.md` (below the environment section from the setup guide):

```markdown
## Model ladder rules
- Plan lives in PLAN.md. Work one rung at a time; each rung is its own folder: cases/rung<N>_<name>/
- Never modify cases/reference/ (professor's files). Copy, then edit the copy.
- Run OpenFOAM via the launcher from zsh: `openfoam ./Allrun` (or `openfoam <utility>`).
- Every case has Allrun, Allclean, 0.orig/, and a README.md stating: purpose, geometry, models, what changed from the previous rung.
- Before any run expected to take > 30 min, estimate the wall time from a short test run and ask me first.
- After each rung, append one row to results/ladder.csv and write results/rung<N>_report.md.
- Report numbers with their source. Never call a result "validated" unless it was compared to measured data that was NOT used to tune it.
- Do not commit time directories, processor*/, postProcessing/, constant/polyMesh/ (unless generated by hand), or log.* files.
```

**`results/ladder.csv` columns:**

```
rung,case,cells,physics,wall_time_h,metric,value,target,target_source,error_pct,gate_pass,notes
```

---

## Mesh strategy (applies to all rungs)

| Rung | Generator | Topology | Cells (approx.) | Blades | MRF interface | Mesh study |
|---|---|---|---|---|---|---|
| 1 | `blockMesh` | 1 structured hex block | 31k | Zero-thickness baffles | Staircase | 3 levels |
| 2 | `blockMesh` (generated by `make_target_mesh.py`) | O-grid, 5 blocks per level | 72k | None (bladeless) | Staircase | Reuse professor's |
| 3 | O-grid + `snappyHexMesh` | Hex-dominant, snapped to STL | 200k to 600k (estimate) | Meshed PBT from STL | Smooth cylinder (target) | 3 levels on blade refinement |
| 4 | Rung 3, maybe coarsened | Same | Fewer than rung 3 | Meshed | Same | Coarse vs medium only (cost) |
| 5 | Rung 4 | Same | Same | Meshed | Same | None (inherit) |
| 6 | Rung 4/5, regenerated per fill height | Same topology | Same | Meshed | Same | None (inherit) |

**Quality gates for every mesh** (from `checkMesh -allGeometry`): `Mesh OK`; max non-orthogonality < 65 (aim < 40; the reference O-grid reaches 36° [^case]); max skewness < 4 (reference 0.58); no negative volumes; meshed liquid volume within ±1 % of 200 mL.

**One change at a time.** A rung changes either the mesh or the physics, never both, so a change in results can be attributed.

> [!warning] Flow regime and wall treatment
> Impeller Reynolds number Re = N D² / ν: at 300 rpm, 5 × 0.026² / 10⁻⁶ ≈ **3,400**; at 500 rpm ≈ **5,600**. That is the **transitional** regime, below the roughly 10⁴ where N_p becomes constant (textbook mixing result; verify with a mixing reference). Consequences:
> - Standard k-ε with wall functions is questionable here; report y⁺ on blades and walls and consider a low-Re or k-ω SST model as a sensitivity case in rung 3.
> - The manufacturer N_p = 1.34 [^xu] is for **both impellers together** (confirmed by the professor) and may be a fully turbulent value. Its Re is still unknown.

---

## Convergence studies (verification)

Verification asks whether the equations are solved accurately. It comes **before** any comparison with data: a model that matches data on an unconverged mesh is matching by accident.

### Four kinds of convergence

| Type | Question | Method | Pass criterion |
|---|---|---|---|
| **Iterative** (steady runs) | Has the solver stopped changing the answer? | Residuals plus **monitored outputs** (torque, mean ε, mean speed) | Residuals down 3 to 4 orders (rule of thumb); each monitored output changes < 0.5 % over the last 20 % of iterations |
| **Spatial** (mesh) | Does the answer depend on cell size? | 3 systematically refined meshes, Richardson extrapolation, **Grid Convergence Index (GCI)** [^celik] | GCI on the fine mesh < 5 % for N_p and mean ε; monotone convergence (check the sign of successive differences) |
| **Temporal** (transient runs) | Does the answer depend on the time step? | Repeat a short window with half the `maxCo` (0.5 → 0.25) | Key outputs change < 2 % |
| **Statistical** (transient, quasi-steady) | Is the averaging window long enough, and is the run past its start-up transient? | Moving-window mean to detect quasi-steady state; **batch means** for the standard error of time-averaged outputs | Drift of holdup and ε < 5 % per window (professor's gate G3 [^case]); standard error of time-averaged kLa < 5 % |

### GCI procedure (rungs 1 and 3, optionally 4)

Following Celik et al. [^celik]: three meshes with representative cell size h₁ < h₂ < h₃, refinement ratio r = h_coarse / h_fine **> 1.3**, output φ (e.g. N_p).

$$p = \frac{\ln\left|\frac{\varphi_3 - \varphi_2}{\varphi_2 - \varphi_1}\right|}{\ln r} \quad (\text{for constant } r), \qquad
\varphi_{ext} = \frac{r^p \varphi_1 - \varphi_2}{r^p - 1}, \qquad
GCI_{fine} = \frac{1.25 \, |(\varphi_1 - \varphi_2)/\varphi_1|}{r^p - 1}$$

Report p (apparent order), φ_ext and GCI. If p is far from the scheme's nominal order (about 2) or the differences change sign (oscillatory convergence), the meshes are not in the asymptotic range: refine further rather than trusting the GCI.

### Per-rung convergence plan

| Rung | Iterative | Mesh study | Time step | Statistical |
|---|---|---|---|---|
| 1 | Yes | 3 levels + GCI on N_p | n/a (steady) | n/a |
| 2 | Yes | Reuse professor's mesh; one finer check | n/a | n/a |
| 3 | Yes | 3 levels of blade refinement + GCI on N_p, mean ε | n/a | n/a |
| 4 | Per time window | Coarse vs medium only (cost) | maxCo 0.5 vs 0.25 on a 1 s window | Yes: quasi-steady detection, batch means |
| 5 | Per time window | Inherit | Inherit | Yes, on kLa from the gassing curve; also vary the fitting window |
| 6 | Inherit | Inherit | Inherit | Record the standard error per DOE point (it becomes **noise** in the GP) |

> [!tip] Run length in revolutions, not seconds
> At 300 rpm the impeller turns 5 times per second, so the professor's 8 s run is 40 revolutions. Express start-up and averaging windows in revolutions (e.g. discard the first 50, average over the next 100) so they transfer across rpm.

---

## Post-processing

### Pipeline

```
function objects in controlDict  ->  postProcessing/<name>/<time>/*.dat   (during the run)
postProcess -func ...            ->  same, for fields already written     (after the run)
scripts/post/*.py                ->  figures/, results/rung<N>_report.md, a row in results/ladder.csv
```

Keep the function objects in a shared file, `cases/common/functions`, and pull them into each case with `#include "$FOAM_CASE/../common/functions"` (adjust the path), so every rung measures things the same way.

### Function objects to use (ESI v2606 names; check each against a tutorial with `grep -r "type  *<name>" $FOAM_TUTORIALS | head`)

| Function object | Measures | Used for |
|---|---|---|
| `solverInfo` | Residuals per field | Iterative convergence |
| `forces` (one per impeller) | Torque M_z | N_p = 2πN·M_z / (ρN³D⁵) |
| `volFieldValue` with `operation volAverage` | Mean ε, |U|, holdup α, DO | Monitored outputs, kLa time series |
| `volFieldValue` with `operation max` | ε_max | Shear proxy |
| `surfaceFieldValue` with `operation sum` on `alphaPhi.air` at the sparger | Gas inflow | Gas inflow gate (professor's G2 [^case]) |
| `yPlus` | y⁺ on walls and blades | Wall-function validity (transitional Re) |
| `fieldAverage` | Time-averaged fields | Transient rungs 4 to 5 |
| `probes` | Point time series (near impeller, near wall, near surface) | Quasi-steady detection, spectra |
| `surfaces` (planes, VTK output) | Slices at y = 0 and impeller planes | Consistent figures without opening ParaView |
| `scalarTransport` | Passive tracer on a frozen flow | **Mixing time** (rung 3 extension) |

Also useful: `foamLog log.simpleFoam` extracts residual histories from a log into `logs/` for plotting.

### Metrics per rung

| Metric | Definition | Rungs | Why |
|---|---|---|---|
| N_p (per impeller, total) | 2πN·M_z / (ρN³D⁵) | 1, 3 | **Total** validated vs 1.34 (both impellers) [^xu] |
| **Energy balance** | ρ∫ε dV compared with torque power 2πN·M_z | 1, 3 | Verification. k-ε models typically recover only part of the input power as resolved ε (a known RANS limitation; check the size in the literature), so report the ratio rather than expecting 1 |
| Pumping number Fl | Q_impeller / (N D³), flux through a surface below each impeller | 3 | Flow characterisation; compare with PBT literature values |
| Mixing time θ₉₅ | Time for the tracer to reach ±5 % of its final value at probes | 3 | Compare with Ambr 250 literature if found |
| ε field | Volume mean, max, histogram, slices | 1 to 5 | Shear and kLa ingredient |
| Kolmogorov length η = (ν³/ε)^¼ | Field and histogram | 3 to 5 | Shear risk relative to cell size (CHO cells roughly 10 to 20 µm; verify) |
| Gas holdup α | Volume mean, slices | 4, 5 | kLa ingredient |
| kLa | Post-hoc kL·a field (Higbie, Xing Eq. 5 [^xing]) and solver gassing-in slope | 4, 5 | Validation vs Xu [^xu] |
| DO uniformity | Coefficient of variation of O₂ field | 5 | Gradients matter at scale [^xing] |
| GEV | Q_gas / A_holes | 4 to 6 | Shear constraint (< 20 m/s for CHO [^xing]) |
| Cost | Wall time per simulated second, cells | All | Feeds the DOE budget |

### Standard figure set (same for every rung, so rungs compare directly)

1. Residuals and monitored outputs vs iteration or time.
2. Velocity magnitude and vectors on the y = 0 slice.
3. ε on the y = 0 slice (log colour scale) and its histogram.
4. Rungs 4+: holdup slice; kLa slice and histogram; DO gassing-in curve with fitted kLa.
5. Mesh study plot: output vs h with the extrapolated value φ_ext.

Professor's existing scripts already produce several of these with `pyvista` (`render_target_mesh.py`, `surface_kla.py`; `postprocess_kla.py` is referenced but not in the zip [^case]). Reuse them where possible.

> [!example] Claude Code task (do once, before rung 1 finishes)
> Create `cases/common/functions` with `solverInfo`, `forces` (patch list as a parameter), `volFieldValue` (volAverage and max of `epsilon`, `mag(U)`), `yPlus`, and `surfaces` (y = 0 plane, VTK). Verify every function-object type and keyword against a v2606 tutorial before using it. Write `scripts/post/`: `monitors.py` (plots residuals and monitored outputs, reports % change over the last 20 %), `gci.py` (Celik three-grid GCI from a CSV of h and φ), `np_from_torque.py`, `energy_balance.py`, `slices.py` (pyvista, fixed colour ranges so rungs compare), and `ladder.py` (appends a row to `results/ladder.csv`). Include them in rung 1 and show me the outputs.

---

## Rung 1: Toy single-phase mixer (learn the toolchain)

| | |
|---|---|
| **Model** | Square box, 4 flat zero-thickness blades (createBaffles), 1 MRF zone, `simpleFoam` k-ε, water |
| **Mesh** | `blockMesh`, single structured hex block, uniform 2 mm (about 31k cells); blades = internal faces turned into baffles; MRF zone = staircase `cylinderToCell` selection. Study: 30 / 40 / 60 cells across |
| **Why** | Learn every file by hand; no claim to represent the Ambr |
| **Gate** | Converges; torque plateaus; N_p changes < 5 % between the two finest of 3 meshes (2, 1.5, 1 mm) |
| **Validation** | None (not a real geometry). Sanity only: N_p of order 1 |
| **Cost** | Minutes per run |

> [!example] Claude Code task
> Build `cases/rung1_toyMixer/` from the files in my notes [[Single-phase toy mixer]] (square 60 × 60 × 68 mm tank, 4 flat blades r ≤ 16 mm, z 12 to 22 mm, MRF zone r = 19 mm, 300 rpm). Add a `forces` function object on `impeller.*`. Run it, then run a 3-level mesh study (30, 40, 60 cells across). Compute N_p = 2πN·M_z / (ρN³D⁵) with D = 0.032 m from the last 10 % of iterations. Report N_p per mesh and the percentage change. Append rows to `results/ladder.csv`.

---

## Rung 2: Ambr 250 vessel, single phase, bladeless MRF (test an assumption)

| | |
|---|---|
| **Model** | Professor's tapered 200 mL vessel and 4 baffles (reuse `make_target_mesh.py`), his two bladeless MRF zones, **no gas**, `simpleFoam` |
| **Mesh** | Professor's generated **O-grid** `blockMesh` (core square + 4 curved outer blocks, follows the taper), about 72k hex cells, ~1.45 mm axial; baffles via `createBaffles`; MRF zones via `cylinderToCell` (staircase) [^case] |
| **Why** | Hypothesis test: *a bladeless MRF zone drives almost no flow in single phase*, so in his two-phase case the stirring comes mainly from the gas plume. Cheap, and the answer changes how his results should be read |
| **Gate** | Converged; report volume-averaged speed, max speed, and volume-averaged ε |
| **How we would know the hypothesis is wrong** | Mean speed comparable to rung 3 (meshed blades) at the same rpm |
| **Cost** | Under an hour (72k cells, steady) |

> [!example] Claude Code task
> Create `cases/rung2_ambrBladeless1p/` by copying the mesh pipeline from `cases/reference/stirredTank_aeration_Ambr250_target/` (`make_target_mesh.py`, blockMesh, topoSet, createBaffles) but make it single-phase `simpleFoam` with k-ε, water, `nu 1e-6`. Remove the sparger (treat that patch as wall), keep both MRF zones at 300 rpm, top patch `symmetryPlane`. Run to convergence. Report volume-averaged |U|, max |U|, volume-averaged ε, and the tip speed ωR for comparison. Do not change anything in `cases/reference/`.

---

## Rung 3: Ambr 250, single phase, meshed pitched blades (first real validation)

| | |
|---|---|
| **Model** | Same vessel, **two 3-blade 45° pitched impellers, D = 26 mm, pumping down**, at z = 17 and 47 mm [^xu]; blades from a Python-generated STL, `snappyHexMesh` on the rung 2 background mesh; MRF zones around each impeller |
| **Mesh** | Rung 2 O-grid as background, then `snappyHexMesh`: castellated + snapped hex-dominant cells around the blade STL, surface refinement level 2 to 3 on blades, optional 2 to 3 prism layers. Rough estimate 200k to 600k cells (speculative). Ideally the MRF interfaces become **smooth cylinders** (cylinder surfaces as faceZones in snappy) instead of staircases |
| **Why** | First model with the real impeller; power number is a cheap, single-phase validation target |
| **Gate** | `checkMesh` OK; N_p mesh change < 5 % (3 levels); torque converged |
| **Validation** | **Total** N_p (both impellers) vs **1.34** (manufacturer value in Xu Table 1 [^xu], confirmed by the professor as the dual-impeller value); accept ±15 % |
| **Cost** | Probably 1 to 3 h per run on the laptop (speculative; estimate from a short run) |

> [!important] Compare like with like
> Xu's P/V values (8.0, 18.9, 36.9 W/m³ at 300, 400, 500 rpm) come from P/V = N_p ρ N³ D⁵ / V with N_p applied **once** and the **250 mL end volume** [^xu]. Check: 1.34 × 1000 × 5³ × 0.026⁵ / 250×10⁻⁶ ≈ 8.0 W/m³. **Resolved:** the professor confirmed 1.34 is the value for **both impellers together**, so Xu's P/V already includes both impellers. Compare the CFD's **total** N_p with 1.34; still report each impeller separately, since they draw different power. To compare P/V, rescale to the same volume (200 vs 250 mL).

> [!tip] Optional code-to-code check
> Build the same geometry in Ansys Fluent (already set up) and compare N_p. Agreement between two codes is verification, not validation, but it catches setup errors fast.

> [!example] Claude Code task
> Create `cases/rung3_ambrBlades1p/`. Write `scripts/make_pbt_stl.py` that generates an STL of a 3-blade 45° pitched-blade turbine (D = 26 mm, blade height 0.2D, thin blades, hub on the axis) and places copies at z = 17 and 47 mm. Use the rung 2 background mesh, then `snappyHexMesh` to cut the blades. MRF zones: cylinders r = 16 mm, z = 9 to 25 and 39 to 55 mm, rotating so the blades pump down. Add a `forces` function object per impeller. Run at 300 rpm, then a 3-level mesh refinement on the blade surfaces. Report per-impeller and total N_p against 1.34 with percentage error, plus wall time. Then repeat at 400 and 500 rpm on the chosen mesh. Ask before any run over 30 min.

**Deliverable for the semester:** rungs 1 to 3 plus a short report = a **validated single-phase Ambr 250 model**. This is a defensible "stage one model".

---

## Rung 4: Two-phase hydrodynamics, no species

| | |
|---|---|
| **Model** | Rung 3 geometry + air sparged at the tube outlet (10 mL/min, 0.04 vvm). Euler-Euler (`reactingTwoPhaseEulerFoam` with a basic two-phase system, or `twoPhaseEulerFoam`), fixed bubble size, drag + virtual mass, **plus turbulent dispersion** (missing from the reference case) |
| **Mesh** | Rung 3 mesh, possibly **coarsened**: Euler-Euler averaging assumes cells larger than bubbles, so very fine blade refinement conflicts with 1.5 to 3 mm bubbles (the reference case already has ~1.07 mm cells near the outlet [^case]). Keep the sparger outlet as a resolved patch |
| **Why** | Isolate the gas hydrodynamics before adding mass transfer |
| **Gate** | Gas inflow monitor equals the set flow; holdup and ε drift < 5 % over the last 2 s (his gate G3 idea) |
| **Validation** | Post-hoc kLa (Higbie / Xing Eq. 5 form [^xing]) compared with Xu's kLa-model conditions: **2.0, 2.4, 3.7 h⁻¹ at 300, 400, 500 rpm**, 0.04 vvm sparge, no headspace flow [^xu]. Expect only trend agreement at this rung |
| **Sensitivity** | With vs without turbulent dispersion; d_b = 1.5 vs 3 mm |
| **Cost** | Many hours per condition (reference: 14.5 h for 8 s at 72k cells, bladeless [^case]) |

> [!warning] Reconcile the target first
> The reference case uses **2.17 h⁻¹** for Xu at 300 rpm, 10 mL/min [^case], while Xu Table 2 lists **2.0 h⁻¹** for the kLa model at 300 rpm, 0.04 vvm [^xu]. They may come from different figures or runs. Pin down which number is the target, and why, before calibrating anything.

> [!example] Claude Code task
> Create `cases/rung4_ambrBlades2p/` from rung 3. Switch to a two-phase Euler-Euler setup modeled on `cases/reference/.../constant/phaseProperties` but with a basic (non-species) two-phase system, keep its sparger patch and the MRF `nonRotatingPatches (sparger walls)` fix. Add a Burns turbulent-dispersion model. First do a 0.05 s test run and estimate wall time per simulated second; report and wait for my go-ahead. Then run to quasi-steady state, report holdup, ε, and post-hoc kLa (Higbie, D_O2 = 3.05e-9, d = model bubble size) against Xu's 2.0 h⁻¹.

---

## Rung 5: Dissolved O₂ and calibration with hold-out validation

| | |
|---|---|
| **Model** | Rung 4 + species (Henry, Frössling) as in the reference rung 5b [^case], gassing-in kLa from the solver, plus the headspace term |
| **Mesh** | Same as rung 4 (do not change mesh and physics in the same rung) |
| **Why** | kLa from simulated O₂ transfer, directly comparable to the lab's dynamic method |
| **Calibration** | Tune d_b on **one** condition only |
| **Validation** | Predict the **other** Xu conditions without retuning; accept ±20 %. Report the headspace share of total kLa and how sensitive the calibrated d_b is to the headspace model |
| **Why it matters for you** | d_b and the headspace term are both fitted to the same totals: an identifiability problem. Quantify it (profile likelihood or a simple 2-parameter scan) |
| **Cost** | Several conditions × many hours: **cluster territory** |

> [!example] Claude Code task
> Create `cases/rung5_ambrBladesO2/` from rung 4, adding the O₂ species setup from the reference `phaseProperties` (Henry k = 0.026, Frössling Le = 143). Write `scripts/calibrate_db.py` that runs or reads results for d_b ∈ {1.0, 1.5, 2.0, 3.0} mm at 300 rpm / 10 mL/min only, fits d_b, then reports predictions at the held-out conditions. Clearly separate calibration and validation points in the report. Prepare (but do not submit) Slurm scripts for the cluster.

---

## Rung 6: First surrogate (bridge to stage two)

| | |
|---|---|
| **Inputs** | rpm, gas flow, working volume (fill level changes during fed-batch) |
| **Mesh** | Cheapest validated mesh from rungs 4 to 5, **parameterised by fill height** (`make_target_mesh.py` regenerates per DOE point). Mesh identical in topology across points so outputs are comparable |
| **Outputs** | kLa, mean ε, max ε (shear proxy), holdup |
| **Design** | Space-filling DOE (Latin hypercube, about 15 to 25 points) on the cheapest model that passed validation |
| **Surrogate** | Gaussian process; leave-one-out cross-validation error reported |
| **Decision link** | First constrained optimization: maximize kLa subject to ε_max and GEV limits [^xing], as a toy version of the control problem |
| **Cost** | DOE size × per-run cost; a 20-point DOE at about 14 h each is ~12 days serial on a laptop, so this is cluster work |

> [!example] Claude Code task
> Write `scripts/doe_generate.py` (Latin hypercube over rpm 150 to 500, gas 2.5 to 20 mL/min, volume 200 to 250 mL), `scripts/doe_run.py` that clones the chosen rung case per point and writes Slurm jobs, and `scripts/fit_gp.py` that fits a GP to collected results and reports LOO-CV error. Do not launch jobs; produce the scripts and a dry-run listing.

---

## Timeline (realistic)

| Weeks (2026) | Work | Output |
|---|---|---|
| Nov 16 to 22 | Rung 1, rung 2; ask professor for missing cases and `KLA_PLAN.md`; request cluster access | Two rows in ladder; hypothesis answered |
| Nov 23 to Dec 6 | Rung 3: STL, snappyHexMesh, mesh study, N_p at 3 rpm | **Validated single-phase model** |
| Dec 7 to 13 | Rung 4 test run and cost estimate; semester write-up | Stage one report |
| Spring 2027 | Rungs 4 to 5 on the cluster | kLa validation with hold-out |
| Thesis | Rung 6 onward: surrogate, optimization, control | Stage two |

---

## Open questions for the professor

- [ ] Can I have `KLA_PLAN.md`, the `_blades` and `_blades_dbSweep` cases, `postprocess_kla.py`, `xing_submodels.py`?
- [ ] Was omitting turbulent dispersion and lift deliberate (stability) or not yet done?
- [ ] Which Xu kLa value is the target at 300 rpm / 10 mL/min: 2.0 or 2.17 h⁻¹, and from which figure?
- [ ] Is the surface-aeration model (64 % of total kLa) supported by any independent check?
- [ ] Does he agree the bladeless single-phase test (rung 2) is worth running?
- [ ] Cluster sponsorship for Discovery/Explorer.

## Related

- [[OpenFOAM macOS Setup Guide]]
- [[Ambr250 target case]]
- [[Surrogate Modeling]]
- [[Model Predictive Control]]

---

## Sources

[^xu]: Xu, P. et al. (2017). Characterization of TAP Ambr 250 disposable bioreactors, as a reliable scale-down model for biologics process development. *Biotechnol. Prog.* 33:478–489. https://doi.org/10.1002/btpr.2417 (Table 1: 2 three-blade pitched impellers, D = 2.6 cm, N_p = 1.34, 4 baffles, open-pipe sparger, pumping down; Eq. 3 for P/V; Table 2: kLa model 2.0 / 2.4 / 3.7 h⁻¹ at 300 / 400 / 500 rpm, 0.04 vvm sparge, P/V 8.0 / 18.9 / 36.9 W/m³ using the 250 mL end volume).
[^celik]: Celik, I. B., Ghia, U., Roache, P. J., Freitas, C. J., Coleman, H., & Raad, P. E. (2008). Procedure for estimation and reporting of uncertainty due to discretization in CFD applications. *J. Fluids Eng.* 130(7):078001. https://doi.org/10.1115/1.2960953
[^xing]: Xing, Z. et al. (2024). Validation of a CFD model for cell culture bioreactors at large scale and its application in scale-up. *J. Biotechnol.* 387:79–88. https://doi.org/10.1016/j.jbiotec.2024.02.006 (Eq. 5 kLa from ε, gas fraction and bubble size; GEV < 20 m/s criterion).
[^case]: Professor's case `stirredTank_aeration_Ambr250_target`: README.md, `figures_do/do_report.txt`, `surface_kla.json`, `log.reactingTwoPhaseEulerFoam` (solver kLa 0.138 h⁻¹ vs target 2.17 h⁻¹; 52,111 s execution time for 8 s simulated; headspace term 1.395 of 2.17 h⁻¹; later cases calibrate d_b = 1.5 mm).
