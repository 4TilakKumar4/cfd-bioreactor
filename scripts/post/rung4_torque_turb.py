#!/usr/bin/env python3
"""Rung 4 torque split (pressure / viscous) and turbulence means over time, against ungassed rung 3 L1 and,
when given, the gas-off control (cases/rung4c_gasOff). Light: reads postProcessing and saved fields only.

Sources
  torque      postProcessing/impeller*Forces/<t0>/moment.dat (pure-water pressure reference, pressure_z and
              viscous_z). Where that record does not exist (gassed run before t = 0.326947 s) the p_rgh record
              impeller*Forces_prgh/0 is used; its viscous part is identical, its pressure part is p_rgh-based
              (marked "p_rgh" in the table). First 2 ms after every start skipped (rung4_morning.T_SKIP).
  rung 3 L1   cases/rung3_ambrBlades1p/meshStudy/L1/postProcessing/impeller*Forces/0/moment.dat, last line
              (iteration 3000), N m for rhoInf = 1000.
  fields      volume means of nut.water, k.water, epsilon.water over saved times (root or processor* folders,
              cell volumes from CASE/0/V via cellProcAddressing). Rung 3 L1: nut, k, epsilon at 3000 with the same
              cell volumes (same mesh, cell-for-cell: scripts/map_rung3_fields.py checks owner/neighbour).
              If the case's tankAverage monitor has nut.water / k.water (added 2026-11-20) it is used as well.

N_p = 2 pi N (-M_z) / (rho N^3 D^5), signed so that pressure + viscous = total; rho = 1027.11 (rung 4, both
cases) and 1000 (rung 3, kinematic x rhoInf), i.e. each case with its own density.

Usage: python3 scripts/post/rung4_torque_turb.py [--gassed CASE] [--control CASE] [--bin 0.1] [--md OUT]
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foamio import mrf_rpm, read_internal  # noqa: E402
from rung4_morning import D_IMP, RHO_W, column, dat, keep_mask, start_times  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
R3 = REPO / "cases" / "rung3_ambrBlades1p" / "meshStudy" / "L1"
RHO3 = 1000.0
IMPS = ("Lower", "Upper")


def np_of(m, rho, N):
    return 2 * math.pi * N * (-m) / (rho * N**3 * D_IMP**5)


def moment_series(case, imp):
    """(t, M_pressure, M_viscous, is_prgh) over the whole record, start-up steps removed."""
    out = []
    for fo, prgh in ((f"impeller{imp}Forces", False), (f"impeller{imp}Forces_prgh", True)):
        nm, m = dat(case, fo, "moment.dat")
        if m is None:
            continue
        keep = keep_mask(m[:, 0], start_times(case, fo))
        out.append((m[keep, 0], m[keep, column(nm, "pressure_z")], m[keep, column(nm, "viscous_z")], prgh))
    if not out:
        return None
    t, p, v, f = out[0][0], out[0][1], out[0][2], np.zeros(len(out[0][0]), bool)
    for t2, p2, v2, prgh in out[1:]:                     # fill the gap before the water-ref record
        sel = t2 < (t.min() if len(t) else np.inf)
        t, p, v = np.r_[t2[sel], t], np.r_[p2[sel], p], np.r_[v2[sel], v]
        f = np.r_[np.full(sel.sum(), prgh), f]
    return t, p, v, f


def rung3_moments():
    out = {}
    for imp in IMPS:
        f = R3 / "postProcessing" / f"impeller{imp}Forces" / "0" / "moment.dat"
        last = [float(x) for x in f.read_text().split("\n")[-2].split()]
        out[imp] = (last[6], last[9])                     # pressure_z, viscous_z
    return out


def saved_times(case):
    ts = {}
    for d in list(case.glob("[0-9]*")) + list(case.glob("processor0/[0-9]*")):
        try:
            t = float(d.name)
        except ValueError:
            continue
        if (d / "nut.water").exists():
            ts.setdefault(t, d.parent if d.parent.name == "processor0" else None)
    return dict(sorted(ts.items()))


def tdir(base, t):
    for p in base.glob("[0-9]*"):
        try:
            if p.is_dir() and abs(float(p.name) - t) < 1e-9:
                return p
        except ValueError:
            pass
    raise FileNotFoundError(f"{base}/{t}")


def field_mean(case, t, src, name, V):
    if src is None:                                      # reconstructed
        d = tdir(case, t)
        x = read_internal(d / name)
        return float(np.sum(x * V) / V.sum()) if np.ndim(x) else x
    num = 0.0
    for pd in sorted(case.glob("processor*")):
        d = tdir(pd, t)
        addr = read_internal_label(pd / "constant" / "polyMesh" / "cellProcAddressing")
        x = read_internal(d / name)
        num += float(np.sum(x * V[addr])) if np.ndim(x) else x * V[addr].sum()
    return num / V.sum()


_addr = {}


def read_internal_label(path):
    if path not in _addr:
        txt = path.read_text()
        i = txt.index("(", txt.index("}"))
        n = int(txt[txt.index("}") + 1:i].split()[-1])
        _addr[path] = np.array(txt[i + 1:txt.index(")", i)].split(), int)[:n]
    return _addr[path]


def field_table(case, V):
    rows = {}
    for t, src in saved_times(case).items():
        rows[t] = tuple(field_mean(case, t, src, f, V) for f in ("nut.water", "k.water", "epsilon.water"))
    return rows


def bins(t, y, width, t_max):
    edges = np.arange(0, t_max + width, width)
    out = []
    for a, b in zip(edges[:-1], edges[1:]):
        s = (t >= a) & (t < b)
        if s.sum() >= 5 and t[s].max() - t[s].min() > 0.5 * width:
            out.append((a, b, y[s].mean()))
    return out


def binned_torque(case, N, width):
    res = {}
    for imp in IMPS:
        ms = moment_series(case, imp)
        if ms is None:
            continue
        t, p, v, f = ms
        tm = t.max()
        bp, bv = bins(t, p, width, tm), bins(t, v, width, tm)
        bf = bins(t, f.astype(float), width, tm)
        res[imp] = [(a, b, np_of(mp, RHO_W, N), np_of(mv, RHO_W, N), fl > 0)
                    for (a, b, mp), (_, _, mv), (_, _, fl) in zip(bp, bv, bf)]
    return res


def window_np(case, imp, N, a, b):
    ms = moment_series(case, imp)
    if ms is None:
        return None
    t, p, v, _ = ms
    s = (t >= a) & (t < b)
    return (np_of(p[s].mean(), RHO_W, N), np_of(v[s].mean(), RHO_W, N)) if s.sum() >= 5 else None


def tank_series(case):
    n, d = dat(case, "tankAverage", "volFieldValue.dat")
    if d is None:
        return {}
    out = {}
    for f in ("nut.water", "k.water", "epsilon.water"):
        c = f"volAverage({f})"
        if c in n:
            y = d[:, n.index(c)]
            ok = ~np.isnan(y)
            out[f] = (d[ok, 0], y[ok])
    return out


def tank_at(series, f, t, half=0.005):
    if f not in series:
        return None
    tt, y = series[f]
    s = np.abs(tt - t) <= half
    return y[s].mean() if s.any() else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--gassed", default=str(REPO / "cases" / "rung4_ambrBlades2p"))
    ap.add_argument("--control")
    ap.add_argument("--bin", type=float, default=0.1, help="bin width for the torque table, s simulated")
    ap.add_argument("--md")
    a = ap.parse_args()
    gas = Path(a.gassed).resolve()
    ctl = Path(a.control).resolve() if a.control else None
    N = mrf_rpm(gas) / 60
    V = read_internal(gas / "0" / "V")
    r3 = rung3_moments()
    r3np = {imp: (np_of(r3[imp][0], RHO3, N), np_of(r3[imp][1], RHO3, N)) for imp in IMPS}
    o = []
    o.append("## Rung 4 torque split and turbulence means (PROVISIONAL)\n")
    o.append(f"Generated by `scripts/post/rung4_torque_turb.py`. Gassed: `{gas.relative_to(REPO)}`"
             + (f"; control: `{ctl.relative_to(REPO)}`" if ctl else "") + ". N_p = 2 pi N (-M_z) / (rho N^3 D^5), "
             f"each case with its own density (rung 4: {RHO_W}; rung 3: kinematic x rhoInf 1000). Bins: {a.bin:g} s "
             "means of the monitor (first 2 ms after every start skipped).\n")
    o.append("**Rung 3 L1 (ungassed, iteration 3000)**: " + "; ".join(
        f"{imp.lower()}: N_p pressure {r3np[imp][0]:.4f} + viscous {r3np[imp][1]:.4f} = {sum(r3np[imp]):.4f}"
        for imp in IMPS) + " [rung3 L1 impeller*Forces/0/moment.dat]\n")

    # ---- torque split, gassed ----
    bt = binned_torque(gas, N, a.bin)
    bc = binned_torque(ctl, N, a.bin) if ctl else {}
    for imp in IMPS:
        p3, v3 = r3np[imp]
        o.append(f"\n### {imp.lower()} impeller: N_p split over time\n")
        hdr = ("| t window (s) | gassed N_p pressure | gassed N_p viscous | gassed total | gassed / rung 3: pressure "
               "| viscous | total |")
        sep = "|---|---|---|---|---|---|---|"
        if bc.get(imp):
            hdr += " control pressure | control viscous | control total | gassed / control: pressure | viscous | total |"
            sep += "---|---|---|---|---|---|"
        o.append(hdr)
        o.append(sep)
        cmap = {round(x[0], 6): x for x in bc.get(imp, [])}
        for (t0, t1, pp, vv, fl) in bt[imp]:
            row = (f"| {t0:.4g}-{t1:.4g}{' (p_rgh)' if fl else ''} | {pp:.4f} | {vv:.4f} | {pp + vv:.4f} | "
                   f"{pp / p3:.3f} | {vv / v3:.3f} | {(pp + vv) / (p3 + v3):.3f} |")
            if bc.get(imp):
                c = cmap.get(round(t0, 6))
                row += (f" {c[2]:.4f} | {c[3]:.4f} | {c[2] + c[3]:.4f} | {pp / c[2]:.3f} | {vv / c[3]:.3f} | "
                        f"{(pp + vv) / (c[2] + c[3]):.3f} |" if c else " | | | | | |")
            o.append(row)
        # attribution of the rise
        first = next((x for x in bt[imp] if not x[4]), bt[imp][0])
        last = bt[imp][-1]
        d_tot = (last[2] + last[3]) - (p3 + v3)
        d_rise = (last[2] + last[3]) - (first[2] + first[3])
        o.append(f"\nRise of total N_p, {imp.lower()}: vs rung 3: {d_tot:+.4f}, of which pressure "
                 f"{last[2] - p3:+.4f} ({(last[2] - p3) / d_tot * 100:.0f} %) and viscous {last[3] - v3:+.4f} "
                 f"({(last[3] - v3) / d_tot * 100:.0f} %). From the {first[0]:.1f}-{first[1]:.1f} s bin to the "
                 f"{last[0]:.1f}-{last[1]:.1f} s bin: {d_rise:+.4f}, pressure {last[2] - first[2]:+.4f} "
                 f"({(last[2] - first[2]) / d_rise * 100:.0f} %), viscous {last[3] - first[3]:+.4f} "
                 f"({(last[3] - first[3]) / d_rise * 100:.0f} %). Viscous share of total: rung 3 "
                 f"{v3 / (p3 + v3) * 100:.1f} %, gassed last bin {last[3] / (last[2] + last[3]) * 100:.1f} %.\n")

    # ---- fields ----
    r3f = tuple(float(np.sum(read_internal(R3 / "3000" / f) * V) / V.sum()) for f in ("nut", "k", "epsilon"))
    o.append("\n### Volume-mean turbulence fields\n")
    o.append(f"Rung 3 L1 (iteration 3000): nut {r3f[0]:.4e} m^2/s, k {r3f[1]:.4e} m^2/s^2, epsilon {r3f[2]:.4e} "
             "m^2/s^3 [rung3 L1 3000/{nut,k,epsilon}, volume-weighted with rung 4 0/V].\n")
    gf = field_table(gas, V)
    cs = tank_series(ctl) if ctl else {}
    cf = field_table(ctl, V) if ctl else {}
    hdr = "| t (s) | gassed nut.water | / rung 3 | gassed k.water | / rung 3 | gassed epsilon.water | / rung 3 |"
    sep = "|---|---|---|---|---|---|---|"
    if ctl:
        hdr += " control nut.water | control k.water | control epsilon.water | gassed / control: nut | k | epsilon |"
        sep += "---|---|---|---|---|---|"
    o.append(hdr)
    o.append(sep)
    for t, (nu, k, e) in gf.items():
        row = f"| {t:.4g} | {nu:.4e} | {nu / r3f[0]:.3f} | {k:.4e} | {k / r3f[1]:.3f} | {e:.4e} | {e / r3f[2]:.3f} |"
        if ctl:
            c = cf.get(t) or tuple(tank_at(cs, f, t) for f in ("nut.water", "k.water", "epsilon.water"))
            if all(x is not None for x in c):
                row += (f" {c[0]:.4e} | {c[1]:.4e} | {c[2]:.4e} | {nu / c[0]:.3f} | {k / c[1]:.3f} | "
                        f"{e / c[2]:.3f} |")
            else:
                row += " | | | | | |"
        o.append(row)
    # binned monitor means (continuous records)
    gs = tank_series(gas)
    o.append("\nBinned tankAverage monitor means (continuous; gassed record has epsilon.water only, nut.water and "
             "k.water were added to the monitor on 2026-11-20):\n")
    cols = [("gassed", gs, "epsilon.water")] + ([("control", cs, f) for f in ("nut.water", "k.water", "epsilon.water")]
                                               if ctl else [])
    o.append("| t window (s) | " + " | ".join(f"{c} {f}" for c, _, f in cols)
             + (" | gassed / control: epsilon |" if ctl else " |"))
    o.append("|---|" + "---|" * (len(cols) + (1 if ctl else 0)))
    tmax = max((ser[f][0].max() for _, ser, f in cols if f in ser), default=0)
    edges = np.arange(0, tmax + a.bin, a.bin)
    for t0, t1 in zip(edges[:-1], edges[1:]):
        vals = []
        for _, ser, f in cols:
            if f in ser:
                tt, y = ser[f]
                m = (tt >= t0) & (tt < t1)
                vals.append(y[m].mean() if m.sum() >= 3 else None)
            else:
                vals.append(None)
        if all(v is None for v in vals):
            continue
        row = f"| {t0:.4g}-{t1:.4g} | " + " | ".join(f"{v:.4e}" if v is not None else "" for v in vals)
        if ctl:
            row += f" | {vals[0] / vals[3]:.3f} |" if vals[0] is not None and vals[3] is not None else " | |"
        else:
            row += " |"
        o.append(row)
    o.append("\nGassed values: saved fields only (purgeWrite 5 kept 0-0.327 s and the last 5 writes, so "
             "0.33-2.4 s has no fields). Control: saved fields where they exist, otherwise the tankAverage "
             "monitor mean over +-5 ms.\n")
    s = "\n".join(o) + "\n"
    print(s)
    if a.md:
        Path(a.md).write_text(s)


if __name__ == "__main__":
    main()
