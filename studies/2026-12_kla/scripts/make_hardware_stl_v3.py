#!/usr/bin/env python3
"""STL surfaces of the fixed hardware (config/geometry_v3.yaml, scripts/geometry_v3.py), for snappyHexMesh:

  shaft.stl        closed cylinder r = 2 mm on the axis, from 1 mm below the floor to 1 mm above the free surface
  boss.stl         closed cone (base r = 6 mm at z = 0, apex z = 10 mm), extended 1 mm below the floor
  <imp>_hub.stl    closed collars r = 2.5 mm, 5 mm tall, centred on each impeller (overwrites make_pbt_stl's hubs)
  sparge.stl       closed solid tube, two STL regions: `tube` (outer wall, bend, end annulus) and `outlet` (the
                   inner-diameter ellipse of the 45-degree cut end = later gas inlet, patch `sparger`). Route: vertical
                   at r = 26 mm, azimuth 45 deg, from 2 mm above the free surface down to the bend; one quarter bend
                   (centreline radius 3 mm) ending at z_out; horizontal run inward; plane cut through the outlet
                   centre (r_out, z_out) with normal (-e_r - e_z)/sqrt(2) (the opening faces down-inward). The bore
                   is not modelled (closed in single phase).
  rotor<Lower|Upper>Rims.stl  closed cylinders of the rotor zones, for their rim feature edges only
  phProbe.stl      (--probe; v3, user 2026-12-04) closed vertical cylinder d = 5 mm, axis at r = 22 mm, azimuth 135 deg
                   (between the baffles at 90 and 180 deg), from 4 mm above the free surface down to a flat tip at
                   z = 0.45 H_L. Clearance to the rotor zones checked (>= 1 mm, as for the tube).
v3 copy (studies/2026-12_kla) of studies/2026-11_geometry_sweep/scripts/make_hardware_stl_v2.py: config geometry_v3.yaml,
the pH probe; the rest unchanged.

Usage: python3 make_hardware_stl_v3.py --out <case>/constant/triSurface [--no-tube]
Prints the extents and checks the tube's clearance to the lower rotor zone from the STL points.
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v3 as G  # noqa: E402


def write_stl(path, solids):
    """solids: list of (name, triangles)."""
    out = []
    for name, tris in solids:
        out.append(f"solid {name}")
        for a, b, c in tris:
            a, b, c = map(np.asarray, (a, b, c))
            n = np.cross(b - a, c - a)
            nn = np.linalg.norm(n)
            n = n / nn if nn > 0 else n
            out += [f"  facet normal {n[0]:.6e} {n[1]:.6e} {n[2]:.6e}", "    outer loop"]
            out += [f"      vertex {p[0]:.9e} {p[1]:.9e} {p[2]:.9e}" for p in (a, b, c)]
            out += ["    endloop", "  endfacet"]
        out.append(f"endsolid {name}")
    Path(path).write_text("\n".join(out) + "\n")


def cylinder(r, z0, z1, n=96, caps=True):
    ring = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    tris = []
    for k in range(n):
        (x0, y0), (x1, y1) = ring[k], ring[(k + 1) % n]
        b0, b1, t0, t1 = (x0, y0, z0), (x1, y1, z0), (x0, y0, z1), (x1, y1, z1)
        tris += [(b0, b1, t1), (b0, t1, t0)]
        if caps:
            tris += [((0, 0, z1), t0, t1), ((0, 0, z0), b1, b0)]
    return tris


def cone(r_base, z_base, z_apex, z_bottom, n=96):
    """Closed cone of base radius r_base at z_base, apex at z_apex, extended (as a cylinder) down to z_bottom."""
    rb2 = r_base * (z_apex - z_bottom) / (z_apex - z_base)     # radius at z_bottom on the same cone
    tris = []
    ring = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        (c0, s0), (c1, s1) = ring[k], ring[(k + 1) % n]
        b0, b1 = (rb2 * c0, rb2 * s0, z_bottom), (rb2 * c1, rb2 * s1, z_bottom)
        tris += [(b0, b1, (0, 0, z_apex))]
        tris += [((0, 0, z_bottom), b1, b0)]
    return tris


def tube(d, cfg, n_phi=48, n_bend=16):
    t = cfg["sparge_tube"]
    Ro, Ri = t["od"]["value"] / 2, t["id"]["value"] / 2
    rv, az, r_out = t["r_vertical"]["value"], math.radians(t["azimuth_deg"]["value"]), t["r_out"]["value"]
    Rb, z_out = t["bend_radius"]["value"], d["z_out"]
    er, et, ez = np.array([math.cos(az), math.sin(az), 0.0]), np.array([-math.sin(az), math.cos(az), 0.0]), np.array([0, 0, 1.0])
    z_top = d["H"] + 0.004
    phis = [2 * math.pi * k / n_phi for k in range(n_phi)]
    # centreline stations: (centre point, axis direction, frame u, frame v) with the cross-section spanned by u, v
    st = []
    for z in np.linspace(z_top, z_out + Rb, 12):                               # vertical, going down (axis -z)
        st.append((rv * er + z * ez, -ez, er, et))
    cb = (rv - Rb) * er + (z_out + Rb) * ez                                    # bend centre
    for a in np.linspace(0, math.pi / 2, n_bend + 1)[1:]:
        c = cb + Rb * (math.cos(a) * er - math.sin(a) * ez)
        ax = -math.sin(a) * er - math.cos(a) * ez                              # tangent (down, then inward)
        u = math.cos(a) * er - math.sin(a) * ez                                # in-plane normal (outward of bend)
        st.append((c, ax, u, et))
    # horizontal run to the cut; for each phi the generator ends on the plane n.(p - P0) = 0
    P0 = r_out * er + z_out * ez
    nrm = (-er - ez) / math.sqrt(2)
    x_start = 0.0
    x_cut_mid = rv - Rb - r_out
    xs = np.linspace(x_start, x_cut_mid - Ro - 1e-5, 20)

    def ring_at(c, u, v, R):
        return [c + R * (math.cos(p) * u + math.sin(p) * v) for p in phis]

    rings = [ring_at(c, u, v, Ro) for c, ax, u, v in st]
    # horizontal cross-section frame: u = e_z, v = e_t; axis -e_r
    for x in xs[1:]:
        rings.append(ring_at((rv - Rb - x) * er + z_out * ez, ez, et, Ro))

    def cut_ring(R):
        pts = []
        for p in phis:
            off = R * (math.cos(p) * ez + math.sin(p) * et)
            # point on generator: (rv - Rb - x) er + z_out ez + off ; solve n.(p - P0) = 0 for x
            x = rv - Rb - r_out + R * math.cos(p)
            pts.append((rv - Rb - x) * er + z_out * ez + off)
        return pts
    rings.append(cut_ring(Ro))
    tris_wall, tris_out = [], []
    for A, B in zip(rings[:-1], rings[1:]):
        for k in range(n_phi):
            a0, a1, b0, b1 = A[k], A[(k + 1) % n_phi], B[k], B[(k + 1) % n_phi]
            tris_wall += [(a0, b0, b1), (a0, b1, a1)]
    top_c = rv * er + z_top * ez
    for k in range(n_phi):
        tris_wall.append((top_c, rings[0][(k + 1) % n_phi], rings[0][k]))
    outer, inner = rings[-1], cut_ring(Ri)
    for k in range(n_phi):
        o0, o1, i0, i1 = outer[k], outer[(k + 1) % n_phi], inner[k], inner[(k + 1) % n_phi]
        tris_wall += [(o0, o1, i1), (o0, i1, i0)]                               # end annulus (tube wall)
        tris_out.append((P0, i0, i1))                                          # bore ellipse = sparger
    pts = np.array([p for R in rings for p in R] + inner)
    return tris_wall, tris_out, pts, nrm


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-tube", action="store_true")
    ap.add_argument("--no-shaft", action="store_true")
    ap.add_argument("--no-boss", action="store_true")
    ap.add_argument("--r-out", type=float, help="sparge outlet centre radius, m (default: config)")
    ap.add_argument("--H", type=float, help="expected free-surface height, m (STL tops reach 3-4 mm above it; default config)")
    ap.add_argument("--no-upper", action="store_true", help="no upper hub / rotor rims (upper impeller out of the liquid)")
    ap.add_argument("--probe", action="store_true", help="add the pH probe (phProbe.stl)")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    import copy
    cfg, d = copy.deepcopy(G.CFG), G.derived()
    if a.r_out is not None:
        cfg["sparge_tube"]["r_out"]["value"] = a.r_out
    if a.H:
        d["H"] = a.H
    H = d["H"] + 0.002          # STL tops reach 3 mm (shaft) / 4 mm (tube) above the configured surface: room for the per-case surface
    hw = cfg["hardware"]
    for f in ("shaft.stl", "boss.stl", "sparge.stl", "phProbe.stl"):
        (out / f).unlink(missing_ok=True)
    if not a.no_shaft:
        write_stl(out / "shaft.stl", [("shaft", cylinder(hw["shaft"]["r"], -0.001, H + 0.001))])
    if not a.no_boss:
        write_stl(out / "boss.stl", [("boss", cone(hw["boss"]["r_base"], 0.0, hw["boss"]["h"], -0.001))])
    for name, zc in list(zip(("impellerLower", "impellerUpper"), G.v("impeller.z")))[:1 if a.no_upper else 2]:
        write_stl(out / f"{name}_hub.stl", [(f"{name}_hub", cylinder(hw["hub"]["r"], zc - hw["hub"]["h"] / 2, zc + hw["hub"]["h"] / 2, n=64))])
    for name, (z0, z1) in (("rotorLower", d["zone_lower"]), ("rotorUpper", d["zone_upper"]))[:1 if a.no_upper else 2]:
        write_stl(out / f"{name}Rims.stl", [(name, cylinder(d["zone_r"], z0, z1, n=720))])
    print(f"shaft r {hw['shaft']['r']*1e3:.1f} mm, z -1 .. {H*1e3+1:.2f} mm; boss cone r {hw['boss']['r_base']*1e3:.0f} mm, "
          f"h {hw['boss']['h']*1e3:.0f} mm; hubs r {hw['hub']['r']*1e3:.1f} mm x {hw['hub']['h']*1e3:.0f} mm")
    print(f"rotor zones r {d['zone_r']*1e3:.0f} mm: lower z {d['zone_lower'][0]*1e3:.2f}-{d['zone_lower'][1]*1e3:.2f}, "
          f"upper z {d['zone_upper'][0]*1e3:.2f}-{d['zone_upper'][1]*1e3:.2f} mm")
    if not a.no_tube:
        tw, to, pts, nrm = tube(d, cfg)
        print(f"sparge outlet centre radius r_out = {cfg['sparge_tube']['r_out']['value']*1e3:.1f} mm")
        write_stl(out / "sparge.stl", [("tube", tw), ("outlet", to)])
        r = np.hypot(pts[:, 0], pts[:, 1])
        under = r <= d["zone_r"] + 1e-9
        # 2026-12-06: with the outlet moved outward (r_out 20 mm) no tube point lies under the zone footprint
        zmax_under = pts[under, 2].max() if under.any() else float("-inf")
        clear_z = d["zone_lower"][0] - zmax_under
        # radial clearance to the zones' cylinder: the vertical run beside the zones, and (outlet outboard) the whole tube
        clear_r = np.min(r[pts[:, 2] > d["zone_lower"][0]]) - d["zone_r"]
        if not under.any():
            clear_r = min(clear_r, r.min() - d["zone_r"])
        print(f"sparge tube: outlet centre z {d['z_out']*1e3:.2f} mm at r {cfg['sparge_tube']['r_out']['value']*1e3:.1f} mm; "
              f"highest tube point under the zone footprint z {zmax_under*1e3:.3f} mm -> clearance {clear_z*1e3:.3f} mm "
              f"(need >= {cfg['sparge_tube']['clearance_to_zone']['value']*1e3:.1f}); radial clearance of the parts beside "
              f"the zones {clear_r*1e3:.2f} mm; tube r range {r.min()*1e3:.2f}-{r.max()*1e3:.2f} mm")
        if clear_z < cfg["sparge_tube"]["clearance_to_zone"]["value"] - 1e-6 or clear_r < 0.001:
            raise SystemExit("CLEARANCE VIOLATION: the tube is too close to a rotor zone")
    if a.probe:
        pr = cfg["ph_probe"]
        az, rp, dp = math.radians(pr["azimuth_deg"]["value"]), pr["r_axis"]["value"], pr["d"]["value"]
        z_tip = pr["tip_frac_HL"]["value"] * d["H"]
        tris = cylinder(dp / 2, z_tip, d["H"] + 0.004, n=64)
        c = np.array([rp * math.cos(az), rp * math.sin(az), 0.0])
        tris = [tuple(np.asarray(q) + c for q in tr) for tr in tris]
        write_stl(out / "phProbe.stl", [("phProbe", tris)])
        clear_r = rp - dp / 2 - d["zone_r"]
        zl, zu = d["zone_lower"], d["zone_upper"]
        # nearest distance between the probe and each zone cylinder (both vertical cylinders on parallel axes)
        def dist(z0, z1):
            dz = max(0.0, z0 - (d["H"] + 0.004), z_tip - z1)
            return math.hypot(max(clear_r, 0), dz) if dz > 0 else clear_r
        dmin = min(dist(*zl), dist(*zu))
        # nearest wall / baffle: wall radius at the tip, baffles at the cardinal planes
        Rw = cfg["vessel"]["R0"]["value"] + cfg["vessel"]["slope"]["value"] * z_tip
        dbaf = min(abs(rp * math.sin(az - k * math.pi / 2)) for k in range(4)) - dp / 2
        print(f"pH probe: d {dp*1e3:.1f} mm, axis r {rp*1e3:.1f} mm, azimuth {pr['azimuth_deg']['value']} deg, tip z {z_tip*1e3:.2f} mm "
              f"(0.45 H_L, H_L {d['H']*1e3:.2f} mm), top z {(d['H']+0.004)*1e3:.2f} mm; clearance to the rotor zones {dmin*1e3:.2f} mm "
              f"(need >= {pr['clearance_to_zone']['value']*1e3:.1f}); to the wall {(Rw - rp - dp/2)*1e3:.2f} mm at the tip; "
              f"to the nearest baffle plane {dbaf*1e3:.2f} mm")
        if dmin < pr["clearance_to_zone"]["value"] - 1e-9:
            raise SystemExit("CLEARANCE VIOLATION: the pH probe is too close to a rotor zone")
    print(f"wrote STLs to {out}")


if __name__ == "__main__":
    main()
