#!/usr/bin/env python3
"""rung4c_vs_rung3t.py: gas-off control (cases/rung4c_gasOff: reactingTwoPhaseEulerFoam, mixtureKEpsilon, no gas)
against rung 3t staircase (cases/rung3t_staircase: pimpleFoam, single phase, k-epsilon), 0-2.8 s, both MRF with the
same staircase zones, the same rung 3 L1 cells, 300 rpm, started from the same rung 3 L1 steady solution.
(User request 2026-11-22.)

Per revolution (0.2 s at 300 rpm):
  torque     N_p per impeller (pressure + viscous) from impeller*Forces/*/moment.dat; gas-off with rho 1027.11
             (rung4_torque_turb.moment_series: start-up steps removed, p_rgh-based object before the water-reference
             one exists), rung 3t with rhoInf 1000 (as rung3t_report.py)
  nu_t, k    tankAverage monitor volume means (gas-off: nut.water, k.water, recorded from the restart at 0.0506 s;
             rung 3t: nut, k); t = 0 is the shared rung 3 L1 start (rung3t_report.md)
  merging    stream-function M and disc index M_disc from scripts/post/flowmon.py on the 0.1 s saved fields
             (results/figures/flowmon/rung3t_staircase.csv, rung4c_gasOff.csv), mean of the saved times in the bin
Writes a Markdown section between markers into results/rung4c_control.md (re-run after rung4_torque_turb.py, which
rewrites that file) and prints it.
Attribution test (thresholds chosen for this comparison, not project acceptance thresholds):
  "torque rise"   total N_p of the last revolution (2.6-2.8 s) over the second revolution (0.2-0.4 s) > 1.05
  "nu_t growth"   volume-mean nu_t at 2.6-2.8 s over the rung 3 L1 start > 1.5
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rung4_torque_turb as r4  # noqa: E402
from foamio import column, read_dat_named  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
G = REPO / "cases" / "rung4c_gasOff"
S = REPO / "cases" / "rung3t_staircase"
MD = REPO / "results" / "rung4c_control.md"
FM = REPO / "results" / "figures" / "flowmon"
N, D, RHO3T = 5.0, 0.026, 1000.0
NUT0, K0 = 3.9103e-05, 2.9519e-03            # rung 3 L1 iteration 3000, volume means (rung3t_report.md)
W, TMAX = 0.2, 2.8
EDGES = np.round(np.arange(0, TMAX + 1e-9, W), 6)
START, END = "<!-- rung3t-staircase comparison: start (scripts/post/rung4c_vs_rung3t.py) -->", \
    "<!-- rung3t-staircase comparison: end -->"


def binmean(t, y, a, b):
    s = (t >= a) & (t < b)
    return float(y[s].mean()) if s.sum() >= 3 and t[s].max() - t[s].min() > 0.5 * (b - a) else None


def np_gasoff():
    out, flag = {}, {}
    for imp in r4.IMPS:
        t, p, v, f = r4.moment_series(G, imp)
        out[imp] = [binmean(t, r4.np_of(p + v, r4.RHO_W, N), a, b) for a, b in zip(EDGES[:-1], EDGES[1:])]
        flag[imp] = [bool(binmean(t, f.astype(float), a, b) or 0) for a, b in zip(EDGES[:-1], EDGES[1:])]
    return out, flag


def np_3t():
    out = {}
    for imp in r4.IMPS:
        nm, d = read_dat_named(S, f"impeller{imp}Forces", "moment.dat")
        t = d[:, 0]
        m = d[:, column(nm, "total_z")]
        y = 2 * math.pi * N * np.abs(m) / (RHO3T * N**3 * D**5)
        out[imp] = [binmean(t, y, a, b) for a, b in zip(EDGES[:-1], EDGES[1:])]
    return out


def turb_gasoff():
    ts = r4.tank_series(G)
    return {f: [binmean(*ts[f + ".water"], a, b) if f + ".water" in ts else None for a, b in zip(EDGES[:-1], EDGES[1:])]
            for f in ("nut", "k")}


def turb_3t():
    nm, d = read_dat_named(S, "tankAverage", "volFieldValue.dat")
    return {f: [binmean(d[:, 0], d[:, column(nm, f"volAverage({f})")], a, b) for a, b in zip(EDGES[:-1], EDGES[1:])]
            for f in ("nut", "k")}


def merging(name):
    rows = [r for r in csv.DictReader(open(FM / f"{name}.csv")) if r["src"] == "fields"]
    t = np.array([float(r["t"]) for r in rows])
    out = {}
    for k in ("M", "M_disc"):
        y = np.array([float(r[k]) for r in rows])
        out[k] = [float(y[(t >= a - 1e-6) & (t < b - 1e-6)].mean()) if ((t >= a - 1e-6) & (t < b - 1e-6)).any() else None
                  for a, b in zip(EDGES[:-1], EDGES[1:])]
    out["t0"] = {k: float([float(r[k]) for r in rows][0]) for k in ("M", "M_disc")}
    return out


def f(x, fmt="{:.4f}"):
    return fmt.format(x) if x is not None else "–"


def ratio(a, b, fmt="{:.3f}"):
    return fmt.format(a / b) if a is not None and b else "–"


def main():
    ng, flag = np_gasoff()
    ns = np_3t()
    tg, ts = turb_gasoff(), turb_3t()
    mg, ms = merging("rung4c_gasOff"), merging("rung3t_staircase")
    L = [START, "", "## Gas-off control vs rung 3t staircase (single phase, same staircase zones), 0-2.8 s", "",
         "Added 2026-11-22 (user request). Both runs: MRF with the same staircase rotor zones, the rung 3 L1 cells "
         "(169,576; identical topology, about 2,400 snapped points near the blades differ by up to 0.13 mm between the two "
         "mesh files), 300 rpm, nu = 1.0e-6 m^2/s, started from the same rung 3 L1 steady solution. What differs is the "
         "solver set-up: rung 3t is pimpleFoam (incompressible single phase, standard k-epsilon, linearUpwind for U, "
         "symmetryPlane top, maxCo 1); the gas-off control is reactingTwoPhaseEulerFoam with no gas (mixtureKEpsilon, "
         "limitedLinearV for U, slip degassing top, gravity and p_rgh, rho 1027.11, maxCo 0.5).", "",
         "Bins: one revolution (0.2 s). Sources: `cases/rung3t_staircase/postProcessing/` and `cases/rung4c_gasOff/postProcessing/` "
         "(impeller*Forces moment.dat, tankAverage); merging indices from `scripts/post/flowmon.py` on the 0.1 s saved fields "
         "(`results/figures/flowmon/rung3t_staircase.csv`, `rung4c_gasOff.csv`). Script: `scripts/post/rung4c_vs_rung3t.py`.", ""]

    L += ["### Torque per impeller (N_p, pressure + viscous)", "",
          "| t (s) | 3t lower | gas-off lower | gas-off / 3t | 3t upper | gas-off upper | gas-off / 3t | 3t total | gas-off total | gas-off / 3t |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    tot_s, tot_g = [], []
    for i, (a, b) in enumerate(zip(EDGES[:-1], EDGES[1:])):
        sl, su, gl, gu = ns["Lower"][i], ns["Upper"][i], ng["Lower"][i], ng["Upper"][i]
        st = sl + su if sl is not None and su is not None else None
        gt = gl + gu if gl is not None and gu is not None else None
        tot_s.append(st)
        tot_g.append(gt)
        mark = " (p_rgh)" if flag["Lower"][i] or flag["Upper"][i] else ""
        L.append(f"| {a:.1f}-{b:.1f}{mark} | {f(sl)} | {f(gl)} | {ratio(gl, sl)} | {f(su)} | {f(gu)} | {ratio(gu, su)} | "
                 f"{f(st)} | {f(gt)} | {ratio(gt, st)} |")
    L += ["", "The gas-off torque comes from the water-reference force object over the whole run (the \"(p_rgh)\" label in the "
          "tables above applies to the gassed run before 0.33 s only).", ""]

    L += ["### Turbulence: volume-mean nu_t and k", "",
          "| t (s) | 3t nu_t (m^2/s) | / start | gas-off nu_t.water | / start | gas-off / 3t | 3t k (m^2/s^2) | / start | gas-off k.water | / start | gas-off / 3t |",
          "|---|---|---|---|---|---|---|---|---|---|---|",
          f"| 0 (rung 3 L1 start) | {NUT0:.4e} | 1.000 | {NUT0:.4e} | 1.000 | 1.000 | {K0:.4e} | 1.000 | {K0:.4e} | 1.000 | 1.000 |"]
    for i, (a, b) in enumerate(zip(EDGES[:-1], EDGES[1:])):
        sn, gn, sk, gk = ts["nut"][i], tg["nut"][i], ts["k"][i], tg["k"][i]
        L.append(f"| {a:.1f}-{b:.1f} | {f(sn, '{:.4e}')} | {ratio(sn, NUT0)} | {f(gn, '{:.4e}')} | {ratio(gn, NUT0)} | {ratio(gn, sn)} | "
                 f"{f(sk, '{:.4e}')} | {ratio(sk, K0)} | {f(gk, '{:.4e}')} | {ratio(gk, K0)} | {ratio(gk, sk)} |")
    L += ["", "The gas-off nu_t.water and k.water monitor starts at the restart (0.0506 s); its first revolution covers "
          "0.05-0.2 s only.", ""]

    L += ["### Merging index (stream-function M; disc index M_disc)", "",
          "Reading of M: >= 0.8 merged, <= 0.3 separate (results/flowpattern_report.md). M_disc reads 0.03-0.14 lower than M.", "",
          "| t (s) | 3t M | gas-off M | 3t M_disc | gas-off M_disc |", "|---|---|---|---|---|",
          f"| 0 (start) | {ms['t0']['M']:.3f} | {mg['t0']['M']:.3f} | {ms['t0']['M_disc']:.3f} | {mg['t0']['M_disc']:.3f} |"]
    for i, (a, b) in enumerate(zip(EDGES[:-1], EDGES[1:])):
        L.append(f"| {a:.1f}-{b:.1f} | {f(ms['M'][i], '{:.3f}')} | {f(mg['M'][i], '{:.3f}')} | "
                 f"{f(ms['M_disc'][i], '{:.3f}')} | {f(mg['M_disc'][i], '{:.3f}')} |")
    L.append("")

    # attribution
    rs = tot_s[-1] / tot_s[1]
    rg = tot_g[-1] / tot_g[1]
    nus, nug = ts["nut"][-1] / NUT0, tg["nut"][-1] / NUT0
    rise_s, rise_g, grow_s, grow_g = rs > 1.05, rg > 1.05, nus > 1.5, nug > 1.5
    L += ["### Attribution", "",
          "Test (thresholds set for this comparison): a run shows the torque rise if its total N_p in the last revolution "
          "(2.6-2.8 s) exceeds that of the second revolution (0.2-0.4 s) by more than 5 %, and the nu_t growth if its volume-mean "
          "nu_t at 2.6-2.8 s exceeds the shared start by more than 1.5x.", "",
          "| run | total N_p 0.2-0.4 s | total N_p 2.6-2.8 s | change | torque rise? | nu_t 2.6-2.8 s / start | nu_t growth? | M at 2.6-2.8 s |",
          "|---|---|---|---|---|---|---|---|",
          f"| rung 3t staircase | {tot_s[1]:.4f} | {tot_s[-1]:.4f} | {(rs - 1) * 100:+.1f} % | {'yes' if rise_s else 'no'} | {nus:.2f} | "
          f"{'yes' if grow_s else 'no'} | {ms['M'][-1]:.3f} |",
          f"| gas-off control | {tot_g[1]:.4f} | {tot_g[-1]:.4f} | {(rg - 1) * 100:+.1f} % | {'yes' if rise_g else 'no'} | {nug:.2f} | "
          f"{'yes' if grow_g else 'no'} | {mg['M'][-1]:.3f} |", ""]
    if not rise_s and not grow_s and rise_g and grow_g:
        L += ["**Attribution: the two-phase solver set-up, not the staircase zones.** With the same staircase zones, cells, "
              "speed and starting solution, single-phase pimpleFoam (rung 3t) shows neither the torque rise nor the nu_t growth, "
              "while reactingTwoPhaseEulerFoam with the gas switched off shows both. Since the gas-off control and gassed rung 4 "
              "agree to within 1.5 % in torque per impeller from 0.4 s on (table above; before 0.4 s the gassed record is p_rgh-based), the rise in rung 4 comes from the two-phase solver set-up "
              "(mixtureKEpsilon, the schemes, or the solver's treatment of the liquid phase), not from the gas and not from the "
              "staircase zones. These runs do not separate those three candidates from each other. The staircase zones still "
              "account for rung 3t's offset (+4.5 % N_p, +11 % nu_t against the steady solution, flat after 2 s; "
              "results/rung3t_report.md), which is small next to the two-phase rise. PROVISIONAL: no measured data involved."]
    else:
        L += [f"**Attribution not as hypothesised:** rung 3t staircase torque rise {rise_s}, nu_t growth {grow_s}; gas-off "
              f"torque rise {rise_g}, nu_t growth {grow_g}. The staircase zones cannot be excluded on this test."]
    L += ["", "**Rung 3t staircase, full 6 s:** already reported in `results/rung3t_report.md` and `results/flowpattern_report.md` "
          "(2026-11-20): total N_p 1.6125 at 4-6 s (+4.5 % against its steady start, reached in revolution 1 and flat from 2 s; "
          "4-5 to 5-6 s change 0.00 %), nu_t +11.1 % (flat from 2 s), stream-function M 0.965 -> 0.925 by 2.8 s then flat "
          "(stays merged), M_disc 0.787 (fields) / 0.788 (monitors).", "", END]
    sec = "\n".join(L)
    txt = MD.read_text()
    if START in txt:
        txt = txt[:txt.index(START)] + sec + txt[txt.index(END) + len(END):]
    else:
        anchor = "**Rung 3 L1 (ungassed"
        i = txt.index(anchor)
        txt = txt[:i] + sec + "\n\n" + txt[i:]
    MD.write_text(txt)
    print(sec)


if __name__ == "__main__":
    main()
