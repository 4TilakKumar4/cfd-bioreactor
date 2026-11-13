#!/usr/bin/env python3
"""|U| and log10(epsilon) on the y = 0 plane, with FIXED colour ranges so rungs can be compared directly.

Reads the VTK cutting plane written by the `surfaces` function object of cases/common/functions
(postProcessing/surfaces/<latest>/yNormal.vtp, point data interpolated with cellPoint) with pyvista, and
draws it with matplotlib (x horizontal, z vertical, true aspect). Colour ranges are the constants below,
not per-case autoscaling: change them here, for all rungs at once.

Usage:
  python3 scripts/post/slices.py CASE --out results/figures/rung3_slices.png [--title "..."]
"""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
import numpy as np
import pyvista as pv

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foamio import rel  # noqa: E402

U_RANGE = (0.0, 0.45)        # m/s; ~1.1 x the 300 rpm impeller tip speed (0.408 m/s)
LOGEPS_RANGE = (-5.0, 1.0)   # log10(epsilon / (m^2/s^3))


def load(case, surface):
    base = Path(case) / "postProcessing" / "surfaces"
    times = sorted((p for p in base.iterdir() if p.is_dir()), key=lambda p: float(p.name))
    for t in reversed(times):
        for ext in (".vtp", ".vtk"):
            f = t / f"{surface}{ext}"
            if f.exists():
                return t.name, pv.read(f).triangulate()
    sys.exit(f"no {surface}.vtp/.vtk under {base}: run the surfaces function object (cases/common/functions)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--surface", default="yNormal")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default=None)
    a = ap.parse_args()

    tname, s = load(a.case, a.surface)
    pts = np.asarray(s.points)
    faces = np.asarray(s.faces).reshape(-1, 4)[:, 1:]
    tri = mtri.Triangulation(pts[:, 0] * 1e3, pts[:, 2] * 1e3, faces)
    U = np.asarray(s.point_data["mag(U)"]) if "mag(U)" in s.point_data else \
        np.linalg.norm(np.asarray(s.point_data["U"]), axis=1)
    logeps = np.log10(np.clip(np.asarray(s.point_data["epsilon"]), 10 ** LOGEPS_RANGE[0], None))

    fig, axes = plt.subplots(1, 2, figsize=(10, 5.2), constrained_layout=True)
    for ax, val, rng, cmap, label in [
            (axes[0], U, U_RANGE, "viridis", "|U|  [m/s]"),
            (axes[1], logeps, LOGEPS_RANGE, "magma", r"log$_{10}$ $\varepsilon$  [m$^2$/s$^3$]")]:
        im = ax.tripcolor(tri, val, shading="gouraud", cmap=cmap, vmin=rng[0], vmax=rng[1])
        ax.set_aspect("equal")
        ax.set_xlabel("x [mm]")
        ax.set_ylabel("z [mm]")
        fig.colorbar(im, ax=ax, shrink=0.85, label=label, extend="max")
    axes[0].set_title(f"|U| (max {U.max():.3f} m/s)", fontsize=10)
    axes[1].set_title(f"log ε (max {10**logeps.max():.3g} m²/s³)", fontsize=10)
    fig.suptitle(a.title or f"{rel(a.case)}: y = 0 plane, t = {tname}", fontsize=11)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=140)
    print(f"wrote {out}  ({s.n_points} points; |U| max {U.max():.3f} m/s; fixed ranges |U| {U_RANGE}, "
          f"log eps {LOGEPS_RANGE})")


if __name__ == "__main__":
    main()
