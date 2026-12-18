#!/usr/bin/env python3
"""flow_viz.py: flow pictures of the two-phase runs F 300 and F 500 (tube outlet r = 20 mm, mesh 0.71), built so that
they can be compared with each other, with the one-way bubble model and with the single-phase flow they started from.
Post-processing of saved fields only; no runs (computations frozen 2026-12-09).

Comparability, by construction (checked at run time, written to the README):
  - one mesh: every case below has the same constant/polyMesh/points (md5 checked), so the cuts are the same cells;
  - the same three fixed planes for every case (scripts/flow_viz_extract.py: vertical plane at 45/225 deg through the sparge
    tube; horizontal planes at the impeller centres z = 23.8 and 53.8 mm); cell values, not interpolated;
  - the same colour limits for both speeds; the liquid velocity is shown as |U|/U_tip (U_tip = pi N D) and epsilon as
    epsilon/(N^3 D^2), so a speed-independent flow pattern looks the same at 300 and 500 rpm; gas volume fraction on one
    log scale;
  - stated time bases: F 300 settled-window mean (saved times 0.8-1.28 s, inside its 0.78-1.28 s window), F 500 the
    single last saved time 1.92 s (not settled: a lower bound on the gas, results/f500_lower_bound.md); a matched
    physical time t = 1.2 s for both; one-way = mean of its last 1 s (as oneway_check.py); single-phase = iteration 3000.
To add a later run, add it to CASES and SETS with its time base; planes and limits stay as they are.

Needs ParaView's pvbatch for the cuts (cached as .npz in results/figures/twophase_flow/slices/); plots with matplotlib.
Outputs results/figures/twophase_flow/*.png, README.md, slices/*.npz.
"""
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.tri as mtri  # noqa: E402
from matplotlib.colors import LogNorm, Normalize  # noqa: E402

HERE = Path(__file__).resolve().parent
ST = HERE.parent
PVBATCH = "/Applications/ParaView-6.2.1.app/Contents/bin/pvbatch"
OUT = ST / "results" / "figures" / "twophase_flow"
CACHE = OUT / "slices"
D = 0.0262
SQ2 = np.sqrt(0.5)

C = ST / "cases"
CASES = {  # key: (case dir, fields)
    "F300": (C / "twophase" / "segment_m071_300rpm_tube20_2p", ["alpha.air", "U.water", "epsilon.water"]),
    "F500": (C / "twophase" / "segment_m071_500rpm_tube20_2p", ["alpha.air", "U.water", "epsilon.water"]),
    "OW300": (C / "bubble_oneway" / "segment_m071_300rpm_tube20_1way", ["alpha"]),
    "OW500": (C / "bubble_oneway" / "segment_m071_500rpm_tube20_1way", ["alpha"]),
    "SP300": (C / "twophase_refs" / "segment_m071_300rpm_tube20", ["U", "epsilon"]),
    "SP500": (C / "twophase_refs" / "segment_m071_500rpm_tube20", ["U", "epsilon"]),
}
OW_T = [5, 5.25, 5.5, 5.75, 6]
SETS = {  # name: (case key, times averaged, label)
    "F300_win": ("F300", [0.8, 0.9, 1, 1.1, 1.2, 1.282653], "F 300, mean 0.8–1.28 s (settled)"),
    "F300_t12": ("F300", [1.2], "F 300, t = 1.2 s"),
    "F500_t12": ("F500", [1.2], "F 500, t = 1.2 s (unsettled)"),
    "F500_end": ("F500", [1.922618], "F 500, t = 1.92 s (last; unsettled)"),
    "F500_t15": ("F500", [1.5], "F 500, t = 1.5 s (unsettled)"),
    "OW300": ("OW300", OW_T, "one-way 300, mean of 5–6 s"),
    "OW500": ("OW500", OW_T, "one-way 500, mean of 5–6 s"),
    "SP300": ("SP300", [3000], "single phase 300 (it. 3000)"),
    "SP500": ("SP500", [3000], "single phase 500 (it. 3000)"),
}
RPM = {"F300": 300, "OW300": 300, "SP300": 300, "F500": 500, "OW500": 500, "SP500": 500}
LIM = dict(alpha=(1e-5, 1e-2), umag=(0.0, 0.6), eps=(3e-3, 3e1), dumag=(-0.15, 0.15), deps=(0.5, 2.0))
CMAP = dict(alpha="Blues", umag="Purples", eps="Greens")
SOLID = "#3a3a3a"  # holes in the cut: walls, impellers, shaft, probe, tube, outside the liquid


def md5_points(case):
    f = case / "constant" / "polyMesh" / "points"
    f = f if f.exists() else f.with_suffix(".gz")
    return hashlib.md5(f.read_bytes()).hexdigest()


def cut(key, t):
    case, fields = CASES[key]
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"{key}_{t:g}.npz"
    if not f.exists():
        r = subprocess.run([PVBATCH, str(HERE / "flow_viz_extract.py"), str(case), repr(float(t)), str(f), ",".join(fields)],
                           capture_output=True, text=True)
        if r.returncode or not f.exists():
            raise SystemExit(f"cut failed {key} {t}:\n{r.stdout[-800:]}\n{r.stderr[-800:]}")
    return np.load(f)


def load(setname):
    key, times, label = SETS[setname]
    Ds = [cut(key, t) for t in times]
    out = {}
    for pl in ("vert45", "zlow", "zup"):
        P, T = Ds[0][f"{pl}/points"], Ds[0][f"{pl}/tri"]
        for d in Ds[1:]:  # same mesh, same plane -> same triangles; check before averaging
            assert d[f"{pl}/tri"].shape == T.shape and np.allclose(d[f"{pl}/points"], P), (setname, pl)
        vals = {}
        for f in CASES[key][1]:
            vals[f] = np.mean([d[f"{pl}/{f}"] for d in Ds], axis=0)
        out[pl] = dict(P=P, T=T, **vals)
    out["meta"] = dict(key=key, rpm=RPM[key], times=[float(d["time"]) for d in Ds], label=label)
    return out


def tri2d(pl, d):
    P = d["P"]
    x = (P[:, 0] + P[:, 1]) * SQ2 if pl == "vert45" else P[:, 0]
    y = P[:, 2] if pl == "vert45" else P[:, 1]
    return mtri.Triangulation(x * 1e3, y * 1e3, d["T"])


def scalars(S, pl, what):
    d, rpm = S[pl], S["meta"]["rpm"]
    N = rpm / 60
    if what == "alpha":
        return d.get("alpha.air", d.get("alpha"))
    U = d.get("U.water", d.get("U"))
    if what == "umag":
        return np.linalg.norm(U, axis=1) / (np.pi * N * D)
    if what == "eps":
        return d.get("epsilon.water", d.get("epsilon")) / (N ** 3 * D ** 2)


def panel(ax, S, pl, what, title, vec=False):
    d = S[pl]
    tr = tri2d(pl, d)
    v = scalars(S, pl, what)
    lo, hi = LIM[what]
    norm = LogNorm(lo, hi) if what in ("alpha", "eps") else Normalize(lo, hi)
    v = np.clip(v, lo, hi)
    ax.set_facecolor(SOLID)
    m = ax.tripcolor(tr, facecolors=v, cmap=CMAP[what], norm=norm, rasterized=True, edgecolors="none")
    if vec:
        U = d.get("U.water", d.get("U")) / (np.pi * S["meta"]["rpm"] / 60 * D)
        us, w = (U[:, 0] + U[:, 1]) * SQ2, U[:, 2]
        xs, ys = np.meshgrid(np.arange(-28, 29, 3.0), np.arange(2, 70, 3.0))
        # slice triangles can overlap at cut cell faces (invalid for matplotlib's trifinder): take the triangle whose
        # centroid is nearest the arrow point, within 1.2 mm (else no arrow: solid or outside)
        from scipy.spatial import cKDTree
        cen = np.c_[tr.x[d["T"]].mean(1), tr.y[d["T"]].mean(1)]
        dist, it = cKDTree(cen).query(np.c_[xs.ravel(), ys.ravel()])
        it, ok = it.reshape(xs.shape), (dist < 1.2).reshape(xs.shape)
        ax.quiver(xs[ok], ys[ok], us[it[ok]], w[it[ok]], color="#1a1a1a", scale=6, width=0.004, headwidth=3.5)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=8.5)
    if pl == "vert45":
        ax.set_xlim(-31, 31); ax.set_ylim(0, 70)
        ax.set_xlabel("r along 45° (mm; + = sparge-tube side)", fontsize=7.5)
        ax.set_ylabel("z (mm)", fontsize=7.5)
    else:
        ax.set_xlim(-32, 32); ax.set_ylim(-32, 32)
        ax.set_xlabel("x (mm)", fontsize=7.5); ax.set_ylabel("y (mm)", fontsize=7.5)
    ax.tick_params(labelsize=7)
    return m


def cbar(fig, m, axes, label):
    c = fig.colorbar(m, ax=axes, shrink=0.8, pad=0.02, extend="both")
    c.set_label(label, fontsize=8)
    c.ax.tick_params(labelsize=7)


def foot(fig, txt):
    fig.get_layout_engine().set(rect=(0, 0.025, 1, 0.975))
    fig.text(0.01, 0.004, txt, fontsize=6.5, color="#444444", va="bottom")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    md5 = {k: md5_points(c) for k, (c, _) in CASES.items()}
    same_mesh = len(set(md5.values())) == 1
    if not same_mesh:
        raise SystemExit(f"meshes differ: {md5}")
    S = {k: load(k) for k in SETS}
    gray = f"Dark grey: no liquid cell (walls, impellers, shaft, probe, sparge tube, outside). All cases share one mesh (mesh 0.71, md5 {list(md5.values())[0][:8]}). scripts/flow_viz.py"
    figs = []

    # A: gas on the vertical plane, one-way vs F, both speeds
    fig, ax = plt.subplots(2, 3, figsize=(11, 8.2), constrained_layout=True)
    for i, (ow, f12, fend) in enumerate((("OW300", "F300_t12", "F300_win"), ("OW500", "F500_t12", "F500_end"))):
        for j, s in enumerate((ow, f12, fend)):
            m = panel(ax[i, j], S[s], "vert45", "alpha", SETS[s][2])
    cbar(fig, m, ax, "gas volume fraction α (log)")
    fig.suptitle("Gas on the vertical plane through the sparge tube (45°): one-way model vs two-phase F, 300 and 500 rpm",
                 fontsize=10)
    foot(fig, gray)
    figs.append(("fig_A_gas_vertical.png", fig))

    # B: liquid velocity, single phase vs F (normalised by tip speed), with in-plane vectors
    fig, ax = plt.subplots(2, 2, figsize=(8.6, 8.4), constrained_layout=True)
    for i, (sp, f) in enumerate((("SP300", "F300_win"), ("SP500", "F500_end"))):
        for j, s in enumerate((sp, f)):
            m = panel(ax[i, j], S[s], "vert45", "umag", SETS[s][2], vec=True)
    cbar(fig, m, ax, "|U_liquid| / U_tip   (U_tip = πND: 0.41 m/s at 300, 0.69 m/s at 500 rpm)")
    fig.suptitle("Liquid velocity on the 45° plane: single phase vs two-phase F (arrows: in-plane velocity / U_tip)", fontsize=10)
    foot(fig, gray)
    figs.append(("fig_B_liquid_velocity.png", fig))

    # C: dissipation, single phase vs F
    fig, ax = plt.subplots(2, 2, figsize=(8.6, 8.2), constrained_layout=True)
    for i, (sp, f) in enumerate((("SP300", "F300_win"), ("SP500", "F500_end"))):
        for j, s in enumerate((sp, f)):
            m = panel(ax[i, j], S[s], "vert45", "eps", SETS[s][2])
    cbar(fig, m, ax, "ε / (N³D²) (log)")
    fig.suptitle("Turbulent dissipation of the liquid on the 45° plane: single phase vs two-phase F", fontsize=10)
    foot(fig, gray)
    figs.append(("fig_C_dissipation.png", fig))

    # D: gas at the impeller planes, one-way vs F
    fig, ax = plt.subplots(2, 4, figsize=(13, 7.0), constrained_layout=True)
    for i, (ow, f) in enumerate((("OW300", "F300_win"), ("OW500", "F500_end"))):
        for j, (pl, s) in enumerate(((("zlow", ow)), ("zlow", f), ("zup", ow), ("zup", f))):
            m = panel(ax[i, j], S[s], pl, "alpha", f"{SETS[s][2]}\n{'lower' if pl == 'zlow' else 'upper'} impeller, "
                      f"z = {'23.8' if pl == 'zlow' else '53.8'} mm")
    cbar(fig, m, ax, "gas volume fraction α (log)")
    fig.suptitle("Gas at the impeller planes (seen from above; sparge tube at 45°): one-way vs two-phase F", fontsize=10)
    foot(fig, gray)
    figs.append(("fig_D_gas_impeller_planes.png", fig))

    # E: F 500 in time on the vertical plane (is it still building up?) next to F 300's settled mean
    fig, ax = plt.subplots(1, 4, figsize=(13, 4.6), constrained_layout=True)
    for j, s in enumerate(("F300_win", "F500_t12", "F500_t15", "F500_end")):
        m = panel(ax[j], S[s], "vert45", "alpha", SETS[s][2])
    cbar(fig, m, ax, "gas volume fraction α (log)")
    fig.suptitle("F 500 at 1.2, 1.5 and 1.92 s vs F 300's settled mean (45° plane)", fontsize=10)
    foot(fig, gray)
    figs.append(("fig_E_f500_in_time.png", fig))

    # F: cell-by-cell difference, F vs single phase (same mesh -> same slice triangles; checked)
    from matplotlib.colors import TwoSlopeNorm
    fig, ax = plt.subplots(2, 2, figsize=(8.6, 8.4), constrained_layout=True)
    for i, (sp, f) in enumerate((("SP300", "F300_win"), ("SP500", "F500_end"))):
        a, b = S[f]["vert45"], S[sp]["vert45"]
        assert np.allclose(a["P"], b["P"]) and np.array_equal(a["T"], b["T"]), "slices differ"
        tr = tri2d("vert45", a)
        du = scalars(S[f], "vert45", "umag") - scalars(S[sp], "vert45", "umag")
        re = scalars(S[f], "vert45", "eps") / scalars(S[sp], "vert45", "eps")
        for j, (v, lim, norm, lab) in enumerate((
                (du, LIM["dumag"], TwoSlopeNorm(0, *LIM["dumag"]), "Δ(|U|/U_tip), F − single phase"),
                (re, LIM["deps"], LogNorm(*LIM["deps"]), "ε_F / ε_single phase (log)"))):
            axx = ax[i, j]
            axx.set_facecolor(SOLID)
            m = axx.tripcolor(tr, facecolors=np.clip(v, *lim), cmap="PuOr_r", norm=norm, rasterized=True, edgecolors="none")
            axx.set_aspect("equal"); axx.set_xlim(-31, 31); axx.set_ylim(0, 70); axx.tick_params(labelsize=7)
            axx.set_xlabel("r along 45° (mm; + = sparge-tube side)", fontsize=7.5); axx.set_ylabel("z (mm)", fontsize=7.5)
            axx.set_title(f"{SETS[f][2]} vs {SETS[sp][2].split(' (')[0]}", fontsize=8.5)
            c = fig.colorbar(m, ax=axx, shrink=0.85, pad=0.02, extend="both"); c.set_label(lab, fontsize=7.5); c.ax.tick_params(labelsize=7)
    fig.suptitle("What the gas changes in the liquid: F minus single phase, cell by cell (45° plane)", fontsize=10)
    foot(fig, gray)
    figs.append(("fig_F_change_vs_single_phase.png", fig))

    for name, fg in figs:
        fg.savefig(OUT / name, dpi=170)
        plt.close(fg)

    # numbers that go with the pictures: plane means (area-weighted) per set, for a quick check that the pictures agree with the reports
    def amean(Sx, pl, what):
        d = Sx[pl]; tr = tri2d(pl, d); P = np.c_[tr.x, tr.y][d["T"]]
        A = 0.5 * np.abs((P[:, 1, 0] - P[:, 0, 0]) * (P[:, 2, 1] - P[:, 0, 1]) - (P[:, 2, 0] - P[:, 0, 0]) * (P[:, 1, 1] - P[:, 0, 1]))
        v = scalars(Sx, pl, what)
        return float(np.sum(A * v) / np.sum(A))
    stats = {}
    for s, (key, _, label) in SETS.items():
        have = CASES[key][1]
        row = dict(label=label, times=S[s]["meta"]["times"])
        for pl in ("vert45", "zlow", "zup"):
            if any(f.startswith("alpha") for f in have):
                row[f"{pl}_alpha_mean"] = amean(S[s], pl, "alpha")
            if any(f.startswith("U") for f in have):
                row[f"{pl}_umag_over_utip_mean"] = amean(S[s], pl, "umag")
                row[f"{pl}_eps_over_N3D2_mean"] = amean(S[s], pl, "eps")
        stats[s] = row
    json.dump(dict(generated=datetime.now().isoformat(timespec="minutes"), mesh_md5=md5, limits=LIM, sets=stats),
              open(OUT / "plane_means.json", "w"), indent=1)
    print(json.dumps(stats, indent=1)[:3000])


if __name__ == "__main__":
    main()
