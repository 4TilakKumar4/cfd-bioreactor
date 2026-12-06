#!/usr/bin/env python3
"""Elephant-ear blades v3, specified by the impeller height W and the blade angle alpha (user 2026-12-04, Miranda et al.
2026: W = 0.45 D = 11.8 mm, alpha 30 deg, D 26.2 mm). _v3 copy of studies/2026-11_geometry_sweep/scripts/
make_elephant_ear_stl.py: the blade solid and its frame are unchanged; the planform is now set by W, and there are two
planforms with the same W. One CLOSED STL per impeller (3 blades; patch <imp>_blades).

Blade plane (v2): radial direction e_r, chord direction s = cos(alpha) e_t + sin(alpha) e_z (down-pumping at omega > 0
about +z), normal n = e_r x s; the solid is the planform offset by +-t/2 along n, closed by an edge strip. In-plane
coordinates: r along e_r, half-width b along s.

Size from W:  W = c sin(alpha) + t cos(alpha)   ->   c = (W - t cos(alpha)) / sin(alpha),  bmax = c / 2.
A surface point sits at radius sqrt(r^2 + (b cos(alpha) + t/2 sin(alpha))^2); the tip radius is set so the swept radius is D/2.
Root: r_root = 2.0 mm (0.5 mm inside the hub's side wall, r = 2.5 mm); root half-width b0 such that the whole root edge,
thickness included, is 0.05 mm inside the hub's side wall: (b0 cos(alpha) + t/2 sin(alpha))^2 + r_root^2 = (r_hub - 0.05 mm)^2.
Neck: b grows from b0 to bmax over 1 mm (r_root -> r_m = r_root + neck) with a sin profile (v2 rule).

Planforms (both with the same W, t, alpha, root and neck):
  ellipse  the current ear (v2 generator): half-ellipse beyond r_m, semi-axes bmax (across) and a = R_tip - r_m (along r);
           with c = 21 mm the semicircle of v2 does not fit inside D/2, so v2's rule shortens it to a half-ellipse.
  segment  broader ear: b = bmax beyond r_m until the outline meets the swept circle, then the outline follows the swept
           circle b(r) = (sqrt((D/2)^2 - r^2) - t/2 sin(alpha)) / cos(alpha) to the tip. Seen from above, the blade beyond
           the neck is close to a circular segment of the swept disc.

Checks (check_blades): every blade STL closed (each edge shared by exactly 2 triangles); swept radius; vertical extent
= W; root edge inside the hub; blade-to-blade gap (closest points of the sampled surfaces of neighbouring blades);
blade-to-shaft gap (blade points outside the hub, distance to the shaft cylinder r = 2 mm); blade points inside the
shaft (none allowed); blades inside the rotor zone. Sampling spacing <= 0.15 mm (fine surface grid), so the gaps are
accurate to about that.

Usage: python3 make_ear_v3.py --out DIR --planform ellipse|segment [--z 0.0238 0.0538] [--render PNG] [--check]
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v3 as G  # noqa: E402
from make_hardware_stl_v3 import write_stl  # noqa: E402

PLANFORMS = ("ellipse", "segment")


def params():
    a = G.v("blades.alpha_deg")
    t = G.v("blades.t")
    W = G.v("blades.W")
    D = G.v("impeller.D")
    c = G.chord(W, a, t)
    r_root = G.v("blades.r_root")
    r_hub = G.CFG["hardware"]["hub"]["r"]
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    b0 = (math.sqrt((r_hub - 5e-5) ** 2 - r_root**2) - 0.5 * t * sa) / ca
    return dict(alpha=a, t=t, W=W, D=D, c=c, bmax=c / 2, b0=b0, r_root=r_root, r_m=r_root + G.v("blades.neck"),
                ca=ca, sa=sa, R=D / 2)


def planform(kind, p=None, n=90):
    """In-plane outline r_i, b_i (b >= 0, symmetric across the chord), from the root to the tip."""
    p = p or params()
    bmax, b0, r_root, r_m, ca, sa, t, R = (p[k] for k in ("bmax", "b0", "r_root", "r_m", "ca", "sa", "t", "R"))
    r1 = np.linspace(r_root, r_m, 25)
    b1 = b0 + (bmax - b0) * np.sin(0.5 * math.pi * (r1 - r_root) / (r_m - r_root))

    def swept(r, b):
        return np.max(np.sqrt(r**2 + (b * ca + 0.5 * t * sa) ** 2))

    if kind == "ellipse":
        def tip(R_tip):
            a_tip = R_tip - r_m
            ph = np.linspace(0, 0.5 * math.pi * 0.97, n)[1:]
            return r_m + a_tip * np.sin(ph), bmax * np.cos(ph)
        lo, hi = r_m + 1e-4, R
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            r2, b2 = tip(mid)
            lo, hi = (mid, hi) if swept(np.r_[r1, r2], np.r_[b1, b2]) < R else (lo, mid)
        r2, b2 = tip(0.5 * (lo + hi))
        info = dict(R_tip=0.5 * (lo + hi), a_tip=0.5 * (lo + hi) - r_m)
    elif kind == "segment":
        Rs = R * (1 - 1e-6)
        r_full = math.sqrt(Rs**2 - (bmax * ca + 0.5 * t * sa) ** 2)        # where the full chord meets the swept circle
        r_end = math.sqrt(Rs**2 - (0.5 * t * sa + 0.03 * bmax * ca) ** 2)  # stop at b = 3 % of bmax: the edge strip closes the tip
        ra = np.linspace(r_m, r_full, 30)[1:]
        rb = r_full + (r_end - r_full) * np.sin(np.linspace(0, 0.5 * math.pi, n))[1:]   # denser towards the tip
        bb = (np.sqrt(np.maximum(Rs**2 - rb**2, 0)) - 0.5 * t * sa) / ca
        r2, b2 = np.r_[ra, rb], np.r_[np.full(len(ra), bmax), bb]
        info = dict(R_tip=r_end, r_full=r_full)
    else:
        raise SystemExit(f"unknown planform {kind}")
    r, b = np.r_[r1, r2], np.r_[b1, b2]
    info.update(swept=swept(r, b), area=float(np.trapezoid(2 * b, r)))
    return r, b, info


def blade_solid(z0, ang, alpha, t, r, b, nb=21):
    th = math.radians(alpha)
    er = np.array([math.cos(ang), math.sin(ang), 0.0])
    et = np.array([-math.sin(ang), math.cos(ang), 0.0])
    ez = np.array([0, 0, 1.0])
    s = math.cos(th) * et + math.sin(th) * ez
    nrm = np.cross(er, s)
    nrm /= np.linalg.norm(nrm)
    eta = np.linspace(-1, 1, nb)

    def P(i, j, side):
        return z0 * ez + r[i] * er + b[i] * eta[j] * s + side * 0.5 * t * nrm

    tris = []
    for side in (1, -1):
        for i in range(len(r) - 1):
            for j in range(nb - 1):
                a, c = P(i, j, side), P(i + 1, j, side)
                d, e = P(i + 1, j + 1, side), P(i, j + 1, side)
                tris += [(a, c, d), (a, d, e)] if side > 0 else [(a, d, c), (a, e, d)]
    ring = [(0, j) for j in range(nb)] + [(i, nb - 1) for i in range(1, len(r))] + \
           [(len(r) - 1, j) for j in range(nb - 2, -1, -1)] + [(i, 0) for i in range(len(r) - 2, 0, -1)]
    for k in range(len(ring)):
        (i0, j0), (i1, j1) = ring[k], ring[(k + 1) % len(ring)]
        a, c = P(i0, j0, 1), P(i1, j1, 1)
        d, e = P(i1, j1, -1), P(i0, j0, -1)
        tris += [(a, e, d), (a, d, c)]
    return tris


def dense_points(z0, ang, alpha, t, r, b, h=1.0e-4):
    """Surface sample of one blade with spacing <= h (both faces + the edge), for the gap checks."""
    rr = np.interp(np.linspace(0, 1, int((r[-1] - r[0]) / h) + 2), np.linspace(0, 1, len(r)), r)
    bb = np.interp(rr, r, b)
    th = math.radians(alpha)
    er = np.array([math.cos(ang), math.sin(ang), 0.0])
    et = np.array([-math.sin(ang), math.cos(ang), 0.0])
    s = math.cos(th) * et + math.sin(th) * np.array([0, 0, 1.0])
    nrm = np.cross(er, s)
    nrm /= np.linalg.norm(nrm)
    nb = int(2 * bb.max() / h) + 2
    eta = np.linspace(-1, 1, nb)
    pts = []
    for side in np.linspace(-1, 1, 5):
        P = (z0 * np.array([0, 0, 1.0]) + rr[:, None, None] * er + (bb[:, None] * eta[None, :])[..., None] * s
             + side * 0.5 * t * nrm)
        pts.append(P.reshape(-1, 3))
    return np.vstack(pts)


def closed(tris):
    from collections import Counter
    key = lambda p: tuple(np.round(np.asarray(p) * 1e9).astype(np.int64))  # noqa: E731
    c = Counter()
    for tr in tris:
        k = [key(p) for p in tr]
        for i in range(3):
            c[tuple(sorted((k[i], k[(i + 1) % 3])))] += 1
    bad = sum(1 for v in c.values() if v != 2)
    return bad == 0, bad


def make(out, kind, z=None, names=("impellerLower", "impellerUpper"), nblades=3, phase=0.0, check=False):
    """phase: rotation of all blades about +z (counter-clockwise from above), rad."""
    p = params()
    r, b, info = planform(kind, p)
    z = z or G.v("impeller.z")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    allpts, rep = {}, {}
    for name, z0 in zip(names, z):
        tris = []
        for k in range(nblades):
            tb = blade_solid(z0, phase + 2 * math.pi * k / nblades, p["alpha"], p["t"], r, b)
            tris += tb
            if check and name == names[0]:
                ok, nbad = closed(tb)
                rep.setdefault("stl_closed", []).append(ok)
        write_stl(out / f"{name}_blades.stl", [(f"{name}_blades", tris)])
        allpts[name] = np.array([q for tr in tris for q in tr])
    rep.update(planform=kind, alpha=p["alpha"], t_mm=p["t"] * 1e3, W_mm=p["W"] * 1e3, D_mm=p["D"] * 1e3,
               chord_mm=p["c"] * 1e3, chord_over_D=p["c"] / p["D"], root_half_width_mm=p["b0"] * 1e3,
               root_chord_mm=2 * p["b0"] * 1e3, r_root_mm=p["r_root"] * 1e3, r_m_mm=p["r_m"] * 1e3,
               R_tip_mm=info["R_tip"] * 1e3, swept_r_mm=info["swept"] * 1e3, area_mm2=info["area"] * 1e6,
               **{k + "_mm": v * 1e3 for k, v in info.items() if k in ("a_tip", "r_full")},
               **{f"{n}_zmin_mm": q[:, 2].min() * 1e3 for n, q in allpts.items()},
               **{f"{n}_zmax_mm": q[:, 2].max() * 1e3 for n, q in allpts.items()},
               **{f"{n}_rmax_mm": np.hypot(q[:, 0], q[:, 1]).max() * 1e3 for n, q in allpts.items()})
    rep["vertical_extent_mm"] = rep[f"{names[0]}_zmax_mm"] - rep[f"{names[0]}_zmin_mm"]
    if check:
        rep.update(check_blades(p, r, b, z[0], phase, nblades))
    return rep, allpts, (r, b)


def check_blades(p, r, b, z0, phase, nblades):
    from scipy.spatial import cKDTree
    hub = G.CFG["hardware"]["hub"]
    r_sh = G.CFG["hardware"]["shaft"]["r"]
    B = [dense_points(z0, phase + 2 * math.pi * k / nblades, p["alpha"], p["t"], r, b) for k in range(nblades)]
    out = {}
    # blade to blade: closest points of neighbouring blades, outside the hub (inside it they are buried)
    def outside_hub(P):
        rho = np.hypot(P[:, 0], P[:, 1])
        return P[(rho > hub["r"]) | (np.abs(P[:, 2] - z0) > hub["h"] / 2)]
    gaps = []
    for k in range(nblades):
        A, Bn = outside_hub(B[k]), outside_hub(B[(k + 1) % nblades])
        d, i = cKDTree(Bn).query(A)
        gaps.append((float(d.min()), A[np.argmin(d)]))
    g, where = min(gaps, key=lambda x: x[0])
    out["gap_blade_blade_mm"] = g * 1e3
    out["gap_blade_blade_at"] = dict(rho_mm=float(np.hypot(*where[:2]) * 1e3), dz_mm=float((where[2] - z0) * 1e3))
    # blade to shaft / hub
    P = np.vstack(B)
    rho = np.hypot(P[:, 0], P[:, 1])
    out["blade_points_inside_shaft"] = int(np.sum(rho < r_sh))
    o = outside_hub(P)
    ro = np.hypot(o[:, 0], o[:, 1])
    out["gap_blade_shaft_mm"] = float((ro.min() - r_sh) * 1e3)                 # blade parts in the liquid, nearest to the shaft
    above = np.abs(o[:, 2] - z0) > hub["h"] / 2
    out["gap_blade_shaft_beyond_hub_height_mm"] = float((ro[above].min() - r_sh) * 1e3) if above.any() else float("nan")
    # root edge inside the hub (all points of the first planform station)
    root = []                                                                   # the root edge: r = r_root, |b| <= b0, both faces
    for k in range(nblades):
        ang = phase + 2 * math.pi * k / nblades
        er = np.array([math.cos(ang), math.sin(ang), 0.0])
        s = math.cos(math.radians(p["alpha"])) * np.array([-math.sin(ang), math.cos(ang), 0.0]) + math.sin(math.radians(p["alpha"])) * np.array([0, 0, 1.0])
        nrm = np.cross(er, s)
        for eta in np.linspace(-1, 1, 41):
            for side in (-1, 1):
                root.append(z0 * np.array([0, 0, 1.0]) + r[0] * er + b[0] * eta * s + side * 0.5 * p["t"] * nrm)
    R0 = np.array(root)
    out["root_inside_hub"] = bool(np.all(np.hypot(R0[:, 0], R0[:, 1]) <= hub["r"]) and np.all(np.abs(R0[:, 2] - z0) <= hub["h"] / 2))
    out["root_rmax_mm"] = float(np.hypot(R0[:, 0], R0[:, 1]).max() * 1e3)
    out["root_dz_max_mm"] = float(np.abs(R0[:, 2] - z0).max() * 1e3)
    zr = G.v("rotor_zones.r")
    out["zone_radial_clearance_mm"] = float((zr - rho.max()) * 1e3)
    return out


def outline3d(z0, ang, alpha, t, r, b, side=1):
    th = math.radians(alpha)
    er = np.array([math.cos(ang), math.sin(ang), 0.0])
    et = np.array([-math.sin(ang), math.cos(ang), 0.0])
    s = math.cos(th) * et + math.sin(th) * np.array([0, 0, 1.0])
    nrm = np.cross(er, s)
    rr, bb = np.r_[r, r[::-1]], np.r_[b, -b[::-1]]
    return z0 * np.array([0, 0, 1.0]) + rr[:, None] * er + bb[:, None] * s + side * 0.5 * t * nrm


def render(png, reps, pts, rbs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon, Rectangle
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    hub, shaft = G.CFG["hardware"]["hub"], G.CFG["hardware"]["shaft"]
    n = len(reps)
    f = plt.figure(figsize=(17, 4.6 * n))
    cols = ("tab:blue", "tab:orange", "tab:green")
    for row, (kind, rep) in enumerate(reps.items()):
        r, b = rbs[kind]
        p = params()
        ax = f.add_subplot(n, 4, 4 * row + 1)
        ax.fill(np.r_[r, r[::-1]] * 1e3, np.r_[b, -b[::-1]] * 1e3, alpha=0.4)
        ax.plot(np.r_[r, r[::-1]] * 1e3, np.r_[b, -b[::-1]] * 1e3, "k-", lw=0.8)
        ax.axvline(hub["r"] * 1e3, color="grey", ls=":", lw=0.8)
        ax.text(hub["r"] * 1e3 + 0.2, -11.5, "hub wall", fontsize=7, color="grey")
        ax.set(aspect="equal", xlabel="r along the blade (mm)", ylabel="across the chord (mm)", ylim=(-12, 12),
               title=f"{kind}: planform in the blade plane\nchord {rep['chord_mm']:.2f} mm, root chord {rep['root_chord_mm']:.2f} mm, "
                     f"area {rep['area_mm2']:.0f} mm²")
        ax = f.add_subplot(n, 4, 4 * row + 2)
        for k in range(3):
            O = outline3d(0, 2 * math.pi * k / 3, p["alpha"], p["t"], r, b)
            ax.add_patch(Polygon(O[:, :2] * 1e3, closed=True, fc=cols[k], ec="k", alpha=0.35, lw=0.7))
            lead = O[np.argmax(O[:, 2])]
            ax.plot(lead[0] * 1e3, lead[1] * 1e3, "^", color=cols[k], ms=5)
        ax.add_patch(Circle((0, 0), rep["D_mm"] / 2, fill=False, ls=":", color="k"))
        ax.add_patch(Circle((0, 0), hub["r"] * 1e3, color="0.6"))
        ax.add_patch(Circle((0, 0), shaft["r"] * 1e3, color="0.25"))
        ax.annotate("", xy=(-9, 9.5), xytext=(-3, 12.5), arrowprops=dict(arrowstyle="->"))
        ax.text(-3, 13.2, "rotation (down-pumping)", fontsize=7)
        ax.set(aspect="equal", xlim=(-14.5, 14.5), ylim=(-14.5, 14.5), xlabel="x (mm)", ylabel="y (mm)",
               title=f"top view: 3 blades overlap in plan view\n(^ = highest point of each blade); D = {rep['D_mm']:.1f} mm")
        ax = f.add_subplot(n, 4, 4 * row + 3)
        for k in range(3):                                   # seen from -y: x-z silhouette of each blade (faces as polygons)
            for side in (1, -1):
                O = outline3d(0, 2 * math.pi * k / 3, p["alpha"], p["t"], r, b, side)
                ax.add_patch(Polygon(np.c_[O[:, 0], O[:, 2]] * 1e3, closed=True, fc=cols[k], ec=cols[k], alpha=0.25, lw=0.6))
        ax.add_patch(Rectangle((-hub["r"] * 1e3, -hub["h"] / 2 * 1e3), 2 * hub["r"] * 1e3, hub["h"] * 1e3, color="0.6"))
        ax.add_patch(Rectangle((-shaft["r"] * 1e3, -8), 2 * shaft["r"] * 1e3, 16, color="0.25"))
        for zz in (-rep["W_mm"] / 2, rep["W_mm"] / 2):
            ax.axhline(zz, color="g", lw=0.7)
        ax.text(-14, rep["W_mm"] / 2 + 0.3, f"W = {rep['W_mm']:.1f} mm", color="g", fontsize=7)
        ax.set(aspect="equal", xlim=(-14.5, 14.5), ylim=(-8, 8), xlabel="x (mm)", ylabel="z − z_imp (mm)",
               title=f"side view (from −y); gap blade–blade {rep.get('gap_blade_blade_mm', float('nan')):.2f} mm,\n"
                     f"blade–shaft {rep.get('gap_blade_shaft_mm', float('nan')):.2f} mm (above/below the hub "
                     f"{rep.get('gap_blade_shaft_beyond_hub_height_mm', float('nan')):.2f} mm)")
        ax = f.add_subplot(n, 4, 4 * row + 4, projection="3d")
        for k in range(3):
            tris = blade_solid(0, 2 * math.pi * k / 3, p["alpha"], p["t"], r, b, nb=9)
            pc = Poly3DCollection([np.array(tr) * 1e3 for tr in tris], fc=cols[k], ec="none", alpha=0.55)
            ax.add_collection3d(pc)
        th = np.linspace(0, 2 * np.pi, 40)
        X, Z = np.meshgrid(th, np.linspace(-hub["h"] / 2, hub["h"] / 2, 2))
        ax.plot_surface(hub["r"] * 1e3 * np.cos(X), hub["r"] * 1e3 * np.sin(X), Z * 1e3, color="0.5", alpha=0.8)
        X, Z = np.meshgrid(th, np.linspace(-0.008, 0.008, 2))
        ax.plot_surface(shaft["r"] * 1e3 * np.cos(X), shaft["r"] * 1e3 * np.sin(X), Z * 1e3, color="0.2", alpha=0.9)
        ax.set(xlabel="x", ylabel="y", zlabel="z", title="3-D view (mm)", xlim=(-14, 14), ylim=(-14, 14), zlim=(-8, 8))
        ax.set_box_aspect((1, 1, 16 / 28))
        ax.view_init(25, -55)
    f.suptitle("v3 elephant-ear impeller (geometry_v3.yaml): D 26.2 mm, 3 blades, α 30°, W 11.8 mm (paper); t 1.5 mm (spec); "
               "planforms assumed", y=1.0)
    f.tight_layout()
    f.savefig(png, dpi=110, bbox_inches="tight")
    plt.close(f)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--planform", choices=PLANFORMS + ("both",), default="both")
    ap.add_argument("--z", type=float, nargs="+")
    ap.add_argument("--render")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    kinds = PLANFORMS if a.planform == "both" else (a.planform,)
    reps, pts, rbs = {}, {}, {}
    for k in kinds:
        rep, P, rb = make(Path(a.out) / k if len(kinds) > 1 else a.out, k, a.z, check=a.check)
        reps[k], pts[k], rbs[k] = rep, P["impellerLower"], rb
        print(f"--- {k}")
        for kk, vv in rep.items():
            print(f"{kk:34s} {vv:.4f}" if isinstance(vv, float) else f"{kk:34s} {vv}")
    if a.render:
        render(a.render, reps, pts, rbs)
    if a.json:
        Path(a.json).write_text(json.dumps(reps, indent=1, default=str))


if __name__ == "__main__":
    main()
