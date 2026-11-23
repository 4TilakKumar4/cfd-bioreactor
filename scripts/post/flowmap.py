#!/usr/bin/env python3
"""flowmap.py: map flow fields of one or more OpenFOAM cases side by side.

Produces, for each case and the chosen time:
  1. vertical slice (y = 0 plane, x-z view) of every available quantity;
  2. horizontal slices at chosen heights (default: just below each impeller and at each impeller);
  3. azimuthally averaged radial profiles of axial velocity U_z below each impeller;
  4. a small CSV of slice statistics.

All cases are drawn with the SAME fixed colour ranges, so colours compare directly across cases.
Works for single-phase (U, epsilon, nut, k) and two-phase cases (U.water, epsilon.water,
nut.water, k.water, alpha.air): field names are detected automatically.

Usage (from the project root; use reconstructed cases):
  python3 scripts/post/flowmap.py cases/rung3_ambrBlades1p/meshStudy/L1 \
      cases/rung4_ambrBlades2p cases/rung4c_gasOff \
      --labels "rung 3 L1" "rung 4 gassed" "rung 4c gas-off" \
      --out results/figures/flowmaps

Options: --time latest (default) or a number per case (--time 2.7 2.7 2.7); --rpm 300; --D 0.026.
Requires: pyvista, numpy, matplotlib. Reads only: safe to run while a solver runs (uses one core
and a few hundred MB of memory per case).
"""
import argparse
import csv
import math
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import pyvista as pv

NU = 1.0e-6  # m^2/s, for nut/nu

# quantity -> (label, colour map, (vmin, vmax), log10?)
QUANTITIES = {
    "magU_tip": (r"$|U| / U_{tip}$", "viridis", (0.0, 1.1), False),
    "Uz":       (r"$U_z$ [m/s]  (< 0 = down)", "RdBu_r", (-0.25, 0.25), False),
    "eps":      (r"$\log_{10}\,\varepsilon$ [m$^2$/s$^3$]", "magma", (-5.0, 1.0), True),
    "nut_nu":   (r"$\nu_t / \nu$", "cividis", (0.0, 30.0), False),
    "k":        (r"$k$ [m$^2$/s$^2$]", "plasma", (0.0, 3e-3), False),
    "alpha":    (r"$\alpha_{air}$", "Blues", (0.0, 0.01), False),
}


def pick(names, *candidates):
    for c in candidates:
        if c in names:
            return c
    return None


def load_case(case, time_value):
    case = Path(case)
    foam = case / "case.foam"
    if not foam.exists():
        foam.touch()
    reader = pv.OpenFOAMReader(str(foam))
    has_times = any(p.is_dir() and p.name.replace(".", "", 1).isdigit() and p.name != "0"
                    for p in case.iterdir())
    if not has_times and (case / "processor0").exists():
        reader.case_type = "decomposed"
    reader.cell_to_point_creation = True
    try:
        reader.disable_all_patch_arrays()
        reader.enable_patch_array("internalMesh")
    except Exception:
        pass
    times = list(reader.time_values)
    if not times:
        raise SystemExit(f"{case}: no time folders found (reconstruct the case first)")
    if time_value in (None, "latest"):
        t = times[-1]
    else:
        tv = float(time_value)
        t = min(times, key=lambda x: abs(x - tv))
    reader.set_active_time_value(t)
    data = reader.read()
    mesh = data["internalMesh"] if "internalMesh" in data.keys() else data[0]
    return mesh, t


def derive(mesh, u_tip):
    """Add derived point arrays; return the list of available quantity keys."""
    names = set(mesh.point_data.keys())
    out = []
    u = pick(names, "U.water", "U")
    if u:
        U = np.asarray(mesh.point_data[u])
        mesh.point_data["magU_tip"] = np.linalg.norm(U, axis=1) / u_tip
        mesh.point_data["Uz"] = U[:, 2]
        out += ["magU_tip", "Uz"]
    e = pick(names, "epsilon.water", "epsilon")
    if e:
        mesh.point_data["eps"] = np.log10(np.clip(np.asarray(mesh.point_data[e]), 1e-12, None))
        out.append("eps")
    n = pick(names, "nut.water", "nut")
    if n:
        mesh.point_data["nut_nu"] = np.asarray(mesh.point_data[n]) / NU
        out.append("nut_nu")
    k = pick(names, "k.water", "k")
    if k:
        mesh.point_data["k"] = np.asarray(mesh.point_data[k])
        out.append("k")
    a = pick(names, "alpha.air")
    if a:
        mesh.point_data["alpha"] = np.asarray(mesh.point_data[a])
        out.append("alpha")
    return out


def slice_tri(mesh, normal, origin):
    s = mesh.slice(normal=normal, origin=origin)
    if s.n_points == 0:
        return None
    s = s.triangulate()
    faces = s.faces.reshape(-1, 4)[:, 1:]
    return s, faces


def draw(ax, s, faces, key, axes_idx):
    label, cmap, (vmin, vmax), _ = QUANTITIES[key]
    pts = s.points * 1e3  # mm
    vals = np.asarray(s.point_data[key])
    tpc = ax.tripcolor(pts[:, axes_idx[0]], pts[:, axes_idx[1]], faces, vals,
                       cmap=cmap, norm=Normalize(vmin, vmax), shading="gouraud")
    ax.set_aspect("equal")
    return tpc


def radial_profile(mesh, z, r_max, n_angles=8, n_pts=60):
    """Azimuthal mean of U_z along radial lines at height z (m)."""
    r = np.linspace(0.0, r_max, n_pts)
    acc = np.zeros(n_pts)
    cnt = np.zeros(n_pts)
    for i in range(n_angles):
        th = 2 * math.pi * (i + 0.5) / n_angles
        a = (0.0, 0.0, z)
        b = (r_max * math.cos(th), r_max * math.sin(th), z)
        line = mesh.sample_over_line(a, b, resolution=n_pts - 1)
        if "Uz" not in line.point_data:
            continue
        v = np.asarray(line.point_data["Uz"])
        ok = np.asarray(line.point_data.get("vtkValidPointMask", np.ones(n_pts))) > 0
        acc[ok] += v[ok]
        cnt[ok] += 1
    with np.errstate(invalid="ignore"):
        return r, np.where(cnt > 0, acc / cnt, np.nan)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--labels", nargs="*")
    ap.add_argument("--time", nargs="*", default=["latest"])
    ap.add_argument("--out", default="results/figures/flowmaps")
    ap.add_argument("--rpm", type=float, default=300.0)
    ap.add_argument("--D", type=float, default=0.026)
    ap.add_argument("--heights", nargs="*", type=float, default=[12, 17, 42, 47],
                    help="horizontal slice heights in mm")
    ap.add_argument("--profile-heights", nargs="*", type=float, default=[12, 42],
                    help="heights (mm) for radial U_z profiles")
    args = ap.parse_args()

    labels = args.labels or [Path(c).name for c in args.cases]
    times = args.time if len(args.time) == len(args.cases) else [args.time[0]] * len(args.cases)
    u_tip = 2 * math.pi * args.rpm / 60 * args.D / 2
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    loaded = []
    for case, lab, tv in zip(args.cases, labels, times):
        mesh, t = load_case(case, tv)
        keys = derive(mesh, u_tip)
        loaded.append((lab, mesh, t, keys))
        print(f"{lab}: t = {t:g} s, {mesh.n_cells} cells, quantities: {', '.join(keys)}")

    all_keys = [k for k in QUANTITIES if any(k in L[3] for L in loaded)]
    ncol = len(loaded)
    stats = []

    # 1. vertical slices (y = 0)
    fig, axes = plt.subplots(len(all_keys), ncol, figsize=(3.6 * ncol + 1.2, 3.4 * len(all_keys)),
                             squeeze=False)
    for j, (lab, mesh, t, keys) in enumerate(loaded):
        st = slice_tri(mesh, "y", (0, 0, 0))
        for i, key in enumerate(all_keys):
            ax = axes[i, j]
            if st is None or key not in keys:
                ax.axis("off")
                continue
            s, faces = st
            tpc = draw(ax, s, faces, key, (0, 2))
            if i == 0:
                ax.set_title(f"{lab}\nt = {t:g} s", fontsize=10)
            ax.set_xlabel("x [mm]", fontsize=8)
            ax.set_ylabel("z [mm]", fontsize=8)
            v = np.asarray(s.point_data[key])
            stats.append(dict(case=lab, t=t, plane="y=0", quantity=key,
                              mean=float(np.nanmean(v)), p05=float(np.nanpercentile(v, 5)),
                              p95=float(np.nanpercentile(v, 95))))
            if j == ncol - 1:
                fig.colorbar(tpc, ax=axes[i, :].tolist(), shrink=0.9, label=QUANTITIES[key][0])
    fig.suptitle(f"Vertical slice y = 0 (U_tip = {u_tip:.3f} m/s; fixed colour ranges)", fontsize=11)
    fig.savefig(out / "slice_y0.png", dpi=130, bbox_inches="tight")
    plt.close(fig)

    # 2. horizontal slices
    for key in [k for k in ("magU_tip", "Uz", "eps", "alpha") if k in all_keys]:
        fig, axes = plt.subplots(len(args.heights), ncol,
                                 figsize=(3.2 * ncol + 1.2, 3.2 * len(args.heights)), squeeze=False)
        for j, (lab, mesh, t, keys) in enumerate(loaded):
            for i, zmm in enumerate(args.heights):
                ax = axes[i, j]
                st = slice_tri(mesh, "z", (0, 0, zmm / 1e3))
                if st is None or key not in keys:
                    ax.axis("off")
                    continue
                s, faces = st
                tpc = draw(ax, s, faces, key, (0, 1))
                ax.set_title(f"{lab}, z = {zmm:g} mm", fontsize=9)
                ax.set_xlabel("x [mm]", fontsize=8)
                ax.set_ylabel("y [mm]", fontsize=8)
                if j == ncol - 1:
                    fig.colorbar(tpc, ax=axes[i, :].tolist(), shrink=0.9, label=QUANTITIES[key][0])
        fig.suptitle(f"Horizontal slices: {QUANTITIES[key][0]}", fontsize=11)
        fig.savefig(out / f"slices_z_{key}.png", dpi=130, bbox_inches="tight")
        plt.close(fig)

    # 3. radial U_z profiles below the impellers
    if "Uz" in all_keys:
        fig, axes = plt.subplots(1, len(args.profile_heights), figsize=(5.2 * len(args.profile_heights), 4),
                                 squeeze=False)
        for i, zmm in enumerate(args.profile_heights):
            ax = axes[0, i]
            for lab, mesh, t, keys in loaded:
                if "Uz" not in keys:
                    continue
                r, uz = radial_profile(mesh, zmm / 1e3, r_max=0.029)
                ax.plot(r * 1e3, uz, label=f"{lab} (t = {t:g} s)")
            ax.axhline(0, color="k", lw=0.6)
            ax.axvline(args.D / 2 * 1e3, color="grey", ls=":", lw=0.8)
            ax.text(args.D / 2 * 1e3, ax.get_ylim()[1], " blade tip", fontsize=8, va="top", color="grey")
            ax.set_xlabel("r [mm]")
            ax.set_ylabel(r"azimuthal mean $U_z$ [m/s]")
            ax.set_title(f"z = {zmm:g} mm (below impeller)", fontsize=10)
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(out / "radial_Uz_profiles.png", dpi=130)
        plt.close(fig)

    with open(out / "slice_stats.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["case", "t", "plane", "quantity", "mean", "p05", "p95"])
        w.writeheader()
        w.writerows(stats)
    print(f"figures and slice_stats.csv written to {out}/")


if __name__ == "__main__":
    main()
