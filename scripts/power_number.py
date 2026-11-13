#!/usr/bin/env python3
"""Impeller power number from an OpenFOAM `forces` function object, and the mesh-study table.

    N_p = P / (rho N^3 D^5),   P = 2 pi N |M_z|

M_z is the moment about the shaft axis (z) from postProcessing/<forcesName>/0/moment.dat, averaged over the
last `--window` fraction of iterations (default 10 %). rho must equal the forces object's rhoInf, because
M_z is reported in N m = rhoInf x (kinematic moment); N_p is then independent of the rho value used.

Each case is given as LABEL=PATH (LABEL = cells across, e.g. 30=cases/x/meshStudy/n30). Cases are reported
in the given order; the percentage change is relative to the previous (coarser) case.

Usage:
  python3 scripts/power_number.py --rung rung1_toyMixer --D 0.032 --rpm 300 \
      30=cases/rung1_toyMixer/meshStudy/n30 40=cases/rung1_toyMixer 60=cases/rung1_toyMixer/meshStudy/n60 \
      [--csv results/ladder.csv] [--note "..."]

(Rung 1 tool, single forces object; for multi-impeller cases use scripts/post/np_from_torque.py.)
"""
import argparse
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "post"))
from foamio import append_ladder, ladder_row  # noqa: E402  (results/ladder.csv, long format)


def read_moment(case, name):
    path = Path(case) / "postProcessing" / name / "0" / "moment.dat"
    rows = [l.split() for l in path.read_text().splitlines() if l.strip() and not l.startswith("#")]
    a = np.array(rows, dtype=float)
    return a[:, 0], a[:, 3]            # iteration, total_z


def n_cells(case):
    log = Path(case) / "log.checkMesh"
    m = re.search(r"^\s*cells:\s+(\d+)", log.read_text(), re.M) if log.exists() else None
    return int(m.group(1)) if m else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cases", nargs="+", help="LABEL=CASE_DIR, coarse to fine")
    ap.add_argument("--rung", required=True)
    ap.add_argument("--D", type=float, required=True, help="impeller diameter, m")
    ap.add_argument("--rpm", type=float, required=True)
    ap.add_argument("--rho", type=float, default=1000.0, help="= rhoInf of the forces object")
    ap.add_argument("--forces", default="impellerForces", help="forces function-object name")
    ap.add_argument("--window", type=float, default=0.10, help="fraction of iterations averaged")
    ap.add_argument("--csv", help="append one row per case to this CSV")
    ap.add_argument("--note", default="")
    a = ap.parse_args()

    N = a.rpm / 60.0
    denom = a.rho * N**3 * a.D**5
    rows, prev = [], None
    print(f"{'mesh':>6} {'cells':>9} {'iters':>6} {'M_z [N m]':>12} {'std':>7} {'N_p':>7} {'change':>8}")
    for spec in a.cases:
        label, case = spec.split("=", 1)
        it, mz = read_moment(case, a.forces)
        n0 = int(math.floor(len(it) * (1 - a.window)))
        sel = mz[n0:]
        mz_mean, mz_std = float(sel.mean()), float(sel.std())
        Np = 2 * math.pi * N * abs(mz_mean) / denom
        change = (Np - prev) / prev * 100 if prev else None
        prev = Np
        win = f"{int(it[n0])}-{int(it[-1])}"
        std_pct = abs(mz_std / mz_mean) * 100
        print(f"{label:>6} {n_cells(case):>9} {int(it[-1]):>6} {mz_mean:>12.5e} {std_pct:>6.2f}% {Np:>7.3f} "
              f"{'' if change is None else f'{change:+.2f}%':>8}")
        chg = "" if change is None else f"; change vs previous mesh {change:.2f} %"
        rows.append(ladder_row(a.rung, case, "Np", Np, "-", mesh=f"{label} cells across", n_cells=n_cells(case),
                               iterations=int(it[-1]), avg_window=win, rpm=a.rpm,
                               note=f"Mz {mz_mean:.6e} N m (std {std_pct:.3f} %), D {a.D} m{chg}; {a.note}"))

    if a.csv:
        append_ladder(rows, a.csv)

if __name__ == "__main__":
    main()
