#!/usr/bin/env python3
"""kla_ode.py: liquid DO + headspace ODEs and the simulated gassing-in measurement (KLA_PLAN_V2.md, sections 3.1, 3.2, 3.4).

Model (well-mixed liquid V_L and headspace V_h; O2 as dissolved concentration C and dry-gas mole fraction y):
  dC/dt        = kLa_b (C*_air - C) + kLa_s (C*_h(t) - C),            C*_h = C*_air y_h / y_air
  V_h c_g dy/dt = c_g [Q_b y_b + Q_hs y_hs - (Q_b + Q_hs) y_h] - kLa_s V_L (C*_h - C) - kLa_b V_L (C*_air - C)
  - c_g = (P - p_w) / (R T): moles of dry gas per m3 of (humid) headspace; y is the O2 fraction of the dry gas.
  - The last two terms are the O2 taken up at the surface (from the headspace) and from the bubbles (the gas that leaves
    the bubbles into the headspace is poorer by what was absorbed). Both are small; switch off with --no-uptake.
  - Bubbles are taken as in equilibrium with air (y_b = y_air drives kLa_b), as in the plan.
  - C*: Henry's law at 37 C, H_cp(O2) = 1.3e-5 mol m-3 Pa-1 at 298.15 K with d ln H / d(1/T) = 1500 K (Sander 2015
    compilation, typical values), corrected for water vapour p_w = 6.3 kPa at 37 C (standard tables).
    -> C*_air = 0.2095 (101325 - 6300) H_cp(310.15 K) ~ 0.213 mol/m3 (6.8 mg/L).
Simulated measurement (as Xu et al. 2017): integrate for t_end (default 45 min) from DO(0) (default 0 %), sample DO every
12 s, fit ln(DO_sat - DO) against t over the samples with 20 % <= DO <= 80 % (DO_sat = 100 % air saturation unless
--do-sat-final, which uses the last sample, as a plateau reading would). Output: apparent kLa (h-1) and the "true"
kLa_b + kLa_s.

Usage:
  python3 kla_ode.py test                               self-test (headspace held at air -> apparent = input within 1 %)
  python3 kla_ode.py run --kla-b 2.0 --kla-s 0.5 --qb 10 [--qhs 0] [--yh0 0 5 10] [--vh 150] [--vl 200] [--json]
     kLa in h-1, flows in mL/min, volumes in mL, y_h(0) in % of air.
Importable: simulate(...), apparent_kla(...), measure(...).
"""
import argparse
import json
import math
import sys

import numpy as np
from scipy.integrate import solve_ivp

R = 8.314462618
T = 310.15                 # 37 C
P = 101325.0               # Pa, headspace total pressure (assumed atmospheric)
P_W = 6.3e3                # Pa, water vapour at 37 C (standard tables, as KLA_PLAN_V2.md)
Y_AIR = 0.2095
H_CP_298, DH_R = 1.3e-5, 1500.0
H_CP = H_CP_298 * math.exp(DH_R * (1 / T - 1 / 298.15))      # mol m-3 Pa-1 at 37 C
C_AIR = Y_AIR * (P - P_W) * H_CP                              # mol/m3, air saturation
C_G = (P - P_W) / (R * T)                                     # mol dry gas per m3 headspace
D_O2 = 3.05e-9             # m2/s at 37 C (Xing et al. 2024), used by surface_kl.py
SAMPLE_S = 12.0
FIT_LO, FIT_HI = 20.0, 80.0


def simulate(kla_b_h, kla_s_h, qb_ml_min=0.0, qhs_ml_min=0.0, vh_ml=150.0, vl_ml=200.0, yh0_pct_air=0.0, do0_pct=0.0,
             t_end_s=45 * 60, y_b=Y_AIR, y_hs=Y_AIR, hold_headspace=False, uptake=True, sample_s=SAMPLE_S, stop_do_pct=None):
    """Integrate the two ODEs. Returns dict(t [s], DO [% air sat.], yh [% of air], sampled every sample_s, t_stop_s, stopped).
    stop_do_pct (S1, user 2026-12-05): end the run at the first sample after DO exceeds this value (Xu: experiment ended once
    DO > 90 %); t_end_s is then only the cap. None (default): run to t_end_s as before."""
    kb, ks = kla_b_h / 3600.0, kla_s_h / 3600.0
    qb, qhs = qb_ml_min * 1e-6 / 60, qhs_ml_min * 1e-6 / 60
    vh, vl = vh_ml * 1e-6, vl_ml * 1e-6

    def rhs(_t, x):
        c, y = x
        ch = C_AIR * y / Y_AIR
        dc = kb * (C_AIR - c) + ks * (ch - c)
        if hold_headspace:
            return [dc, 0.0]
        dy = (qb * y_b + qhs * y_hs - (qb + qhs) * y) / vh
        if uptake:
            dy -= (ks * vl * (ch - c) + kb * vl * (C_AIR - c)) / (vh * C_G)
        return [dc, dy]
    x0 = [do0_pct / 100 * C_AIR, Y_AIR if hold_headspace else yh0_pct_air / 100 * Y_AIR]
    ts = np.arange(0.0, t_end_s + 1e-9, sample_s)
    sol = solve_ivp(rhs, (0.0, ts[-1]), x0, t_eval=ts, method="LSODA", rtol=1e-10, atol=1e-14)
    if not sol.success:
        raise RuntimeError(sol.message)
    t, do, yh = sol.t, 100 * sol.y[0] / C_AIR, 100 * sol.y[1] / Y_AIR
    stopped = False
    if stop_do_pct is not None:
        above = np.nonzero(do > stop_do_pct)[0]
        if above.size:
            n = above[0] + 1
            t, do, yh, stopped = t[:n], do[:n], yh[:n], True
    return dict(t=t, DO=do, yh=yh, t_stop_s=float(t[-1]), stopped=stopped)


def measure(t, do, do_sat=100.0, lo=FIT_LO, hi=FIT_HI):
    """Xu's evaluation: slope of ln(DO_sat - DO) over the samples with lo <= DO <= hi. Returns (kLa h-1, info)."""
    t, do = np.asarray(t), np.asarray(do)
    m = (do >= lo) & (do <= hi) & (do < do_sat)
    info = dict(n_points=int(m.sum()), do_sat=float(do_sat))
    if m.sum() < 3:
        info["note"] = f"fewer than 3 samples between {lo} and {hi} % DO"
        return float("nan"), info
    yy = np.log(do_sat - do[m])
    A = np.vstack([t[m], np.ones(m.sum())]).T
    (s, b), res, *_ = np.linalg.lstsq(A, yy, rcond=None)
    ss = float(np.sum((yy - yy.mean()) ** 2))
    info.update(t_window_s=[float(t[m][0]), float(t[m][-1])], r2=1 - float(res[0]) / ss if len(res) and ss > 0 else 1.0)
    return -s * 3600.0, info


def apparent_kla(kla_b_h, kla_s_h, do_sat_final=False, **kw):
    """Simulated measurement -> dict(apparent, true, bias_pct, fit info, final DO and y_h)."""
    s = simulate(kla_b_h, kla_s_h, **kw)
    k, info = measure(s["t"], s["DO"], do_sat=float(s["DO"][-1]) if do_sat_final else 100.0)
    true = kla_b_h + kla_s_h
    return dict(apparent_h=k, true_h=true, bias_pct=100 * (k / true - 1) if true else float("nan"), fit=info,
                DO_end_pct=float(s["DO"][-1]), yh_end_pct_air=float(s["yh"][-1]), t_stop_s=s["t_stop_s"], stopped=s["stopped"],
                yh_at_fit_start_pct_air=float(np.interp(info.get("t_window_s", [0])[0], s["t"], s["yh"])))


def selftest():
    ok = True
    print(f"C*_air = {C_AIR:.4f} mol/m3 ({C_AIR * 32:.2f} mg/L), H_cp(37 C) = {H_CP:.3e} mol m-3 Pa-1, c_g = {C_G:.2f} mol/m3")
    print("1) headspace held at air: apparent kLa must equal kLa_b + kLa_s within 1 %")
    for kb, ks, qb in ((2.0, 0.0, 10), (0.0, 1.0, 0), (1.3, 0.7, 10), (3.7, 0.0, 10), (0.5, 2.5, 10), (10.0, 0.0, 10)):
        r = apparent_kla(kb, ks, qb_ml_min=qb, hold_headspace=True)
        good = abs(r["bias_pct"]) < 1.0
        ok &= good
        print(f"   kLa_b {kb:4.1f} + kLa_s {ks:4.1f} h-1 -> apparent {r['apparent_h']:.4f} h-1 ({r['bias_pct']:+.3f} %, "
              f"{r['fit']['n_points']} samples) {'OK' if good else 'FAIL'}")
    print("2) dynamic headspace with a very large V_h starting at air must match 1) within 1 %")
    r1 = apparent_kla(1.3, 0.7, qb_ml_min=10, vh_ml=1e9, yh0_pct_air=100)
    good = abs(r1["bias_pct"]) < 1.0
    ok &= good
    print(f"   apparent {r1['apparent_h']:.4f} h-1 ({r1['bias_pct']:+.3f} %) {'OK' if good else 'FAIL'}")
    print("3) mass balance: no flow, closed headspace starting at air, no bubbles -> final equilibrium conserves O2")
    s = simulate(0.0, 5.0, vh_ml=150, yh0_pct_air=100, t_end_s=20 * 3600)
    n0 = 150e-6 * C_G * Y_AIR + 0.0
    n1 = 150e-6 * C_G * Y_AIR * s["yh"][-1] / 100 + 200e-6 * C_AIR * s["DO"][-1] / 100
    good = abs(n1 / n0 - 1) < 1e-6 and abs(s["DO"][-1] - s["yh"][-1]) < 1e-3
    ok &= good
    print(f"   O2 moles start {n0:.6e}, end {n1:.6e} (rel {n1 / n0 - 1:+.1e}); DO end {s['DO'][-1]:.3f} % = y_h end "
          f"{s['yh'][-1]:.3f} % of air {'OK' if good else 'FAIL'}")
    print("4) illustration (not a test): headspace starting low biases the apparent kLa (Fig. 1b-like, no bubbles, 10 mL/min)")
    for yh0 in (0, 5, 10):
        r = apparent_kla(0.0, 1.0, qhs_ml_min=10, yh0_pct_air=yh0)
        print(f"   kLa_s 1.0 h-1, Q_hs 10 mL/min, y_h(0) {yh0:2d} %: apparent {r['apparent_h']:.3f} h-1 ({r['bias_pct']:+.1f} %), "
              f"y_h at fit start {r['yh_at_fit_start_pct_air']:.0f} % of air")
    for yh0 in (0, 5, 10):
        r = apparent_kla(2.0, 0.5, qb_ml_min=10, yh0_pct_air=yh0)
        print(f"   kLa_b 2.0 + kLa_s 0.5 h-1, sparged 10 mL/min, y_h(0) {yh0:2d} %: apparent {r['apparent_h']:.3f} h-1 "
              f"({r['bias_pct']:+.1f} %)")
    print("SELF-TEST", "PASSED" if ok else "FAILED")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["test", "run"])
    ap.add_argument("--kla-b", type=float, default=0.0, help="h-1")
    ap.add_argument("--kla-s", type=float, default=0.0, help="h-1")
    ap.add_argument("--qb", type=float, default=0.0, help="sparge flow, mL/min")
    ap.add_argument("--qhs", type=float, default=0.0, help="headspace inflow, mL/min")
    ap.add_argument("--vh", type=float, default=150.0, help="mL")
    ap.add_argument("--vl", type=float, default=200.0, help="mL")
    ap.add_argument("--yh0", type=float, nargs="+", default=[0.0, 5.0, 10.0], help="% of air")
    ap.add_argument("--do0", type=float, default=0.0, help="% air saturation")
    ap.add_argument("--t-end-min", type=float, default=45.0)
    ap.add_argument("--hold-headspace", action="store_true")
    ap.add_argument("--no-uptake", action="store_true")
    ap.add_argument("--do-sat-final", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.cmd == "test":
        sys.exit(0 if selftest() else 1)
    out = []
    for yh0 in a.yh0:
        r = apparent_kla(a.kla_b, a.kla_s, qb_ml_min=a.qb, qhs_ml_min=a.qhs, vh_ml=a.vh, vl_ml=a.vl, yh0_pct_air=yh0, do0_pct=a.do0,
                         t_end_s=a.t_end_min * 60, hold_headspace=a.hold_headspace, uptake=not a.no_uptake, do_sat_final=a.do_sat_final)
        r["yh0_pct_air"] = yh0
        out.append(r)
    if a.json:
        print(json.dumps(out, indent=1))
    else:
        for r in out:
            print(f"y_h(0) {r['yh0_pct_air']:5.1f} % of air: apparent {r['apparent_h']:.3f} h-1, true {r['true_h']:.3f} h-1 "
                  f"({r['bias_pct']:+.1f} %); {r['fit']['n_points']} samples; DO end {r['DO_end_pct']:.1f} %")


if __name__ == "__main__":
    main()
