#!/usr/bin/env python3
"""pocket_diag.py: diagnosis of the gas pocket at the lower impeller in F 300 rpm (user 2026-12-06). Analysis only (no solver).

Reads every reconstructed time >= 0.1 s of cases/twophase/mesh4_s071_2p (and of its diverged_run, if fields were kept there):
  - the pocket: cells with alpha.air > 0.3; their count, gas volume and share, centroid (r, z, theta), max alpha, and the
    hub region (r < 10 mm, z 18-32 mm) gas volume and max alpha, per time;
  - whether the gas comes straight from the sparger outlet below: gas volume in a vertical column above the outlet
    (r within +-3 mm of the outlet radius, azimuth within +-45 deg of the outlet's, z from the outlet to the pocket) in 2 mm
    bins, and the azimuth offset between outlet and pocket;
  - local liquid velocity (U.water: axial, radial, tangential; |U|) and pressure (p_rgh minus the mean p_rgh of cells at the
    same height, i.e. the dynamic low-pressure signature) in the pocket cells vs a ring of cells around them;
  - the gas flow number Fl_g = Q_g / (N D^3) and the bubble slip velocity for comparison with the axial liquid velocity.
Output: results/f300_pocket_diagnosis.md and .json. Model results only.
Usage: python3 pocket_diag.py [cases/twophase/mesh4_s071_2p]
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ST = HERE.parent
REPO = ST.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "scripts" / "post"))
from foamio import read_internal  # noqa: E402

TRAP = 0.3
U_SLIP = 0.2985      # terminal velocity of a 3 mm bubble in water at 37 C (bubble_oneway.py, Schiller-Naumann)


def vec(f):
    t = Path(f).read_text(errors="replace")
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*(\d+)\s*\(", t)
    n = int(m.group(1))
    a = np.array(re.findall(r"\(([-\deE.+]+) ([-\deE.+]+) ([-\deE.+]+)\)", t[m.end():m.end() + n * 90]), float)[:n]
    assert len(a) == n, (f, len(a), n)
    return a


def times(case):
    out = []
    for base in (case, case / "diverged_run"):
        if base.exists():
            out += [p for p in base.iterdir() if p.is_dir() and re.fullmatch(r"[0-9.eE+-]+", p.name) and float(p.name) >= 0.1
                    and (p / "alpha.air").exists()]
    seen, res = set(), []
    for p in sorted(out, key=lambda p: float(p.name)):
        if p.name not in seen:
            seen.add(p.name)
            res.append(p)
    return res


def main():
    case = Path(sys.argv[1] if len(sys.argv) > 1 else ST / "cases" / "twophase" / "mesh4_s071_2p").resolve()
    info = json.loads((case / "case.json").read_text())
    tds = times(case)
    ref = next(p for p in tds[::-1] if (p / "Cx").exists() and (p / "V").exists())
    x, y, z = (read_internal(ref / f"C{c}") for c in "xyz")
    V = read_internal(ref / "V")
    r, th = np.hypot(x, y), np.degrees(np.arctan2(y, x)) % 360
    sc = np.array(info["sparger_centre"])
    r_s, th_s, z_s = float(np.hypot(*sc[:2])), float(np.degrees(np.arctan2(sc[1], sc[0])) % 360), float(sc[2])
    N = info["rpm"] / 60
    D = info["D"]
    Fl = info["Q_m3s"] / (N * D ** 3)
    omega = info["omega"]
    hub = (r < 0.010) & (z > 0.018) & (z < 0.032)
    rows = []
    for td in tds:
        al = read_internal(td / "alpha.air")
        g = al * V
        hi = al > TRAP
        row = dict(t=float(td.name), n_cells=int(hi.sum()), gas_pocket_mm3=float(g[hi].sum() * 1e9), gas_total_mm3=float(g.sum() * 1e9),
                   share_pct=float(100 * g[hi].sum() / g.sum()), alpha_max=float(al.max()),
                   hub_gas_mm3=float(g[hub].sum() * 1e9), hub_alpha_max=float(al[hub].max()))
        if hi.any():
            w = g[hi]
            cx, cy, cz = (float(np.sum(a[hi] * w) / w.sum()) for a in (x, y, z))
            row.update(r_mm=np.hypot(cx, cy) * 1e3, z_mm=cz * 1e3, theta_deg=float(np.degrees(np.arctan2(cy, cx)) % 360))
            dth = ((th - th_s + 180) % 360) - 180
            col = (np.abs(r - r_s) < 0.003) & (np.abs(dth) < 45) & (z >= z_s) & (z <= cz)
            edges = np.arange(z_s, cz + 2e-3, 2e-3)
            idx = np.clip(np.digitize(z[col], edges) - 1, 0, len(edges) - 2)
            Vb = np.bincount(idx, weights=V[col], minlength=len(edges) - 1)
            ab = np.bincount(idx, weights=g[col], minlength=len(edges) - 1) / np.maximum(Vb, 1e-30)
            row["column"] = [dict(z_lo_mm=edges[i] * 1e3, alpha_mean=float(ab[i])) for i in range(len(edges) - 1)]
            # liquid velocity and pressure in the pocket vs a 2 mm shell around it
            if (td / "U.water").exists() and (td / "p_rgh").exists():
                U = vec(td / "U.water")
                er = np.c_[x, y, np.zeros_like(x)] / np.maximum(r, 1e-12)[:, None]
                et = np.c_[-y, x, np.zeros_like(x)] / np.maximum(r, 1e-12)[:, None]
                ur, ut, uz = np.sum(U * er, 1), np.sum(U * et, 1), U[:, 2]
                p = read_internal(td / "p_rgh")
                zb = np.round(z / 1e-3).astype(int)
                pm = {k: float(np.mean(p[zb == k])) for k in np.unique(zb[hi])}
                dp = np.array([p[i] - pm[zb[i]] for i in np.nonzero(hi)[0]])
                from scipy.spatial import cKDTree
                dist, _ = cKDTree(np.c_[x[hi], y[hi], z[hi]]).query(np.c_[x, y, z], distance_upper_bound=3e-3)
                shell = (~hi) & (dist < 2e-3)
                row.update(uz_pocket=float(np.average(uz[hi], weights=V[hi])), ur_pocket=float(np.average(ur[hi], weights=V[hi])),
                           ut_pocket=float(np.average(ut[hi], weights=V[hi])), umag_pocket=float(np.average(np.linalg.norm(U[hi], axis=1), weights=V[hi])),
                           uz_shell=float(np.average(uz[shell], weights=V[shell])) if shell.any() else None,
                           ut_shell=float(np.average(ut[shell], weights=V[shell])) if shell.any() else None,
                           dp_pocket_Pa=float(np.average(dp, weights=V[hi])),
                           ut_rigid_body=float(omega * row["r_mm"] * 1e-3))
        rows.append(row)
    out = dict(case=str(case.relative_to(REPO)), generated=datetime.now().isoformat(timespec="minutes"), Fl_g=Fl, rpm=info["rpm"], D=D,
               Q_mL_min=info["Q_mL_min"], sparger=dict(r_mm=r_s * 1e3, theta_deg=th_s, z_mm=z_s * 1e3), u_slip=U_SLIP, rows=rows)
    (ST / "results" / "f300_pocket_diagnosis.json").write_text(json.dumps(out, indent=1, default=float))
    f = lambda v, s="{:.3g}": "-" if v is None else s.format(v)  # noqa: E731
    L = ["# F 300 rpm: gas pocket at the lower impeller (diagnosis)", "",
         f"Generated {out['generated']} by `scripts/pocket_diag.py` from the written fields of `{out['case']}` (two-phase, mesh 0.71, "
         f"segment, probe, 200 mL, 300 rpm, 10 mL/min, d_b 3 mm). Pocket = cells with α > {TRAP}. Model results only.", "",
         f"**Gas flow number** Fl_g = Q_g / (N D³) = {Fl:.2e} (Q {info['Q_mL_min']} mL/min, N {N:.0f} s⁻¹, D {D * 1e3:.1f} mm). "
         "This is far below the gas flow numbers at which pitched-blade impellers form large gas cavities (user's assessment; "
         "no literature threshold is computed here), so a pocket holding several % of the gas is suspect.", "",
         f"Sparger outlet: r {r_s * 1e3:.1f} mm, azimuth {th_s:.0f}°, z {z_s * 1e3:.1f} mm.", "",
         "## Pocket over time", "",
         "| t (s) | cells α > 0.3 | pocket gas (mm³) | share of gas | α max | centroid r / z (mm) | azimuth (°) | hub region gas (mm³) / α max |",
         "|---|---|---|---|---|---|---|---|"]
    for w in rows:
        L.append(f"| {w['t']:.2f} | {w['n_cells']} | {w['gas_pocket_mm3']:.2f} | {w['share_pct']:.1f} % | {w['alpha_max']:.2f} | "
                 f"{f(w.get('r_mm'), '{:.1f}')} / {f(w.get('z_mm'), '{:.1f}')} | {f(w.get('theta_deg'), '{:.0f}')} | {w['hub_gas_mm3']:.2f} / {w['hub_alpha_max']:.2f} |")
    L += ["", "## Is it fed straight from the outlet?", "",
          "Mean α in 2 mm bins of a vertical column above the outlet (r ± 3 mm of the outlet radius, azimuth ± 45° of the outlet's), "
          "from the outlet up to the pocket centroid:", ""]
    for w in rows:
        if w.get("column"):
            L.append(f"- t = {w['t']:.2f} s (pocket azimuth {w['theta_deg'] - th_s:+.0f}° from the outlet): " +
                     ", ".join(f"z {c['z_lo_mm']:.0f} mm {c['alpha_mean']:.1e}" for c in w["column"]))
    L += ["", "## Liquid velocity and pressure at the pocket", "",
          "| t (s) | u_z pocket / shell (m/s) | u_θ pocket / shell (m/s) | ωr at the centroid (m/s) | u_r pocket | |U| pocket | p_rgh − mean at the same height (Pa) |",
          "|---|---|---|---|---|---|---|"]
    for w in rows:
        if "uz_pocket" in w:
            L.append(f"| {w['t']:.2f} | {w['uz_pocket']:+.3f} / {f(w.get('uz_shell'), '{:+.3f}')} | {w['ut_pocket']:+.3f} / {f(w.get('ut_shell'), '{:+.3f}')} | "
                     f"{w['ut_rigid_body']:.3f} | {w['ur_pocket']:+.3f} | {w['umag_pocket']:.3f} | {w['dp_pocket_Pa']:+.1f} |")
    L += ["", f"Bubble slip velocity (3 mm, terminal): {U_SLIP} m/s. A downward liquid velocity close to it holds bubbles in place "
          "(they rise at u_z + u_slip ≈ 0); a local pressure minimum (negative p_rgh deviation) collects gas, as in a vortex "
          "cavity behind a blade.", "",
          "Reading guide: pocket directly above the outlet with a continuous α column → fed by the plume; strong downflow "
          "(u_z ≈ −u_slip) → held by the liquid; strong low pressure → held by a vortex. These numbers are the model's; the "
          "question is whether the model's pocket is physical at Fl_g ~ 2e-3 or a numerical accumulation (see "
          "results/d_crash_diagnosis.md for D; F's crash note in STATUS.md)."]
    (ST / "results" / "f300_pocket_diagnosis.md").write_text("\n".join(L) + "\n")
    print("results/f300_pocket_diagnosis.md")


if __name__ == "__main__":
    main()
