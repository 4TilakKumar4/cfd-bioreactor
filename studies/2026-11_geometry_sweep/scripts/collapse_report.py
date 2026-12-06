#!/usr/bin/env python3
"""Collapse analysis (no new runs): N_p (total, lower, upper) of the 36 sweep cases and B2 against
 (a) the projected blade height h/D = w sin(theta) / D   (w = blade width along the chord; B2: old rectangular blades,
     w/D 0.20, theta 45 deg, zero thickness), and
 (b) the projected blade area per impeller, from the lower impeller's STL: the area the blades present to the rotation,
     A_p = sum over the facets of |n . e_theta| dA (e_theta = the local tangential direction at the facet centre),
     halved for the closed elephant-ear solids (both faces project) and not halved for B2's zero-thickness sheets.
     Reported in m^2 and as A_p / D^2.
Each fitted with one power law N_p = a x^b (least squares in log-log) through all 37 points; the collapse is judged
by R^2 (in N_p, linear) and the rms of the relative residuals. The cases added later (outside the sweep levels) are
plotted if they exist, but are not in the fit. Writes results/collapse_report.md, results/collapse.csv and
results/figures/sweep/collapse_*.png. Usage: python3 collapse_report.py
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v2 as G  # noqa: E402

ST = G.STUDY
R = ST / "results"
FIG = R / "figures" / "sweep"
D = G.v("impeller.D")
LEV = G.CFG["blades_ear"]


def read_stl(p):
    v = np.array(re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", Path(p).read_text()), float).reshape(-1, 3, 3)
    return v


def projected_area(p, closed):
    tri = read_stl(p)
    c = tri.mean(1)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) / 2          # area-weighted normal
    et = np.column_stack([-c[:, 1], c[:, 0], np.zeros(len(c))])
    et /= np.linalg.norm(et, axis=1)[:, None]
    a = np.abs((n * et).sum(1)).sum()
    return a / 2 if closed else a


def powerfit(x, y):
    b, la = np.polyfit(np.log(x), np.log(y), 1)
    f = lambda z: np.exp(la) * z**b  # noqa: E731
    res = y - f(x)
    return dict(a=float(np.exp(la)), b=float(b), R2=float(1 - (res**2).sum() / ((y - y.mean())**2).sum()),
                rms_rel_pct=float(np.sqrt(np.mean((res / f(x))**2)) * 100), max_rel_pct=float(np.max(np.abs(res / f(x))) * 100), f=f)


def main():
    rows = [r for r in csv.DictReader(open(R / "blade_sweep.csv")) if r.get("height_mm", "") in ("", "24")]   # 24/54 mm sweep only
    std = {(float(t), float(w), float(th)) for th in LEV["theta_deg"]["levels"] for t in [x * 1e3 for x in LEV["t"]["levels"]]
           for w in LEV["w_over_D"]["levels"]}
    pts = []
    for r in rows:
        if not r["checks_status"].startswith("OK"):
            continue
        th, t, w = float(r["theta"]), float(r["t_mm"]), float(r["w"])
        case = ST / "cases" / "sweep" / r["id"]
        A = projected_area(case / "constant" / "triSurface" / "impellerLower_blades.stl", closed=True)
        pts.append(dict(id=r["id"], theta=th, t=t, w=w, h=w * math.sin(math.radians(th)), A=A, Ad=A / D**2,
                        Np_total=float(r["Np_total"]), Np_lower=float(r["Np_lower"]), Np_upper=float(r["Np_upper"]),
                        fit=(t, w, th) in std))
    b2 = json.loads((ST / "cases" / "bridge" / "B2" / "checks.json").read_text())
    ob = G.CFG["blades_old"]
    th, w = ob["pitch_deg"]["value"], ob["width_ratio"]["value"]
    A = projected_area(ST / "cases" / "bridge" / "B2" / "constant" / "triSurface" / "impellerLower_blades.stl", closed=False)
    pts.append(dict(id="B2 (old rectangular)", theta=th, t=0.0, w=w, h=w * math.sin(math.radians(th)), A=A, Ad=A / D**2,
                    Np_total=b2["Np_total"], Np_lower=b2["Np_lower"], Np_upper=b2["Np_upper"], fit=True))
    with open(R / "collapse.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=["id", "theta", "t", "w", "h", "A", "Ad", "Np_total", "Np_lower", "Np_upper", "fit"])
        wr.writeheader()
        wr.writerows(pts)
    F = [p for p in pts if p["fit"]]
    X = [p for p in pts if not p["fit"]]
    metrics = (("h", "projected blade height w sin θ / D"), ("Ad", "projected blade area per impeller A_p / D²"))
    qs = (("Np_total", "N_p total"), ("Np_lower", "N_p lower"), ("Np_upper", "N_p upper"))
    fits = {}
    fig, ax = plt.subplots(2, 3, figsize=(15, 9))
    cm = plt.get_cmap("viridis")
    mk = {1.0: "o", 1.2: "s", 1.5: "^", 0.0: "*"}
    for i, (mx, mlab) in enumerate(metrics):
        for j, (q, qlab) in enumerate(qs):
            x, y = np.array([p[mx] for p in F]), np.array([p[q] for p in F])
            fr = powerfit(x, y)
            fits[(mx, q)] = fr
            a = ax[i, j]
            for p in pts:
                a.scatter(p[mx], p[q], c=[cm((p["theta"] - 30) / 15)], marker=mk.get(p["t"], "D"), s=110 if p["t"] == 0 else 40,
                          edgecolors="k" if p["fit"] else "r", linewidths=0.5 if p["fit"] else 1.5)
            xx = np.linspace(min(p[mx] for p in pts) * 0.95, max(p[mx] for p in pts) * 1.05, 100)
            a.plot(xx, fr["f"](xx), "k--", lw=1, label=f"N_p = {fr['a']:.3g} x^{fr['b']:.2f}; R² {fr['R2']:.3f}; rms {fr['rms_rel_pct']:.1f} %")
            for ref in ((1.34, 1.47) if q == "Np_total" else ()):
                a.axhline(ref, color="grey", lw=0.6, ls=":")
            a.set_xlabel(mlab)
            a.set_ylabel(qlab)
            a.legend(fontsize=8, loc="upper left")
            a.grid(alpha=0.3)
    sm = plt.cm.ScalarMappable(cmap=cm, norm=plt.Normalize(30, 45))
    fig.colorbar(sm, ax=ax, label="θ (°)", shrink=0.6)
    hs = [plt.Line2D([], [], marker=mk[t], ls="", color="grey", label=l) for t, l in
          ((1.0, "t 1.0 mm"), (1.2, "t 1.2 mm"), (1.5, "t 1.5 mm"), (0.0, "B2 (old rectangular, t 0)"))]
    if X:
        hs.append(plt.Line2D([], [], marker="o", ls="", mfc="w", mec="r", label="added cases (not in the fit)"))
    fig.legend(handles=hs, loc="upper center", ncol=5, bbox_to_anchor=(0.45, 0.965))
    fig.suptitle("Collapse of N_p (200 mL, 300 rpm): 36 sweep cases + B2; one power law through all 37 points", y=1.0)
    fig.savefig(FIG / "collapse.png", dpi=130, bbox_inches="tight")
    o = ["## Collapse of N_p on the projected blade height and the projected blade area (no new runs)\n",
         "Generated by `scripts/collapse_report.py` (data: `results/collapse.csv`). Points: the 36 sweep cases and B2 "
         "(old rectangular blades: w/D 0.20, θ 45°, zero thickness; `cases/bridge/B2/checks.json`), all at 200 mL and 300 rpm. "
         "Definitions:\n",
         "- **projected blade height** h/D = (w/D) sin θ, with w the width along the chord;",
         "- **projected blade area per impeller** A_p, from the lower impeller's STL: the area the three blades present to the "
         "rotation, Σ |n·e_θ| dA over the facets with e_θ the local tangential direction. For the closed elephant-ear solids the sum "
         "is halved, since both faces project; for B2's zero-thickness sheets it is not.\n",
         "Each quantity is fitted with one power law N_p = a·x^b through all 37 points (least squares in log–log). R² is in N_p "
         "(linear); \"rms\" is the rms relative residual about the fitted curve. For comparison, the GP on (θ, t, w) reproduces "
         "left-out total N_p to an rms of 0.008.\n",
         "| quantity | against | a | b | R² | rms scatter | max scatter |", "|---|---|---|---|---|---|---|"]
    for (mx, q), fr in fits.items():
        o.append(f"| {dict(qs)[q]} | {'h/D' if mx == 'h' else 'A_p/D²'} | {fr['a']:.4g} | {fr['b']:.3f} | {fr['R2']:.4f} | "
                 f"{fr['rms_rel_pct']:.1f} % | {fr['max_rel_pct']:.1f} % |")
    o += ["", "![collapse](figures/sweep/collapse.png)\n",
          "| case | θ | t (mm) | w/D | h/D | A_p (mm²) | A_p/D² | N_p total |", "|---|---|---|---|---|---|---|---|"]
    for p in sorted(pts, key=lambda p: p["Ad"]):
        o.append(f"| {p['id']}{'' if p['fit'] else ' (added, not in the fit)'} | {p['theta']:g} | {p['t']:g} | {p['w']:.2f} | "
                 f"{p['h']:.4f} | {p['A'] * 1e6:.2f} | {p['Ad']:.4f} | {p['Np_total']:.4f} |")
    # residual structure: how much of the leftover does theta / t explain?
    o.append("")
    for mx in ("h", "Ad"):
        fr = fits[(mx, "Np_total")]
        res = {}
        for key in ("theta", "t"):
            g = {}
            for p in F:
                if p["t"] == 0:
                    continue
                g.setdefault(p[key], []).append((p["Np_total"] / fr["f"](p[mx]) - 1) * 100)
            res[key] = {k: float(np.mean(v)) for k, v in sorted(g.items())}
        b2r = [(p["Np_total"] / fr["f"](p[mx]) - 1) * 100 for p in F if p["t"] == 0][0]
        o.append(f"- Total N_p against {'h/D' if mx == 'h' else 'A_p/D²'}: mean residual by θ "
                 + ", ".join(f"{k:g}° {v:+.1f} %" for k, v in res["theta"].items()) + "; by t "
                 + ", ".join(f"{k:g} mm {v:+.1f} %" for k, v in res["t"].items()) + f"; B2 {b2r:+.1f} %.")
    for mx in ("h", "Ad"):
        rel = []
        for th in sorted({p["theta"] for p in F if p["t"] > 0}):
            g = [p for p in F if p["t"] > 0 and p["theta"] == th]
            x, y = np.array([p[mx] for p in g]), np.array([p["Np_total"] for p in g])
            fr = powerfit(x, y)
            rel += list((y / fr["f"](x) - 1) * 100)
        o.append(f"- With a separate power law for each θ (sweep cases only), total N_p against {'h/D' if mx == 'h' else 'A_p/D²'} "
                 f"scatters by {np.sqrt(np.mean(np.square(rel))):.1f} % rms (max {np.max(np.abs(rel)):.1f} %).")
    o.append("\n**Finding:** neither the projected height nor the projected area collapses N_p onto one curve (R² 0.47–0.51, "
             "rms scatter 17–21 %). The residuals are ordered by θ: at the same projected size, a steeper blade draws more power. "
             "Within one θ, both variables order the data well. B2's rectangular blades sit 40–47 % above the curve. N_p therefore "
             "depends on pitch separately, beyond the blade's projected size, so neither variable can stand in for (θ, w).\n")
    (R / "collapse_report.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main()
