#!/usr/bin/env python3
"""gp_heights.py: Gaussian-process refit of the blade sweep with the impeller height as a fourth input and the lower-impeller
N_p as a second output (user 2026-12-03, item 4). Data: results/blade_sweep.csv, all rows with checks OK / OK-WARN at both heights
(24/54 mm: 36 + 3 added cases; 17/47 mm: the same 39; 200 mL, 300 rpm). 17/47 mm is a sensitivity test of the heights.
Model: the sweep's GP (scripts/sweep_report.py gp_fit: zero-mean GP on standardised output, squared-exponential ARD kernel,
Gaussian noise, ML hyperparameters, 3 restarts), generalised to 4 inputs coded to [-1, 1] on the sweep box (theta 30-45 deg,
t 1-1.5 mm, w/D 0.30-0.50, height 17-24 mm; the added w/D 0.15-0.25 cases lie outside and are coded beyond -1).
Leave-one-out errors: closed form (Rasmussen & Williams eq. 5.12) for fixed hyperparameters; reported overall, per height and
in %, beside the 3-input fit of each height alone.
Writes results/gp_heights.md and results/gp_heights.json. Usage: python3 gp_heights.py
"""
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

ST = Path(__file__).resolve().parents[1]
R = ST / "results"
BOX = np.array([[30, 45], [1.0, 1.5], [0.30, 0.50], [17, 24]], float)
NAMES = ["θ (°)", "t (mm)", "w/D", "height (mm, lower impeller)"]


def gp_fit(X, y, box):
    Xc = 2 * (X - box[:, 0]) / (box[:, 1] - box[:, 0]) - 1
    d = X.shape[1]
    mu, sd = y.mean(), y.std()
    z = (y - mu) / sd

    def K(A, B, p):
        ls, sf = np.exp(p[:d]), np.exp(p[d])
        return sf**2 * np.exp(-0.5 * (((A[:, None, :] - B[None, :, :]) / ls) ** 2).sum(-1))

    def nll(p):
        Kxx = K(Xc, Xc, p) + (np.exp(p[d + 1]) ** 2 + 1e-8) * np.eye(len(z))
        try:
            L = np.linalg.cholesky(Kxx)
        except np.linalg.LinAlgError:
            return 1e10
        a = np.linalg.solve(L.T, np.linalg.solve(L, z))
        return 0.5 * z @ a + np.log(np.diag(L)).sum()
    best = None
    for p0 in ([0] * d + [0, -3], [0.5] * d + [0, -4], [-0.5] * d + [0.3, -2]):
        r = minimize(nll, np.array(p0, float), method="L-BFGS-B", bounds=[(-3, 3)] * d + [(-3, 3), (-8, 0)])
        if best is None or r.fun < best.fun:
            best = r
    p = best.x
    Kxx = K(Xc, Xc, p) + (np.exp(p[d + 1]) ** 2 + 1e-8) * np.eye(len(z))
    Ki = np.linalg.inv(Kxx)
    loo = (Ki @ z / np.diag(Ki)) * sd                                # residual y_i - mean_{-i}
    return dict(lengthscales_coded=np.exp(p[:d]).tolist(), noise_sd=float(np.exp(p[d + 1]) * sd), loo=loo)


def stats(loo, y, m=None):
    m = np.ones(len(y), bool) if m is None else m
    e, rel = loo[m], loo[m] / y[m] * 100
    return dict(n=int(m.sum()), rmse=float(np.sqrt(np.mean(e**2))), max_abs=float(np.abs(e).max()),
                rmse_pct=float(np.sqrt(np.mean(rel**2))), max_pct=float(np.abs(rel).max()))


def main():
    rows = [r for r in csv.DictReader(open(R / "blade_sweep.csv")) if r["checks_status"] in ("OK", "OK-WARN") and r.get("Np_lower")]
    h = np.array([float(r.get("height_mm") or 24) for r in rows])
    X = np.array([[float(r["theta"]), float(r["t_mm"]), float(r["w"]), hh] for r, hh in zip(rows, h)])
    out = dict(n_cases={f"{k:g}": int((h == k).sum()) for k in sorted(set(h))}, outputs={})
    L = ["# Blade-sweep GP with the impeller height as a fourth input", "",
         "> 17/47 mm is a **sensitivity test** of the impeller heights, not a geometry estimate; 24/54 mm results are conditional "
         "on those heights. Model results only (200 mL, 300 rpm, steady MRF); nothing is compared with measured data. PROVISIONAL.", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/gp_heights.py` from `results/blade_sweep.csv` "
         f"({', '.join(f'{v} cases at {k} mm' for k, v in out['n_cases'].items())}; checks OK / OK-WARN only).", "",
         "Model: the sweep's GP (squared-exponential ARD kernel, noise term, maximum-likelihood hyperparameters, 3 restarts) with "
         "four inputs coded to [−1, 1] on the box θ 30–45°, t 1–1.5 mm, w/D 0.30–0.50, height 17–24 mm (the added w/D 0.15–0.25 "
         "cases lie outside the box). Leave-one-out (LOO) errors are the closed-form values for the fitted hyperparameters: "
         "each case predicted from all the others.", ""]
    if len(set(h)) < 2:
        L += ["**Only one height in the data so far: the 4-input fit is not meaningful yet.**", ""]
    for key, lab in (("Np_total", "total N_p"), ("Np_lower", "lower-impeller N_p")):
        y = np.array([float(r[key]) for r in rows])
        f4 = gp_fit(X, y, BOX)
        o = dict(lengthscales_coded=dict(zip(["theta", "t", "w", "height"], f4["lengthscales_coded"])), noise_sd=f4["noise_sd"],
                 loo_all=stats(f4["loo"], y), loo_by_height={f"{k:g}": stats(f4["loo"], y, h == k) for k in sorted(set(h))},
                 three_input_per_height={})
        for k in sorted(set(h)):
            m = h == k
            if m.sum() >= 8:
                f3 = gp_fit(X[m, :3], y[m], BOX[:3])
                o["three_input_per_height"][f"{k:g}"] = stats(f3["loo"], y[m])
        o["worst_cases"] = sorted(({"id": r["id"], "y": float(yy), "loo": float(e)} for r, yy, e in zip(rows, y, f4["loo"])),
                                  key=lambda d: -abs(d["loo"]))[:5]
        out["outputs"][key] = o
        L += [f"## {lab}", "",
              "| fit | cases | LOO RMSE | LOO max | LOO RMSE (%) | LOO max (%) |", "|---|---|---|---|---|---|"]
        s = o["loo_all"]
        L.append(f"| 4 inputs, all cases | {s['n']} | {s['rmse']:.4f} | {s['max_abs']:.4f} | {s['rmse_pct']:.2f} | {s['max_pct']:.2f} |")
        for k, s in o["loo_by_height"].items():
            L.append(f"| 4 inputs, cases at {k} mm | {s['n']} | {s['rmse']:.4f} | {s['max_abs']:.4f} | {s['rmse_pct']:.2f} | {s['max_pct']:.2f} |")
        for k, s in o["three_input_per_height"].items():
            L.append(f"| 3 inputs, {k} mm cases only | {s['n']} | {s['rmse']:.4f} | {s['max_abs']:.4f} | {s['rmse_pct']:.2f} | {s['max_pct']:.2f} |")
        ls = o["lengthscales_coded"]
        L += ["", "Length scales (coded units; larger = smoother / weaker dependence): " +
              ", ".join(f"{n} {ls[k]:.2f}" for n, k in zip(NAMES, ["theta", "t", "w", "height"])) +
              f"; noise sd {o['noise_sd']:.4f}.", "",
              "Largest LOO residuals (simulated − predicted from the others): " +
              "; ".join(f"{d['id']} {d['loo']:+.4f}" for d in o["worst_cases"]) + ".", ""]
    (R / "gp_heights.json").write_text(json.dumps(out, indent=1))
    (R / "gp_heights.md").write_text("\n".join(L) + "\n")
    print(f"wrote {R / 'gp_heights.md'}")


if __name__ == "__main__":
    main()
