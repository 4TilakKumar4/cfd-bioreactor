#!/usr/bin/env python3
"""Closed cylinder STLs of the two rotor interfaces (r = 16 mm, z = 9-25 and 39-55 mm), 720 segments.
Used ONLY for their feature edges (surfaceFeatureExtract -> the four cap rims), so snappy keeps the rims of the
searchableCylinder interfaces sharp. The interface surfaces themselves are the searchableCylinders."""
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
R, NSEG = 0.016, 720


def cyl(name, z0, z1):
    tri = []
    p = [(R * math.cos(2 * math.pi * i / NSEG), R * math.sin(2 * math.pi * i / NSEG)) for i in range(NSEG)]
    for i in range(NSEG):
        (x0, y0), (x1, y1) = p[i], p[(i + 1) % NSEG]
        tri += [((x0, y0, z0), (x1, y1, z0), (x1, y1, z1)), ((x0, y0, z0), (x1, y1, z1), (x0, y0, z1))]
        tri += [((0, 0, z0), (x1, y1, z0), (x0, y0, z0)), ((0, 0, z1), (x0, y0, z1), (x1, y1, z1))]
    lines = [f"solid {name}"]
    for a, b, c in tri:
        lines += ["  facet normal 0 0 0", "    outer loop"] + [f"      vertex {v[0]:.9e} {v[1]:.9e} {v[2]:.9e}"
                                                             for v in (a, b, c)] + ["    endloop", "  endfacet"]
    lines.append(f"endsolid {name}")
    (HERE / "constant" / "triSurface" / f"{name}Rims.stl").write_text("\n".join(lines) + "\n")


(HERE / "constant" / "triSurface").mkdir(parents=True, exist_ok=True)
cyl("rotorLower", 0.009, 0.025)
cyl("rotorUpper", 0.039, 0.055)
