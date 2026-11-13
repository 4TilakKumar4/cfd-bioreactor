#!/usr/bin/env python3
"""Write STL surfaces of a 3-blade 45-degree pitched-blade turbine (PBT), one copy per impeller height.

Geometry (defaults = the Ambr250 impellers, rung 3):
  * D = 26 mm = SWEPT diameter (the blade's outer corners lie on r = 13 mm; the blade centreline tip is
    at 12.87 mm), 3 blades 120 deg apart, pitch 45 deg;
  * blade height W = 0.2 D = 5.2 mm, measured ALONG the pitched blade (the usual PBT W/D convention,
    and the one make_target_mesh.py uses: vertical extent W sin(45) = 3.68 mm, so blade_half = 1.84 mm);
  * THIN blades: each blade is an open, zero-thickness rectangle. snappyHexMesh turns it into a baffle
    (faceType baffle), so both blade faces are walls without having to resolve a thickness;
  * hub: a closed cylinder on the axis (radius 2.5 mm, height = W) that snappyHexMesh removes from the mesh;
    the blades start 0.5 mm inside the hub so there is no gap at the blade root;
  * no shaft.

Pumping direction: with the shaft rotating at +omega about +z (right-hand rule: anticlockwise seen from
above), a DOWN-pumping blade has its leading edge HIGHER than its trailing edge; the leading face then
faces forward-and-down and pushes liquid down. The blade direction across its height is
    s = cos(pitch) e_t + sigma sin(pitch) e_z,   sigma = +1 for down-pumping at omega > 0
(e_t = direction of blade motion). After a run, the axial force of the liquid on a down-pumping
impeller is UP (F_z > 0, the reaction to pushing liquid down).

Outputs, per impeller NAME at height z0 (names default to impellerLower, impellerUpper):
    <out>/<NAME>_blades.stl   (open surface: 3 blades)       -> snappy faceZone + baffle
    <out>/<NAME>_hub.stl      (closed cylinder, normals out)  -> snappy wall
Units: metres.

Usage:
    python3 scripts/make_pbt_stl.py --out cases/rung3_ambrBlades1p/constant/triSurface
        [--D 0.026] [--width-ratio 0.2] [--pitch 45] [--blades 3] [--z 0.017 0.047]
        [--names impellerLower impellerUpper] [--pump down|up] [--omega-sign 1|-1]
"""
import argparse
import math
from pathlib import Path


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def write_stl(path, name, tris):
    lines = [f"solid {name}"]
    for a, b, c in tris:
        n = cross(sub(b, a), sub(c, a))
        n = unit(n) if any(n) else (0.0, 0.0, 0.0)
        lines += [f"  facet normal {n[0]:.6e} {n[1]:.6e} {n[2]:.6e}", "    outer loop"]
        lines += [f"      vertex {p[0]:.9e} {p[1]:.9e} {p[2]:.9e}" for p in (a, b, c)]
        lines += ["    endloop", "  endfacet"]
    lines.append(f"endsolid {name}")
    path.write_text("\n".join(lines) + "\n")


def blades(z0, R, r_root, W, pitch, nblades, sigma, nr=12, nw=6):
    """Triangles of `nblades` flat pitched rectangles (radial span r_root..R, width W centred on z0)."""
    tris = []
    ca, sa = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    for i in range(nblades):
        th = 2 * math.pi * i / nblades
        er = (math.cos(th), math.sin(th), 0.0)
        et = (-math.sin(th), math.cos(th), 0.0)
        s = tuple(ca * et[k] + sigma * sa * (k == 2) for k in range(3))

        def P(r, w):
            return tuple(r * er[k] + w * s[k] + (z0 if k == 2 else 0.0) for k in range(3))

        rs = [r_root + (R - r_root) * a / nr for a in range(nr + 1)]
        ws = [-W / 2 + W * b / nw for b in range(nw + 1)]
        for a in range(nr):
            for b in range(nw):
                p00, p10 = P(rs[a], ws[b]), P(rs[a + 1], ws[b])
                p01, p11 = P(rs[a], ws[b + 1]), P(rs[a + 1], ws[b + 1])
                tris += [(p00, p10, p11), (p00, p11, p01)]
    return tris


def hub(z0, r, h, n=64):
    """Closed cylinder (side + 2 caps), outward normals."""
    zb, zt = z0 - h / 2, z0 + h / 2
    ring = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    tris = []
    for k in range(n):
        (x0, y0), (x1, y1) = ring[k], ring[(k + 1) % n]
        b0, b1, t0, t1 = (x0, y0, zb), (x1, y1, zb), (x0, y0, zt), (x1, y1, zt)
        tris += [(b0, b1, t1), (b0, t1, t0)]                  # side, anticlockwise from outside
        tris += [((0.0, 0.0, zt), t0, t1)]                     # top cap, normal +z
        tris += [((0.0, 0.0, zb), b1, b0)]                     # bottom cap, normal -z
    return tris


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True, help="output directory (e.g. <case>/constant/triSurface)")
    ap.add_argument("--D", type=float, default=0.026, help="impeller diameter, m")
    ap.add_argument("--width-ratio", type=float, default=0.2, help="blade height W/D (along the blade)")
    ap.add_argument("--pitch", type=float, default=45.0, help="blade pitch from the horizontal, deg")
    ap.add_argument("--blades", type=int, default=3)
    ap.add_argument("--hub-radius", type=float, default=0.0025, help="m")
    ap.add_argument("--z", type=float, nargs="+", default=[0.017, 0.047], help="impeller mid-planes, m")
    ap.add_argument("--names", nargs="+", default=["impellerLower", "impellerUpper"])
    ap.add_argument("--pump", choices=["down", "up"], default="down")
    ap.add_argument("--omega-sign", type=int, choices=[1, -1], default=1,
                    help="sign of the MRF omega about +z (constant/MRFProperties)")
    a = ap.parse_args()
    if len(a.names) != len(a.z):
        ap.error("--names and --z need the same number of entries")

    W = a.width_ratio * a.D
    # Swept diameter = D: the blade's outer CORNERS sit at w = +/-W/2, offset tangentially by
    # (W/2) cos(pitch), so the radial tip is pulled in until the corners lie on the r = D/2 circle.
    R = math.sqrt((a.D / 2) ** 2 - (0.5 * W * math.cos(math.radians(a.pitch))) ** 2)
    sigma = a.omega_sign * (1 if a.pump == "down" else -1)
    r_root = a.hub_radius - 0.0005
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    half_v = 0.5 * W * math.sin(math.radians(a.pitch))
    for name, z0 in zip(a.names, a.z):
        write_stl(out / f"{name}_blades.stl", f"{name}_blades",
                  blades(z0, R, r_root, W, a.pitch, a.blades, sigma))
        write_stl(out / f"{name}_hub.stl", f"{name}_hub", hub(z0, a.hub_radius, W))
        print(f"{name}: z0 = {z0*1e3:.1f} mm, blades z = {(z0-half_v)*1e3:.2f}-{(z0+half_v)*1e3:.2f} mm, "
              f"hub z = {(z0-W/2)*1e3:.2f}-{(z0+W/2)*1e3:.2f} mm, hub r = {a.hub_radius*1e3:.1f} mm, "
              f"blade centreline tip r = {R*1e3:.2f} mm, swept r = {a.D/2*1e3:.2f} mm")
    print(f"D = {a.D*1e3:.1f} mm, W = {W*1e3:.2f} mm along the blade, pitch {a.pitch:.0f} deg, "
          f"{a.blades} blades, pumping {a.pump} for omega {'>' if a.omega_sign > 0 else '<'} 0 about +z")
    print(f"wrote {2*len(a.names)} STL files to {out}")


if __name__ == "__main__":
    main()
