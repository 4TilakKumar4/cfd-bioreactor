#!/usr/bin/env python3
"""flowmon.py: flow pattern vs torque over time, for one case. Does each impeller's torque rise as its inflow falls
and as the loops separate (merging index falls)? And which comes first?

Flow-pattern series, from either source (both if available):
  fields    scripts/post/loops.py analyse() at the saved times: stream-function merging index M, the disc index
            M_disc = Q_down(32 mm)/Q_down(42 mm), and the disc flows Q_down at z = 12, 22, 32, 42, 52 mm
            (r <= D/2), as flow numbers Fl = Q/(N D^3);
  monitors  postProcessing/disc{12,22,32,42,52}/*/surfaceFieldValue.dat (cases/common/flowPattern), every 5 steps:
            M_disc and the disc flows, averaged per revolution.
Inflow to an impeller = downward flow through the disc 5 mm above it: lower z = 22 mm, upper z = 52 mm.
Torque: |M_z| of impeller{Lower,Upper}Forces/*/moment.dat (total_z; for two-phase cases the pure-water-reference
coded object), as N_p, averaged over one revolution centred on each field time, or per revolution for monitors.

Timing: for each series, t10/t50/t90 = first time the series (revolution means, or field times) has covered 10/50/90 %
of its change from the start value to the mean of the last --tail s. A loop change that leads the torque rise
has t50 earlier than the torque's.

Output: <out>/<name>.csv (one row per time), <name>.png (time series; torque vs inflow and vs M, coloured by
time), and a Markdown block printed to stdout (and --md).
Usage:  python3 scripts/post/flowmon.py CASE [--fields all|t1 t2 ...] [--name X] [--out results/figures/flowmon]
"""
import argparse
import csv
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foamio import REPO, column, read_dat_named  # noqa: E402

D, RHO, N, T = 0.026, 1000.0, 5.0, 0.2
DISCS = (12, 22, 32, 42, 52)
IMPS = ("impellerLowerForces", "impellerUpperForces")
FL = N * D**3


def rel(p):
    try:
        return Path(p).resolve().relative_to(REPO)
    except ValueError:
        return p


def np_of(m):
    return 2 * math.pi * N * abs(m) / (RHO * N**3 * D**5)


def torque(case):
    out = {}
    for fo in IMPS:
        nm, d = read_dat_named(case, fo, "moment.dat")
        out[fo] = (d[:, 0], d[:, column(nm, "total_z")])
    return out


def around(t, y, tc, half=T / 2):
    s = (t >= tc - half) & (t <= tc + half)
    return float(np.mean(y[s])) if s.sum() >= 3 else float("nan")


def field_times(case):
    ts = []
    for p in Path(case).iterdir():
        try:
            if p.is_dir() and (p / ("U" if (p / "U").exists() else "U.water")).exists():
                ts.append(float(p.name))
        except ValueError:
            pass
    return sorted(ts)


def from_fields(case, times):
    import loops
    rows = []
    for tv in times:
        o = loops.analyse(case, str(tv), 36, D, N, [b / 1e3 for b in (25, 28, 32, 35, 39)])
        rows.append(dict(t=o["t"], M=o["M"], M_disc=o["M_disc"],
                         **{f"Fl{z}": -o["disc"][z][0] / FL for z in DISCS}))
        print(f"  fields t = {o['t']:.4f}: M {o['M']:.3f}, M_disc {o['M_disc']:.3f}", file=sys.stderr)
    return rows


def from_monitors(case):
    base = Path(case) / "postProcessing"
    if not (base / "disc32").exists():
        return []
    series = {}
    for z in DISCS:
        nm, d = read_dat_named(case, f"disc{z}", "surfaceFieldValue.dat")
        series[z] = (d[:, 0], d[:, column(nm, "areaIntegrate(uzDown)")])
    t = series[32][0]
    k0, k1 = int(np.floor(t.min() / T)), int(np.floor(t.max() / T))
    rows = []
    for k in range(k0, k1):
        r = dict(t=(k + 0.5) * T)
        for z in DISCS:
            tz, q = series[z]
            s = (tz > k * T) & (tz <= (k + 1) * T)
            r[f"Fl{z}"] = -q[s].mean() / FL if s.sum() >= 3 else float("nan")
        r["M_disc"] = r["Fl32"] / r["Fl42"]
        r["M"] = float("nan")
        rows.append(r)
    return rows


def timing(t, y, tail):
    t, y = np.asarray(t), np.asarray(y)
    g = ~np.isnan(y)
    t, y = t[g], y[g]
    if len(y) < 4:
        return None
    y0, y1 = y[0], y[t >= t.max() - tail].mean()
    dy = y1 - y0
    if abs(dy) < 1e-12:
        return None
    frac = (y - y0) / dy
    out = {}
    for p in (0.1, 0.5, 0.9):
        i = np.where(frac >= p)[0]
        out[p] = t[i[0]] if len(i) else float("nan")
    return out, y0, y1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--fields", nargs="*", default=["all"])
    ap.add_argument("--no-fields", action="store_true")
    ap.add_argument("--name")
    ap.add_argument("--tail", type=float, default=1.0)
    ap.add_argument("--out", default=str(REPO / "results" / "figures" / "flowmon"))
    ap.add_argument("--md")
    a = ap.parse_args()
    case = Path(a.case).resolve()
    name = a.name or case.name
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tq = torque(case)

    rows = []
    if not a.no_fields:
        times = field_times(case) if a.fields == ["all"] else [float(x) for x in a.fields]
        for r in from_fields(case, times):
            r["src"] = "fields"
            rows.append(r)
    mon = from_monitors(case)
    for r in mon:
        r["src"] = "monitors"
        rows.append(r)
    for r in rows:
        for fo, key in zip(IMPS, ("Np_lower", "Np_upper")):
            t, m = tq[fo]
            r[key] = np_of(around(t, m, r["t"]))
    rows.sort(key=lambda r: (r["src"], r["t"]))
    keys = ["src", "t", "M", "M_disc"] + [f"Fl{z}" for z in DISCS] + ["Np_lower", "Np_upper"]
    with open(out / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows([{k: r.get(k) for k in keys} for r in rows])

    # timing, per source
    md = [f"### {name}: flow pattern vs torque\n",
          f"Source: `{case.relative_to(REPO)}`; `scripts/post/flowmon.py` (CSV `{rel(out / name)}.csv`). "
          "Inflow = downward flow through the r <= D/2 disc 5 mm above each impeller (Fl = Q/(N D^3)); torque = "
          "N_p averaged over one revolution around each time. t10/t50/t90: when 10/50/90 % of the change from the "
          f"first value to the mean of the last {a.tail:g} s is reached.\n",
          "Two merging indices are used and never mixed in one table: the **stream-function M** (loops.py, saved "
          "fields only) and the **disc-monitor M_disc** = Q_down(32 mm)/Q_down(42 mm) (from the disc monitors, or the "
          "same discs evaluated on the saved fields). M_disc reads 0.03-0.14 below M for the same field.\n"]

    def ttable(title, specs, sources):
        out = [f"**{title}**\n", "| source | series | start | end | change | t10 (s) | t50 (s) | t90 (s) |",
               "|---|---|---|---|---|---|---|---|"]
        n = 0
        for src in sources:
            R = [r for r in rows if r["src"] == src]
            if len(R) < 4:
                continue
            t = [r["t"] for r in R]
            for lab, key in specs:
                res = timing(t, [r[key] for r in R], a.tail)
                if not res:
                    continue
                tm, y0, y1 = res
                small = " (change < 1 %: timing not meaningful)" if abs(y1 / y0 - 1) < 0.01 else ""
                out.append(f"| {src} | {lab}{small} | {y0:.4f} | {y1:.4f} | {(y1 / y0 - 1) * 100:+.1f} % | {tm[0.1]:.2f} | "
                           f"**{tm[0.5]:.2f}** | {tm[0.9]:.2f} |")
                n += 1
        return out + [""] if n else []
    common = (("inflow above lower (Fl, z = 22 mm)", "Fl22"), ("inflow above upper (Fl, z = 52 mm)", "Fl52"),
              ("mid-gap downflow (Fl, z = 32 mm)", "Fl32"), ("N_p lower", "Np_lower"), ("N_p upper", "Np_upper"))
    md += ttable("Table A: stream-function merging index M (saved fields), with flows and torque at the same times",
                 (("stream-function M", "M"),) + common, ("fields",))
    md += ttable("Table B: disc-monitor merging index M_disc, with flows and torque at the same times",
                 (("M_disc", "M_disc"),) + common, ("monitors", "fields"))
    # correlations
    for src in ("fields", "monitors"):
        R = [r for r in rows if r["src"] == src]
        if len(R) < 4:
            continue
        for imp, fl in (("lower", "Fl22"), ("upper", "Fl52")):
            x = np.array([r[fl] for r in R]); y = np.array([r[f"Np_{imp}"] for r in R])
            g = ~np.isnan(x) & ~np.isnan(y)
            if g.sum() > 3:
                c = np.corrcoef(x[g], y[g])[0, 1]
                sl = np.polyfit(x[g], y[g], 1)[0]
                rng = (y[g].max() / y[g].min() - 1) * 100
                md.append(f"- {src}, {imp}: corr(N_p, inflow) = **{c:+.2f}**, slope dN_p/dFl = {sl:+.3f} ({g.sum()} points; "
                          f"N_p range {rng:.1f} %{', too small for the correlation to mean much' if rng < 2 else ''}).")
            for key, lab in ((("M", "stream-function M"),) if src == "fields" else ()) + (("M_disc", "M_disc"),):
                xm = np.array([r[key] for r in R])
                g = ~np.isnan(xm) & ~np.isnan(y)
                if g.sum() > 3:
                    md.append(f"  corr(N_p {imp}, {lab}) = {np.corrcoef(xm[g], y[g])[0, 1]:+.2f}.")
    md.append(f"\n![{name}](figures/flowmon/{name}.png)\n")

    # figure
    f, ax = plt.subplots(2, 3, figsize=(15, 8))
    for src, mk in (("fields", "o-"), ("monitors", "-")):
        R = [r for r in rows if r["src"] == src]
        if not R:
            continue
        t = np.array([r["t"] for r in R])
        ax[0, 0].plot(t, [r["M"] for r in R], mk, label=f"stream-function M ({src})", ms=3)
        ax[0, 0].plot(t, [r["M_disc"] for r in R], mk, label=f"disc-monitor M_disc ({src})", ms=3, alpha=0.7)
        ax[0, 1].plot(t, [r["Fl22"] for r in R], mk, label=f"inflow lower, z 22 ({src})", ms=3)
        ax[0, 1].plot(t, [r["Fl52"] for r in R], mk, label=f"inflow upper, z 52 ({src})", ms=3)
        ax[0, 1].plot(t, [r["Fl32"] for r in R], mk, label=f"mid-gap, z 32 ({src})", ms=3, alpha=0.6)
        ax[0, 2].plot(t, [r["Np_lower"] for r in R], mk, label=f"N_p lower ({src} times)", ms=3)
        ax[0, 2].plot(t, [r["Np_upper"] for r in R], mk, label=f"N_p upper ({src} times)", ms=3)
        for j, (imp, fl) in enumerate((("lower", "Fl22"), ("upper", "Fl52"))):
            sc = ax[1, j].scatter([r[fl] for r in R], [r[f"Np_{imp}"] for r in R], c=t, cmap="viridis", s=14,
                                  marker="o" if src == "fields" else ".")
        ax[1, 2].scatter([r["M"] if src == "fields" else r["M_disc"] for r in R], [r["Np_lower"] for r in R], c=t,
                         cmap="viridis", s=14, marker="o" if src == "fields" else ".", label=f"lower ({src})")
        ax[1, 2].scatter([r["M"] if src == "fields" else r["M_disc"] for r in R], [r["Np_upper"] for r in R], c=t,
                         cmap="viridis", s=14, marker="s" if src == "fields" else "x", label=f"upper ({src})")
    ax[0, 0].set(xlabel="t (s)", ylabel="merging index", title="loops: merged (1) -> separate (0)")
    ax[0, 1].set(xlabel="t (s)", ylabel="downward flow number Q_down/(N D^3)", title="disc flows (r <= 13 mm)")
    ax[0, 2].set(xlabel="t (s)", ylabel="N_p (one revolution)", title="torque per impeller")
    ax[1, 0].set(xlabel="inflow above lower impeller (Fl, z = 22 mm)", ylabel="N_p lower", title="lower: torque vs inflow")
    ax[1, 1].set(xlabel="inflow above upper impeller (Fl, z = 52 mm)", ylabel="N_p upper", title="upper: torque vs inflow")
    ax[1, 2].set(xlabel="stream-function M (fields, o/s) | disc-monitor M_disc (monitors, ./x)", ylabel="N_p", title="torque vs merging index")
    for x in ax.ravel():
        x.grid(alpha=0.3)
    for x in (ax[0, 0], ax[0, 1], ax[0, 2], ax[1, 2]):
        x.legend(fontsize=7)
    f.colorbar(sc, ax=ax[1, :].tolist(), shrink=0.8, label="t (s)")
    f.suptitle(f"{name}: flow pattern vs torque", fontsize=11)
    f.savefig(out / f"{name}.png", dpi=120, bbox_inches="tight")
    s = "\n".join(md) + "\n"
    print(s)
    if a.md:
        Path(a.md).write_text(s)


if __name__ == "__main__":
    main()
