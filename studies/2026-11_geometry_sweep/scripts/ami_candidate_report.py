#!/usr/bin/env python3
"""ami_candidate_report.py: report for the AMI (rotating-mesh) run of the best candidate th30_t1.5_w0.40 at 250 mL,
441 rpm (user 2026-11-22). Reads only; one core.

  torque   impeller{Lower,Upper}Forces moment.dat total_z over the whole record (0 - 26.59 s), mean per whole
           revolution (T = 60/441 s), as N_p = 2 pi N |M_z| / (rho N^3 D^5), rho 993.3, D 0.026 m; every revolution
           -> results/figures/ami/ami_torque_per_rev.csv; table in 2 s windows (14 revolutions, the settle-rule window)
  settle   from case.json (ami_v2.py settle: two consecutive 14-revolution windows within 2 %) and ami.json
  M        stream-function merging index and disc index M_disc_v2 = Q_down(39)/Q_down(48) from the saved fields
           (scripts/loops_v2.py analyse, impellers 24 / 54 mm; fields read from the decomposed case with
           pyvista's POpenFOAMReader -- the shared flowmap.load_case path for decomposed cases fails with this pyvista);
           M_disc_v2 also from the disc39 / disc48 monitors, mean per revolution, in 2 s windows
  theta95  ami.json (ami_v2.py analyse) per probe and whole volume, both Sc_t, with the time each value had held
           until the end of the record; frozen-flow values from cases/candidates/th30_t1.5_w0.40_250mL_441rpm/mixing.out
Writes results/ami_candidate_report.md, results/figures/ami/{ami_torque_per_rev.csv, ami_M.csv, ami_overview.png}.
"""
import json
import math
import sys
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ST.parent.parent / "scripts" / "post"))
import pyvista as pv  # noqa: E402
import loops_v2 as L  # noqa: E402
from ami_v2 import per_rev, series  # noqa: E402

CASE = ST / "cases" / "candidates" / "th30_t1.5_w0.40_250mL_441rpm_AMI"
STEADY = ST / "cases" / "candidates" / "th30_t1.5_w0.40_250mL_441rpm"
OUT = ST / "results" / "ami_candidate_report.md"
FIG = ST / "results" / "figures" / "ami"
RPM, RHO, D = 441.0, 993.3, 0.026
N = RPM / 60
T = 1 / N
WIN = 14                                   # revolutions per 2 s window (settle rule)


def npv(m):
    return 2 * math.pi * N * abs(m) / (RHO * N**3 * D**5)


def load_decomposed(case, tv):
    r = pv.POpenFOAMReader(str(Path(case) / "case.foam"))
    r.case_type = "decomposed"
    r.cell_to_point_creation = True
    r.disable_all_patch_arrays()
    r.enable_patch_array("internalMesh")
    t = min(r.time_values, key=lambda x: abs(x - float(tv)))
    r.set_active_time_value(t)
    d = r.read()
    return (d["internalMesh"] if "internalMesh" in d.keys() else d[0]), t


def f(x, fmt="{:.3f}"):
    return "–" if x is None or (isinstance(x, float) and math.isnan(x)) else fmt.format(x)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    cj = json.loads((CASE / "case.json").read_text())
    aj = json.loads((CASE / "ami.json").read_text())
    sj = json.loads((STEADY / "checks.json").read_text())
    t_set = cj["settle"]["t_written"]
    t_inj = cj["tracer"]["t_inj"]
    # ---- torque per revolution
    pr = {}
    for imp in ("Lower", "Upper"):
        t, mz = series(CASE, f"impeller{imp}Forces", "moment.dat", "total_z")
        p = per_rev(t, mz, T)
        pr[imp] = {int(k): npv(v) for k, v in p}
    revs = sorted(set(pr["Lower"]) & set(pr["Upper"]))
    t_end = (revs[-1] + 1) * T
    with open(FIG / "ami_torque_per_rev.csv", "w") as fh:
        fh.write("rev,t_start_s,t_end_s,Np_lower,Np_upper,Np_total\n")
        for k in revs:
            fh.write(f"{k},{k * T:.5f},{(k + 1) * T:.5f},{pr['Lower'][k]:.5f},{pr['Upper'][k]:.5f},"
                     f"{pr['Lower'][k] + pr['Upper'][k]:.5f}\n")
    rows_t = []
    for w0 in range(0, len(revs), WIN):
        ks = revs[w0:w0 + WIN]
        if len(ks) < WIN // 2:
            continue
        lo = np.array([pr["Lower"][k] for k in ks]); up = np.array([pr["Upper"][k] for k in ks])
        tot = lo + up
        rows_t.append((ks[0] * T, (ks[-1] + 1) * T, len(ks), lo.mean(), up.mean(), tot.mean(), tot.std() / tot.mean() * 100))
    # windows quoted in the text
    def win_mean(a, b):
        ks = [k for k in revs if k * T >= a - 1e-9 and (k + 1) * T <= b + 1e-9]
        lo = np.mean([pr["Lower"][k] for k in ks]); up = np.mean([pr["Upper"][k] for k in ks])
        return lo, up, lo + up, len(ks)
    w_flow = win_mean(t_set, t_inj)          # 6.59 - 16.59 s, before the tracer
    w_trac = win_mean(t_inj, t_end)          # 16.59 - 26.59 s, during the tracer phase
    w_last5 = win_mean(t_end - 5, t_end)
    w_all = win_mean(t_set, t_end)
    # linear trend of the total per revolution after settling
    ks = np.array([k for k in revs if k * T >= t_set])
    tot = np.array([pr["Lower"][k] + pr["Upper"][k] for k in ks])
    slope = np.polyfit((ks + 0.5) * T, tot, 1)[0]
    trend_pct_per_s = slope / tot.mean() * 100
    # ---- M from fields
    L.load_case = load_decomposed
    L.set_heights(0.024, 0.054)
    r0 = pv.POpenFOAMReader(str(CASE / "case.foam")); r0.case_type = "decomposed"
    times = sorted(r0.time_values)
    mrows = []
    for tv in times:
        try:
            o = L.analyse(str(CASE), tv, 36, D, N, [L.Z_MID - 0.007, L.Z_MID, L.Z_MID + 0.007])
            mrows.append((o["t"], o["M"], o["M_disc"]))
        except Exception as e:                 # noqa: BLE001
            print(f"loops_v2 at t = {tv}: {e}", file=sys.stderr)
    with open(FIG / "ami_M.csv", "w") as fh:
        fh.write("t_s,M_streamfunction,M_disc_v2_fields\n")
        for r in mrows:
            fh.write(f"{r[0]:.4f},{r[1]:.4f},{r[2]:.4f}\n")
    # ---- M_disc from monitors, per revolution
    t39, d39 = series(CASE, "disc39", "surfaceFieldValue.dat", "areaIntegrate(uzDownV2)")
    t48, d48 = series(CASE, "disc48", "surfaceFieldValue.dat", "areaIntegrate(uzDownV2)")
    n = min(len(t39), len(t48))
    tm = t39[:n]; md = np.abs(d39[:n]) / np.maximum(np.abs(d48[:n]), 1e-30)
    prm = {int(k): v for k, v in per_rev(tm, md, T)}
    mon_rows = []
    for a, b, *_ in rows_t:
        ks2 = [k for k in prm if k * T >= a - 1e-9 and (k + 1) * T <= b + 1e-9]
        mon_rows.append(np.mean([prm[k] for k in ks2]) if ks2 else None)
    pairs = [(r[5], m) for r, m in zip(rows_t, mon_rows) if m is not None and r[2] == WIN]
    corr = float(np.corrcoef([p[0] for p in pairs], [p[1] for p in pairs])[0, 1]) if len(pairs) > 3 else float("nan")
    post = [r for r in rows_t if r[0] >= t_set - T and r[2] == WIN]
    post_lo, post_hi = min(r[5] for r in post), max(r[5] for r in post)
    # ---- figure
    fig, ax = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    tt = np.array([(k + 0.5) * T for k in revs])
    ax[0].plot(tt, [pr["Lower"][k] for k in revs], lw=0.8, label="lower")
    ax[0].plot(tt, [pr["Upper"][k] for k in revs], lw=0.8, label="upper")
    ax[0].plot(tt, [pr["Lower"][k] + pr["Upper"][k] for k in revs], lw=1.2, label="total")
    ax[0].axhline(1.337, ls="--", c="grey", lw=0.8); ax[0].text(0.2, 1.345, "steady MRF 1.337", fontsize=8)
    ax[0].axhline(1.34, ls=":", c="k", lw=0.8)
    ax[0].set_ylabel("N_p per revolution"); ax[0].legend(fontsize=8)
    if mrows:
        ax[1].plot([r[0] for r in mrows], [r[1] for r in mrows], "o-", label="stream-function M (fields)")
        ax[1].plot([r[0] for r in mrows], [r[2] for r in mrows], "s-", label="M_disc_v2 (fields)")
    ax[1].plot([(k + 0.5) * T for k in sorted(prm)], [prm[k] for k in sorted(prm)], lw=0.5, alpha=0.6,
               label="M_disc_v2 (monitors, per rev)")
    ax[1].axhline(0.8, ls="--", c="grey", lw=0.8); ax[1].axhline(0.3, ls="--", c="grey", lw=0.8)
    ax[1].set_ylabel("merging index"); ax[1].set_xlabel("t (s)"); ax[1].legend(fontsize=8)
    for a_ in ax:
        a_.axvline(t_set, c="g", lw=0.8); a_.axvline(t_inj, c="m", lw=0.8)
    ax[0].text(t_set, ax[0].get_ylim()[0], " settled", color="g", fontsize=8)
    ax[0].text(t_inj, ax[0].get_ylim()[0], " tracer injected", color="m", fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "ami_overview.png", dpi=130)
    # ---- frozen-flow values
    fz = {}
    txt = (STEADY / "mixing.out").read_text()
    for i, blk in enumerate(txt.split("}")[:2]):
        d = {}
        for line in blk.splitlines():
            if ":" in line and "theta95" in line:
                k, v = line.split(":")
                d[k.strip().strip('"')] = float(v.strip().strip(","))
        fz[("C07", "C09")[i]] = d
    # ---- write
    Lr = []
    a = Lr.append
    a("# AMI (rotating-mesh) run of candidate th30_t1.5_w0.40, 250 mL, 441 rpm (PROVISIONAL)")
    a("")
    a("> **All results here are conditional on the impeller heights of 24 / 54 mm** (config/geometry_v2.yaml, from the "
      "best available information, not measured on the vessel). The bridge runs showed the heights alone move N_p by "
      "about +15 %; if the real heights differ, these numbers move with them.")
    a("")
    a(f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/ami_candidate_report.py`. Model results only; nothing here "
      "has been compared with measured data for this set-up. 1.34, 1.47 and 4.4 s are reference values, not measurements.")
    a("")
    a("**Case.** `cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI`: the steady candidate's geometry (θ 30°, t 1.5 mm, "
      "w/D 0.40, shaft, boss, sparge tube; 250 mL, free surface 84.4 mm) with the two rotor zones turning (AMI, "
      "pimpleFoam, standard k–ε, 37 °C water ν 6.96e-7 m²/s, ρ 993.3 kg/m³), 282,802 cells, 4 ranks. "
      f"Record 0 – {t_end:.2f} s ({len(revs)} whole revolutions, 70,348 time steps in three segments: 0 – 6.59 s settle, "
      f"6.59 – 16.59 s flow (first tracer attempt, tracer not transported), 16.59 – 26.59 s tracer rerun with the flow "
      "still running). Initial flow: the steady MRF candidate's final iteration (3000), copied cell by cell "
      "(`scripts/build_ami_v2.py`).")
    a("")
    a("## Comparison with the frozen-flow (steady MRF) results and the targets")
    a("")
    c7, c9 = aj["C07"], aj["C09"]
    a("| quantity | AMI (this run) | steady MRF + frozen-flow tracer | target | AMI vs target |")
    a("|---|---|---|---|---|")
    a(f"| N_p total, settle window {aj['window_s'][0]:.2f}–{aj['window_s'][1]:.2f} s | **{aj['Np_total']:.3f}** | 1.337 | 1.34 / 1.47 | "
      f"{(aj['Np_total'] / 1.34 - 1) * 100:+.1f} % / {(aj['Np_total'] / 1.47 - 1) * 100:+.1f} % |")
    a(f"| N_p total, {t_set:.2f}–{t_end:.2f} s (all after settling) | {w_all[2]:.3f} | 1.337 | 1.34 / 1.47 | "
      f"{(w_all[2] / 1.34 - 1) * 100:+.1f} % / {(w_all[2] / 1.47 - 1) * 100:+.1f} % |")
    a(f"| N_p lower / upper, settle window | {aj['Np_lower']:.3f} / {aj['Np_upper']:.3f} | "
      f"{sj.get('Np_lower', 0.7433):.3f} / {sj.get('Np_upper', 0.5938):.3f} | – | – |")
    a(f"| θ₉₅ whole volume, Sc_t 0.7 / 0.9 | **{c7['theta95_volume_CoV']:.2f} / {c9['theta95_volume_CoV']:.2f} s** | 3.60 / 3.80 s | 4.4 s | "
      f"{(c7['theta95_volume_CoV'] / 4.4 - 1) * 100:+.0f} % / {(c9['theta95_volume_CoV'] / 4.4 - 1) * 100:+.0f} % |")
    a(f"| N·θ₉₅ (volume, Sc_t 0.7 / 0.9) | {N * c7['theta95_volume_CoV']:.0f} / {N * c9['theta95_volume_CoV']:.0f} | "
      f"{N * 3.60:.0f} / {N * 3.80:.0f} | ≈ 30 (Sartorius) | – |")
    lateM = [r[1] for r in mrows if r[0] >= t_set - 1e-6]
    a(f"| stream-function M, mean of snapshots after settling (range) | {np.mean(lateM):.3f} ({min(lateM):.2f}–{max(lateM):.2f}) | "
      f"{sj['M_streamfunction']:.3f} | – | – |")
    a(f"| P_ε / P_shaft | {aj['P_ratio']:.3f} | {sj['P_ratio']:.3f} | ≤ 1 | – |")
    a("")
    a(f"N_p from the settle window is {(aj['Np_total'] / 1.337 - 1) * 100:+.1f} % against the steady MRF value; over "
      f"everything after settling it is {(w_all[2] / 1.337 - 1) * 100:+.1f} %. The whole-volume θ₉₅ is "
      f"{c7['theta95_volume_CoV'] / 3.60:.1f}× (Sc_t 0.7) and {c9['theta95_volume_CoV'] / 3.80:.1f}× (0.9) the frozen-flow value, and "
      "about twice the 4.4 s target. In the steady model the candidate met both targets; with the impellers turning it is "
      "outside ±5 % of 1.34 but within ±5 % of 1.47, and it misses the mixing-time target by about a factor of two.")
    a("")
    a("## Torque per revolution over the whole record")
    a("")
    a(f"Every revolution: `results/figures/ami/ami_torque_per_rev.csv`; figure `results/figures/ami/ami_overview.png`. "
      f"Table: means of the per-revolution N_p in consecutive {WIN}-revolution windows (≈ 2 s, the settle-rule window); "
      "SD = revolution-to-revolution standard deviation of the total within the window.")
    a("")
    a("| t (s) | revs | N_p lower | N_p upper | N_p total | SD total (%) | M_disc_v2 (monitors) |")
    a("|---|---|---|---|---|---|---|")
    for (a0, b0, nr, lo, up, to, sd), mm in zip(rows_t, mon_rows):
        mark = " (settle window)" if abs(a0 - aj["window_s"][0]) < T and nr == WIN else ""
        a(f"| {a0:.2f}–{b0:.2f}{mark} | {nr} | {lo:.3f} | {up:.3f} | {to:.3f} | {sd:.1f} | {f(mm)} |")
    a("")
    s = cj["settle"]["state"]
    a(f"**When it settled.** By the rule set for this run (both impellers' per-revolution torque: two consecutive "
      f"14-revolution windows within 2 %), the torque settled at **t = {t_set:.2f} s** (≈ {t_set / T:.0f} revolutions from "
      f"the steady start): window {s['Lower']['window'][0]:.2f}–{s['Lower']['window'][1]:.2f} s against the one before, "
      f"lower {s['Lower']['change_pct']:.2f} %, upper {s['Upper']['change_pct']:.2f} %.")
    a("")
    a(f"**After that the torque has no trend but swings slowly.** Total N_p: {w_flow[2]:.3f} over {t_set:.2f}–{t_inj:.2f} s, "
      f"{w_trac[2]:.3f} over {t_inj:.2f}–{t_end:.2f} s, {w_last5[2]:.3f} over the last 5 s; linear trend of the total after "
      f"settling {trend_pct_per_s:+.2f} % per s (none to speak of). But the 2 s window means swing between "
      f"{post_lo:.3f} and {post_hi:.3f} (±{(post_hi - post_lo) / (post_hi + post_lo) * 100:.1f} %) over several seconds. The settle "
      f"rule happened to be met in a low phase: the settle-window value {aj['Np_total']:.3f} is below that range, "
      f"and the **mean over everything after settling, {w_all[2]:.3f}, is the better estimate** of the time-averaged N_p. "
      f"(The earlier status note of a slow upward drift, from the 6.59–16.59 s segment alone, does not hold over the whole "
      f"record.) Revolution-to-revolution scatter of each impeller: lower {aj['Np_lower_rev_sd_pct']:.1f} %, upper "
      f"{aj['Np_upper_rev_sd_pct']:.1f} % (settle window).")
    a("")
    a(f"**The swings follow the flow pattern.** Across the 2 s windows, total N_p and the monitor M_disc_v2 are "
      f"anti-correlated (r = {corr:.2f}, {len(pairs)} windows): the torque is high when less of the upper impeller's core "
      "flow continues down past mid-height (loops more separate), low when the loops merge. The same sign as the "
      "project's rung 3f AMI run on the old geometry, where M fell to 0.72 by 4.5 s while the torque rose 20–30 % "
      "(results/flowpattern_report.md). There, as here, the merged-loop steady MRF state is not kept once the rotor "
      "actually turns.")
    a("")
    a("## Merging index over time")
    a("")
    a("Stream-function M and the disc index M_disc_v2 = Q_down(39 mm) / Q_down(48 mm) from the saved fields "
      "(`scripts/loops_v2.py`, impellers 24 / 54 mm, 36 azimuths; every saved time, about 1 s apart), "
      "`results/figures/ami/ami_M.csv`. Reading of M: ≥ 0.8 merged (one loop through both impellers), ≤ 0.3 separate. "
      "M_disc_v2 is not interchangeable with M (different definition; in the steady candidate M "
      f"{sj['M_streamfunction']:.3f} vs M_disc_v2 {sj['M_disc_v2']:.3f}). Fields are instantaneous snapshots (not averaged over "
      "a revolution), so single values scatter. Rotation about the axis leaves r and z (and U_z) unchanged, so the "
      "azimuthal means do not depend on the rotor position beyond the blade-shaped holes.")
    a("")
    a("| t (s) | stream-function M | M_disc_v2 (fields) |")
    a("|---|---|---|")
    for r in mrows:
        a(f"| {r[0]:.2f} | {r[1]:.3f} | {r[2]:.3f} |")
    if mrows:
        late = [r for r in mrows if r[0] >= t_set - 1e-6]
        a("")
        Ms = np.array([r[1] for r in late]); Mds = np.array([r[2] for r in late])
        a(f"After settling ({len(late)} snapshots, {late[0][0]:.2f}–{late[-1][0]:.2f} s): M mean {Ms.mean():.3f} "
          f"(range {Ms.min():.3f}–{Ms.max():.3f}), M_disc_v2 mean {Mds.mean():.3f} (range {Mds.min():.3f}–{Mds.max():.3f}). "
          f"Steady MRF: M {sj['M_streamfunction']:.3f}, M_disc_v2 {sj['M_disc_v2']:.3f}.")
    a("")
    a("## Mixing time per probe (tracer rerun)")
    a("")
    a(f"Tracer: the same slug as the steady mixing test (C = 1 in a sphere r 4 mm on the axis 3 mm below the surface), "
      f"injected at t = {t_inj:.2f} s into the running flow, diffusivity ν/700 + ν_t/Sc_t. θ₉₅ = time after injection from "
      "which the probe (or the whole-volume coefficient of variation) stays within 5 % of the final mean. Probe positions "
      "are assumed (scripts/mixing_v2.py): floor DO spot r 20 mm, 135°, z 1.5 mm; between the impellers r 8 mm, 0°, z 39 mm; "
      "near the surface by the wall r = R − 3 mm, 225°, 3 mm below the surface. Frozen-flow values: "
      "`cases/candidates/th30_t1.5_w0.40_250mL_441rpm/mixing.out`.")
    a("")
    te = c7["t_end_after_inj"]
    a("| location | AMI Sc_t 0.7 | AMI Sc_t 0.9 | held until end (0.7 / 0.9) | frozen flow 0.7 / 0.9 | target |")
    a("|---|---|---|---|---|---|")
    for key, lab in (("floor_DO", "floor DO spot"), ("between_impellers", "between impellers"),
                     ("surface_wall", "near surface by the wall"), ("volume_CoV", "**whole volume (CoV)**")):
        v7, v9 = c7[f"theta95_{key}"], c9[f"theta95_{key}"]
        f7, f9 = (3.60, 3.80) if key == "volume_CoV" else (fz["C07"].get(f"theta95_{key}"), fz["C09"].get(f"theta95_{key}"))
        a(f"| {lab} | {f(v7, '{:.2f} s')} | {f(v9, '{:.2f} s')} | {f(te - v7, '{:.1f}')} / {f(te - v9, '{:.1f}')} s | "
          f"{f(f7, '{:.2f}')} / {f(f9, '{:.2f}')} s | 4.4 s |")
    a("")
    a(f"**Caveat: the run ended at the {te:.1f} s cap before the stop rule was met** (every probe and the CoV inside the 5 % "
      "band for 2 s). The floor DO spot and the surface probe entered the band less than 1.2 s before the end, so "
      "those values are not confirmed by a 2 s hold: they could be later if the signal left the band again. The "
      "whole-volume values held for 1.1–1.4 s. Tracer mass drift "
      f"{c7['mass_drift_pct']:+.2f} % (0.7) / {c9['mass_drift_pct']:+.2f} % (0.9). The order of the probes is the same as in "
      "the frozen flow (between impellers first, floor and surface last), but every time is {:.1f}–{:.1f}× longer.".format(
      min(c[f"theta95_{k}"] / fz[n][f"theta95_{k}"] for c, n in ((c7, "C07"), (c9, "C09")) for k in ("floor_DO", "between_impellers", "surface_wall")),
      max(c[f"theta95_{k}"] / fz[n][f"theta95_{k}"] for c, n in ((c7, "C07"), (c9, "C09")) for k in ("floor_DO", "between_impellers", "surface_wall"))))
    a("")
    a("## Reading")
    a("")
    a("- With the impellers turning, the best steady candidate draws "
      f"{(aj['Np_total'] / 1.337 - 1) * 100:+.0f} to {(w_all[2] / 1.337 - 1) * 100:+.0f} % more power than in the steady MRF "
      f"model (N_p {aj['Np_total']:.3f}–{w_all[2]:.3f} against 1.337), which puts it between the two reference values "
      f"({(aj['Np_total'] / 1.34 - 1) * 100:+.0f} to {(w_all[2] / 1.34 - 1) * 100:+.0f} % over 1.34, "
      f"{(aj['Np_total'] / 1.47 - 1) * 100:+.0f} to {(w_all[2] / 1.47 - 1) * 100:+.0f} % over 1.47).")
    a("- The time-accurate flow mixes about twice as slowly as the frozen steady flow; θ₉₅ 8.6–8.9 s against 4.4 s. "
      "The frozen-flow mixing times of all four candidates (3.3–4.1 s) are therefore probably too short.")
    a(f"- The loops are less merged in the time-accurate flow (M about {np.mean([r[1] for r in mrows if r[0] >= t_set - 1e-6]):.2f} "
      f"after settling against {sj['M_streamfunction']:.2f} steady), which fits slower top-to-bottom exchange." if mrows else "")
    a("- One AMI run of one candidate; no mesh study for the AMI set-up. The steady-to-AMI difference may be similar "
      "for the other candidates, but that is not tested.")
    OUT.write_text("\n".join(x for x in Lr) + "\n")
    print(f"wrote {OUT}")
    print(json.dumps(dict(Np_settle=aj["Np_total"], Np_after=w_all[2], Np_flow=w_flow[2], Np_tracer=w_trac[2],
                          Np_last5=w_last5[2], trend_pct_per_s=trend_pct_per_s, n_M=len(mrows)), default=float))


if __name__ == "__main__":
    main()
