#!/usr/bin/env python3
"""ami_heights_report.py: impeller-height SENSITIVITY TEST (user 2026-11-22), side by side: the AMI-with-tracer run of
candidate th30_t1.5_w0.40 (250 mL, 441 rpm) at impeller heights 24/54 mm and at 17/47 mm. Reads only; one core.

Per case (steady MRF source case + its _AMI case):
  steady   checks.json: N_p lower/upper/total, stream-function M, M_disc_v2, discharge angles
  torque   per whole revolution (T = 60/441 s) from impeller*Forces total_z; N_p over the settle window (ami.json) and the
           mean over everything after the settle time (the better estimate: the 24/54 run showed slow swings)
  M        stream-function M and M_disc_v2 from every saved field (scripts/loops_v2.py at the case's heights, decomposed
           case read with pyvista POpenFOAMReader); intermittency = share of post-settle snapshots with M < 0.8 (the
           'merged' threshold of loops.py) and the spread of the per-revolution monitor M_disc_v2 (10/50/90 % quantiles,
           CoV); monitors: disc39/disc48 at 24/54 mm, disc32r/disc41r at 17/47 mm (same positions relative to the impellers)
  corr     Pearson r between total N_p and monitor M_disc_v2, per revolution and per 14-revolution (~2 s) window, after
           settling
  theta95  ami.json, every probe and the whole volume, both Sc_t, with the hold time to the end of the record
Writes results/ami_heights_sensitivity.md, results/figures/ami/ami_heights_{torque,M}.png and per-case CSVs.
Usage: python3 ami_heights_report.py [--test]   (--test: the 24/54 run in both columns, to check the script)
"""
import argparse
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

CAND = ST / "cases" / "candidates"
OUT = ST / "results" / "ami_heights_sensitivity.md"
FIG = ST / "results" / "figures" / "ami"
RPM, RHO, D = 441.0, 993.3, 0.026
N = RPM / 60
T = 1 / N
WIN = 14
TARGET_TH = 4.4
CASES = {
    "24/54 mm": dict(src="th30_t1.5_w0.40_250mL_441rpm", zimp=(0.024, 0.054), mid="disc39", up="disc48"),
    "17/47 mm": dict(src="th30_t1.5_w0.40_250mL_441rpm_z17_47", zimp=(0.017, 0.047), mid="disc32r", up="disc41r"),
}
PROBES = (("floor_DO", "floor DO spot"), ("between_impellers", "between impellers (r 8 mm, z 39 mm)"),
          ("surface_wall", "near surface by the wall"), ("volume_CoV", "whole volume (CoV)"))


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


def analyse(label, c):
    src = CAND / c["src"]
    ami = CAND / (c["src"] + "_AMI")
    out = dict(label=label, src=src, ami=ami, ok=False)
    if (src / "checks.json").exists():
        out["steady"] = json.loads((src / "checks.json").read_text())
    if not (ami / "ami.json").exists():
        return out
    cj = json.loads((ami / "case.json").read_text())
    aj = json.loads((ami / "ami.json").read_text())
    out.update(ok=True, aj=aj, t_set=cj["settle"]["t_written"], settled=cj["settle"].get("settled"),
               t_inj=cj.get("tracer", {}).get("t_inj"), zimp_case=cj.get("zimp"))
    if [round(z, 4) for z in cj.get("zimp", c["zimp"])] != [round(z, 4) for z in c["zimp"]]:
        raise SystemExit(f"{ami}: case.json zimp {cj.get('zimp')} != expected {c['zimp']}")
    pr = {}
    for imp in ("Lower", "Upper"):
        t, mz = series(ami, f"impeller{imp}Forces", "moment.dat", "total_z")
        pr[imp] = {int(k): npv(v) for k, v in per_rev(t, mz, T)}
    revs = sorted(set(pr["Lower"]) & set(pr["Upper"]))
    tot = {k: pr["Lower"][k] + pr["Upper"][k] for k in revs}
    post = [k for k in revs if k * T >= out["t_set"] - 1e-9]
    out.update(revs=revs, pr=pr, tot=tot, t_end=(revs[-1] + 1) * T,
               Np_after=float(np.mean([tot[k] for k in post])),
               Np_after_lower=float(np.mean([pr["Lower"][k] for k in post])),
               Np_after_upper=float(np.mean([pr["Upper"][k] for k in post])),
               trend=float(np.polyfit([(k + 0.5) * T for k in post], [tot[k] for k in post], 1)[0] / np.mean([tot[k] for k in post]) * 100))
    wins = [post[i:i + WIN] for i in range(0, len(post), WIN) if len(post[i:i + WIN]) == WIN]
    out["win_np"] = [float(np.mean([tot[k] for k in w])) for w in wins]
    # monitors
    tm, dm = series(ami, c["mid"], "surfaceFieldValue.dat", "areaIntegrate(uzDownV2)")
    tu, du = series(ami, c["up"], "surfaceFieldValue.dat", "areaIntegrate(uzDownV2)")
    n = min(len(tm), len(tu))
    md = np.abs(dm[:n]) / np.maximum(np.abs(du[:n]), 1e-30)
    prm = {int(k): v for k, v in per_rev(tm[:n], md, T)}
    pk = [k for k in post if k in prm]
    out["mdisc_rev"] = prm
    m = np.array([prm[k] for k in pk])
    out["mdisc_q"] = np.quantile(m, [0.1, 0.5, 0.9]).tolist()
    out["mdisc_cov"] = float(m.std() / m.mean() * 100)
    out["r_rev"] = float(np.corrcoef([tot[k] for k in pk], m)[0, 1])
    wm = [float(np.mean([prm[k] for k in w if k in prm])) for w in wins]
    out["win_mdisc"] = wm
    out["r_win"] = float(np.corrcoef(out["win_np"], wm)[0, 1]) if len(wins) > 3 else float("nan")
    out["n_win"] = len(wins)
    # fields
    L.load_case = load_decomposed
    L.set_heights(*c["zimp"])
    (ami / "case.foam").touch(exist_ok=True)              # reader marker; build_ami_v2 does not create it
    r0 = pv.POpenFOAMReader(str(ami / "case.foam"))
    r0.case_type = "decomposed"
    rows = []
    for tv in sorted(r0.time_values):
        try:
            o = L.analyse(str(ami), tv, 36, D, N, [L.Z_MID - 0.007, L.Z_MID, L.Z_MID + 0.007])
            rows.append((float(o["t"]), float(o["M"]), float(o["M_disc"])))
        except Exception as e:              # noqa: BLE001
            print(f"{label}: loops_v2 at t = {tv}: {e}", file=sys.stderr)
    out["Mrows"] = rows
    late = [r for r in rows if r[0] >= out["t_set"] - 1e-6]
    Ms = np.array([r[1] for r in late])
    out.update(M_mean=float(Ms.mean()), M_min=float(Ms.min()), M_max=float(Ms.max()), M_n=len(Ms),
               M_share_below=float((Ms < 0.8).mean()), M_snap_dt=float(np.median(np.diff([r[0] for r in late]))) if len(late) > 1 else float("nan"))
    tag = c["src"].replace("th30_t1.5_w0.40_250mL_441rpm", "").strip("_") or "z24_54"
    FIG.mkdir(parents=True, exist_ok=True)
    with open(FIG / f"ami_heights_{tag}_per_rev.csv", "w") as fh:
        fh.write("rev,t_mid_s,Np_lower,Np_upper,Np_total,M_disc_v2_monitor\n")
        for k in revs:
            fh.write(f"{k},{(k + 0.5) * T:.4f},{pr['Lower'][k]:.5f},{pr['Upper'][k]:.5f},{tot[k]:.5f},{f(prm.get(k), '{:.4f}')}\n")
    with open(FIG / f"ami_heights_{tag}_M.csv", "w") as fh:
        fh.write("t_s,M_streamfunction,M_disc_v2_fields\n")
        for r in rows:
            fh.write(f"{r[0]:.4f},{r[1]:.4f},{r[2]:.4f}\n")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    cases = dict(CASES)
    if a.test:
        cases["17/47 mm"] = dict(CASES["24/54 mm"])
    R = {k: analyse(k, c) for k, c in cases.items()}
    A, B = R["24/54 mm"], R["17/47 mm"]
    Lr = []
    a_ = Lr.append
    a_("# Impeller-height sensitivity test: AMI with tracer at 24/54 mm and 17/47 mm (PROVISIONAL)")
    a_("")
    a_("> **This is a sensitivity test of the impeller heights, not a geometry estimate.** The real heights are not known "
       "from measurement; 24/54 mm is the study's best-information value and 17/47 mm is the rung 3 value. The comparison "
       "shows how much N_p, the loop pattern and the mixing time depend on the heights, all else equal. Neither column "
       "is a prediction for the real vessel.")
    a_("")
    a_(f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/ami_heights_report.py`{' (TEST: 24/54 mm in both columns)' if a.test else ''}. "
       "Model results only; nothing is compared with measured data. 1.34, 1.47 and 4.4 s are reference values.")
    a_("")
    a_("**Set-up (both).** Blade θ 30°, t 1.5 mm, w/D 0.40; shaft, hubs, boss, sparge tube; 250 mL (free surface set per case); "
       "441 rpm; 37 °C water; standard k–ε. Steady MRF run (simpleFoam), then AMI (pimpleFoam, rotating mesh, 1° per step) "
       "started from it; settled by the 2 % rule (two consecutive 14-revolution windows, both impellers); tracer slug on the "
       "axis 3 mm below the surface, Sc_t 0.7 and 0.9, run to mixed + 2 s (at least 6 s). **Only difference:** impellers, "
       "cylindrical rotor zones (r 16 mm, same axial extent around each impeller), sparge-tube outlet (same 1.25 mm design "
       "clearance below the lower zone) and the flow monitors moved down 7 mm together. Tracer cap: 10 s at 24/54 mm, "
       "12 s at 17/47 mm. Probes at the same absolute positions: the 'between impellers' probe (z 39 mm) is at mid-height "
       "for 24/54 mm but 8 mm below the upper impeller for 17/47 mm.")
    a_("")
    if not B["ok"]:
        a_("**17/47 mm: pending** (not finished when this file was generated).")
        a_("")
    a_("## Side by side")
    a_("")
    a_("| quantity | 24/54 mm | 17/47 mm | change |")
    a_("|---|---|---|---|")

    def row(lab, x, y, fmt="{:.3f}", pct=True):
        ch = f"{(y / x - 1) * 100:+.1f} %" if pct and x not in (None, 0) and y is not None else (
            f"{y - x:+.3f}" if (x is not None and y is not None) else "–")
        a_(f"| {lab} | {f(x, fmt)} | {f(y, fmt)} | {ch} |")
    sA, sB = A.get("steady", {}), B.get("steady", {})
    row("steady MRF N_p total", sA.get("Np_total"), sB.get("Np_total"))
    row("steady MRF N_p lower / upper", None, None)
    Lr[-1] = (f"| steady MRF N_p lower / upper | {f(sA.get('Np_lower'))} / {f(sA.get('Np_upper'))} | "
              f"{f(sB.get('Np_lower'))} / {f(sB.get('Np_upper'))} | – |")
    row("steady stream-function M", sA.get("M_streamfunction"), sB.get("M_streamfunction"), pct=False)
    a_(f"| steady discharge angle lower / upper (° from straight down) | {f(sA.get('discharge_angle_lower_deg'), '{:.1f}')} / "
       f"{f(sA.get('discharge_angle_upper_deg'), '{:.1f}')} | {f(sB.get('discharge_angle_lower_deg'), '{:.1f}')} / "
       f"{f(sB.get('discharge_angle_upper_deg'), '{:.1f}')} | – |")
    if A["ok"]:
        g = lambda X, k: X[k] if X["ok"] else None  # noqa: E731
        a_(f"| AMI settled at (2 % rule) | {f(A['t_set'], '{:.2f} s')} | {f(g(B, 't_set'), '{:.2f} s')} | – |")
        row("**AMI N_p total, mean after settling**", A["Np_after"], g(B, "Np_after"))
        a_(f"| AMI N_p lower / upper, after settling | {A['Np_after_lower']:.3f} / {A['Np_after_upper']:.3f} | "
           f"{f(g(B, 'Np_after_lower'))} / {f(g(B, 'Np_after_upper'))} | – |")
        row("AMI N_p total, settle window (ami.json)", A["aj"]["Np_total"], B["aj"]["Np_total"] if B["ok"] else None)
        a_(f"| AMI N_p vs 1.34 / 1.47 (after settling) | {(A['Np_after'] / 1.34 - 1) * 100:+.1f} % / {(A['Np_after'] / 1.47 - 1) * 100:+.1f} % | "
           + (f"{(B['Np_after'] / 1.34 - 1) * 100:+.1f} % / {(B['Np_after'] / 1.47 - 1) * 100:+.1f} %" if B["ok"] else "–") + " | – |")
        a_(f"| AMI vs steady N_p | {(A['Np_after'] / sA['Np_total'] - 1) * 100:+.1f} % | "
           + (f"{(B['Np_after'] / sB['Np_total'] - 1) * 100:+.1f} %" if B["ok"] and sB else "–") + " | – |")
        a_(f"| trend of total N_p after settling | {A['trend']:+.2f} %/s | {f(g(B, 'trend'), '{:+.2f} %/s')} | – |")
        row("stream-function M, mean of snapshots after settling", A["M_mean"], g(B, "M_mean"), pct=False)
        a_(f"| M range (snapshots, n, spacing) | {A['M_min']:.2f}–{A['M_max']:.2f} ({A['M_n']}, {A['M_snap_dt']:.1f} s) | "
           + (f"{B['M_min']:.2f}–{B['M_max']:.2f} ({B['M_n']}, {B['M_snap_dt']:.1f} s)" if B["ok"] else "–") + " | – |")
        a_(f"| **M intermittency**: share of snapshots with M < 0.8 | {A['M_share_below'] * 100:.0f} % | "
           + (f"{B['M_share_below'] * 100:.0f} %" if B["ok"] else "–") + " | – |")
        a_(f"| M_disc_v2 per revolution (monitors): 10 / 50 / 90 % | {' / '.join(f'{x:.2f}' for x in A['mdisc_q'])} | "
           + (" / ".join(f"{x:.2f}" for x in B["mdisc_q"]) if B["ok"] else "–") + " | – |")
        a_(f"| M_disc_v2 per revolution, CoV | {A['mdisc_cov']:.0f} % | {f(g(B, 'mdisc_cov'), '{:.0f} %')} | – |")
        a_(f"| **torque–M correlation** r (N_p vs M_disc_v2), per revolution | {A['r_rev']:+.2f} | {f(g(B, 'r_rev'), '{:+.2f}')} | – |")
        a_(f"| torque–M correlation r, per ~2 s window (n) | {A['r_win']:+.2f} ({A['n_win']}) | "
           + (f"{B['r_win']:+.2f} ({B['n_win']})" if B["ok"] else "–") + " | – |")
        for key, lab in PROBES:
            for sc, nm in (("0.7", "C07"), ("0.9", "C09")):
                xa = A["aj"][nm][f"theta95_{key}"]
                xb = B["aj"][nm][f"theta95_{key}"] if B["ok"] else None
                bold = "**" if key == "volume_CoV" else ""
                a_(f"| {bold}θ₉₅ {lab}, Sc_t {sc}{bold} | {f(xa, '{:.2f} s')} ({(xa / TARGET_TH - 1) * 100:+.0f} % vs 4.4 s) | "
                   + (f"{f(xb, '{:.2f} s')} ({(xb / TARGET_TH - 1) * 100:+.0f} % vs 4.4 s)" if xb is not None and not math.isnan(xb) else
                      ("not mixed by the cap" if B["ok"] else "–")) + " | "
                   + (f"{(xb / xa - 1) * 100:+.0f} %" if xb and not math.isnan(xb) else "–") + " |")
        for X in (A, B):
            if X["ok"]:
                te = X["aj"]["C07"]["t_end_after_inj"]
                held = {k: (te - X["aj"]["C07"][f"theta95_{k}"]) for k, _ in PROBES}
                short = [lab for k, lab in PROBES if not math.isnan(held[k]) and held[k] < 2.0]
                a_("")
                a_(f"*{X['label']}:* tracer ran {te:.1f} s after injection; "
                   + (f"values held < 2 s before the end (Sc_t 0.7), not confirmed by the hold rule: {', '.join(short)}."
                      if short else "every value held at least 2 s (Sc_t 0.7)."))
    a_("")
    a_("## Torque per ~2 s window after settling")
    a_("")
    if A["ok"]:
        n = max(len(A["win_np"]), len(B.get("win_np", [])))
        a_("| window | 24/54 N_p total | 24/54 M_disc_v2 | 17/47 N_p total | 17/47 M_disc_v2 |")
        a_("|---|---|---|---|---|")
        for i in range(n):
            ga = lambda X, k: X[k][i] if X["ok"] and i < len(X[k]) else None  # noqa: E731
            a_(f"| {i + 1} | {f(ga(A, 'win_np'))} | {f(ga(A, 'win_mdisc'))} | {f(ga(B, 'win_np'))} | {f(ga(B, 'win_mdisc'))} |")
        a_("")
        a_("Window 1 starts at each case's settle time; 14 revolutions each. Every revolution and every M snapshot: "
           "`results/figures/ami/ami_heights_*_per_rev.csv`, `ami_heights_*_M.csv`; figures `ami_heights_torque.png`, "
           "`ami_heights_M.png`.")
        fig, ax = plt.subplots(figsize=(9, 4))
        for X in (A, B):
            if X["ok"]:
                ax.plot([(k + 0.5) * T for k in X["revs"]], [X["tot"][k] for k in X["revs"]], lw=0.8, label=X["label"])
        ax.axhline(1.34, ls=":", c="k", lw=0.8); ax.axhline(1.47, ls="--", c="grey", lw=0.8)
        ax.set_xlabel("t (s)"); ax.set_ylabel("N_p total per revolution"); ax.legend(); fig.tight_layout()
        fig.savefig(FIG / "ami_heights_torque.png", dpi=130)
        fig, ax = plt.subplots(figsize=(9, 4))
        for X in (A, B):
            if X["ok"]:
                ax.plot([r[0] for r in X["Mrows"]], [r[1] for r in X["Mrows"]], "o-", ms=3, label=f"M {X['label']}")
        ax.axhline(0.8, ls="--", c="grey", lw=0.8)
        ax.set_xlabel("t (s)"); ax.set_ylabel("stream-function M"); ax.legend(); fig.tight_layout()
        fig.savefig(FIG / "ami_heights_M.png", dpi=130)
    OUT.write_text("\n".join(Lr) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
