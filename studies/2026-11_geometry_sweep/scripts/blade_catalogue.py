#!/usr/bin/env python3
"""Blade-generator check (GEOMETRY_SWEEP.md section 2): render one impeller per (theta, w) at t = 1.2 mm
(results/figures/blades/ear_<theta>_<w>.png) and tabulate every variant's projected blade height (w D sin(theta)),
total vertical extent (with thickness), one-face blade area, swept radius and blade z-range at the lower impeller
(results/blade_catalogue.csv, .md). STLs go to a temporary folder (not kept)."""
import csv
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v2 as G  # noqa: E402
from make_elephant_ear_stl import make, render  # noqa: E402

ST = G.STUDY
lev = G.CFG["blades_ear"]
rows = []
with tempfile.TemporaryDirectory() as tmp:
    for th in lev["theta_deg"]["levels"]:
        for w in lev["w_over_D"]["levels"]:
            for t in lev["t"]["levels"]:
                rep, pts, rb = make(tmp, th, t, w)
                rows.append(rep)
                if abs(t - 0.0012) < 1e-9:
                    render(ST / "results" / "figures" / "blades" / f"ear_{th:g}_{w:.2f}.png", th, t, w, pts["impellerLower"], rb)
keys = ["theta", "t", "w", "proj_height_mm", "total_vertical_mm", "area_mm2", "swept_r_mm", "R_tip_mm", "r_m_mm",
        "tip_ellipse", "impellerLower_zmin_mm", "impellerLower_zmax_mm"]
with open(ST / "results" / "blade_catalogue.csv", "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
    wr.writeheader()
    wr.writerows(rows)
md = ["| θ (°) | t (mm) | w/D | projected height w·D·sin θ (mm) | total vertical extent (mm) | blade area, one face (mm²) | swept r (mm) | lower blade z range (mm) |",
      "|---|---|---|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['theta']:g} | {r['t']*1e3:g} | {r['w']:.2f} | {r['proj_height_mm']:.2f} | {r['total_vertical_mm']:.2f} | "
              f"{r['area_mm2']:.1f} | {r['swept_r_mm']:.3f} | {r['impellerLower_zmin_mm']:.2f}–{r['impellerLower_zmax_mm']:.2f} |")
(ST / "results" / "blade_catalogue.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
