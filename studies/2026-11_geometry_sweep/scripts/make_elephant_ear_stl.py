#!/usr/bin/env python3
"""Parametric elephant-ear blades (GEOMETRY_SWEEP.md section 2): 3 pitched blades of finite thickness per impeller,
as one CLOSED STL per impeller (snappyHexMesh removes the inside; patch <imp>_blades).

Planform, in the blade's own plane, with the radial coordinate r along the blade centreline and the half-width b(r)
measured in the plane, across the radial direction (exact curve; config/geometry_v2.yaml `blades_ear.planform`):
    bmax = w D / 2                       (widest chord = w D)
    b0   = root_chord_ratio * bmax       (chord at the root)
    r_m  = R_tip - bmax                  (start of the rounded tip)
    r_root <= r <= r_m :  b(r) = b0 + (bmax - b0) sin( pi/2 (r - r_root) / (r_m - r_root) )    (smooth widening)
    r_m    <= r <= R_tip: b(r) = sqrt(bmax^2 - (r - r_m)^2)                                    (semicircular tip)
R_tip is set so the swept radius is exactly D/2: a surface point sits at radius sqrt(r^2 + (b cos(theta) + t/2 sin(theta))^2)
(the chord direction is tilted by theta out of the horizontal plane; the face offset adds t/2 sin(theta) tangentially).
The tip arc stops at 97 % of the quarter circle (b > 0 there) and the edge strip closes the tip. If r_m < r_root + 1 mm (very wide blades) the
widening part is kept at least 1 mm long by shortening the circle into a half-ellipse along r (reported).
The blade plane: chord direction s = cos(theta) e_t + sin(theta) e_z (down-pumping at omega > 0 about +z, as
scripts/make_pbt_stl.py), normal n = e_r x s; the solid is the planform offset by +-t/2 along n, closed by the edge
strip. The root sits at r_root = 2.0 mm, 0.5 mm inside the hub (r = 2.5 mm), so blades and hub overlap.

Reports per variant: projected blade height (w D sin(theta) + t cos(theta) total vertical extent), blade area
(one face, one blade), swept radius, and the lowest / highest blade point at each impeller.

Usage: python3 make_elephant_ear_stl.py --out DIR --theta 45 --t 0.0015 --w 0.5 [--z 0.024 0.054] [--render PNG]
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v2 as G  # noqa: E402
from make_hardware_stl_v2 import write_stl  # noqa: E402


def planform(theta, w_over_D, D, root_ratio, r_root, t=0.0, n=60):
    bmax = 0.5 * w_over_D * D
    b0 = root_ratio * bmax
    ct, st = math.cos(math.radians(theta)), math.sin(math.radians(theta))

    def outline(R_tip):
        r_m = max(R_tip - bmax, r_root + 0.001)
        a_tip = R_tip - r_m                                   # semi-axis along r (= bmax unless shortened)
        r1 = np.linspace(r_root, r_m, n)
        b1 = b0 + (bmax - b0) * np.sin(0.5 * math.pi * (r1 - r_root) / (r_m - r_root))
        ph = np.linspace(0, 0.5 * math.pi * 0.97, n)[1:]      # stop just short of b = 0: the edge strip closes the tip
        r2 = r_m + a_tip * np.sin(ph)
        b2 = bmax * np.cos(ph)
        return np.r_[r1, r2], np.r_[b1, b2], r_m, a_tip

    lo, hi = 0.5 * D / 2, D / 2
    for _ in range(80):                                       # swept radius = D/2
        mid = 0.5 * (lo + hi)
        r, b, _, _ = outline(mid)
        sw = np.max(np.sqrt(r**2 + (b * ct + 0.5 * t * st) ** 2))
        lo, hi = (mid, hi) if sw < D / 2 else (lo, mid)
    r, b, r_m, a_tip = outline(0.5 * (lo + hi))
    return r, b, dict(R_tip=0.5 * (lo + hi), r_m=r_m, a_tip=a_tip, bmax=bmax, b0=b0,
                      swept=np.max(np.sqrt(r**2 + (b * ct + 0.5 * t * st) ** 2)), ellipse=a_tip < bmax - 1e-9)


def blade_solid(z0, ang, theta, t, r, b):
    th = math.radians(theta)
    er = np.array([math.cos(ang), math.sin(ang), 0.0])
    et = np.array([-math.sin(ang), math.cos(ang), 0.0])
    ez = np.array([0, 0, 1.0])
    s = math.cos(th) * et + math.sin(th) * ez
    nrm = np.cross(er, s)
    nrm /= np.linalg.norm(nrm)
    nb = 9                                                   # points across the chord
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
    # edge strip: around the outline (root edge, leading edge, tip, trailing edge)
    ring = [(0, j) for j in range(nb)] + [(i, nb - 1) for i in range(1, len(r))] + \
           [(len(r) - 1, j) for j in range(nb - 2, -1, -1)] + [(i, 0) for i in range(len(r) - 2, 0, -1)]
    for k in range(len(ring)):
        (i0, j0), (i1, j1) = ring[k], ring[(k + 1) % len(ring)]
        a, c = P(i0, j0, 1), P(i1, j1, 1)
        d, e = P(i1, j1, -1), P(i0, j0, -1)
        tris += [(a, e, d), (a, d, c)]
    return tris


def make(out, theta, t, w, z=None, names=("impellerLower", "impellerUpper"), nblades=3, phase=0.0):
    """phase: rotation of all blades about +z (right-handed, i.e. counter-clockwise seen from above), rad."""
    D = G.v("impeller.D")
    cfg = G.CFG["blades_ear"]
    r, b, info = planform(theta, w, D, cfg["root_chord_ratio"]["value"], cfg["r_root"]["value"], t)
    z = z or G.v("impeller.z")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    allpts = {}
    for name, z0 in zip(names, z):
        tris = []
        for k in range(nblades):
            tris += blade_solid(z0, phase + 2 * math.pi * k / nblades, theta, t, r, b)
        write_stl(out / f"{name}_blades.stl", [(f"{name}_blades", tris)])
        allpts[name] = np.array([p for tr in tris for p in tr])
    # one-face area of one blade (planform area: integral of 2 b dr along r)
    area = np.trapezoid(2 * b, r)
    half = G.blade_half_extent(theta, w, t)
    rep = dict(theta=theta, t=t, w=w, area_mm2=area * 1e6, proj_height_mm=w * D * math.sin(math.radians(theta)) * 1e3,
               total_vertical_mm=2 * half * 1e3, swept_r_mm=info["swept"] * 1e3, R_tip_mm=info["R_tip"] * 1e3,
               r_m_mm=info["r_m"] * 1e3, tip_ellipse=info["ellipse"],
               **{f"{n}_zmin_mm": p[:, 2].min() * 1e3 for n, p in allpts.items()},
               **{f"{n}_zmax_mm": p[:, 2].max() * 1e3 for n, p in allpts.items()},
               **{f"{n}_rmax_mm": np.hypot(p[:, 0], p[:, 1]).max() * 1e3 for n, p in allpts.items()})
    return rep, allpts, (r, b)


def render(png, theta, t, w, allpts_one, rb):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    r, b = rb
    p = allpts_one
    f = plt.figure(figsize=(12, 4))
    ax1 = f.add_subplot(1, 3, 1)
    ax1.fill(np.r_[r, r[::-1]] * 1e3, np.r_[b, -b[::-1]] * 1e3, alpha=0.4)
    ax1.plot(np.r_[r, r[::-1]] * 1e3, np.r_[b, -b[::-1]] * 1e3, "k-", lw=0.8)
    ax1.set(aspect="equal", xlabel="r along the blade (mm)", ylabel="half-width b (mm)", title="planform (blade plane)")
    ax2 = f.add_subplot(1, 3, 2)
    ax2.scatter(p[:, 0] * 1e3, p[:, 1] * 1e3, s=0.3, c=p[:, 2], cmap="viridis")
    ax2.add_patch(plt.Circle((0, 0), 13, fill=False, ls=":", color="r"))
    ax2.set(aspect="equal", xlabel="x (mm)", ylabel="y (mm)", title="top view (colour = z), D = 26 mm circle")
    ax3 = f.add_subplot(1, 3, 3)
    one = p[(p[:, 0] > 0.004) & (np.abs(np.arctan2(p[:, 1], p[:, 0])) < 0.9)]      # the blade along +x
    ax3.scatter(one[:, 1] * 1e3, one[:, 2] * 1e3, s=0.3, c=one[:, 0] * 1e3, cmap="magma")
    zc = 0.5 * (one[:, 2].min() + one[:, 2].max())
    L = 8
    ax3.plot([-L * math.cos(math.radians(theta)), L * math.cos(math.radians(theta))],
             [zc * 1e3 - L * math.sin(math.radians(theta)), zc * 1e3 + L * math.sin(math.radians(theta))], "c--", lw=1,
             label=f"{theta:g} deg line")
    ax3.set(aspect="equal", xlabel="y (mm), tangential", ylabel="z (mm)", title="side view of one blade (along its radius)")
    ax3.legend(fontsize=7)
    f.suptitle(f"elephant-ear impeller: theta {theta:g} deg, t {t*1e3:g} mm, w {w:g} D")
    f.tight_layout()
    f.savefig(png, dpi=120)
    plt.close(f)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--theta", type=float, required=True)
    ap.add_argument("--t", type=float, required=True)
    ap.add_argument("--w", type=float, required=True)
    ap.add_argument("--z", type=float, nargs="+")
    ap.add_argument("--render")
    a = ap.parse_args()
    rep, pts, rb = make(a.out, a.theta, a.t, a.w, a.z)
    for k, v in rep.items():
        print(f"{k:24s} {v:.4f}" if isinstance(v, float) else f"{k:24s} {v}")
    if a.render:
        render(a.render, a.theta, a.t, a.w, pts["impellerLower"], rb)


if __name__ == "__main__":
    main()
