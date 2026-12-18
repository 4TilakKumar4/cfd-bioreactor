# CFD-based bioreactor control

OpenFOAM models of a small stirred bioreactor: the Ambr 250 vessel with elephant-ear impellers, filled with 200–250 mL of
water at 37 °C. The aim of stage one is a model whose numbers can be checked against published measurements:

- the power number, N_p;
- the mixing time, as N·t_m;
- the oxygen transfer coefficient, kLa.

Stage two, planned for the thesis, uses that model to build a surrogate and a control layer.

Every number in this repository is a model result unless a report says it was compared with measured data. Reports name
the measured points that were fitted and the ones that were predicted. A result is called "validated" only if it was
compared with data that was not used to tune it.

## Where things are

| path | contents |
|---|---|
| `PLAN.md` | the model ladder: each rung adds one step of realism, with an acceptance gate and a status log |
| `results/ladder.csv` | one row per rung and quantity: value, reference, error, mesh, cells, iterations, averaging window |
| `cases/rung*/` | the ladder cases, rungs 1–4. Each has `Allrun`, `Allclean`, `0.orig/` and a `README.md` (purpose, geometry, models, what changed from the previous rung) |
| `cases/reference/` | the professor's original cases. **Do not edit them**; copy them first |
| `results/` | the rung reports (`rung<N>_report.md`), control and diagnostic reports, figures |
| `scripts/` | shared tools (`power_number.py`, `mesh_metrics.py`, …) and post-processing in `scripts/post/` |
| `studies/2026-11_geometry_sweep/` | corrected Ambr 250 geometry and a 36-case sweep of elephant-ear blades against N_p and mixing time |
| `studies/2026-12_kla/` | geometry v3 (Miranda et al. 2026), its power and mixing checks, and the reproduction of Xu et al. (2017) kLa with a headspace model |
| `data/` | digitised measurements from Xu et al. (2017), Fig. 1 a–c, with reading uncertainties |
| `CLAUDE.md` | working rules for the project: environment, conventions, ladder rules |

Each study folder has its own `README.md`, `STATUS.md` (current state, newest first), `CLAUDE.md` (rules and decisions)
and `logs/` (`run_log.md` and `error_log.md`). A study keeps everything it creates inside its own folder.

## Where the work stands

- **Ladder, rungs 1–4.**
  - The single-phase model with conforming MRF zones gives a total N_p of 1.561, which is +16.5 % against the measured 1.34
    for both impellers (`results/rung3e_report.md`).
  - Two-phase runs and gas-off controls are documented in `results/rung4_*.md` and `results/twophase_*.md`.
- **Geometry sweep (2026-11).** See `studies/2026-11_geometry_sweep/results/geometry_sweep_report.md`.
- **kLa study (2026-12).** Computations frozen on 2026-12-09. The final reports and figures are copied in
  `studies/2026-12_kla/results/final_bundle/`, with a description of each file in `INDEX.md`.
  - **Power number:** with the segment blade outline, geometry v3 gives N_p 1.781 against the paper's 1.58 (+12.7 %, no probe;
    `gate_v3.md`).
  - **pH probe:** the model's probe adds 0.1–1.4 % to N_p against the measured +34 %. This gap is not explained
    (`probe_test_v3.md`).
  - **kLa:** two bubble models are calibrated at 300 rpm, S2 (fixed bubble size) and S2b (bubble size set by turbulence).
    - At 400 rpm, S2b predicts 2.42 h⁻¹ against the measured 2.40.
    - At 500 rpm both fall short of the measured 3.70 h⁻¹: S2 gives 2.44 and S2b 2.78 (Table 2 calibration; `s2b_breakup.md`).
  - **Uncertainty:** each source of uncertainty and its size is listed in `uncertainty_table.md`.

## Environment

- **OpenFOAM** ESI v2606, the native macOS app (gerlero/openfoam-app). Its commands work only inside an `openfoam` session.
  From zsh, run them through the launcher: `openfoam ./Allrun` or `openfoam <utility>`.
- **ParaView** 6.2.1 (`/Applications/ParaView-6.2.1.app`). Its `pvbatch` makes the flow cuts in
  `studies/2026-12_kla/scripts/flow_viz.py`.
- **Python** 3 with the packages in `requirements.txt` (numpy, scipy, matplotlib, pyvista):
  `python3 -m pip install -r requirements.txt`.
- If MPI or compilation misbehaves while Conda is active, deactivate Conda.

## Running a case

```
cd cases/rung3e_conformingMRF      # or any case folder
openfoam ./Allrun                  # mesh, initial fields, solve
openfoam ./Allclean                # back to the committed state
```

Read the case's `README.md` first: some cases restart from another case's solution, and the README says which.
Before any run expected to take more than 30 minutes, estimate its wall time from a short test run.

## What is not in git

- Time directories, `processor*/`, `postProcessing/`, `constant/polyMesh/`, `dynamicCode/` and `log.*`: the case scripts
  regenerate them (see `.gitignore`).
- `config/ntfy_topic`: the phone-alert topic, which is private. Anyone who knows it can read and send alerts.

## Literature

The top-level `literature/` folder is empty in git. The kLa study's plan and paper notes are in `studies/2026-12_kla/literature/`.
The papers used most:

- **Xu et al. (2017):** kLa measurements in the Ambr 250 (`data/` holds the digitised figures).
- **Miranda et al. (2026):** power numbers and mixing times for the Ambr 250 with elephant-ear impellers (the source of
  geometry v3).
