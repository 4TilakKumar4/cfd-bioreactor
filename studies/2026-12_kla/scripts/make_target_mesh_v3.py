#!/usr/bin/env python3
"""Generate system/blockMeshDict and system/topoSetDict for the Ambr250 target vessel.

STUDY 2026-11_geometry_sweep, _v2 copy of cases/rung3f_ambrBladesAMI/mesh/make_target_mesh.py (rung 3e mesh). Changes:
  * impellers at z = 24 / 54 mm and H from config/geometry_v3.yaml (67.52 mm);
  * no axial split at the old sparge-outlet plane (no plate; the sparge tube is a snapped STL): one block layer;
  * topoSetDict holds the tank-baffle actions only (= the rung 3e topoSetDict.tank);
  * writes into the directory given by --case (default: this directory).
Cell layout (O-grid, N_CORE, N_RAD, DZ) unchanged.

RUNG 3 (cases/rung3_ambrBlades1p) uses this UNCHANGED copy of the rung-2 generator as the background mesh;
snappyHexMesh then cuts the PBT blades into it (system/snappyHexMeshDict).

RUNG 2 (single-phase, cases/rung2_ambrBladeless1p) -- copied from
cases/reference/stirredTank_aeration_Ambr250_target/make_target_mesh.py with exactly two changes,
both in the blockMeshDict boundary list (geometry, cell layout and topoSet are identical):
  1. the top patch `freeSurface` is type symmetryPlane (flat rigid lid) instead of an open patch;
  2. no `sparger` patch: system/createBafflesDict puts BOTH sides of the sparge-tube outlet faces on
     `walls`, so the outlet becomes a closed 2.14 mm zero-thickness plate (no gas, single phase).

KLA_PLAN.md Phase 1: the 200 mL Ambr250 mammalian vessel from Xu 2017 Table 1 / Ambr250 manual
Table 2-1 (KLA_PLAN.md section 5.1), with the section 5.2 baseline sparge tube.

Geometry (all lengths in m):
  * wall: linear taper, radius 30 mm at the base widening 2.5 mm per 120 mm of height
    (base width 60 mm; average width 62.5 mm from the manual's baffle footnote), flat bottom;
  * liquid height H chosen so the cone frustum holds V_TARGET (200 mL);
  * impellers (bladeless here: two MRF zones) centred at 17 and 47 mm, D = 26 mm;
  * 4 zero-thickness baffles, W_b = 6.25 mm measured from the average radius (31.25 mm),
    on the cardinal planes (createBaffles, appended to `walls`);
  * sparge tube outlet: a 2x2-cell square on the axis at z = Z_SPARGE (5 mm below the bottom
    impeller's blade edge), made an internal inlet by createBaffles (sparger above, walls below).

Mesh: O-grid (core square + 4 outer blocks), split axially at Z_SPARGE so the outlet faces lie on a
block face. Core square half-side = 0.6 R/sqrt(2) at each height, as in the other Ambr250 cases.

Usage:  python3 make_target_mesh.py      (prints the derived numbers; writes the two dicts)
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v3 as G  # noqa: E402

HERE = Path(__file__).resolve().parent

V_TARGET = 200e-6          # m^3, Xu's water volume
R0 = 0.030                 # m, radius at the base (60 mm width)
SLOPE = 0.0025 / 0.120     # radius growth per metre of height (60 -> 65 mm over 120 mm)
Z_IMP = tuple(G.v("impeller.z"))     # v2: impeller mid-planes 24 / 54 mm
D_IMP = G.v('impeller.D')     # v3: 26.2 mm (paper)
BLADE_HALF = 0.5 * 0.2 * D_IMP * math.sin(math.radians(45))   # vertical half-extent, 45 deg PBT
Z_SPARGE = Z_IMP[0] - BLADE_HALF - 0.005                     # 5 mm below the blade bottom edge
R_AVG = 0.03125            # average radius (62.5 mm width)
W_BAFFLE = G.CFG['vessel']['baffles']['width']     # v3: 6.35 mm (paper; v2 6.25 mm)

_S = float(__import__('os').environ.get('V3_MESH_SCALE', '1'))   # v3 mesh study (E): all background spacings / s
N_CORE = 2 * round(12 * _S)                # cells across the core square (even: axis on a node)
N_RAD = round(10 * _S)                 # radial cells in each outer block
DZ = 1.45e-3 / _S               # target axial cell size


def radius(z):
    return R0 + SLOPE * z


def frustum_volume(h):
    return math.pi * (R0**2 * h + R0 * SLOPE * h**2 + SLOPE**2 * h**3 / 3)


def liquid_height():
    lo, hi = 0.01, 0.12
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if frustum_volume(mid) < V_TARGET else (lo, mid)
    return 0.5 * (lo + hi)


def level(z):
    """8 O-grid vertices at height z: 4 core-square corners, then 4 outer (45 deg) points."""
    r = radius(z)
    c = 0.6 * r / math.sqrt(2)
    o = r / math.sqrt(2)
    core = [(-c, -c), (c, -c), (c, c), (-c, c)]
    outer = [(-o, -o), (o, -o), (o, o), (-o, o)]
    return [(x, y, z) for x, y in core + outer]


def fmt(p):
    return "(" + " ".join(f"{v:.7g}" for v in p) + ")"


def main():
    global HERE
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", default=str(HERE))
    ap.add_argument("--H", type=float, help="free-surface height, m (default: config vessel.H)")
    args = ap.parse_args()
    HERE = Path(args.case).resolve()
    H = args.H or G.v("vessel.H")             # v2: config 67.52 mm, or set per case for 200 mL of liquid (user 2026-11-20)
    zs = [0.0, H]
    n1 = max(2, round(H / DZ))
    n2 = 0
    cell = 2 * 0.6 * radius(Z_SPARGE) / math.sqrt(2) / N_CORE
    sparge_area = (2 * cell) ** 2

    verts = []
    for z in zs:
        verts += level(z)
    lines = [f"    {fmt(v)}   // {i}" for i, v in enumerate(verts)]

    def blocks(b, t, n):      # b, t = first vertex index of bottom / top level
        c0, c1, c2, c3, o0, o1, o2, o3 = range(b, b + 8)
        d0, d1, d2, d3, p0, p1, p2, p3 = range(t, t + 8)
        nc, nr = N_CORE, N_RAD
        return [
            f"    hex ({c0} {c1} {c2} {c3} {d0} {d1} {d2} {d3}) ({nc} {nc} {n}) simpleGrading (1 1 1)",
            f"    hex ({c1} {o1} {o2} {c2} {d1} {p1} {p2} {d2}) ({nr} {nc} {n}) simpleGrading (1 1 1)",
            f"    hex ({c0} {o0} {o1} {c1} {d0} {p0} {p1} {d1}) ({nr} {nc} {n}) simpleGrading (1 1 1)",
            f"    hex ({c3} {c2} {o2} {o3} {d3} {d2} {p2} {p3}) ({nc} {nr} {n}) simpleGrading (1 1 1)",
            f"    hex ({c0} {c3} {o3} {o0} {d0} {d3} {p3} {p0}) ({nc} {nr} {n}) simpleGrading (1 1 1)",
        ]

    blk = blocks(0, 8, n1)                   # v2: one block layer
    edges = []
    for lev, z in enumerate(zs):
        r, k = radius(z), 8 * lev
        o0, o1, o2, o3 = k + 4, k + 5, k + 6, k + 7
        edges += [f"    arc {o0} {o1} {fmt((0, -r, z))}", f"    arc {o1} {o2} {fmt((r, 0, z))}",
                  f"    arc {o2} {o3} {fmt((0, r, z))}", f"    arc {o3} {o0} {fmt((-r, 0, z))}"]

    def side(k0, k1):         # outer wall faces between two levels
        a, b = k0 + 4, k1 + 4
        return [f"({a} {a+1} {b+1} {b})", f"({a+1} {a+2} {b+2} {b+1})",
                f"({a+2} {a+3} {b+3} {b+2})", f"({a+3} {a} {b} {b+3})"]

    floor = ["(0 3 2 1)", "(1 2 6 5)", "(0 1 5 4)", "(3 7 6 2)", "(0 4 7 3)"]
    top = ["(8 9 10 11)", "(9 13 14 10)", "(8 12 13 9)", "(11 10 14 15)", "(8 11 15 12)"]
    walls = side(0, 8) + floor

    header = f"""/*--------------------------------*- C++ -*----------------------------------*\\
| Stirred-tank teaching case : system/blockMeshDict  (Ambr250 TARGET, 200 mL) |
\\*---------------------------------------------------------------------------*/
// GENERATED by make_target_mesh.py -- edit the script, not this file.
// KLA_PLAN.md Phase 1, section 5.1: tapered Ambr250 vessel (60 mm base, widening 2.5 mm per
// 120 mm), flat bottom, liquid height {H*1e3:.2f} mm for {V_TARGET*1e6:.0f} mL (cone frustum).
// v2 (studies/2026-12_kla): one block layer, no sparge plane split.
FoamFile
{{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      blockMeshDict;
}}

scale   1;

vertices
(
"""
    body = header + "\n".join(lines) + "\n);\n\nblocks\n(\n" + "\n".join(blk) + "\n);\n\nedges\n(\n" \
        + "\n".join(edges) + "\n);\n\nboundary\n(\n" \
        + "    walls               // tapered side wall + flat floor (baffles appended by createBaffles)\n" \
        + "    {\n        type wall;\n        faces\n        (\n" \
        + "\n".join("            " + f for f in walls) + "\n        );\n    }\n" \
        + "    freeSurface         // RUNG 2: flat liquid surface as a rigid frictionless lid\n" \
        + "    {\n        type symmetryPlane;\n        faces\n        (\n" \
        + "\n".join("            " + f for f in top) + "\n        );\n    }\n" \
        + "    // v2: no sparger plate; the sparge tube is a snappyHexMesh STL\n" \
        + ");\n\nmergePatchPairs\n(\n);\n"
    (HERE / "system" / "blockMeshDict").write_text(body)

    tol = 0.2 * cell
    rin = R_AVG - W_BAFFLE
    rout = radius(H) + 0.001
    half_mrf = 8e-3

    def box(lo, hi):
        return f"box     {fmt(lo)} {fmt(hi)};"

    baffle_boxes = [((rin, -4e-4, -1e-3), (rout, 4e-4, H + 1e-3)),
                    ((-rout, -4e-4, -1e-3), (-rin, 4e-4, H + 1e-3)),
                    ((-4e-4, rin, -1e-3), (4e-4, rout, H + 1e-3)),
                    ((-4e-4, -rout, -1e-3), (4e-4, -rin, H + 1e-3))]
    acts = []
    for i, (lo, hi) in enumerate(baffle_boxes):
        acts.append(f"""    {{
        name    baffleFaces;
        type    faceSet;
        action  {'new' if i == 0 else 'add'};
        source  boxToFace;
        {box(lo, hi)}
    }}""")
    acts.append("""    {
        name    baffleFacesZone;
        type    faceZoneSet;
        action  new;
        source  setToFaceZone;
        faceSet baffleFaces;
    }""")
    topo = f"""/*--------------------------------*- C++ -*----------------------------------*\\
| Stirred-tank teaching case : system/topoSetDict  (Ambr250 TARGET)            |
\\*---------------------------------------------------------------------------*/
// GENERATED by make_target_mesh.py -- edit the script, not this file.
// v2: tank-baffle faces only (cardinal planes, r >= {rin*1e3:.2f} mm = average radius - {W_BAFFLE*1e3:.2f} mm).
FoamFile
{{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      topoSetDict;
}}

actions
(
""" + "\n".join(acts) + "\n);\n"
    (HERE / "system" / "topoSetDict").write_text(topo)

    print(f"liquid height H         = {H*1e3:.2f} mm  (frustum volume {frustum_volume(H)*1e6:.2f} mL)")
    print(f"surface width           = {2*radius(H)*1e3:.2f} mm; top-impeller submergence {(H-Z_IMP[1])*1e3:.1f} mm")
    print(f"axial cells             = {n1}; cells = {(N_CORE**2 + 4*N_CORE*N_RAD)*n1:,}")
    return H, sparge_area


if __name__ == "__main__":
    main()
