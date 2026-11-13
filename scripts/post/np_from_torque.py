#!/usr/bin/env python3
"""Per-impeller and total power number from the forces function objects' moment files.

    N_p,i = 2 pi N |M_z,i| / (rho N^3 D^5),    N_p,total = sum_i N_p,i

M_z,i is the moment about the shaft (z) axis from postProcessing/<forces_i>/*/moment.dat (all start-time
folders, merged), averaged over the last `--window` of iterations (default 20 %). rho must equal the forces
objects' rhoInf (M_z is reported in N m = rhoInf x kinematic moment), so N_p does not depend on its value.
N (rev/s) comes from constant/MRFProperties unless --rpm is given.

Also printed per impeller: drift = change of M_z between the first and second half of the window
(iterative convergence), pressure share of M_z, and the sign of F_z (> 0 = pumping down).

Usage:
  python3 scripts/post/np_from_torque.py CASE [CASE ...] --D 0.026 [--target 1.34] [--rung NAME] [--csv]
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foamio import append_ladder, ladder_row, mrf_rpm, n_cells, read_dat, rel, wall_time  # noqa: E402


def torque(case, fo, window):
    m = read_dat(case, fo, "moment.dat")      # time, total xyz, pressure xyz, viscous xyz
    f = read_dat(case, fo, "force.dat")
    n0 = int(len(m) * (1 - window))
    mz = m[n0:, 3]
    half = len(mz) // 2
    return {"Mz": mz.mean(), "drift": (mz[half:].mean() / mz[:half].mean() - 1) * 100,
            "p_share": m[n0:, 6].mean() / mz.mean() * 100, "Fz": f[n0:, 3].mean(),
            "window": f"{int(m[n0, 0])}-{int(m[-1, 0])}", "iters": int(m[-1, 0])}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--D", type=float, required=True, help="impeller (swept) diameter, m")
    ap.add_argument("--rpm", type=float, help="default: omega in constant/MRFProperties")
    ap.add_argument("--rho", type=float, default=1000.0, help="= rhoInf of the forces objects")
    ap.add_argument("--forces", nargs="+", default=["impellerLowerForces", "impellerUpperForces"])
    ap.add_argument("--window", type=float, default=0.20, help="fraction of iterations averaged")
    ap.add_argument("--target", type=float, help="reference N_p per impeller (error shown vs each impeller "
                                                 "and the per-impeller mean; total is listed without error)")
    ap.add_argument("--rung", help="rung name for the ladder (default: case folder name)")
    ap.add_argument("--mesh", default="", help="mesh label for the ladder")
    ap.add_argument("--csv", nargs="?", const="results/ladder.csv", help="append to the ladder CSV")
    ap.add_argument("--note", default="")
    a = ap.parse_args()

    rows = []
    for case in a.cases:
        rpm = a.rpm or mrf_rpm(case)
        N = rpm / 60
        denom = a.rho * N**3 * a.D**5
        res = {fo: torque(case, fo, a.window) for fo in a.forces}
        nps = {fo: 2 * math.pi * N * abs(r["Mz"]) / denom for fo, r in res.items()}
        total = sum(nps.values())
        mean = total / len(nps)
        wt = wall_time(case)
        err = lambda v: "" if a.target is None else f"  ({(v - a.target) / a.target * 100:+.1f} % vs {a.target})"
        any_r = next(iter(res.values()))
        print(f"\n{rel(case)}: {rpm:.0f} rpm, {n_cells(case)} cells, {any_r['iters']} iterations, "
              f"window {any_r['window']} (last {a.window:.0%})"
              + (f", wall time {wt/60:.1f} min" if wt else ""))
        for fo, r in res.items():
            print(f"  {fo:22s} M_z = {r['Mz']:+.5e} N m   N_p = {nps[fo]:.4f}{err(nps[fo])}   "
                  f"drift {r['drift']:+.3f} %, pressure {r['p_share']:.1f} %, F_z {r['Fz']:+.2e} N "
                  f"({'down' if r['Fz'] > 0 else 'UP'}-pumping)")
        print(f"  {'total':22s} N_p = {total:.4f}    mean per impeller = {mean:.4f}{err(mean)}")

        rung = a.rung or Path(case).resolve().name
        common = dict(mesh=a.mesh, n_cells=n_cells(case), iterations=any_r["iters"],
                      avg_window=any_r["window"], rpm=f"{rpm:.0f}")
        for fo, r in res.items():
            rows.append(ladder_row(rung, case, f"Np_{fo.replace('Forces', '')}", nps[fo], "-", a.target,
                                   note=f"Mz {r['Mz']:.5e} N m; drift {r['drift']:+.3f} %; D {a.D} m; {a.note}",
                                   **common))
        rows.append(ladder_row(rung, case, "Np_total", total, "-", None,
                               note=f"sum of {len(nps)} impellers; wall {wt/60:.1f} min; {a.note}" if wt else a.note,
                               **common))
    if a.csv:
        append_ladder(rows, a.csv)


if __name__ == "__main__":
    main()
