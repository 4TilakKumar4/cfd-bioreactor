#!/usr/bin/env python3
"""s3_gas_rate.py: S3 gas-rate predictions at 450 rpm (user 2026-12-08; KLA_PLAN_V2.md row "S3 gas rate").

Measured (Xu 2017 Fig. 1a, duplicates, KLA_PLAN_V2.md table): 450 rpm, sparge 6 mL/min 2.12 +- 0.16 h-1, 20 mL/min
4.60 +- 0.15 h-1. Nothing is fitted to them.
Model inputs:
  - single-phase reference cases/twophase_refs/segment_m071_450rpm_tube20 (segment, probe, 200 mL, mesh 0.71, sparge outlet
    r 20 mm; the same build as the 300/400/500 rpm references);
  - one-way bubble runs on it at 6 and 20 mL/min (bubble_oneway.py --q), d_b 3 mm for the transport as at 10 mL/min:
    cases/bubble_oneway/segment_m071_450rpm_tube20_q6_1way, ..._q20_1way;
  - calibration unchanged from S2 / S2b: 300 rpm, 10 mL/min (one-way segment_m071_300rpm_tube20_1way), against Table 2 (2.0 h-1)
    and separately Fig. 1a (2.18 h-1); surface kLa_s = c_s x S1 table (450 rpm log-log interpolated between the sweep's 400 and
    500 rpm), c_s from S1's calibration point, per draw as in S2.
Models: S2 (fixed d_b, a = 6 alpha / d_b rescaled at fixed holdup) and S2b (d_b = min(C eps^-0.4, 4 mm)); the 3 mm cap is not
reported here (sensitivity only in S2b).
Simulated measurement: kla_ode.apparent_kla with the run's own sparge rate (6, 10 or 20 mL/min), no headspace flow (Fig. 1a
condition), y_h(0) 0 / 5 / 10 % of air (5 % main); tabulated on the S2 (kLa_b, kLa_s) grid per gas rate.
Uncertainty as S2: sigma_total = sqrt(u^2 + (0.06 kLa)^2), u = the duplicate spread given (0.16, 0.15) for the targets; Monte
Carlo 500 draws with the S2 seed (S1 and calibration points perturbed, theta refitted per draw), trapped-gas factor U(1 - ua, 1)
independent per point (ua from F 300, as S2). Flag when |median - measured| > 2 sigma_total. Also the ratio kLa(20)/kLa(6),
model vs measured (2.17), per draw.
Outputs: results/s3_gas_rate.md and .json. Model results vs measurements (a test, not a validation).
Usage: python3 s3_gas_rate.py
"""
import json
import math
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
import s2_bubbles as S2  # noqa: E402
import s2b_breakup as S2B  # noqa: E402
from s2_bubbles import K, S1, SK, read_internal, surface_interp  # noqa: E402

OUT = ST / "results" / "s3_gas_rate"
CAL = (300, 10.0)
TARGETS = {(450, 6.0): (2.12, 0.16), (450, 20.0): (4.60, 0.15)}
CASES = {CAL: S2.OW / "segment_m071_300rpm_tube20_1way",
         (450, 6.0): S2.OW / "segment_m071_450rpm_tube20_q6_1way",
         (450, 20.0): S2.OW / "segment_m071_450rpm_tube20_q20_1way"}
CAP = 4e-3


def fields(case):
    b = json.loads((case / "bubble.json").read_text())
    ref = Path(b["src"])
    td = max((p for p in ref.iterdir() if p.is_dir() and p.name.isdigit()), key=lambda p: int(p.name))
    V = read_internal(td / "V")
    eps = np.maximum(read_internal(td / "epsilon"), 0.0)
    al = np.mean([read_internal(case / t / "alpha") for t in b["fields_used"]], axis=0)
    kl = (2 / math.sqrt(math.pi)) * math.sqrt(SK.D_O2) * (eps / SK.NU) ** 0.25
    return dict(V=V, eps=eps, al=al, kl=kl, VL=V.sum(), b=b, case=str(case.relative_to(ST)),
                ref=str(ref.relative_to(ST)) + f"/{td.name}", eps_tank=float(np.sum(eps * V) / V.sum()))


def tabulate(q):
    T = {}
    for y in S2.YH0:
        A = np.array([[K.apparent_kla(kb, ks, qb_ml_min=q, qhs_ml_min=0.0, yh0_pct_air=y, t_end_s=S1.T_END,
                                      stop_do_pct=S1.STOP_DO)["apparent_h"] for ks in S2.GS] for kb in S2.GB])
        T[y] = RegularGridInterpolator((np.log(S2.GB), np.log(S2.GS)), np.log(A), bounds_error=False, fill_value=np.nan)
    return T


class Fixed:
    name = "S2 fixed d_b"

    def __init__(self, KB):
        self.KB = KB

    def kb(self, p, th):
        return self.KB[p] * S2.D_B0 / np.asarray(th, float)

    def theta(self, p, kb):
        return S2.D_B0 * self.KB[p] / np.asarray(kb, float)


class Breakup:
    def __init__(self, F, cap):
        self.cap, self.name = cap, f"S2b break-up, cap {cap * 1e3:g} mm"
        self.tab = {p: np.array([S2B.kla_b(F[p], c, cap) for c in S2B.CG]) for p in F}

    def kb(self, p, th):
        th = np.asarray(th, float)
        return np.where(np.isfinite(th), np.exp(np.interp(np.log(th), np.log(S2B.CG), np.log(self.tab[p]))), np.nan)

    def theta(self, p, kb):
        t, kb = self.tab[p], np.asarray(kb, float)
        c = np.exp(np.interp(np.log(kb), np.log(t[::-1]), np.log(S2B.CG[::-1])))
        return np.where((kb >= t[-1]) & (kb <= t[0]) & np.isfinite(kb), c, np.nan)


def run_set(cal, model, ksurf, TQ, T1, ua):
    """cal = (kla, unc) at 300 rpm / 10 mL/min. Same generator seeds as S2."""
    rng, ru = np.random.default_rng(S2.SEED), np.random.default_rng(S2.SEED + 1)
    s1cal = json.loads((ST / "results" / "s1_surface.json").read_text())["calibration"]
    k350 = ksurf(s1cal["rpm"])[0]
    pts = [CAL, *TARGETS]
    res = []
    for y in S2.YH0:
        cs0 = float(S1.kls_of(T1, s1cal["q"], y, s1cal["kla"]) / k350)
        Z = rng.standard_normal((S2.DRAWS, 2))
        U = ru.uniform(1 - ua, 1.0, (S2.DRAWS, len(pts))) if ua > 0 else np.ones((S2.DRAWS, len(pts)))
        sgc = S2.sig(*cal)
        Mc = np.maximum(cal[0] + Z[:, 0] * sgc, 1e-3)
        cs = S1.kls_of(T1, s1cal["q"], y, np.maximum(s1cal["kla"] + Z[:, 1] * s1cal["sigma"], 1e-3)) / k350
        ks = {p: ksurf(p[0])[0] for p in pts}
        kb0 = float(S2.kb_for(TQ[CAL[1]], y, cs0 * ks[CAL], cal[0]))
        th0 = float(model.theta(CAL, kb0))
        thd = model.theta(CAL, S2.kb_for(TQ[CAL[1]], y, cs * ks[CAL], Mc) / U[:, 0])
        rows, P = [], {}
        for j, p in enumerate(TARGETS, start=1):
            meas, unc = TARGETS[p]
            sg = S2.sig(meas, unc)
            kbn, ksn = float(model.kb(p, th0)), float(cs0 * ks[p])
            run = K.apparent_kla(kbn, ksn, qb_ml_min=p[1], qhs_ml_min=0.0, yh0_pct_air=y, t_end_s=S1.T_END, stop_do_pct=S1.STOP_DO)
            ok = np.isfinite(thd)
            pred = np.full(S2.DRAWS, np.nan)
            pred[ok] = S2.app(TQ[p[1]], y, model.kb(p, thd[ok]) * U[ok, j], cs[ok] * ks[p])
            P[p] = pred
            ok &= np.isfinite(pred)
            med, lo, hi = np.percentile(pred[ok], [50, 2.5, 97.5]) if ok.any() else (np.nan,) * 3
            rows.append(dict(rpm=p[0], q_mL_min=p[1], kla=meas, unc=unc, sigma_total=sg, kLa_b_nominal=kbn, kLa_s_nominal=ksn,
                             bubble_share_pct=100 * kbn / (kbn + ksn), pred_nominal=float(run["apparent_h"]), pred_median=float(med),
                             pred_lo=float(lo), pred_hi=float(hi), miss_pct=float(100 * (med / meas - 1)),
                             miss_over_sigma=float((med - meas) / sg), flag=bool(abs(med - meas) > 2 * sg), n_ok=int(ok.sum())))
        a, b = P[(450, 20.0)], P[(450, 6.0)]
        r = a / b
        okr = np.isfinite(r)
        rq = np.percentile(r[okr], [50, 2.5, 97.5]) if okr.any() else (np.nan,) * 3
        res.append(dict(yh0_pct_air=y, cs_nominal=cs0, theta_nominal=th0, n_draws_ok=int(np.isfinite(thd).sum()), rows=rows,
                        ratio_20_6=dict(median=float(rq[0]), lo=float(rq[1]), hi=float(rq[2]))))
    return res


def main():
    miss = [str(c.relative_to(ST)) for c in CASES.values() if not (c / "bubble.json").exists()]
    if miss:
        sys.exit(f"one-way runs missing: {miss}")
    F = {p: fields(c) for p, c in CASES.items()}
    KB = {p: S2B.kla_b(F[p], 1.0, S2.D_B0) for p in F}
    tab, meta = SK.table(SK.CSV, None, "none")
    ksurf = surface_interp(tab, False)
    TQ = {q: tabulate(q) for q in sorted({p[1] for p in F})}
    T1 = S1.tabulate([10.0])
    fs = json.loads((ST / "results" / "f_status_s2.json").read_text()) if (ST / "results" / "f_status_s2.json").exists() else {}
    UA = S2.trapped_unc()[0] if str(fs.get("F300", "")).startswith("accepted") else 0.0
    f1a = S2.load_fig1a()
    sets = {"Table 2": (S2.TABLE2[300], S2.TABLE2_UNC), "Fig. 1a": f1a[300][:2]}
    models = [Fixed(KB), Breakup(F, CAP)]
    R = {(sn, m.name): run_set(cal, m, ksurf, TQ, T1, UA) for sn, cal in sets.items() for m in models}
    meas_ratio = TARGETS[(450, 20.0)][0] / TARGETS[(450, 6.0)][0]
    ru = meas_ratio * math.hypot(S2.sig(*TARGETS[(450, 20.0)]) / 4.60, S2.sig(*TARGETS[(450, 6.0)]) / 2.12)
    D = {}
    for sn in sets:
        th = [f for f in R[(sn, models[1].name)] if f["yh0_pct_air"] == 5.0][0]["theta_nominal"]
        D[sn] = {f"{p[0]}/{p[1]:g}": S2B.dstats(F[p], th, CAP) if np.isfinite(th) else {} for p in F}
    ow = {f"{p[0]} rpm, {p[1]:g} mL/min": dict(case=F[p]["case"], ref=F[p]["ref"], holdup=F[p]["b"]["holdup"],
                                               a=F[p]["b"]["a_tank_m2_m3"], balance_err_pct=F[p]["b"].get("balance_err_pct"),
                                               change_pct=F[p]["b"].get("holdup_change_last_two_halves_pct"),
                                               alpha_gt1=F[p]["b"].get("alpha_gt1_cells"), eps_tank=F[p]["eps_tank"],
                                               kLa_b_3mm=KB[p]) for p in F}
    refck = ST / "cases" / "twophase_refs" / "segment_m071_450rpm_tube20" / "checks.json"
    rck = json.loads(refck.read_text()) if refck.exists() else {}
    out = dict(generated=datetime.now().isoformat(timespec="minutes"), targets={f"{k[0]}/{k[1]:g}": v for k, v in TARGETS.items()},
               one_way=ow, ref_450=dict(status=rck.get("status"), Np_total=rck.get("Np_total"), cells=rck.get("cells")),
               kLa_s_450_source=ksurf(450)[1], trapped_unc_a=UA, measured_ratio_20_6=dict(value=meas_ratio, sigma=ru),
               results={f"{k[0]} | {k[1]}": v for k, v in R.items()}, d_stats_cap4=D)
    OUT.with_suffix(".json").write_text(json.dumps(out, indent=1, default=float))

    f = lambda x, s="{:.2f}": "-" if x is None or (isinstance(x, float) and not math.isfinite(x)) else s.format(x)  # noqa: E731
    L = ["# S3: gas-rate predictions at 450 rpm (6 and 20 mL/min)", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/s3_gas_rate.py` (results/s3_gas_rate.json). Model results against "
         "measurements not used in any calibration (a test, not a validation). Measured: Xu et al. (2017) Fig. 1a duplicates at 450 rpm, "
         "2.12 ± 0.16 h⁻¹ (6 mL/min) and 4.60 ± 0.15 h⁻¹ (20 mL/min) (KLA_PLAN_V2.md). Calibration unchanged from S2 / S2b (300 rpm, "
         "10 mL/min; Table 2 2.0 h⁻¹, separately Fig. 1a 2.18 h⁻¹). S2 (fixed d_b) and S2b (break-up, 4 mm cap) on equal footing.", "",
         f"σ_total = √(u² + (0.06 kLa)²) with u the duplicate spread; flag when |median − measured| > 2σ. Monte Carlo {S2.DRAWS} draws "
         f"(S2 seed), trapped-gas uncertainty {100 * UA:.1f} % on a (F 300). kLa_s at 450 rpm: S1 table, {ksurf(450)[1]} (400 and 500 rpm "
         "sweep values). Simulated measurement with each run's own sparge rate, no headspace flow.", "",
         "## Predictions (y_h(0) = 5 % of air), median [95 %]", "",
         "| calibration | model | 6 mL/min (meas. 2.12 ± 0.16) | miss | 20 mL/min (meas. 4.60 ± 0.15) | miss | ratio 20/6 (meas. "
         f"{meas_ratio:.2f} ± {ru:.2f}) |", "|---|---|---|---|---|---|---|"]
    for sn in sets:
        for m in models:
            fr = [x for x in R[(sn, m.name)] if x["yh0_pct_air"] == 5.0][0]
            a, b = fr["rows"]
            rr = fr["ratio_20_6"]
            cell = lambda r: (f"{r['pred_median']:.2f} [{r['pred_lo']:.2f}–{r['pred_hi']:.2f}]",  # noqa: E731
                              f"{r['miss_pct']:+.0f} %, {r['miss_over_sigma']:+.1f}σ" + (" **FLAG**" if r["flag"] else ""))
            L.append(f"| {sn} | {m.name} | {cell(a)[0]} | {cell(a)[1]} | {cell(b)[0]} | {cell(b)[1]} | "
                     f"{rr['median']:.2f} [{rr['lo']:.2f}–{rr['hi']:.2f}] |")
    L += ["", "## All y_h(0) (Table 2 calibration)", "", "| model | y_h(0) % | 6 mL/min | 20 mL/min | kLa_b / kLa_s at 6 | kLa_b / kLa_s at 20 |",
          "|---|---|---|---|---|---|"]
    for m in models:
        for fr in R[("Table 2", m.name)]:
            a, b = fr["rows"]
            L.append(f"| {m.name} | {fr['yh0_pct_air']:g} | {a['pred_median']:.2f} ({a['miss_over_sigma']:+.1f}σ) | "
                     f"{b['pred_median']:.2f} ({b['miss_over_sigma']:+.1f}σ) | {a['kLa_b_nominal']:.2f} / {a['kLa_s_nominal']:.2f} | "
                     f"{b['kLa_b_nominal']:.2f} / {b['kLa_s_nominal']:.2f} |")
    L += ["", "## One-way runs (inputs)", "", "| point | case | holdup | a (m²/m³) | kLa_b at 3 mm (h⁻¹) | gas balance | holdup change "
          "(last two halves) | α > 1 cells | mean ε (m²/s³) |", "|---|---|---|---|---|---|---|---|---|"]
    for k, v in ow.items():
        L.append(f"| {k} | `{v['case']}` | {v['holdup']:.2e} | {v['a']:.3g} | {v['kLa_b_3mm']:.3f} | {f(v['balance_err_pct'], '{:+.2f}')} % | "
                 f"{f(v['change_pct'], '{:+.2f}')} % | {v['alpha_gt1']} | {v['eps_tank']:.3g} |")
    L += ["", f"Single-phase reference at 450 rpm: `cases/twophase_refs/segment_m071_450rpm_tube20`, N_p {f(rck.get('Np_total'), '{:.3f}')}, "
          f"{rck.get('cells')} cells, checks {rck.get('status')}.", "",
          "## S2b bubble sizes (cap 4 mm, nominal C, y_h(0) 5 %)", "", "| calibration | point | volume-mean d_b (mm) | gas-weighted (mm) | "
          "Sauter (mm) | gas at the cap | gas < 2 mm |", "|---|---|---|---|---|---|---|"]
    for sn, d in D.items():
        for p, s in d.items():
            if s:
                L.append(f"| {sn} | {p} | {s['d_vol_mm']:.2f} | {s['d_gas_mm']:.2f} | {s['d_sauter_gas_mm']:.2f} | {s['capped_gas_pct']:.0f} % | "
                         f"{s['gas_below_2mm_pct']:.0f} % |")
    L += ["", "Notes: the one-way transport uses a 3 mm rise velocity at every gas rate (as at 10 mL/min); S2 rescales a at fixed holdup, "
          "S2b uses the local size only in a. No bubble-size change with gas rate (coalescence) is modelled. Xu's own correlation is "
          "not evaluated here: Table 2 gives P/V only at 300, 400 and 500 rpm.", ""]
    OUT.with_suffix(".md").write_text("\n".join(L))
    print("\n".join(L[:20]))


if __name__ == "__main__":
    main()
