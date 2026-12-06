#!/usr/bin/env python3
"""surface_turb.py: near-surface turbulence of a steady case (user 2026-12-04, item C; input to the surface kLa model).

From the latest time of CASE (ascii fields k, epsilon; cell centres C written here with postProcess writeCellCentres if
missing; cell volumes V):
  eps_surf, k_surf      area-weighted mean over the cell layer under the free surface: the cells owning the freeSurface
                        patch faces, weighted by those faces' areas
  eps_surf_vol, k_surf_vol  volume-weighted mean over the same cells (the measure the AMI run monitors; for the AMI / steady ratio)
  layer_h_mm            mean height of that layer (cell volume / top-face area)
  profile               volume-weighted mean k and epsilon in 1 mm depth bins over the top 10 mm (depth = H - z of the cell centre)
  eps_top10, k_top10    volume-weighted mean over the whole top 10 mm
Writes CASE/surface_turb.json and prints it. Usage: python3 surface_turb.py CASE [--time T]
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "scripts" / "post"))
from foamio import read_internal  # noqa: E402
from mesh_interface_check import face_geometry, read_faces, read_labels, read_points  # noqa: E402


def boundary(P):
    t = (P / "boundary").read_text()
    out = {}
    for m in re.finditer(r"\n\s*(\w+)\s*\{([^}]*)\}", t):
        n, s = re.search(r"nFaces\s+(\d+);", m.group(2)), re.search(r"startFace\s+(\d+);", m.group(2))
        if n and s:
            out[m.group(1)] = (int(s.group(1)), int(n.group(1)))
    return out


def read_vec(p):
    t = Path(p).read_text()
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*\n?\s*(\d+)\s*\(", t)
    n = int(m.group(1))
    b = t[m.end():]
    return np.array(re.findall(r"\(([^()]*)\)", b[:b.index("\n)")])[:n], dtype=object).astype(str), n


def cell_centres(case, td):
    f = td / "C"
    if not f.exists():
        subprocess.run(["openfoam", "-c", f"postProcess -func writeCellCentres -time {td.name} > log.writeCellCentres.surf 2>&1"],
                       cwd=case, check=True)
    t = f.read_text()
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*\n?\s*(\d+)\s*\(", t)
    n = int(m.group(1))
    b = t[m.end():]
    arr = re.findall(r"\(([-\deE.+]+) ([-\deE.+]+) ([-\deE.+]+)\)", b[:b.index("\n)")])
    return np.array(arr[:n], float)


def latest(case):
    ts = [p for p in case.iterdir() if p.is_dir() and re.fullmatch(r"[0-9.eE+-]+", p.name) and p.name != "0"]
    return max(ts, key=lambda p: float(p.name))


def analyse(case, time=None):
    case = Path(case).resolve()
    td = case / time if time else latest(case)
    P = case / "constant" / "polyMesh"
    bd = boundary(P)
    s0, nf = bd["freeSurface"]
    own = read_labels(P / "owner")
    faces = read_faces(P)
    pts = read_points(P)
    sf = faces[s0:s0 + nf]
    _, S = face_geometry(pts, sf)
    A = np.linalg.norm(S, axis=1)
    cells = own[s0:s0 + nf]
    k, eps = read_internal(td / "k"), read_internal(td / "epsilon")
    Vf = td / "V" if (td / "V").exists() else None
    if Vf is None:
        subprocess.run(["openfoam", "-c", f"postProcess -func writeCellVolumes -time {td.name} > log.writeCellVolumes.surf 2>&1"],
                       cwd=case, check=True)
        Vf = td / "V"
    V = read_internal(Vf)
    C = cell_centres(case, td)
    H = float(np.mean([pts[f][:, 2].mean() for f in sf]))
    out = dict(case=case.name, time=td.name, H_mm=H * 1e3, n_layer_cells=int(len(cells)), area_mm2=float(A.sum() * 1e6))
    out["eps_surf"] = float(np.sum(eps[cells] * A) / A.sum())
    out["k_surf"] = float(np.sum(k[cells] * A) / A.sum())
    out["eps_surf_vol"] = float(np.sum(eps[cells] * V[cells]) / V[cells].sum())
    out["k_surf_vol"] = float(np.sum(k[cells] * V[cells]) / V[cells].sum())
    out["layer_h_mm"] = float(V[cells].sum() / A.sum() * 1e3)
    d = H - C[:, 2]
    prof = []
    for lo in range(10):
        m = (d >= lo * 1e-3) & (d < (lo + 1) * 1e-3)
        if m.any():
            prof.append(dict(depth_mm=lo + 0.5, n=int(m.sum()), eps=float(np.sum(eps[m] * V[m]) / V[m].sum()),
                             k=float(np.sum(k[m] * V[m]) / V[m].sum())))
    out["profile"] = prof
    m = (d >= 0) & (d < 0.010)
    out["eps_top10"] = float(np.sum(eps[m] * V[m]) / V[m].sum())
    out["k_top10"] = float(np.sum(k[m] * V[m]) / V[m].sum())
    out["eps_tank"] = float(np.sum(eps * V) / V.sum())
    (case / "surface_turb.json").write_text(json.dumps(out, indent=1))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--time")
    a = ap.parse_args()
    print(json.dumps(analyse(a.case, a.time), indent=1))


if __name__ == "__main__":
    main()
