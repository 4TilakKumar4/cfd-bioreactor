#!/usr/bin/env python3
"""Free-surface (headspace) O2 transfer for the Ambr250 target vessel — KLA_PLAN.md Phase 4.

The solver has no O2 exchange through the free surface (0.orig/O2.water: zeroGradient). This script supplies
it as an additive term,  kLa_total = kLa_solver (bubbles) + kLa_surf,  anchored on Xu et al. 2017 Fig. 1b
(headspace aeration only, 200 mL water, 37 C; digitised in
AI-projects/proposal2_hybrid_twin/xu2017_kla_digitised.csv).

Why data-based, not epsilon-based: a liquid-film model on the CFD's near-surface epsilon (Higbie or
Lamont-Scott) gives 11-31 /h at 300 rpm, 10-25x Xu's headspace-only 0.9-1.5 /h, and Xu's values rise with the
headspace GAS flow, which a liquid-side film would not. The measured surface transfer is limited by flushing
the headspace back to air. Model: two first-order steps in series,

    1/kLa_surf = 1/k_flush + 1/k_liq(N),   k_flush = Q / V_headspace,

with V_headspace the frustum between the liquid surface and the vessel top (from make_target_mesh.py, 168 mL)
and k_liq(N) fitted per stirring speed to Fig. 1b, then interpolated as a power law in N.

In Xu's sparge-only runs the sparged air also flushes the headspace at the same Q, so the same term applies
with Q = sparge flow. Assumes the two paths add (parallel first-order transfer to the same C*), a well-mixed
headspace, and the full frustum as headspace volume (lid and ports ignored).

Usage:  python3 surface_kla.py   -> prints the fit and writes surface_kla.json next to this script
"""
import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

import make_target_mesh as G

HERE = Path(__file__).resolve().parent
XU_CSV = HERE.parent / "AI-projects/proposal2_hybrid_twin/xu2017_kla_digitised.csv"
H_VESSEL = 0.120
XU_SPARGE = {(300, 10): 2.17, (300, 20): 2.96, (400, 10): 2.64, (400, 20): 4.23}   # Fig. 1a, KLA_PLAN §1


def headspace_volume():
    return G.frustum_volume(H_VESSEL) - G.frustum_volume(G.liquid_height())


def k_flush(Q_mL_min, Vh):
    return np.asarray(Q_mL_min, float) * 1e-6 / 60.0 / Vh * 3600.0        # 1/h


def fit():
    rows = [r for r in csv.DictReader(l for l in XU_CSV.open() if not l.startswith("#"))]
    hs = [r for r in rows if r["mode"] == "headspace"]
    Vh = headspace_volume()
    per_rpm = {}
    for N in sorted({int(r["rpm"]) for r in hs}):
        s = [r for r in hs if int(r["rpm"]) == N]
        Q = np.array([float(r["flow_mL_min"]) for r in s])
        y = np.array([float(r["kla_h"]) for r in s])
        res = least_squares(lambda x: 1 / (1 / k_flush(Q, Vh) + 1 / x[0]) - y, [2.0], bounds=(0.01, 100))
        pred = 1 / (1 / k_flush(Q, Vh) + 1 / res.x[0])
        per_rpm[N] = {"k_liq_per_h": float(res.x[0]), "Q_mL_min": Q.tolist(), "measured": y.tolist(),
                      "fitted": np.round(pred, 3).tolist()}
    Ns = np.array(sorted(per_rpm))
    b, a = np.polyfit(np.log(Ns), np.log([per_rpm[n]["k_liq_per_h"] for n in Ns]), 1)
    return Vh, per_rpm, math.exp(a), b


def kla_surf(N_rpm, Q_mL_min, Vh, c, b):
    return float(1 / (1 / k_flush(Q_mL_min, Vh) + 1 / (c * N_rpm**b)))


def main():
    Vh, per_rpm, c, b = fit()
    print(f"headspace volume {Vh*1e6:.0f} mL")
    for N, d in per_rpm.items():
        print(f"  {N} rpm: k_liq {d['k_liq_per_h']:.2f} /h; Q {d['Q_mL_min']} measured {d['measured']} "
              f"fitted {d['fitted']}")
    print(f"  k_liq(N) = {c:.4g} * N^{b:.2f}  [1/h, N in rpm]")
    targets = {}
    for (N, Q), tot in XU_SPARGE.items():
        ks = kla_surf(N, Q, Vh, c, b)
        targets[f"{N}rpm_{Q}mLmin"] = {"xu_total": tot, "kla_surf": round(ks, 3), "bubble_target": round(tot - ks, 3)}
        print(f"  {N} rpm, {Q} mL/min: Xu {tot:.2f} = surface {ks:.2f} + bubbles {tot-ks:.2f} /h")
    out = {"model": "1/kLa_surf = 1/(Q/V_h) + 1/k_liq(N); k_liq = c*N^b", "V_headspace_m3": Vh, "c": c, "b": b,
           "fit_per_rpm": per_rpm, "xu_conditions": targets,
           "assumptions": ["paths add in parallel", "well-mixed headspace", "full frustum as headspace",
                           "sparge gas flushes the headspace at the sparge flow"]}
    (HERE / "surface_kla.json").write_text(json.dumps(out, indent=1))
    print("wrote", HERE / "surface_kla.json")


if __name__ == "__main__":
    main()
