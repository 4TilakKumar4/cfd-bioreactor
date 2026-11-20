#!/usr/bin/env python3
"""Per-impeller and total power number from the forces function objects' moment files.

    N_p,i = 2 pi N |M_z,i| / (rho N^3 D^5),    N_p,total = sum_i N_p,i

M_z,i is the moment about the shaft (z) axis from postProcessing/<forces_i>/*/moment.dat (all start-time
folders, merged), averaged over the last `--window` of iterations (default 20 %). rho must equal the forces
objects' rhoInf (M_z is reported in N m = rhoInf x kinematic moment), so N_p does not depend on its value.
N (rev/s) comes from constant/MRFProperties unless --rpm is given.

Target convention (professor, 2026-11-13): the reference N_p = 1.34 (Xu Table 1) is the value for BOTH
impellers together, so --target is compared with the TOTAL N_p only. Each impeller's N_p is still printed
and written to the ladder, without a reference or error.

Also printed per impeller: drift = change of M_z between the first and second half of the window
(iterative convergence), pressure share of M_z, and the sign of F_z (> 0 = pumping down).
Re = N D^2 / nu, with nu from constant/transportProperties (or --nu), is printed and put in the ladder note.
Columns are taken from the .dat header by name (total_z, pressure_z), not by position.
Wall time is summed over restarted log segments (foamio.wall_time_info); if the logs do not cover the
whole run the ladder note says so instead of giving a wrong number.

Usage:
  python3 scripts/post/np_from_torque.py CASE [CASE ...] --D 0.026 [--target 1.34] [--rung NAME] [--csv]
"""
import argparse
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foamio import (append_ladder, column, ladder_row, mrf_rpm, n_cells, read_dat_named, rel,
                    wall_time_info)  # noqa: E402


def kinematic_nu(case):
    """nu from constant/transportProperties (simpleFoam cases), or None."""
    p = Path(case) / "constant" / "transportProperties"
    m = re.search(r"^\s*nu\s+(?:\[[^]]*\]\s*)?([-\deE.+]+)\s*;", p.read_text(), re.M) if p.exists() else None
    return float(m.group(1)) if m else None


def torque(case, fo, window):
    mn, m = read_dat_named(case, fo, "moment.dat")
    fn, f = read_dat_named(case, fo, "force.dat")
    n0 = int(len(m) * (1 - window))
    mz = m[n0:, column(mn, "total_z")]
    half = len(mz) // 2
    return {"Mz": mz.mean(), "drift": (mz[half:].mean() / mz[:half].mean() - 1) * 100,
            "p_share": m[n0:, column(mn, "pressure_z")].mean() / mz.mean() * 100,
            "Fz": f[n0:, column(fn, "total_z")].mean(),
            "window": f"{int(m[n0, 0])}-{int(m[-1, 0])}", "iters": int(m[-1, 0])}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--D", type=float, required=True, help="impeller (swept) diameter, m")
    ap.add_argument("--rpm", type=float, help="default: omega in constant/MRFProperties")
    ap.add_argument("--rho", type=float, default=1000.0, help="= rhoInf of the forces objects")
    ap.add_argument("--nu", type=float, help="kinematic viscosity for Re (default: constant/transportProperties)")
    ap.add_argument("--log", default="log.simpleFoam", help="solver log for the wall time")
    ap.add_argument("--forces", nargs="+", default=["impellerLowerForces", "impellerUpperForces"])
    ap.add_argument("--window", type=float, default=0.20, help="fraction of iterations averaged")
    ap.add_argument("--target", type=float, help="reference TOTAL N_p (both impellers together); error is "
                                                 "shown for the total only, per-impeller values have none")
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
        wt = wall_time_info(case, a.log)
        nu = a.nu or kinematic_nu(case)
        Re = N * a.D**2 / nu if nu else None
        re_txt = f"Re = ND^2/nu = {Re:,.0f} (nu {nu:g})" if Re else "Re unknown (no nu)"
        err = lambda v: "" if a.target is None else f"  ({(v - a.target) / a.target * 100:+.1f} % vs {a.target})"
        any_r = next(iter(res.values()))
        print(f"\n{rel(case)}: {rpm:.0f} rpm, {n_cells(case)} cells, {any_r['iters']} iterations, "
              f"window {any_r['window']} (last {a.window:.0%})"
              + f"; {wt['note']}")
        print(f"  {re_txt}")
        for fo, r in res.items():
            print(f"  {fo:22s} M_z = {r['Mz']:+.5e} N m   N_p = {nps[fo]:.4f}   "
                  f"drift {r['drift']:+.3f} %, pressure {r['p_share']:.1f} %, F_z {r['Fz']:+.2e} N "
                  f"({'down' if r['Fz'] > 0 else 'UP'}-pumping)")
        print(f"  {'total':22s} N_p = {total:.4f}{err(total)}    (mean per impeller {mean:.4f})")

        rung = a.rung or Path(case).resolve().name
        common = dict(mesh=a.mesh, n_cells=n_cells(case), iterations=any_r["iters"],
                      avg_window=any_r["window"], rpm=f"{rpm:.0f}")
        for fo, r in res.items():
            rows.append(ladder_row(rung, case, f"Np_{fo.replace('Forces', '')}", nps[fo], "-", None,
                                   note=f"Mz {r['Mz']:.5e} N m; drift {r['drift']:+.3f} %; D {a.D} m; {re_txt}; {a.note}",
                                   **common))
        rows.append(ladder_row(rung, case, "Np_total", total, "-", a.target,
                               note=f"sum of {len(nps)} impellers; target = total N_p of both impellers; "
                                    f"{wt['note']}; {re_txt}; {a.note}",
                               **common))
    if a.csv:
        append_ladder(rows, a.csv)


if __name__ == "__main__":
    main()
