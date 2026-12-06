#!/usr/bin/env python3
"""Volume-weighted mean |U|, cell maximum |U| and volume-weighted mean epsilon at the latest time.

The tip speed omega R is NOT a reference value for these (a mean liquid speed is not supposed to equal it),
so no error_pct is written. Instead the ratios mean_magU_over_tip and max_magU_over_tip are separate
ladder quantities; the tip speed used is in the note.

Reads <latest>/U (or mag(U)), <latest>/epsilon and <latest>/V. V comes from
    openfoam -c 'postProcess -latestTime -func writeCellVolumes'
which this script does NOT run. Works on any single-phase case, with or without monitors.

Usage:
  python3 scripts/post/flow_stats.py CASE [--tip 0.408] [--rung NAME] [--csv]
"""
import argparse
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foamio import (append_ladder, field_exists, ladder_row, latest_time, mrf_rpm, n_cells, read_field_text,  # noqa: E402
                    read_internal, rel)


def read_vector_internal(path):
    txt = read_field_text(path)
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*\n?\s*(\d+)\s*\(", txt)
    n, start = int(m.group(1)), m.end()
    vals = re.findall(r"\(([-\deE.+]+) ([-\deE.+]+) ([-\deE.+]+)\)", txt[start:])[:n]
    return np.array(vals, float)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--tip", type=float, help="tip speed omega R (m/s); default omega(MRF) x 0.013 m")
    ap.add_argument("--R", type=float, default=0.013, help="impeller radius for the default tip speed, m")
    ap.add_argument("--rung", help="rung name for the ladder (default: case folder name)")
    ap.add_argument("--csv", nargs="?", const="results/ladder.csv", help="append to the ladder CSV")
    ap.add_argument("--note", default="")
    a = ap.parse_args()

    t = latest_time(a.case)
    if not field_exists(t / "V"):
        sys.exit(f"{t}/V missing: run  openfoam -c 'postProcess -latestTime -func writeCellVolumes'  in {a.case}")
    V = read_internal(t / "V")
    magU = read_internal(t / "mag(U)") if field_exists(t / "mag(U)") else \
        np.linalg.norm(read_vector_internal(t / "U"), axis=1)
    eps = read_internal(t / "epsilon")
    # a uniform internalField (e.g. U = 0 everywhere) is read as a single float
    magU = np.broadcast_to(np.asarray(magU, float), V.shape)
    eps = np.broadcast_to(np.asarray(eps, float), V.shape)
    rpm = mrf_rpm(a.case)
    tip = a.tip or rpm * 2 * math.pi / 60 * a.R

    mean_u = float(np.sum(magU * V) / V.sum())
    max_u = float(magU.max())
    mean_eps = float(np.sum(eps * V) / V.sum())
    print(f"{rel(a.case)} at t = {t.name}: {V.size} cells, V = {V.sum()*1e6:.2f} mL, tip speed {tip:.3f} m/s")
    print(f"  mean |U| = {mean_u:.4e} m/s  ({mean_u/tip:.2%} of tip)")
    print(f"  max  |U| = {max_u:.4e} m/s  ({max_u/tip:.2%} of tip; single-cell maximum)")
    print(f"  mean eps = {mean_eps:.4e} m^2/s^3   (rho*eps*V = {1000*mean_eps*V.sum()*1e3:.3f} mW at rho 1000)")

    if a.csv:
        rung = a.rung or Path(a.case).resolve().name
        kw = dict(n_cells=n_cells(a.case) or V.size, iterations=t.name, rpm=f"{rpm:.0f}")
        tip_txt = f"U_tip = omega x {a.R} m = {tip:.4f} m/s"
        mean_note = f"volume-weighted mean over cells, latest time {t.name}; {a.note}"
        max_note = f"maximum over cells (single cell, not volume-weighted), latest time {t.name}; {a.note}"
        append_ladder([ladder_row(rung, a.case, "mean_magU", mean_u, "m/s", None, note=mean_note, **kw),
                       ladder_row(rung, a.case, "max_magU", max_u, "m/s", None, note=max_note, **kw),
                       ladder_row(rung, a.case, "mean_magU_over_tip", mean_u / tip, "-", None,
                                  note=f"{tip_txt}; {mean_note}", **kw),
                       ladder_row(rung, a.case, "max_magU_over_tip", max_u / tip, "-", None,
                                  note=f"{tip_txt}; {max_note}", **kw),
                       ladder_row(rung, a.case, "mean_epsilon", mean_eps, "m^2/s^3", None, note=mean_note, **kw)],
                      a.csv)


if __name__ == "__main__":
    main()
