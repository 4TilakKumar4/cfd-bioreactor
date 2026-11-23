# Study 2026-11_geometry_sweep

The corrected Ambr 250 geometry (37 °C water; impellers at 24 / 54 mm; shaft, hubs, bearing boss and sparge tube) and a single-phase sweep of elephant-ear blades:
- **sweep levels:** θ 30–45°, t 1.0–1.5 mm, w 0.30–0.50 D (36 cases);
- **target:** N_p = 1.34, both impellers;
- **follow-up:** up to four candidates checked against mixing time at 250 mL, 441 rpm.

Task: `GEOMETRY_SWEEP.md`. Rules, decisions and shared tools: `CLAUDE.md`. Progress: `STATUS.md`.

| folder | contents |
|---|---|
| `config/` | `geometry_v2.yaml` (all inputs, each with its source); `flowPattern_v2` (disc monitors at the v2 heights) |
| `scripts/` | geometry and case builders, mesh-quality and per-case checks, `_v2` copies of shared tools, drivers |
| `cases/bridge/` | B1 (rung 3e + 37 °C water), B2 (B1 + v2 hardware, old blades) |
| `cases/sweep/` | the 36 elephant-ear variants |
| `cases/candidates/` | 250 mL / 441 rpm and 117.5 mL checks of up to four matching geometries |
| `results/` | `parameters_derived.md`, `blade_catalogue.*`, `mesh_quality.csv` / `_report.md`, `bridge_report.md`, `blade_sweep.csv`, `geometry_sweep_report.md`, figures |
| `logs/` | `run_log.md` (every start and finish), `error_log.md` (every error, its diagnosis, fix and result) |
