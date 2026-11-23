#!/usr/bin/env python3
"""Tabulate the per-surface F_z split written by system/postImpellerSplit (coded function object, run with
`reactingTwoPhaseEulerFoam -postProcess -dict system/postImpellerSplit`), and check that the p_rgh sum over all
surfaces reproduces the run's own monitor (postProcessing/impeller*Forces/*/force.dat) at the same times.

Usage:  python3 scripts/post/rung4_fz_split.py [CASE] [--md OUT.md]
"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402

from rung4_morning import D_IMP, RUNG3, column, dat, mrf_rpm  # noqa: E402


DENSITY_NOTE = """
### Water density, viscosity and the N_p normalisation (checked 2026-11-20)

**(1) Where 1027.11 kg/m^3 comes from.** `cases/rung4_ambrBlades2p/constant/thermophysicalProperties.water`:
`heRhoThermo`, `pureMixture`, `transport const` (mu = 1.027e-3 Pa s, Pr 2.289), `thermo eConst`,
`equationOfState perfectFluid` with rho0 = 1027 kg/m^3 and R = 3000 J/(kg K), at T = 310 K (`T.water`, uniform).
v2606 `perfectFluid` gives rho = rho0 + p/(R T) (`perfectFluidI.H`). At p ~ 1e5 Pa that is 1027 + 1e5/(3000 x 310)
= 1027.1075; the hydrostatic range in the tank (~650 Pa) changes it by < 0.001 kg/m^3. The volume mean of
`thermo:rho.water` is 1027.11 at every saved time (`log.postImpellerSplit`, RHOW lines). This set-up comes from the
reference case (rho0 1027, 37 C). It is not pure water at 37 C (~993 kg/m^3).

**Viscosity vs rung 3.** Rung 4: nu = mu / rho = 1.027e-3 / 1027.11 = 0.99989e-6 m^2/s. Rung 3 (L1, L2):
`transportProperties` nu = 1e-6 m^2/s. Same kinematic viscosity to 0.011 %, so Re = N D^2 / nu = 3,380 in both.
Dynamic viscosity is not comparable directly (rung 3 is kinematic), but only nu enters the single-phase flow, and the
rung 4 viscous force uses mu = 1.027e-3 = rho_w nu, consistent with it.

**(2) Each case's own density in the normalisation: yes, so the density difference cancels.**
- Rung 3: simpleFoam pressure is kinematic. The `forces` objects scale by rhoInf = 1000 (`system/controlDict`),
  and `np_from_torque.py` normalises with --rho 1000 (its default, used for the ladder rows). So
  N_p = 2 pi N |M_kin| / (N^3 D^5), independent of any density.
- Rung 4: torque is in real N m for water of 1027.11 kg/m^3 and is normalised with that same rho_w (this table:
  the RHOW value of each time; `rung4_morning.py` and the watchdog: RHO_W = 1027.11).

So N_p,gassed / N_p,ungassed compares like with like, and the ratios above need **no correction**. For scale:
normalising rung 4 with 1000 instead of 1027.11 would inflate every ratio by 2.7 % (e.g. total at 0.327 s:
1.059 -> 1.087). Before 2026-11-20 the morning script used rho_w = 1027.0 (0.011 % off); no ratio was reported with it.
"""

GROUPS = ["hub bottom end", "hub top end", "hub side", "blades (both faces)"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case", nargs="?", default=str(Path(__file__).resolve().parents[2] / "cases" / "rung4_ambrBlades2p"))
    ap.add_argument("--md")
    a = ap.parse_args()
    case = Path(a.case)
    txt = (case / "log.postImpellerSplit").read_text()
    split, gas = {}, {}
    for m in re.finditer(r"^SPLIT (\S+) (\S+) (\d) (\S+) (\S+) (\S+) (\S+)$", txt, re.M):
        t, imp, k = float(m.group(1)), m.group(2), int(m.group(3))
        split[(t, imp, k)] = tuple(float(m.group(i)) for i in range(4, 8))   # Fz_rgh, Fz_wat, Fz_vis, alphaMax
    mom = {}
    for m in re.finditer(r"^MOMENT (\S+) (\S+) (\d) (\S+) (\S+) (\S+)$", txt, re.M):
        mom[(float(m.group(1)), m.group(2), int(m.group(3)))] = tuple(float(m.group(i)) for i in range(4, 7))
    rhow = {float(m.group(1)): float(m.group(2)) for m in re.finditer(r"^RHOW (\S+) (\S+)$", txt, re.M)}
    for m in re.finditer(r"^GAS (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)$", txt, re.M):
        gas[(float(m.group(1)), m.group(2))] = tuple(float(m.group(i)) for i in range(3, 8))
    times = sorted({k[0] for k in split})
    out = []
    for imp in ("impellerLower", "impellerUpper"):
        nf, f = dat(case, imp + "Forces_prgh", "force.dat")   # p_rgh-based record 0-0.327 s
        out.append(f"\n### {imp}\n")
        out.append("F_z in N (force of the fluid on the surface; > 0 = up, i.e. the surface pushes liquid down). "
                   "p_rgh: pressure part with the solver's p_rgh (mixture-density hydrostatics removed); "
                   "water ref: p - rho_w (g.x) (pure-water hydrostatics removed). Viscous part is the same for both.\n")
        out.append("| t (s) | surface | pressure, p_rgh | pressure, water ref | viscous | total, p_rgh | total, water ref | max alpha.air on surface |")
        out.append("|---|---|---|---|---|---|---|---|")
        for t in times:
            sr = sw = 0.0
            for k, g in enumerate(GROUPS):
                r, w, v, am = split[(t, imp, k)]
                sr += r + v
                sw += w + v
                out.append(f"| {t:g} | {g} | {r:+.3e} | {w:+.3e} | {v:+.3e} | {r + v:+.3e} | {w + v:+.3e} | {am:.3f} |")
            i = np.argmin(np.abs(f[:, 0] - t))
            mon = f[i, column(nf, "total_z")]
            out.append(f"| {t:g} | **sum** | | | | **{sr:+.3e}** | **{sw:+.3e}** | p_rgh monitor {mon:+.3e} at t = {f[i, 0]:.4f} |")
        out.append("\nGas under the hub (cell centres r <= 2.5 mm):\n")
        out.append("| t (s) | hub z range (mm) | max alpha.air, 0-1 mm below | gas volume 0-2 mm below (m^3) | mean alpha there |")
        out.append("|---|---|---|---|---|")
        for t in times:
            z0, z1, amax, vg, vc = gas[(t, imp)]
            out.append(f"| {t:g} | {z0 * 1e3:.2f}-{z1 * 1e3:.2f} | {amax:.3f} | {vg:.3e} | {vg / vc:.3f} |")
    if mom:
        N = mrf_rpm(case) / 60
        out.append("\n### Torque, recomputed with the pure-water reference\n")
        out.append("M_z in N m, summed over hub and blades (pressure + viscous). N_p = 2 pi N |M_z| / (rho_w N^3 D^5), "
                   "with rho_w = the case's volume-mean water density (thermo:rho.water). Ungassed: rung 3 L1 (same mesh), "
                   "N_p lower 0.8008, upper 0.7422 (results/ladder.csv).\n")
        out.append("| t (s) | impeller | M_z, p_rgh | M_z, water ref | change from p_rgh | N_p, water ref | gassed / ungassed N_p |")
        out.append("|---|---|---|---|---|---|---|")
        for t in times:
            tot = 0.0
            for imp in ("impellerLower", "impellerUpper"):
                r = sum(mom[(t, imp, k)][0] + mom[(t, imp, k)][2] for k in range(4))
                w = sum(mom[(t, imp, k)][1] + mom[(t, imp, k)][2] for k in range(4))
                npw = 2 * math.pi * N * abs(w) / (rhow[t] * N**3 * D_IMP**5)
                ref = RUNG3["Np_" + imp]
                tot += npw
                out.append(f"| {t:g} | {imp[8:].lower()} | {r:+.4e} | {w:+.4e} | {(w / r - 1) * 100:+.2f} % | "
                           f"{npw:.4f} | {npw / ref:.3f} |")
            out.append(f"| {t:g} | **total** | | | | **{tot:.4f}** | **{tot / RUNG3['Np_total']:.3f}** |")
    out.append(DENSITY_NOTE)
    s = "\n".join(out) + "\n"
    print(s)
    if a.md:
        Path(a.md).write_text(s)


if __name__ == "__main__":
    main()
