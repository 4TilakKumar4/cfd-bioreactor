#!/usr/bin/env python3
"""Energy balance: turbulent dissipation in the liquid vs shaft power from the impeller torque.

    P_eps   = rho * sum(epsilon_i V_i)            (latest time; epsilon is per unit mass in simpleFoam)
    P_shaft = 2 pi N * sum_impellers |M_z|        (M_z averaged over the last `--window` of iterations)

In a steady state, the power the impellers put in is dissipated, so P_eps / P_shaft = 1 ideally. k-epsilon
usually under-predicts epsilon in the impeller stream, and this ratio does not count the mean-flow viscous
dissipation or the dissipation inside the wall-function cells, so 0.5-0.9 is common. Without forces
objects (bladeless MRF) only P_eps is reported.

Needs <latest>/V (openfoam -c 'postProcess -latestTime -func writeCellVolumes').

Usage:
  python3 scripts/post/energy_balance.py CASE [--rho 1000] [--rung NAME] [--csv]
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foamio import (append_ladder, column, field_exists, ladder_row, latest_time, mrf_rpm, n_cells, read_dat_named,
                    read_internal, rel)  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--rho", type=float, default=1000.0, help="= rhoInf of the forces objects")
    ap.add_argument("--forces", nargs="+", default=["impellerLowerForces", "impellerUpperForces"])
    ap.add_argument("--window", type=float, default=0.20)
    ap.add_argument("--rung")
    ap.add_argument("--csv", nargs="?", const="results/ladder.csv")
    ap.add_argument("--note", default="")
    a = ap.parse_args()

    t = latest_time(a.case)
    if not field_exists(t / "V"):
        sys.exit(f"{t}/V missing: run  openfoam -c 'postProcess -latestTime -func writeCellVolumes'  in {a.case}")
    V = read_internal(t / "V")
    eps = read_internal(t / "epsilon")
    p_eps = a.rho * float(np.sum(eps * V))
    rpm = mrf_rpm(a.case)
    N = rpm / 60

    pp = Path(a.case) / "postProcessing"
    have = [fo for fo in a.forces if (pp / fo).exists()]
    print(f"{rel(a.case)} at t = {t.name}, {rpm:.0f} rpm")
    print(f"  P_eps   = rho * int(eps dV) = {p_eps*1e3:.4f} mW   (P/V = {p_eps/V.sum():.2f} W/m^3)")
    rung = a.rung or Path(a.case).resolve().name
    kw = dict(n_cells=n_cells(a.case) or V.size, iterations=t.name, rpm=f"{rpm:.0f}")
    rows = [ladder_row(rung, a.case, "P_eps", p_eps, "W", None, note=f"rho {a.rho}; {a.note}", **kw)]
    if have:
        mz = []
        for fo in have:
            names, m = read_dat_named(a.case, fo, "moment.dat")
            mz.append(abs(m[int(len(m) * (1 - a.window)):, column(names, "total_z")].mean()))
        p_shaft = 2 * math.pi * N * sum(mz)
        print(f"  P_shaft = 2 pi N sum|M_z| = {p_shaft*1e3:.4f} mW   ({' + '.join(f'{x:.4e}' for x in mz)} N m)")
        print(f"  P_eps / P_shaft = {p_eps/p_shaft:.3f}")
        rows += [ladder_row(rung, a.case, "P_shaft", p_shaft, "W", None, note=f"{len(have)} impellers; {a.note}", **kw),
                 ladder_row(rung, a.case, "P_eps_over_P_shaft", p_eps / p_shaft, "-", 1.0,
                            note=f"energy balance; last {a.window:.0%} torque; {a.note}", **kw)]
    else:
        print("  no forces output: shaft power not available (bladeless MRF?)")
    if a.csv:
        append_ladder(rows, a.csv)


if __name__ == "__main__":
    main()
