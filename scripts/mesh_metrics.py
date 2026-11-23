#!/usr/bin/env python3
"""Mesh numbers needed for the two-phase rungs, from an OpenFOAM ASCII polyMesh.

  * sparger patch: number of faces, area, mean z, vector area (the outward normal should point -z), and the
    U.air value that gives 10 mL/min at alpha.air = 0.5 on that area;
  * cells next to the impeller patches ("impeller.*"): size h = V^(1/3), min / 5th percentile / median, and
    the ratio to the bubble diameter d_b (Euler-Euler averaging wants h > d_b).

Cell volumes come from <case>/0/V (write it first:  openfoam postProcess -func writeCellVolumes -time 0).

Usage:  python3 scripts/mesh_metrics.py CASE [--db 3e-3] [--q-ml-min 10]
"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "post"))
from foamio import read_internal  # noqa: E402


def body(fn):
    t = Path(fn).read_text()
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    return t[t.index("}", t.index("FoamFile")) + 1:]


def labels(fn):
    t = body(fn)
    return np.array(t[t.index("(") + 1:t.rindex(")")].split(), int)


def patches(poly):
    t = body(poly / "boundary")
    out = {}
    for m in re.finditer(r"(\S+)\s*\{([^}]*)\}", t):
        nf = re.search(r"nFaces\s+(\d+)", m.group(2))
        sf = re.search(r"startFace\s+(\d+)", m.group(2))
        if nf and sf:
            out[m.group(1)] = (int(sf.group(1)), int(nf.group(1)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--db", type=float, default=3e-3, help="bubble diameter, m")
    ap.add_argument("--q-ml-min", type=float, default=10.0)
    a = ap.parse_args()
    case = Path(a.case)
    poly = case / "constant" / "polyMesh"
    P = np.array(re.findall(r"\(([-\d.eE+]+) ([-\d.eE+]+) ([-\d.eE+]+)\)", body(poly / "points")), float)
    F = [list(map(int, m.split())) for m in re.findall(r"\d+\(([\d ]+)\)", body(poly / "faces"))]
    own = labels(poly / "owner")
    pt = patches(poly)

    sf, nf = pt["sparger"]
    S, A, zs = np.zeros(3), 0.0, []
    for f in F[sf:sf + nf]:
        x = P[f]
        c = x.mean(0)
        s = sum(0.5 * np.cross(x[i] - c, x[(i + 1) % len(x)] - c) for i in range(len(x)))
        S += s
        A += np.linalg.norm(s)
        zs.append(c[2])
    U = a.q_ml_min * 1e-6 / 60 / (0.5 * A)
    print(f"sparger: {nf} faces, area {A * 1e6:.4f} mm^2, z {np.mean(zs) * 1e3:.4f} mm "
          f"(range {min(zs) * 1e3:.4f}-{max(zs) * 1e3:.4f}), vector area {np.round(S * 1e6, 4)} mm^2, "
          f"U.air for {a.q_ml_min:g} mL/min at alpha 0.5: {U:.5f} m/s")

    vf = case / "0" / "V"
    if not vf.exists():
        sys.exit("no 0/V: run  openfoam postProcess -func writeCellVolumes -time 0  first")
    V = read_internal(vf)
    cells = set()
    for name, (s0, n) in pt.items():
        if name.startswith("impeller"):
            cells.update(own[s0:s0 + n].tolist())
    h = np.cbrt(V[sorted(cells)])
    print(f"cells next to impeller patches: {len(cells)}; h = V^(1/3): min {h.min() * 1e3:.3f} mm, "
          f"5th pct {np.percentile(h, 5) * 1e3:.3f} mm, median {np.median(h) * 1e3:.3f} mm; "
          f"median h / d_b = {np.median(h) / a.db:.3f} (d_b {a.db * 1e3:g} mm)")
    print(f"all cells: {len(V)}, h median {np.median(np.cbrt(V)) * 1e3:.3f} mm")


if __name__ == "__main__":
    main()
