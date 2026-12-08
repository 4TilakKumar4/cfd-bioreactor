#!/usr/bin/env python3
"""fit_s1.py: S1 surface calibration (user 2026-12-05, item 6b; KLA_PLAN_V2.md section 4, row S1).

Data: data/xu2017_fig1b.csv, digitised by the user from Xu et al. (2017) Fig. 1b (headspace air only, no sparging).
Expected columns (header names, any order; extra columns ignored):
  rpm            agitation speed
  q_hs_mL_min    headspace air flow (2.5, 5, 10 mL/min)
  kla_h          measured kLa read from the figure, h-1
Fit: c_s on ONE chosen point (--point RPM,Q), so that the simulated measurement (kla_ode.apparent_kla: no bubbles, headspace
inflow Q of air, headspace starting at y_h(0), DO(0) = 0, 12 s sampling, 20-80 % fit) returns the measured kLa there. The
same c_s then predicts every other point. Done separately for y_h(0) = 0, 5 and 10 % of air (the unknown initial headspace).
kLa_s / c_s per speed comes from surface_kl.table() (step C sweep; optionally with the AMI ratio, --ami); speeds not in the
sweep are interpolated log-log in rpm (flagged; no extrapolation beyond the sweep's range).
Outputs: results/s1_fit.json, results/s1_fit.md. Not "validated": the other points test the model; only the chosen point is fitted.

Usage: python3 fit_s1.py --point 300,5 [--csv data/xu2017_fig1b.csv] [--ami none|PATH] [--planform segment] [--yh0 0 5 10]
       [--surface-csv results/speed_sweep_200mL.csv] [--out-prefix results/s1_fit]
"""
import argparse
import csv
import json
import math
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
import kla_ode as K  # noqa: E402
import surface_kl as S  # noqa: E402

DATA = ST / "data" / "xu2017_fig1b.csv"


def load_points(path):
    rows = list(csv.DictReader(open(path)))
    need = {"rpm", "q_hs_mL_min", "kla_h"}
    if not rows or not need <= set(rows[0]):
        raise SystemExit(f"{path}: needs columns {sorted(need)}; found {list(rows[0]) if rows else 'no rows'}")
    return [dict(rpm=float(r["rpm"]), q=float(r["q_hs_mL_min"]), kla=float(r["kla_h"])) for r in rows if r["kla_h"].strip()]


def surface_interp(tab, use_ami):
    key = "kLas_per_cs_h_ami" if use_ami else "kLas_per_cs_h"
    pts = sorted((d["rpm"], d[key]) for d in tab if key in d and d[key] == d[key])
    if len(pts) < 1:
        raise SystemExit(f"no surface values ({key})")
    r, k = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])

    def f(rpm):
        if rpm in r:
            return float(k[list(r).index(rpm)]), "sweep"
        if rpm < r.min() or rpm > r.max():
            return float("nan"), f"outside the sweep range {r.min():.0f}-{r.max():.0f} rpm"
        return float(np.exp(np.interp(np.log(rpm), np.log(r), np.log(k)))), "log-log interpolated"
    return f


def apparent(cs, kla_s_per_cs, q, yh0):
    return K.apparent_kla(0.0, cs * kla_s_per_cs, qhs_ml_min=q, yh0_pct_air=yh0)["apparent_h"]


def fit(points, point, ksurf, yh0):
    p0 = next((p for p in points if abs(p["rpm"] - point[0]) < 1e-6 and abs(p["q"] - point[1]) < 1e-6), None)
    if p0 is None:
        raise SystemExit(f"point rpm {point[0]:g}, Q {point[1]:g} mL/min not in the data")
    k0, how = ksurf(p0["rpm"])
    if not k0 == k0:
        raise SystemExit(f"no surface value at {p0['rpm']:g} rpm ({how})")
    g = lambda cs: apparent(cs, k0, p0["q"], yh0) - p0["kla"]  # noqa: E731
    # apparent kLa rises with c_s; it is undefined (NaN) when DO stays below 20 % within the 45 min: bracket on a log grid
    grid = np.logspace(-5, 3, 81)
    vals = [g(c) for c in grid]
    br = next(((grid[i], grid[i + 1]) for i in range(len(grid) - 1)
               if vals[i] == vals[i] and vals[i + 1] == vals[i + 1] and vals[i] <= 0 <= vals[i + 1]), None)
    if br is None:
        raise SystemExit(f"y_h(0) {yh0}: no c_s in 1e-5..1e3 reproduces {p0['kla']} h-1 at the calibration point")
    cs = brentq(g, *br, xtol=1e-10)
    preds = []
    for p in points:
        k, how = ksurf(p["rpm"])
        if k == k:
            r = K.apparent_kla(0.0, cs * k, qhs_ml_min=p["q"], yh0_pct_air=yh0)
            pa, true = r["apparent_h"], r["true_h"]
        else:
            pa, true = float("nan"), float("nan")
        preds.append(dict(p, surface=how, kla_s_true_h=true, kla_pred_h=pa, err_pct=100 * (pa / p["kla"] - 1) if pa == pa else None,
                          fitted=p is p0))
    used = [abs(d["err_pct"]) for d in preds if not d["fitted"] and d["err_pct"] is not None]
    return dict(yh0_pct_air=yh0, cs=cs, point=dict(rpm=p0["rpm"], q=p0["q"], kla=p0["kla"]), predictions=preds,
                mean_abs_err_pct=float(np.mean(used)) if used else None, max_abs_err_pct=float(np.max(used)) if used else None,
                n_within_10pct=sum(1 for e in used if e <= 10), n_tested=len(used))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--point", required=True, help="RPM,Q of the calibration point, e.g. 300,5")
    ap.add_argument("--csv", default=str(DATA))
    ap.add_argument("--surface-csv", default=str(S.CSV))
    ap.add_argument("--planform")
    ap.add_argument("--ami", default=None, help="ami.json or 'none' (default: newest, if any)")
    ap.add_argument("--yh0", type=float, nargs="+", default=[0.0, 5.0, 10.0])
    ap.add_argument("--out-prefix", default=str(ST / "results" / "s1_fit"))
    a = ap.parse_args()
    if not Path(a.csv).exists():
        raise SystemExit(f"{a.csv} does not exist yet: digitise Xu Fig. 1b first (columns rpm, q_hs_mL_min, kla_h). Not run.")
    point = tuple(float(x) for x in a.point.split(","))
    pts = load_points(a.csv)
    tab, meta = S.table(a.surface_csv, a.planform, a.ami)
    use_ami = bool(meta["ami_ratio"])
    ksurf = surface_interp(tab, use_ami)
    res = dict(generated=datetime.now().isoformat(timespec="minutes"), data=a.csv, surface=meta, use_ami=use_ami,
               fits=[fit(pts, point, ksurf, y) for y in a.yh0])
    Path(a.out_prefix + ".json").write_text(json.dumps(res, indent=1))
    L = ["# S1: surface constant c_s from one Fig. 1b point (item 6b)", "",
         f"Generated {res['generated']} by `scripts/fit_s1.py`. Data `{Path(a.csv).name}` (digitised from Xu et al. 2017 Fig. 1b; "
         f"headspace air only). Surface ε from `{Path(a.surface_csv).name}` ({meta['planform']} outline)"
         + (f", × AMI ratio {meta['ami_ratio']:.3f} (`{meta['ami_source']}`, 300 rpm, assumed speed-independent)" if use_ami else
            ", steady (no AMI correction)") + ". Simulated measurement: kla_ode.py (V_h 150 mL, V_L 200 mL, DO(0) 0, 12 s, 20–80 %).",
         f"Calibration point: {point[0]:g} rpm, {point[1]:g} mL/min. Every other point is a prediction with the same c_s.", ""]
    for F in res["fits"]:
        L += [f"## y_h(0) = {F['yh0_pct_air']:g} % of air: c_s = {F['cs']:.4f}", "",
              f"Other points: mean |error| {S_(F['mean_abs_err_pct'])} %, max {S_(F['max_abs_err_pct'])} %, "
              f"{F['n_within_10pct']}/{F['n_tested']} within ±10 % (Xu's reproducibility).", "",
              "| rpm | Q_hs (mL/min) | measured kLa (h⁻¹) | predicted apparent (h⁻¹) | error | true kLa_s (h⁻¹) | surface value |",
              "|---|---|---|---|---|---|---|"]
        for d in sorted(F["predictions"], key=lambda d: (d["rpm"], d["q"])):
            err = "-" if d["err_pct"] is None else f"{d['err_pct']:+.1f} %"
            L.append(f"| {d['rpm']:.0f} | {d['q']:g} | {d['kla']:.3f} | {d['kla_pred_h']:.3f}{' (fitted)' if d['fitted'] else ''} | "
                     f"{err} | {d['kla_s_true_h']:.3f} | {d['surface']} |")
        L.append("")
    Path(a.out_prefix + ".md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def S_(x):
    return "-" if x is None else f"{x:.1f}"


if __name__ == "__main__":
    main()
