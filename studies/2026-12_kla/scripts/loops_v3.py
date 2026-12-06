#!/usr/bin/env python3
"""loops_v3.py (studies/2026-12_kla; _v2 copy of scripts/post/loops.py): impeller heights from
--zimp (default config/geometry_v3.yaml: 24 / 54 mm), the lower/upper cell split at mid-height, the discs at
z_imp -/+ 6 mm (clear of the widest sweep blades) and mid-height, the between band at mid-height +- 7 mm. Original docstring:

loops.py: do the two impellers' circulation loops merge or stay separate? Companion to flowmap.py (same loader,
same field-name detection; reads only, one core).

For each case and time, velocity (U or U.water) is sampled on an r-z grid at --nang azimuths and averaged over the
valid samples (azimuthal mean; points inside blades/baffles/shaft drop out). From the azimuthal mean:

  Stokes stream function  psi(r, z) = int_0^r U_z r' dr'   (volume flow through the disc of radius r = 2 pi psi).
      Down-pumping impellers make psi < 0 cells (down in the core, up at the wall).
  Q_down(z) = -2 pi min_r psi(r, z): the downward flow through height z; flow number Fl(z) = Q_down / (N D^3).
  Cells: local minima of psi(r, z) deeper than 10 % of the global minimum, not within 3 mm of the wall, merging minima
      closer than 6 mm.
  Merging index M = Q_down at the pass between the two impellers / Q_down of the weaker cell, where the pass is the
      highest psi_min(z) on the way between the two cell centres (z between them). If only one cell is found, the
      loops are merged (M = 1). Reading: M >= 0.8 merged (one loop through both impellers); M <= 0.3 separate
      (each impeller's loop closes on itself); in between, partly merged.
  U_z between impellers (z = 25-39 mm by default): area-weighted mean of the azimuthal mean over r < D/2 and the
      fraction of that disc with U_z < 0.
  Disc monitors (as cases/common/flowPattern): downward and upward flow through r <= D/2 at z = 12, 22, 32, 42,
      52 mm, from the azimuthal means of min(U_z, 0) and max(U_z, 0); M_disc = Q_down(32 mm) / Q_down(42 mm), the
      share of the upper impeller's core discharge still going down at mid-gap (the monitor form of M).
  Discharge below each impeller (z_imp - 5 mm): the flux-weighted direction of (U_r, U_z) over r < D/2 + 2 mm where
      U_z < 0, as an angle from straight down (0 deg = axial, 90 deg = radially out), and the radius of peak downward
      U_z. Also the mean U_r through the cylinder r = D/2 + 1 mm, z_imp +- 2.5 mm (radial share of the discharge).

Usage:  python3 scripts/post/loops.py CASE:TIME[:LABEL] ... [--out results/figures/loops] [--md file.md]
        e.g. cases/rung3f_ambrBladesAMI:0:"3f t=0 (3e)" cases/rung3f_ambrBladesAMI:4.5
"""
import argparse
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pyvista as pv  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flowmap import load_case, pick  # noqa: E402

Z_IMP = (0.024, 0.054)        # v2 default (config/geometry_v3.yaml); set by set_heights()
DISCS = (0.018, 0.030, 0.039, 0.048, 0.060)   # v2: 6 mm below / above each impeller centre, and mid-height
Z_MID = 0.039
DISCH_DZ = 0.005              # v3: discharge plane distance from the impeller centre (check_case_v3 sets W/2 + 1 mm)
PUMP = "down"                 # v3: up-pumping measures the discharge above the impeller (U_z > 0), angle from straight up


def set_heights(zl, zu):
    global Z_IMP, DISCS, Z_MID
    Z_IMP = (zl, zu)
    Z_MID = 0.5 * (zl + zu)
    DISCS = (zl - 0.006, zl + 0.006, Z_MID, zu - 0.006, zu + 0.006)   # clear of the widest blades (+-5.13 mm)


def azimean(mesh, r, z, nang):
    uname = pick(set(mesh.point_data.keys()) | set(mesh.cell_data.keys()), "U.water", "U")
    th = 2 * math.pi * (np.arange(nang) + 0.5) / nang
    R, Z, TH = np.meshgrid(r, z, th, indexing="ij")
    pts = np.c_[(R * np.cos(TH)).ravel(), (R * np.sin(TH)).ravel(), Z.ravel()]
    smp = pv.PolyData(pts).sample(mesh)
    U = np.asarray(smp.point_data[uname]).reshape(len(r), len(z), nang, 3)
    ok = np.asarray(smp.point_data["vtkValidPointMask"]).reshape(len(r), len(z), nang) > 0
    c, s = np.cos(TH), np.sin(TH)
    ur = U[..., 0] * c + U[..., 1] * s
    uz = U[..., 2]
    n = ok.sum(-1)
    with np.errstate(invalid="ignore", divide="ignore"):
        Ur = np.where(n > 0, (ur * ok).sum(-1) / n, np.nan)
        Uz = np.where(n > 0, (uz * ok).sum(-1) / n, np.nan)
        Udn = np.where(n > 0, (np.minimum(uz, 0) * ok).sum(-1) / n, np.nan)   # azimuthal mean of the downward part
        Uup = np.where(n > 0, (np.maximum(uz, 0) * ok).sum(-1) / n, np.nan)
    return Ur, Uz, n / nang, Udn, Uup


def local_minima(psi, r, z, rmax, frac=0.1, sep=0.006):
    from scipy.ndimage import minimum_filter
    p = np.nan_to_num(psi, nan=0.0)
    m = (p == minimum_filter(p, size=5)) & (p < frac * p.min()) & (r[:, None] < rmax)
    idx = sorted(zip(*np.where(m)), key=lambda ij: p[ij])
    keep = []
    for i, j in idx:
        if all(math.hypot(r[i] - r[a], z[j] - z[b]) > sep for a, b in keep):
            keep.append((i, j))
    return [(r[i], z[j], p[i, j]) for i, j in keep]


def analyse(case, time, nang, D, N, zb):
    mesh, t = load_case(case, time)
    xmn, xmx, ymn, ymx, zmn, zmx = mesh.bounds
    Rt = min(xmx, -xmn, ymx, -ymn)
    r = np.linspace(2.5e-4, Rt - 2.5e-4, 80)
    z = np.arange(zmn + 1e-3, zmx - 0.5e-3, 5e-4)
    Ur, Uz, cov, Udn, Uup = azimean(mesh, r, z, nang)
    Uzf = np.nan_to_num(Uz)
    psi = np.concatenate([np.zeros((1, len(z))),
                          np.cumsum(0.5 * (Uzf[1:] * r[1:, None] + Uzf[:-1] * r[:-1, None]) * np.diff(r)[:, None], 0)])
    psi = psi + Uzf[0] * r[0] ** 2 / 2
    qd = -2 * math.pi * psi.min(0)                   # Q_down(z), m^3/s
    fl = qd / (N * D**3)
    cells = local_minima(psi, r, z, Rt - 0.003)          # not in the 3 mm next to the wall (baffle gaps)
    out = dict(t=t, r=r, z=z, Uz=Uz, Ur=Ur, psi=psi, qd=qd, fl=fl, cells=cells, Rt=Rt)
    # disc monitors as in cases/common/flowPattern: r <= D/2 at z = 12, 22, 32, 42, 52 mm (down / up parts, m^3/s)
    disc = {}
    for zd in DISCS:
        j = np.argmin(abs(z - zd))
        sel = (r <= D / 2) & ~np.isnan(Udn[:, j])
        dr = np.gradient(r)[sel]
        disc[int(round(zd * 1e3))] = (2 * math.pi * np.sum(Udn[sel, j] * r[sel] * dr), 2 * math.pi * np.sum(Uup[sel, j] * r[sel] * dr))
    out["disc"] = disc
    k = [int(round(x * 1e3)) for x in DISCS]
    out["M_disc"] = abs(disc[k[2]][0]) / abs(disc[k[3]][0])           # Q_down(mid) / Q_down(5 mm below the upper impeller)
    out["disc_keys"] = k
    # merging index between the two impellers' cells
    lo = [c for c in cells if c[1] < Z_MID]
    up = [c for c in cells if c[1] >= Z_MID]
    if lo and up:
        cl, cu = lo[0], up[0]
        s = (z >= cl[1]) & (z <= cu[1])
        jp = np.where(s)[0][np.argmin(qd[s])]
        out["pass_z"], out["q_pass"] = z[jp], qd[jp]
        out["M"] = qd[jp] / min(-2 * math.pi * cl[2], -2 * math.pi * cu[2])
        out["cells2"] = (cl, cu)
    else:
        out["M"], out["cells2"] = 1.0, tuple(cells[:1])
    # U_z between impellers
    rin = r <= D / 2
    w = r[rin]
    out["between"] = []
    for zz in zb:
        j = np.argmin(abs(z - zz))
        u = Uz[rin, j]
        g = ~np.isnan(u)
        out["between"].append((z[j], np.sum(u[g] * w[g]) / np.sum(w[g]), np.sum(w[g] * (u[g] < 0)) / np.sum(w[g])))
    # discharge
    out["disch"] = []
    sg = 1 if PUMP == "down" else -1                       # sg * U_z < 0 = the discharge direction
    for zi in Z_IMP:
        j = np.argmin(abs(z - (zi - sg * DISCH_DZ)))
        sel = (r <= D / 2 + 0.002) & ~np.isnan(Uz[:, j]) & (sg * Uz[:, j] < 0)
        wq = -sg * Uz[sel, j] * r[sel]
        ang = math.degrees(math.atan2(np.sum(Ur[sel, j] * wq), np.sum(-sg * Uz[sel, j] * wq))) if wq.sum() else float("nan")
        rpk = r[np.nanargmin(sg * Uz[:, j])]
        i = np.argmin(abs(r - (D / 2 + 0.001)))
        sz = abs(z - zi) <= 0.0025
        ur_side = np.nanmean(Ur[i, sz])
        q_side = 2 * math.pi * r[i] * np.nansum(np.clip(Ur[i, sz], 0, None)) * np.mean(np.diff(z))
        q_bot = 2 * math.pi * np.sum(wq) * np.mean(np.diff(r))
        out["disch"].append(dict(z=z[j], angle=ang, r_peak=rpk, ur_side=ur_side,
                                 radial_share=q_side / (q_side + q_bot) if (q_side + q_bot) else float("nan")))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("specs", nargs="+", help="CASE:TIME[:LABEL]")
    ap.add_argument("--nang", type=int, default=36)
    ap.add_argument("--D", type=float, default=0.026)
    ap.add_argument("--rpm", type=float, default=300.0)
    ap.add_argument("--between", nargs="*", type=float, help="mm (default: mid-height -7, -3.5, 0, +3.5, +7 mm)")
    ap.add_argument("--zimp", nargs=2, type=float, default=[0.024, 0.054], help="impeller centres, m")
    ap.add_argument("--out", default="results/figures/loops")
    ap.add_argument("--name", default="loops")
    ap.add_argument("--md")
    a = ap.parse_args()
    set_heights(*a.zimp)
    if not a.between:
        a.between = [round(Z_MID * 1e3 + d, 2) for d in (-7, -3.5, 0, 3.5, 7)]
    N = a.rpm / 60
    res = []
    for sp in a.specs:
        parts = sp.split(":")
        case, tv = parts[0], parts[1] if len(parts) > 1 else "latest"
        lab = parts[2] if len(parts) > 2 else f"{Path(case).name} t={tv}"
        o = analyse(case, tv, a.nang, a.D, N, [b / 1e3 for b in a.between])
        o["label"] = lab
        res.append(o)
        print(f"{lab}: t = {o['t']:g} s, cells {[(round(c[0]*1e3,1), round(c[1]*1e3,1)) for c in o['cells']]}, M = {o['M']:.2f}",
              file=sys.stderr)

    md = ["| case, time | cells: (r, z) mm, Fl | pass z (mm) | Fl at pass | **stream-function M** | reading | "
          + " | ".join(f"U_z r<D/2 at {zb:g} mm (mm/s; % down)" for zb in a.between)
          + " | lower discharge: angle from down, r_peak, radial share | upper discharge: angle, r_peak, radial share |",
          "|---|---|---|---|---|---|" + "---|" * len(a.between) + "---|---|"]
    kk = [int(round(x * 1e3)) for x in DISCS]
    md2 = [f"| case, time | disc r <= D/2: downward Fl at z = {' / '.join(map(str, kk))} mm | **disc M_disc** = Q_down({kk[2]})/Q_down({kk[3]}) |",
           "|---|---|---|"]
    for o in res:
        cs = "; ".join(f"({c[0] * 1e3:.1f}, {c[1] * 1e3:.1f}), {-2 * math.pi * c[2] / (N * a.D**3):.3f}" for c in o["cells2"])
        rd = "merged" if o["M"] >= 0.8 else "separate" if o["M"] <= 0.3 else "partly merged"
        pz = f"{o['pass_z'] * 1e3:.1f}" if "pass_z" in o else "-"
        fp = f"{o['q_pass'] / (N * a.D**3):.3f}" if "q_pass" in o else "-"
        bt = " | ".join(f"{u * 1e3:+.1f}; {f * 100:.0f} %" for _, u, f in o["between"])
        dc = " | ".join(f"{d['angle']:.0f} deg, {d['r_peak'] * 1e3:.1f} mm, {d['radial_share'] * 100:.0f} %" for d in o["disch"])
        dq = " / ".join(f"{-o['disc'][k][0] / (N * a.D**3):.3f}" for k in sorted(o["disc"]))
        md.append(f"| {o['label']} | {cs} | {pz} | {fp} | **{o['M']:.2f}** | {rd} | {bt} | {dc} |")
        md2.append(f"| {o['label']} | {dq} | **{o['M_disc']:.2f}** |")
    table = ("**Stream-function merging index M** (from psi; reading: >= 0.8 merged, <= 0.3 separate)\n\n" + "\n".join(md)
             + "\n\n**Disc-monitor merging index M_disc** (the monitor definition of cases/common/flowPattern, evaluated "
             "on the same fields; not interchangeable with M: it reads 0.03-0.14 lower)\n\n" + "\n".join(md2))
    print(table)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.md:
        Path(a.md).write_text(table + "\n")

    # figures: psi contours on U_z, and Q_down(z)
    n = len(res)
    f, ax = plt.subplots(1, n + 1, figsize=(2.6 * n + 4, 5.2), squeeze=False, gridspec_kw=dict(width_ratios=[1] * n + [1.4]))
    for k, o in enumerate(res):
        x = ax[0, k]
        pc = x.pcolormesh(o["r"] * 1e3, o["z"] * 1e3, o["Uz"].T, cmap="RdBu_r", vmin=-0.15, vmax=0.15, shading="auto")
        lv = np.linspace(np.nanmin(o["psi"]), 0, 9)[:-1]
        x.contour(o["r"] * 1e3, o["z"] * 1e3, o["psi"].T, levels=lv, colors="k", linewidths=0.6)
        for c in o["cells"]:
            x.plot(c[0] * 1e3, c[1] * 1e3, "y*", ms=9, mec="k")
        for zi in Z_IMP:
            x.plot([0, a.D / 2 * 1e3], [zi * 1e3] * 2, color="0.3", lw=2)
        x.axhspan(min(a.between), max(a.between), color="0.5", alpha=0.08)
        x.set_title(f"{o['label']}\nstream-fn M = {o['M']:.2f}", fontsize=9)
        x.set_xlabel("r (mm)")
        if k == 0:
            x.set_ylabel("z (mm)")
        x.set_aspect("equal")
    f.colorbar(pc, ax=ax[0, :n].tolist(), shrink=0.6, orientation="horizontal", pad=0.1, label="azimuthal mean U_z (m/s)")
    x = ax[0, n]
    for o in res:
        x.plot(o["fl"], o["z"] * 1e3, label=o["label"])
    for zi in Z_IMP:
        x.axhline(zi * 1e3, color="0.4", lw=0.8, ls=":")
    x.axhspan(min(a.between), max(a.between), color="0.5", alpha=0.08)
    x.set(xlabel="downward flow number Q_down / (N D^3)", ylabel="z (mm)", title="downward flow through each height")
    x.grid(alpha=0.3)
    x.legend(fontsize=7)
    f.savefig(out / f"{a.name}.png", dpi=130, bbox_inches="tight")
    print(f"figure: {out / (a.name + '.png')}", file=sys.stderr)


if __name__ == "__main__":
    main()
