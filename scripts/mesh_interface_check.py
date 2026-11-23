#!/usr/bin/env python3
"""Rotor-interface geometry check for an OpenFOAM ASCII polyMesh (RUNG3F_AMI.md Phase 1, step 5).

For each rotor interface it takes the faces between the rotor cellZone and the rest of the mesh (for a mesh with
a snapped faceZone these ARE the faceZone faces; the script checks that and reports both), and reports:
  * |n . theta_hat| (theta_hat = tangential direction at the face centre): max, area-weighted mean, and the number
    of faces above 0.05. A surface of revolution about z has n . theta_hat = 0 everywhere.
  * how far the interface is from the ideal cylinder: face-centre radius on the side faces, and the area of faces
    that are neither side (n ~ r_hat) nor cap (n ~ +-z), i.e. "stair" faces.
It also reports the internal faces with the largest non-orthogonality (cell centres from face centres and areas),
with their location, and per-region maxima (inside rotors, on interfaces, elsewhere).

Usage:  python3 scripts/mesh_interface_check.py CASE [--zones rotorLower rotorUpper] [--faceZones ...] [--md OUT]
"""
import argparse
import re
from pathlib import Path

import numpy as np


def body(f):
    t = Path(f).read_text()
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    t = re.sub(r"//[^\n]*", "", t)
    return t[t.index("}", t.index("FoamFile")) + 1:]


def read_points(P):
    t = body(P / "points")
    t = t[t.index("(") + 1:t.rindex(")")]
    return np.array([s.split() for s in re.findall(r"\(([^()]*)\)", t)], float)


def read_faces(P):
    t = body(P / "faces")
    t = t[t.index("(") + 1:t.rindex(")")]
    return [np.array(m.split(), int) for m in re.findall(r"\d+\s*\(([^()]*)\)", t)]


def read_labels(f):
    t = body(f)
    return np.array(t[t.index("(") + 1:t.rindex(")")].split(), int)


def read_zones(f):
    """{name: label array} for cellZones / faceZones (ascii)."""
    t = body(f)
    out = {}
    for m in re.finditer(r"(\w+)\s*\{\s*type\s+\w+;(.*?)\n\s*\}", t, re.S):
        lab = re.search(r"(cellLabels|faceLabels)\s+List<label>\s*(\d+)\s*\(([^)]*)\)", m.group(2), re.S)
        if lab:
            out[m.group(1)] = np.array(lab.group(3).split(), int)
        else:
            lab = re.search(r"(cellLabels|faceLabels)\s+List<label>\s*(\d+)\s*\{(\d+)\}", m.group(2))
            out[m.group(1)] = np.full(int(lab.group(2)), int(lab.group(3))) if lab else np.array([], int)
    return out


def face_geometry(pts, faces):
    """Face centres and area vectors (triangle fan about the point average, as OpenFOAM does)."""
    n = len(faces)
    C, S = np.zeros((n, 3)), np.zeros((n, 3))
    sizes = np.array([len(f) for f in faces])
    for k in np.unique(sizes):
        idx = np.where(sizes == k)[0]
        F = np.array([faces[i] for i in idx])
        X = pts[F]                                   # (m, k, 3)
        xc = X.mean(1)
        sumA, sumAc = np.zeros(len(idx)), np.zeros((len(idx), 3))
        sumN = np.zeros((len(idx), 3))
        for j in range(k):
            a, b = X[:, j], X[:, (j + 1) % k]
            nrm = np.cross(b - a, xc - a)
            ar = np.linalg.norm(nrm, axis=1)
            sumN += nrm
            sumA += ar
            sumAc += ar[:, None] * (a + b + xc) / 3
        C[idx] = sumAc / np.maximum(sumA, 1e-300)[:, None]
        S[idx] = 0.5 * sumN
    return C, S


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--zones", nargs="+", default=["rotorLower", "rotorUpper"], help="rotor cellZones")
    ap.add_argument("--faceZones", nargs="*", help="faceZones to compare with the zone boundary (default: same names)")
    ap.add_argument("--R", type=float, default=0.016)
    ap.add_argument("--md")
    a = ap.parse_args()
    P = Path(a.case) / "constant" / "polyMesh"
    pts, faces = read_points(P), read_faces(P)
    own, nei = read_labels(P / "owner"), read_labels(P / "neighbour")
    nInt, nCells = len(nei), max(own.max(), nei.max()) + 1
    C, S = face_geometry(pts, faces)
    A = np.linalg.norm(S, axis=1)
    N = S / A[:, None]
    cz = read_zones(P / "cellZones")
    fz = read_zones(P / "faceZones") if (P / "faceZones").exists() else {}
    out = [f"## Interface check: `{a.case}`\n"]
    out.append("| interface | faces | of which in faceZone | max abs(n.theta) | area-weighted mean | faces > 0.05 | "
               "side-face radius min / median / max (mm) | 'stair' area share |")
    out.append("|---|---|---|---|---|---|---|---|")
    inzone_any = np.zeros(nCells, bool)
    iface_all = np.zeros(len(faces), bool)
    for zname, fzname in zip(a.zones, a.faceZones or a.zones):
        inz = np.zeros(nCells, bool)
        inz[cz[zname]] = True
        inzone_any |= inz
        bnd = np.where(inz[own[:nInt]] != inz[nei])[0]       # internal faces between zone and rest
        iface_all[bnd] = True
        infz = np.isin(bnd, fz[fzname]).sum() if fzname in fz else 0
        c, n, ar = C[bnd], N[bnd], A[bnd]
        r = np.hypot(c[:, 0], c[:, 1])
        th = np.stack([-c[:, 1], c[:, 0], np.zeros(len(c))], 1) / r[:, None]
        rh = np.stack([c[:, 0], c[:, 1], np.zeros(len(c))], 1) / r[:, None]
        nt = np.abs(np.einsum("ij,ij->i", n, th))
        nr = np.abs(np.einsum("ij,ij->i", n, rh))
        nz = np.abs(n[:, 2])
        side, cap = nr > 0.95, nz > 0.95
        stair = ~(side | cap)
        rs = r[side] * 1e3 if side.any() else np.array([np.nan])
        out.append(f"| {zname} | {len(bnd)} | {infz} | {nt.max():.4f} | {np.sum(nt * ar) / ar.sum():.4f} | "
                   f"{(nt > 0.05).sum()} ({(nt > 0.05).mean() * 100:.1f} %) | {rs.min():.2f} / {np.median(rs):.2f} / "
                   f"{rs.max():.2f} | {ar[stair].sum() / ar.sum() * 100:.1f} % |")
    # non-orthogonality: cell centres from face centres weighted by area (good enough for ranking)
    cc = np.zeros((nCells, 3))
    w = np.zeros(nCells)
    np.add.at(cc, own, C * A[:, None])
    np.add.at(w, own, A)
    np.add.at(cc, nei, C[:nInt] * A[:nInt, None])
    np.add.at(w, nei, A[:nInt])
    cc /= w[:, None]
    d = cc[nei] - cc[own[:nInt]]
    cosang = np.einsum("ij,ij->i", d, N[:nInt]) / np.linalg.norm(d, axis=1)
    ang = np.degrees(np.arccos(np.clip(cosang, -1, 1)))
    rot = inzone_any[own[:nInt]] & inzone_any[nei]
    ifc = iface_all[:nInt]
    out.append("\nNon-orthogonality (deg; cell centres approximated from face centres, so values differ slightly "
               "from checkMesh):\n")
    out.append("| region | internal faces | max | faces > 50 | faces > 60 |\n|---|---|---|---|---|")
    for lab, m in (("rotor interfaces", ifc), ("inside rotors", rot & ~ifc), ("elsewhere", ~rot & ~ifc)):
        out.append(f"| {lab} | {m.sum()} | {ang[m].max():.1f} | {(ang[m] > 50).sum()} | {(ang[m] > 60).sum()} |")
    top = np.argsort(ang)[-5:][::-1]
    out.append("\nWorst faces: " + "; ".join(
        f"{ang[i]:.1f} deg at r {np.hypot(*C[i, :2]) * 1e3:.2f} mm, z {C[i, 2] * 1e3:.2f} mm"
        f"{' (interface)' if ifc[i] else ''}" for i in top))
    s = "\n".join(out) + "\n"
    print(s)
    if a.md:
        Path(a.md).write_text(s)


if __name__ == "__main__":
    main()
