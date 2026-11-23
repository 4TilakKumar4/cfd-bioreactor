#!/usr/bin/env python3
"""Rung 3t report: transient single-phase MRF (pimpleFoam, standard k-epsilon) from the converged steady solutions,
on the staircase zones (rung 3 L1 mesh) and the cylindrical zones (rung 3e mesh). Does either drift the way rung 4
did (gassed rung 4 by 2.77 s: nu_t 3.4x rung 3 L1, total torque +34 %)?

Sources
  transient torque      cases/rung3t_*/postProcessing/impeller*Forces/0/moment.dat (stock forces, rhoInf 1000)
  transient means       cases/rung3t_*/postProcessing/tankAverage/0/volFieldValue.dat (volAverage nut, k, epsilon)
  steady start values   N_p: the steady case's moment.dat, last 20 % of iterations (as np_from_torque.py);
                        nut, k, epsilon: the 0.orig fields (= the steady solution) volume-weighted with a V of the
                        same cells (rung 4 0/V for the L1 mesh, rung 3e 3000/V for the rung 3e mesh)
  rung 4                cases/rung4_ambrBlades2p (gassed): binned torque (scripts/post/rung4_torque_turb.py) and
                        saved-field nut means; vs rung 3 L1 (its starting solution)

Runs extended 2026-11-20 from 2.8 s to 6 s (30 revolutions) to cover the window in which the rung 3f AMI torque
rose (about 2-5.2 s). Table: one row per revolution (0.2 s) over the whole record, with M_z as in the rung 3f caveat.

Drift test, stated in the report: a case DRIFTS if, over the last 2 s (4-6 s), total N_p differs from the steady
value by more than 5 % or volume-mean nut by more than 10 %, or total N_p still changes by more than 1 % between
4-5 s and 5-6 s.

Usage:  python3 scripts/post/rung3t_report.py [--md results/rung3t_report.md] [--bin 0.2] [--tend 6.0]
"""
import argparse
import math
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foamio import REPO, column, read_dat_named, read_internal  # noqa: E402
import rung4_torque_turb as r4  # noqa: E402

D, RHO, N = 0.026, 1000.0, 5.0
CASES = {
    "rung3t_staircase": dict(label="staircase zones (rung 3 L1 mesh)", steady=REPO / "cases/rung3_ambrBlades1p/meshStudy/L1",
                             V=REPO / "cases/rung4_ambrBlades2p/0/V"),
    "rung3t_cylindrical": dict(label="cylindrical zones (rung 3e mesh)", steady=REPO / "cases/rung3e_conformingMRF",
                               V=REPO / "cases/rung3e_conformingMRF/3000/V"),
}
IMPS = ("impellerLowerForces", "impellerUpperForces")


def np_of(m, rho=RHO):
    return 2 * math.pi * N * abs(m) / (rho * N**3 * D**5)


def steady_np(case):
    out = {}
    for fo in IMPS:
        nm, d = read_dat_named(case, fo, "moment.dat")
        mz = d[:, column(nm, "total_z")]
        out[fo] = np_of(mz[int(0.8 * len(mz)):].mean())
    return out


def steady_fields(case_dir, V):
    Vol = read_internal(V)
    return {f: float(np.sum(read_internal(case_dir / "0.orig" / f) * Vol) / Vol.sum()) for f in ("nut", "k", "epsilon")}


def binmean(t, y, a, b):
    s = (t >= a) & (t < b)
    return y[s].mean() if s.sum() >= 3 else None


def wall_info(case):
    logs = sorted(case.glob("log.pimpleFoam*"))
    txt = "\n".join(p.read_text(errors="replace") for p in logs)
    clock_per_log = [re.findall(r"^ExecutionTime = \S+ s\s+ClockTime = (\S+) s", p.read_text(errors="replace"), re.M)
                     for p in logs]
    clock = [str(sum(float(c[-1]) for c in clock_per_log if c))] if any(clock_per_log) else []  # restarts: sum
    dts = [float(x) for x in re.findall(r"^deltaT = (\S+)", txt, re.M)]
    co = [float(x) for x in re.findall(r"^Courant Number mean: \S+ max: (\S+)", txt, re.M)]
    ts = [float(x) for x in re.findall(r"^Time = (\S+)", txt, re.M)]
    maxco = re.search(r"^maxCo\s+(\S+);", (case / "system" / "controlDict").read_text(), re.M).group(1)
    return dict(clock=float(clock[-1]) if clock else None, steps=len(ts), t_end=max(ts) if ts else 0,
                dt_med=float(np.median(dts)) if dts else None, dt_min=min(dts) if dts else None,
                co_max=max(co[10:]) if len(co) > 10 else None, co_med=float(np.median(co[10:])) if len(co) > 10 else None,
                maxCo=maxco)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--md", default=str(REPO / "results" / "rung3t_report.md"))
    ap.add_argument("--bin", type=float, default=0.2)
    ap.add_argument("--tend", type=float, default=6.0)
    ap.add_argument("--figdir", default=str(REPO / "results" / "figures" / "rung3t"))
    a = ap.parse_args()
    fig = Path(a.figdir)
    fig.mkdir(parents=True, exist_ok=True)
    edges = np.round(np.arange(0, a.tend + 1e-9, a.bin), 6)

    # rung 4 reference (gassed, vs rung 3 L1)
    g4 = REPO / "cases" / "rung4_ambrBlades2p"
    bt4 = r4.binned_torque(g4, N, a.bin)
    r3L1 = steady_np(CASES["rung3t_staircase"]["steady"])
    r4tot = {}
    for (lo, up) in zip(bt4["Lower"], bt4["Upper"]):
        r4tot[round(lo[0], 6)] = (lo[2] + lo[3] + up[2] + up[3]) / sum(r3L1.values())
    Vl1 = read_internal(CASES["rung3t_staircase"]["V"])
    r4nut = {}
    for t, src in r4.saved_times(g4).items():
        r4nut[t] = r4.field_mean(g4, t, src, "nut.water", Vl1) / steady_fields(REPO / "cases/rung3t_staircase", CASES["rung3t_staircase"]["V"])["nut"]

    o = ["# Rung 3t: transient single-phase MRF, staircase vs cylindrical zones (PROVISIONAL)\n",
         "Generated by `scripts/post/rung3t_report.py`. pimpleFoam, standard k-epsilon, MRF at 300 rpm, adjustable "
         "time step (maxCo in the table), started from the converged steady solutions. Nothing here is validated.\n",
         "**Drift test:** a case drifts if, over the last 2 s (4-6 s), total N_p differs from its steady value "
         "by > 5 % or volume-mean nut by > 10 %, or total N_p still changes by > 1 % between 4-5 s and 5-6 s. "
         "(Runs extended from 2.8 s to 6 s on 2026-11-20 to cover the 2-5.2 s window where the rung 3f AMI torque rose.) "
         "For scale, gassed rung 4 by 2.77 s: total torque +34 %, nu_t 3.4x (vs rung 3 L1, its starting solution).\n"]
    series = {}
    verdicts = {}
    for name, c in CASES.items():
        case = REPO / "cases" / name
        st_np, st_f = steady_np(c["steady"]), steady_fields(case, c["V"])
        st_tot = sum(st_np.values())
        mz = {}
        for fo in IMPS:
            nm, d = read_dat_named(case, fo, "moment.dat")
            mz[fo] = (d[:, 0], np.array([np_of(x) for x in d[:, column(nm, "total_z")]]))
        nt, dtank = read_dat_named(case, "tankAverage", "volFieldValue.dat")
        tt = dtank[:, 0]
        fl = {f: dtank[:, column(nt, f"volAverage({f})")] for f in ("nut", "k", "epsilon")}
        w = wall_info(case)
        o.append(f"\n## {name}: {c['label']}\n")
        o.append(f"Steady start ({c['steady'].relative_to(REPO)}, iteration 3000): N_p lower {st_np[IMPS[0]]:.4f}, "
                 f"upper {st_np[IMPS[1]]:.4f}, total {st_tot:.4f}; volume means nut {st_f['nut']:.4e} m^2/s, "
                 f"k {st_f['k']:.4e} m^2/s^2, epsilon {st_f['epsilon']:.4e} m^2/s^3.\n")
        if w["clock"]:
            o.append(f"Run: {w['steps']} steps to t = {w['t_end']:.4f} s, wall {w['clock'] / 3600:.2f} h "
                     f"({w['clock'] / max(w['t_end'], 1e-9):.0f} s per simulated s); maxCo {w['maxCo']}; Delta t median "
                     f"{w['dt_med']:.3e} s (min {w['dt_min']:.3e}); max Courant median {w['co_med']:.2f}, highest "
                     f"{w['co_max']:.2f} [log.pimpleFoam].\n")
        o.append("| rev | t window (s) | M_z lower (1e-5 N m) | M_z upper (1e-5 N m) | N_p lower | / steady | N_p upper | / steady | N_p total | / steady | rung 4 total / rung 3 L1 "
                 "| nut / steady | k / steady | epsilon / steady |")
        o.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        rows = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            nl, nu = (binmean(*mz[fo], lo, hi) for fo in IMPS)
            fv = {f: binmean(tt, fl[f], lo, hi) for f in fl}
            if nl is None or nu is None:
                continue
            tot = nl + nu
            rows.append((lo, hi, nl, nu, tot, fv))
            r4v = r4tot.get(round(lo, 6))
            mzf = RHO * N**3 * D**5 / (2 * math.pi * N) * 1e5
            o.append(f"| {int(round(lo / a.bin)) + 1} | {lo:.1f}-{hi:.1f} | {nl * mzf:.3f} | {nu * mzf:.3f} | {nl:.4f} | {nl / st_np[IMPS[0]]:.3f} | {nu:.4f} | {nu / st_np[IMPS[1]]:.3f} | "
                     f"{tot:.4f} | **{tot / st_tot:.3f}** | {f'{r4v:.3f}' if r4v else ''} | "
                     + " | ".join(f"{fv[f] / st_f[f]:.3f}" if fv[f] else "" for f in ("nut", "k", "epsilon")) + " |")
        # verdict
        def window(a_, b_):
            s = [r for r in rows if r[0] >= a_ - 1e-9 and r[1] <= b_ + 1e-9]
            return (np.mean([r[4] for r in s]), np.mean([r[5]["nut"] for r in s])) if s else (None, None)
        last_np, last_nut = window(4.0, 6.0)
        h1, _ = window(4.0, 5.0)
        h2, _ = window(5.0, 6.0)
        prev_np = h1
        if last_np is None or not rows or rows[-1][1] < a.tend - 1e-6:
            verdicts[name] = f"NOT EVALUABLE (run did not reach {a.tend} s)"
        else:
            d_np = (last_np / st_tot - 1) * 100
            d_nut = (last_nut / st_f["nut"] - 1) * 100
            trend = (h2 / h1 - 1) * 100 if (h1 and h2) else float("nan")
            peak = max(rows, key=lambda r: abs(r[4] / st_tot - 1))
            drift = abs(d_np) > 5 or abs(d_nut) > 10 or abs(trend) > 1
            verdicts[name] = (f"**{'DRIFTS' if drift else 'does not drift'}**: 4-6 s vs steady: total N_p "
                              f"{d_np:+.1f} % (N_p {last_np:.4f}), nut {d_nut:+.1f} %; total N_p 4-5 -> 5-6 s {trend:+.2f} %; "
                              f"largest single-revolution excursion {(peak[4] / st_tot - 1) * 100:+.1f} % (rev {int(round(peak[0] / a.bin)) + 1})")
        o.append(f"\nVerdict: {verdicts[name]}.\n")
        series[name] = dict(t_np=mz, st_np=st_np, st_tot=st_tot, tt=tt, fl=fl, st_f=st_f)

    # rung 4 nut at saved times
    o.append("\n## Rung 4 (gassed) for comparison\n")
    o.append("Total N_p / rung 3 L1 per 0.1 s bin is in the tables above (`rung 4 total / rung 3 L1`; pure-water "
             "pressure reference after 0.327 s, p_rgh before; rho_w 1027.11). Volume-mean nut.water / rung 3 L1 at the "
             "saved times: " + ", ".join(f"{t:.3g} s {v:.2f}x" for t, v in r4nut.items()) + ".\n")
    o.append("\n## Summary\n")
    for name, v in verdicts.items():
        o.append(f"- `{name}` ({CASES[name]['label']}): {v}.")
    o.append("- Rung 4 (gassed, staircase, L1, mixtureKEpsilon, two-phase solver): total torque +34 %, nu_t 3.4x by 2.77 s.\n")

    # figures
    f1, ax = plt.subplots(1, 2, figsize=(11, 4))
    for name, s in series.items():
        t = s["t_np"][IMPS[0]][0]
        k = min(len(s["t_np"][IMPS[0]][1]), len(s["t_np"][IMPS[1]][1]))
        tot = s["t_np"][IMPS[0]][1][:k] + s["t_np"][IMPS[1]][1][:k]
        sm = np.convolve(tot / s["st_tot"], np.ones(51) / 51, mode="same")
        ax[0].plot(t[:k], sm, label=name)
        ax[1].plot(s["tt"], s["fl"]["nut"] / s["st_f"]["nut"], label=name)
    b4 = sorted(r4tot.items())
    ax[0].plot([x + a.bin / 2 for x, _ in b4], [v for _, v in b4], "k--", label="rung 4 gassed (vs rung 3 L1)")
    ax[1].plot(list(r4nut), list(r4nut.values()), "ko", label="rung 4 gassed nut.water (saved fields)")
    ax[0].set(xlabel="t (s)", ylabel="total N_p / steady start", title="torque")
    ax[1].set(xlabel="t (s)", ylabel="volume-mean nu_t / steady start", title="eddy viscosity")
    for x in ax:
        x.grid(alpha=0.3)
        x.legend(fontsize=8)
    f1.tight_layout()
    f1.savefig(fig / "drift.png", dpi=130)
    o.append("![drift](figures/rung3t/drift.png)\n")
    s = "\n".join(o) + "\n"
    print(s)
    Path(a.md).write_text(s)


if __name__ == "__main__":
    main()
