# Final bundle: study 2026-12_kla (frozen 2026-12-09)

Copies of the final reports and figures, taken 2026-12-09 after the last analysis. **Computations are frozen: no further
runs.** The originals stay in `results/` and are produced by the scripts in `scripts/` (each report names its script and
sources). If an original is regenerated later, this copy does not change. Model results only; where measured data appear,
the report says which points were fitted and which were predicted. Nothing here is called validated.

Conditions unless a report says otherwise: Xu et al. (2017) vessel, geometry v3 (Miranda et al. 2026), segment blades,
pH probe, 200 mL water at 37 °C, steady MRF, standard k-ε, 10 mL/min sparge.

## kLa model chain

| file | contents |
|---|---|
| `s1_surface.md` / `.json` | **S1**: surface constant c_s fitted at one point (Xu Fig. 1b, 350 rpm headspace); the other eight points predicted; DO-probe simulation and Monte Carlo set-up used by every later step |
| `s2_bubbles.md` / `.json` | **S2**: bubble size d_b fitted at 300 rpm (Table 2 and Fig. 1a), 400 / 500 rpm predicted; one-way vs two-phase checks; F 500 lower bound and the 500 rpm what-if |
| `s2b_breakup.md` / `.json` | **S2b**: bubble size scaling with ε (break-up, cap 4 / 3 mm) vs S2 and Xu's correlation; bubble / surface split; F 500 lower bound and what-if |
| `s3_gas_rate.md` / `.json` | **S3**: predictions at 450 rpm for 6 and 20 mL/min against measurements used in no calibration |
| `s4_exponents.md` / `.json` | **S4**: fit kLa = K (P/V)^a G_g^b to the S2 / S2b predictions vs Xu's a = 0.25, b = 0.61 and the measured points |

## Two-phase runs (F)

| file | contents |
|---|---|
| `twophase_v3_report.md` | set-up and results of the two-phase runs (F 300, F 500) on mesh 0.71 |
| `f300_tube20_pocket_diagnosis.md` | F 300: the gas pocket at the lower impeller (trapped-gas share) |
| `bubble_oneway_compare.md` / `.json` | **F 300 vs one-way**: holdup and a by height, with and without trapped / inlet cells (15 % rule) |
| `f500_acceptance_check.md` | F 500 acceptance check: not usable (not settled at 1.92 s); F 400 deliberately not run (user 2026-12-09) |
| `f500_lower_bound.md` / `.json` | F 500 at 1.92 s as a lower bound on holdup and a vs the one-way model and F 300, with 500/300 ratios |
| `f500_whatif.md` / `.json` | lower-bound **what-if** (not a calibrated prediction): one-way kLa_b at 500 rpm × the F 500 / one-way holdup ratio (≥ 1.25) |

## Power number, mesh and uncertainty

| file | contents |
|---|---|
| `power_gate.md` | first power gate (mesh 1.0, 250 mL, 441 rpm) vs Miranda et al. N_p; outline choice (segment) |
| `gate_v3.md` / `.json` | power gate on mesh 1.41, with and without the probe |
| `meshstudy4_v3.md` / `.json`, `meshstudy4_report.md` | four-mesh study of N_p (scales 0.71–2.0) at 200 mL, 300 rpm |
| `probe_test_v3.md` / `.json` | larger pH-probe tests: +0.1 to +1.4 % on N_p in the model vs +34 % measured |
| `uncertainty_v3.md`, `uncertainty_v3_m141.json` | numerical uncertainty: mesh study (Celik et al. 2008), and at mesh 1.41 the rotor-zone size and k-ω SST (attempts 1 and 2, indicative) |
| `uncertainty_table.md` / `.json` | **uncertainty table** for N_p and kLa at 300 / 400 / 500 rpm: each source's size, how it was estimated, whether the calibrations absorb it |

## Figures (`figures/`, copies of `results/figures/final/`)

| file | contents |
|---|---|
| `fig1_kla_pred_vs_measured.png` | predicted vs measured kLa: S2 and S2b, both calibrations, 95 % intervals, 300–500 rpm and 450 rpm at 6 / 20 mL/min |
| `fig2_bubble_surface_split.png` | bubble / surface split of kLa by speed (models vs the Fig. 1b data) |
| `fig3_f300_vs_oneway.png` | F 300 vs the one-way model (holdup by height) |
| `fig4_Ntm_vs_miranda.png` | N·t_m compared with Miranda et al. (2026) |
| `figure_data.json` | every number plotted, with its source |
