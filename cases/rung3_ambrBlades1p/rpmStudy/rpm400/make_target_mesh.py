#!/usr/bin/env python3
"""Generate system/blockMeshDict and system/topoSetDict for the Ambr250 target vessel.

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
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

V_TARGET = 200e-6          # m^3, Xu's water volume
R0 = 0.030                 # m, radius at the base (60 mm width)
SLOPE = 0.0025 / 0.120     # radius growth per metre of height (60 -> 65 mm over 120 mm)
Z_IMP = (0.017, 0.047)     # impeller mid-planes
D_IMP = 0.026
BLADE_HALF = 0.5 * 0.2 * D_IMP * math.sin(math.radians(45))   # vertical half-extent, 45 deg PBT
Z_SPARGE = Z_IMP[0] - BLADE_HALF - 0.005                     # 5 mm below the blade bottom edge
R_AVG = 0.03125            # average radius (62.5 mm width)
W_BAFFLE = 0.00625

N_CORE = 24                # cells across the core square (even: axis on a node)
N_RAD = 10                 # radial cells in each outer block
DZ = 1.45e-3               # target axial cell size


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
    H = liquid_height()
    zs = [0.0, Z_SPARGE, H]
    n1 = max(2, round(Z_SPARGE / DZ))
    n2 = max(2, round((H - Z_SPARGE) / DZ))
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

    blk = blocks(0, 8, n1) + blocks(8, 16, n2)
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
    top = ["(16 17 18 19)", "(17 21 22 18)", "(16 20 21 17)", "(19 18 22 23)", "(16 19 23 20)"]
    walls = side(0, 8) + side(8, 16) + floor

    header = f"""/*--------------------------------*- C++ -*----------------------------------*\\
| Stirred-tank teaching case : system/blockMeshDict  (Ambr250 TARGET, 200 mL) |
\\*---------------------------------------------------------------------------*/
// GENERATED by make_target_mesh.py -- edit the script, not this file.
// KLA_PLAN.md Phase 1, section 5.1: tapered Ambr250 vessel (60 mm base, widening 2.5 mm per
// 120 mm), flat bottom, liquid height {H*1e3:.2f} mm for {V_TARGET*1e6:.0f} mL (cone frustum).
// Split at z = {Z_SPARGE*1e3:.2f} mm, the sparge-tube outlet plane (section 5.2 baseline).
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
        + "    // RUNG 2: no sparger patch -- createBaffles puts both sides of the outlet faces on walls\n" \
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
    acts.append(f"""    {{
        name    spargerFaces;    // 2x2 cells around the axis on the z = {Z_SPARGE*1e3:.2f} mm block face
        type    faceSet;
        action  new;
        source  boxToFace;
        {box((-cell - tol, -cell - tol, Z_SPARGE - tol), (cell + tol, cell + tol, Z_SPARGE + tol))}
    }}""")
    acts.append("""    {
        name    spargerFacesZone;
        type    faceZoneSet;
        action  new;
        source  setToFaceZone;
        faceSet spargerFaces;
    }""")
    for name, zc in (("Lower", Z_IMP[0]), ("Upper", Z_IMP[1])):
        acts.append(f"""    {{
        name    rotatingZone{name}Cells;
        type    cellSet;
        action  new;
        source  cylinderToCell;
        point1  (0 0 {zc - half_mrf:.6g});
        point2  (0 0 {zc + half_mrf:.6g});
        radius  0.016;
    }}""")
        acts.append(f"""    {{
        name    rotatingZone{name};
        type    cellZoneSet;
        action  new;
        source  setToCellZone;
        set     rotatingZone{name}Cells;
    }}""")
    topo = f"""/*--------------------------------*- C++ -*----------------------------------*\\
| Stirred-tank teaching case : system/topoSetDict  (Ambr250 TARGET)            |
\\*---------------------------------------------------------------------------*/
// GENERATED by make_target_mesh.py -- edit the script, not this file.
// Baffle faces (cardinal planes, r >= {rin*1e3:.2f} mm = average radius - 6.25 mm), the sparge-tube
// outlet faces, and the two MRF zones (radius 16 mm, z = impeller mid-plane +/- {half_mrf*1e3:.0f} mm).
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
    print(f"sparge outlet           = z {Z_SPARGE*1e3:.2f} mm, square side {2*cell*1e3:.3f} mm, "
          f"area {sparge_area:.3e} m^2 (2.5 mm tube: {math.pi*0.00125**2:.3e})")
    print(f"axial cells             = {n1} + {n2}; cells = {(N_CORE**2 + 4*N_CORE*N_RAD)*(n1+n2):,}")
    return H, sparge_area


if __name__ == "__main__":
    main()
