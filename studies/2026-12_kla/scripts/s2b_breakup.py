#!/usr/bin/env python3
"""s2b_breakup.py: S2b, turbulence-dependent bubble size on the one-way fields (user 2026-12-07). Light job, no new runs.

Local bubble size d_b = min(C * eps^-0.4, d_cap) (Hinze-type break-up scaling, eps = local liquid dissipation from the
single-phase reference, m2/s3; d in m), cap = detachment size: 4 mm (main) and 3 mm (sensitivity). a = 6 alpha / d_b cell by
cell, alpha from the one-way runs (mean of the last 1 s of fields, as S2). Assumption: holdup roughly independent of bubble size
for 2-5 mm bubbles in water (near-constant rise velocity), so alpha is kept while d_b changes.
  kLa_b(C) = sum_cells k_L 6 alpha / d_b V / V_L,  k_L = (2 / sqrt(pi)) sqrt(D) (eps / nu)^(1/4)  (as S2)
C calibrated at 300 rpm against Table 2 (2.0 h-1) and separately Fig. 1a (2.18), through the same simulated measurement as S2
(kla_ode, 10 mL/min, no headspace flow, DO to 90 %, fit 20-80 %, y_h(0) 0 / 5 / 10 %), then 400 and 500 rpm predicted.
Monte Carlo as S2 (same generators and order of draws, so S2's fixed-d_b numbers are reproduced here side by side): S1 and S2
calibration points and the tested points perturbed by N(0, sigma_total); c_s and C refitted per draw; trapped-gas uncertainty on
a as S2 (independent U(1 - ua, 1) per speed, ua from F 300). kLa_b(C) is tabulated on a log-C grid per speed (monotone).
F 500 (when settled): one-way vs F holdup ratio 500/300 (the alpha the S2b a is built on); a itself differs by design.
Outputs: results/s2b_breakup.md, results/s2b_breakup.json. Model results vs measurements (a test, not a validation).
"""
import json
import math
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
import s2_bubbles as S2  # noqa: E402
from s2_bubbles import K, S1, SK, read_internal, surface_interp  # noqa: E402

RPMS = S2.RPMS
CAPS = (4e-3, 3e-3)
EXP = -0.4
CG = np.logspace(-6, -1, 600)            # C grid (m (m2/s3)^0.4)
OUT = ST / "results" / "s2b_breakup"
# Xu et al. (2017) own correlation (Fig. 1d) kLa = 0.31 (P/V)^0.25 G_g^0.61 with P/V from Table 2 (values: user 2026-12-07)
XU_CORR = {300: 2.12, 400: 2.63, 500: 3.11}
FIG1B = REPO_DATA = S2.REPO / "data" / "xu2017_fig1b_all.csv"


def fig1b_split():
    """Data-implied bubble part at 10 mL/min: sparger only minus headspace only (Fig. 1b), additivity approximation."""
    import csv
    rows = list(csv.DictReader(open(FIG1B)))
    d = {}
    for r in rows:
        if float(r["q_mL_min"]) == 10.0:
            d.setdefault(int(float(r["rpm"])), {})[r["gas_path"]] = (float(r["kla_h"]), float(r["reading_unc_h"]))
    out = {}
    for rpm, v in sorted(d.items()):
        if "sparger" in v and "headspace" in v:
            (ks_, us), (kh, uh) = v["sparger"], v["headspace"]
            sd = math.hypot(S2.sig(ks_, us), S2.sig(kh, uh))
            out[rpm] = dict(sparger=ks_, headspace=kh, bubble=ks_ - kh, sigma=sd, bubble_share_pct=100 * (ks_ - kh) / ks_)
    return out


def model_split(model, th, ks_fun, cs0, y, rpm):
    """Same estimator applied to the model: apparent sparger-only (Q_b 10, no headspace flow) minus apparent headspace-only
    (no sparging, headspace 10 mL/min). kLa_b at 350 rpm interpolated log-linearly in rpm between 300 and 400."""
    if rpm in RPMS:
        kb = float(model.kb(rpm, th))
    else:
        lo, hi = 300, 400
        k1, k2 = float(model.kb(lo, th)), float(model.kb(hi, th))
        kb = float(np.exp(np.interp(rpm, [lo, hi], np.log([k1, k2]))))
    ks = cs0 * ks_fun(rpm)[0]
    sp = K.apparent_kla(kb, ks, qb_ml_min=S2.QB, qhs_ml_min=0.0, yh0_pct_air=y, t_end_s=S1.T_END, stop_do_pct=S1.STOP_DO)["apparent_h"]
    hs = K.apparent_kla(0.0, ks, qb_ml_min=0.0, qhs_ml_min=10.0, yh0_pct_air=y, t_end_s=S1.T_END, stop_do_pct=S1.STOP_DO)["apparent_h"]
    return dict(kLa_b=kb, kLa_s=ks, sparger=float(sp), headspace=float(hs), bubble_est=float(sp - hs))


def fields(rpm):
    case = S2.OW / f"segment_m071_{rpm}rpm_tube20_1way"
    b = json.loads((case / "bubble.json").read_text())
    ref = Path(b["src"])
    td = max((p for p in ref.iterdir() if p.is_dir() and p.name.isdigit()), key=lambda p: int(p.name))
    V = read_internal(td / "V")
    eps = np.maximum(read_internal(td / "epsilon"), 0.0)
    al = np.mean([read_internal(case / t / "alpha") for t in b["fields_used"]], axis=0)
    kl = (2 / math.sqrt(math.pi)) * math.sqrt(SK.D_O2) * (eps / SK.NU) ** 0.25
    return dict(V=V, eps=eps, al=al, kl=kl, VL=V.sum(), case=str(case.relative_to(ST)), ref=str(ref.relative_to(ST)) + f"/{td.name}")


def dloc(Fd, C, cap):
    return np.minimum(C * np.maximum(Fd["eps"], 1e-30) ** EXP, cap)


def kla_b(Fd, C, cap):
    return float(np.sum(Fd["kl"] * 6 * Fd["al"] / dloc(Fd, C, cap) * Fd["V"]) / Fd["VL"] * 3600)


def dstats(Fd, C, cap):
    d = dloc(Fd, C, cap)
    w = Fd["al"] * Fd["V"]
    return dict(d_vol_mm=float(np.sum(d * Fd["V"]) / Fd["VL"] * 1e3), d_gas_mm=float(np.sum(d * w) / np.sum(w) * 1e3),
                d_sauter_gas_mm=float(np.sum(w) / np.sum(w / d) * 1e3),
                capped_vol_pct=float(np.sum(Fd["V"][d >= cap * (1 - 1e-9)]) / Fd["VL"] * 100),
                capped_gas_pct=float(np.sum(w[d >= cap * (1 - 1e-9)]) / np.sum(w) * 100), d_min_mm=float(d.min() * 1e3),
                gas_below_2mm_pct=float(np.sum(w[d < 2e-3]) / np.sum(w) * 100))


class Fixed:
    """S2: fixed d_b; theta = d_b (m)."""
    name = "S2 fixed d_b"

    def __init__(self, KB):
        self.KB = KB

    def kb(self, r, th):
        return self.KB[r] * S2.D_B0 / th

    def theta(self, r, kb):
        return S2.D_B0 * self.KB[r] / kb


class Breakup:
    """S2b: d_b = min(C eps^-0.4, cap); theta = C. kLa_b(C) tabulated (decreasing in C)."""

    def __init__(self, F, cap):
        self.cap, self.F = cap, F
        self.name = f"S2b break-up, cap {cap * 1e3:g} mm"
        self.tab = {r: np.array([kla_b(F[r], c, cap) for c in CG]) for r in RPMS}

    def kb(self, r, th):
        th = np.asarray(th, float)
        v = np.interp(np.log(th), np.log(CG), np.log(self.tab[r]))
        return np.where(np.isfinite(th), np.exp(v), np.nan)

    def theta(self, r, kb):
        """C giving kLa_b = kb at rpm r; NaN where kb is below the all-capped value (no C can reach it) or off the grid."""
        t = self.tab[r]
        kb = np.asarray(kb, float)
        c = np.exp(np.interp(np.log(kb), np.log(t[::-1]), np.log(CG[::-1])))
        return np.where((kb >= t[-1]) & (kb <= t[0]) & np.isfinite(kb), c, np.nan)


def run_set(data, model, ksurf, T, T1, ua, seed_rng):
    """Same draws as S2.run_set (generators seeded identically, consumed in the same order)."""
    rng = np.random.default_rng(seed_rng)
    ru = np.random.default_rng(S2.SEED + 1)
    s1cal = json.loads((ST / "results" / "s1_surface.json").read_text())["calibration"]
    k350 = ksurf(s1cal["rpm"])[0]
    rpms = list(data)
    ic = rpms.index(300)
    res = []
    for y in S2.YH0:
        cs0 = float(S1.kls_of(T1, s1cal["q"], y, s1cal["kla"]) / k350)
        meas = np.array([data[r][0] for r in rpms])
        sg = np.array([S2.sig(*data[r][:2]) for r in rpms])
        Z = rng.standard_normal((S2.DRAWS, len(rpms) + 1))
        U = ru.uniform(1 - ua, 1.0, (S2.DRAWS, len(rpms))) if ua > 0 else np.ones((S2.DRAWS, len(rpms)))
        M = np.maximum(meas + Z[:, :-1] * sg, 1e-3)
        cs = S1.kls_of(T1, s1cal["q"], y, np.maximum(s1cal["kla"] + Z[:, -1] * s1cal["sigma"], 1e-3)) / k350
        ks = {r: ksurf(r)[0] for r in rpms}
        kb0 = float(S2.kb_for(T, y, cs0 * ks[300], data[300][0]))
        th0 = float(model.theta(300, kb0))
        thd = model.theta(300, S2.kb_for(T, y, cs * ks[300], M[:, ic]) / U[:, ic])
        rows = []
        for j, r in enumerate(rpms):
            kbn = float(model.kb(r, th0))
            run = K.apparent_kla(kbn, cs0 * ks[r], qb_ml_min=S2.QB, qhs_ml_min=0.0, yh0_pct_air=y, t_end_s=S1.T_END,
                                 stop_do_pct=S1.STOP_DO)
            ok = np.isfinite(thd)
            pred = np.full(S2.DRAWS, np.nan)
            pred[ok] = S2.app(T, y, model.kb(r, thd[ok]) * U[ok, j], cs[ok] * ks[r])
            ok &= np.isfinite(pred)
            med, lo, hi = np.percentile(pred[ok], [50, 2.5, 97.5]) if ok.any() else (np.nan,) * 3
            ksn = cs0 * ks[r]
            rows.append(dict(rpm=r, kla=float(meas[j]), sigma_total=float(sg[j]), calibration=(j == ic), kLa_b_nominal=kbn,
                             kLa_s_nominal=float(ksn), bubble_share_pct=100 * kbn / (kbn + ksn), true_sum_nominal=kbn + ksn,
                             pred_nominal=float(run["apparent_h"]), pred_median=float(med), pred_lo=float(lo), pred_hi=float(hi),
                             miss_over_sigma=float((med - meas[j]) / sg[j]), flag=bool(j != ic and abs(med - meas[j]) > 2 * sg[j]),
                             n_ok=int(ok.sum())))
        res.append(dict(yh0_pct_air=y, cs_nominal=cs0, theta_nominal=th0, n_draws_ok=int(np.isfinite(thd).sum()),
                        theta_lo=float(np.nanpercentile(thd, 2.5)) if np.isfinite(thd).any() else float("nan"),
                        theta_hi=float(np.nanpercentile(thd, 97.5)) if np.isfinite(thd).any() else float("nan"), rows=rows))
    return res


def main():
    F = {r: fields(r) for r in RPMS}
    B = {r: S2.kla_b_oneway(r) for r in RPMS}
    KB = {r: B[r]["whole"]["kLa_b_h"] for r in RPMS}
    for r in RPMS:  # same kLa_b at a fixed 3 mm as S2
        assert abs(kla_b(F[r], 1.0, S2.D_B0) / KB[r] - 1) < 1e-9
    tab, meta = SK.table(SK.CSV, None, "none")
    ksurf = surface_interp(tab, False)
    T = S2.tabulate()
    T1 = S1.tabulate([10.0])
    fs = json.loads((ST / "results" / "f_status_s2.json").read_text()) if (ST / "results" / "f_status_s2.json").exists() else {}
    UA = S2.trapped_unc()[0] if str(fs.get("F300", "")).startswith("accepted") else 0.0
    f1a = S2.load_fig1a()
    sets = {"Table 2": {r: (S2.TABLE2[r], S2.TABLE2_UNC) for r in RPMS}, "Fig. 1a": {r: f1a[r][:2] for r in RPMS}}
    models = [Fixed(KB)] + [Breakup(F, c) for c in CAPS]
    R = {}
    for sn, data in sets.items():
        for m in models:
            R[(sn, m.name)] = run_set(data, m, ksurf, T, T1, UA, S2.SEED)
    # S2 reproduced?
    s2j = json.loads((ST / "results" / "s2_bubbles.json").read_text())
    rep = max(abs(a["pred_median"] - b["pred_median"]) for fa, fb in zip(R[("Table 2", models[0].name)], s2j["table2"])
              for a, b in zip(fa["rows"], fb["rows"]))
    # d_b statistics at the nominal C (y_h(0) 5 %)
    D = {}
    for sn in sets:
        for m in models[1:]:
            th = [f for f in R[(sn, m.name)] if f["yh0_pct_air"] == 5.0][0]["theta_nominal"]
            D[(sn, m.name)] = {r: dstats(F[r], th, m.cap) if np.isfinite(th) else {} for r in RPMS}
    Dfix = {sn: [f for f in R[(sn, models[0].name)] if f["yh0_pct_air"] == 5.0][0]["theta_nominal"] * 1e3 for sn in sets}
    # verdict: main model (cap 4 mm), Table 2, all y_h(0): 500 rpm within 2 sigma?
    main = models[1].name
    fixed500 = all(not f["rows"][2]["flag"] for f in R[("Table 2", main)])
    # F 500 holdup ratio
    c3, c5 = ST / "results" / "bubble_oneway_compare.json", ST / "results" / "bubble_oneway_compare_500.json"
    hr = None
    if c3.exists() and c5.exists():
        a3, a5 = json.loads(c3.read_text())["summary"], json.loads(c5.read_text())["summary"]
        hr = {reg: dict(F=a5[reg]["F"]["holdup"] / a3[reg]["F"]["holdup"], oneway=a5[reg]["oneway"]["holdup"] / a3[reg]["oneway"]["holdup"])
              for reg in a3}
        for v in hr.values():
            v["diff_pct"] = 100 * (v["oneway"] / v["F"] - 1)
    out = dict(generated=datetime.now().isoformat(timespec="minutes"), exponent=EXP, caps_mm=[c * 1e3 for c in CAPS],
               trapped_unc_a=UA, s2_reproduced_max_diff=rep, results={f"{k[0]} | {k[1]}": v for k, v in R.items()},
               d_stats={f"{k[0]} | {k[1]}": v for k, v in D.items()}, fixed_d_mm=Dfix, main_fixes_500=fixed500,
               holdup_ratio_500_300=hr, f_status=fs, xu_correlation=XU_CORR)
    # data-implied split (Fig. 1b) vs the models' splits, Table 2 calibration, y_h(0) 5 %
    fb = fig1b_split()
    SPL = {}
    for m in models[:2]:
        fit = [f for f in R[("Table 2", m.name)] if f["yh0_pct_air"] == 5.0][0]
        SPL[m.name] = {r: model_split(m, fit["theta_nominal"], ksurf, fit["cs_nominal"], 5.0, r) for r in (350, 500)}
    out.update(fig1b_split=fb, model_split=SPL)
    OUT.with_suffix(".json").write_text(json.dumps(out, indent=1, default=float))

    L = ["# S2b: turbulence-dependent bubble size (break-up scaling) on the one-way fields", "",
         f"Generated {out['generated']} by `scripts/s2b_breakup.py` (`results/s2b_breakup.json`). No new runs. Model results "
         "compared with Xu et al. (2017): one point is fitted (C at 300 rpm), the others are predictions (a test, not a validation).", "",
         "**Framing (user 2026-12-07):** S2 (fixed bubble size, the baseline) and S2b (break-up model, 4 mm cap) are reported on "
         "equal footing; the 3 mm cap is a sensitivity note only (a third of its draws cannot match the 300 rpm calibration point). "
         "Xu et al.'s own correlation is given as a third comparison. " +
         ("S2b brings 500 rpm within 2 σ of Table 2 at every y_h(0)." if fixed500 else
          "Neither model brings 500 rpm within 2 σ of Table 2; S2b narrows the miss."), "",
         "## Set-up", "",
         f"- Local bubble size d_b = min(C · ε^{EXP}, d_cap) (Hinze-type break-up scaling; ε = local liquid dissipation from the "
         "single-phase reference at each speed, m²/s³). Cap = detachment size, **4 mm (main)** and 3 mm (sensitivity). "
         "a = 6α/d_b cell by cell; k_L as S2 (Higbie / Kolmogorov, local ε).",
         "- α from the one-way runs (`cases/bubble_oneway/segment_m071_<rpm>rpm_tube20_1way`, mean of the last 1 s), unchanged. "
         "**Assumption:** the holdup is roughly independent of bubble size for 2–5 mm bubbles in water (near-constant rise "
         "velocity), so α is kept while d_b varies. Below about 2 mm this weakens (slower rise, higher holdup); the share of gas "
         "in such cells is given below.",
         "- C calibrated at 300 rpm against Table 2 (2.0 h⁻¹) and, separately, Fig. 1a (2.18 h⁻¹), through the same simulated "
         "measurement as S2 (10 mL/min, no headspace flow, DO to 90 %, fit 20–80 %, y_h(0) = 0 / 5 / 10 %); surface part as S2 "
         "(c_s from S1, refitted per draw).",
         f"- Monte Carlo as S2: {S2.DRAWS} draws, seed {S2.SEED}, same draws as S2 (S2's fixed-d_b predictions reproduced here to "
         f"{rep:.1e} h⁻¹); trapped-gas uncertainty on a {100 * UA:.1f} % as S2. Draws where no C can reach the needed kLa_b "
         "(the all-capped value is already too high) are dropped and counted; they are the draws with a low 300 rpm value, so "
         "dropping them biases C low and the predictions high (mostly the 3 mm cap). Flag: |median − measured| > 2 σ_total.", ""]
    main2 = models[:2]

    def side(sn, y=5.0):
        fx = [f for f in R[(sn, main2[0].name)] if f["yh0_pct_air"] == y][0]
        fb_ = [f for f in R[(sn, main2[1].name)] if f["yh0_pct_air"] == y][0]
        out_ = [f"**{sn}, y_h(0) = {y:.0f} % of air** (median [95 %], miss in σ_total; Xu's correlation: miss in % and σ_total):", "",
                f"| rpm | measured | S2 fixed d_b ({fx['theta_nominal'] * 1e3:.2f} mm) | S2b break-up, cap 4 mm (C {fb_['theta_nominal']:.3g}) | "
                "Xu correlation, 0.31 (P/V)^0.25 G_g^0.61 |", "|---|---|---|---|---|"]
        for a_, b_ in zip(fx["rows"], fb_["rows"]):
            c = XU_CORR[a_["rpm"]]
            cell = lambda r: (f"{r['pred_median']:.2f} [{r['pred_lo']:.2f}–{r['pred_hi']:.2f}]" +
                              (" (fit)" if r["calibration"] else f", {r['miss_over_sigma']:+.1f} σ" + (" **FLAG**" if r["flag"] else "")))  # noqa: E731
            out_.append(f"| {a_['rpm']} | {a_['kla']:.2f} | {cell(a_)} | {cell(b_)} | {c:.2f}, {100 * (c / a_['kla'] - 1):+.0f} %, "
                        f"{(c - a_['kla']) / a_['sigma_total']:+.1f} σ |")
        return out_ + [""]

    L += ["## Side by side: S2, S2b and Xu's correlation", ""]
    for sn in sets:
        L += side(sn)
    L += ["Xu's correlation (Xu et al. 2017, Fig. 1d; P/V from their Table 2; values 2.12 / 2.63 / 3.11 h⁻¹ as given by the user, "
          "not recomputed here) also under-predicts 500 rpm (−16 % against Table 2), consistent with the scatter about the fit in "
          "Xu's Fig. 1d: a single power law in P/V and G_g does not follow the rise from 400 to 500 rpm either.", ""]
    for sn in sets:
        L += [f"## {sn}: details per y_h(0)", ""]
        for y in S2.YH0:
            L += [f"**y_h(0) = {y:.0f} % of air**", "",
                  "| model | fitted parameter | rpm | measured | predicted median [95 %] | miss / σ | kLa_b | kLa_s | bubble share | flag |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
            for m in main2:
                fit = [f for f in R[(sn, m.name)] if f["yh0_pct_air"] == y][0]
                if isinstance(m, Fixed):
                    par = f"d_b {fit['theta_nominal'] * 1e3:.2f} mm"
                else:
                    par = (f"C {fit['theta_nominal']:.3g} (95 % {fit['theta_lo']:.3g}–{fit['theta_hi']:.3g}; "
                           f"{fit['n_draws_ok']}/{S2.DRAWS} draws)")
                for r in fit["rows"]:
                    L.append(f"| {m.name} | {par if r['rpm'] == 300 else ''} | {r['rpm']} | {r['kla']:.2f}{' (fit)' if r['calibration'] else ''} | "
                             f"{S2.f(r['pred_median'])} [{S2.f(r['pred_lo'])}–{S2.f(r['pred_hi'])}] | "
                             f"{'-' if r['calibration'] else S2.f(r['miss_over_sigma'], '{:+.1f}')} | {S2.f(r['kLa_b_nominal'])} | "
                             f"{r['kLa_s_nominal']:.2f} | {S2.f(r['bubble_share_pct'], '{:.0f} %')} | {'**FLAG**' if r['flag'] else ''} |")
            L.append("")
        L += [f"**Bubble size at the nominal C** ({sn}, y_h(0) = 5 %; S2 fixed d_b = {Dfix[sn]:.2f} mm at every speed):", "",
              "| model | rpm | d_b volume-mean (mm) | d_b gas-weighted (mm) | Sauter, gas-weighted (mm) | smallest (mm) | volume at cap | gas at cap | gas in d_b < 2 mm |",
              "|---|---|---|---|---|---|---|---|---|"]
        m = main2[1]
        for r in RPMS:
            d = D[(sn, m.name)][r]
            if d:
                L.append(f"| {m.name} | {r} | {d['d_vol_mm']:.2f} | {d['d_gas_mm']:.2f} | {d['d_sauter_gas_mm']:.2f} | {d['d_min_mm']:.2f} | "
                         f"{d['capped_vol_pct']:.0f} % | {d['capped_gas_pct']:.0f} % | {d['gas_below_2mm_pct']:.0f} % |")
        L.append("")
    m3 = models[2]
    sens = []
    for sn in sets:
        for f_ in R[(sn, m3.name)]:
            if f_["yh0_pct_air"] == 5.0:
                p4, p5 = f_["rows"][1], f_["rows"][2]
                sens.append(f"{sn}: 400 rpm {p4['pred_median']:.2f} ({p4['miss_over_sigma']:+.1f} σ), 500 rpm {p5['pred_median']:.2f} "
                            f"({p5['miss_over_sigma']:+.1f} σ), {f_['n_draws_ok']}/{S2.DRAWS} draws fitted")
    L += ["**Sensitivity: 3 mm cap.** " + "; ".join(sens) + " (y_h(0) 5 %). Not used further: a third of its Table 2 draws cannot "
          "match the 300 rpm calibration point (even all-capped bubbles give too much kLa_b), and dropping them biases its predictions "
          "high.", ""]
    # data-implied split
    L += ["## Bubble / surface split: data-implied (Fig. 1b) vs the models", "",
          "Data: bubble part ≈ sparger only (10 mL/min, no headspace flow) − headspace only (10 mL/min, no sparging), Fig. 1b "
          "(`data/xu2017_fig1b_all.csv`). **Additivity approximation:** it assumes the surface transfer is the same in both "
          "experiments, although the headspace composition differs (flushed with air vs fed only by the bubbles' outflow), and "
          "that the two paths add. σ = √(σ_sparger² + σ_headspace²), each σ_total as S2.", "",
          "Models: the same estimator applied to each model (simulated sparger-only measurement minus simulated headspace-only "
          "measurement with the S1 surface model), Table 2 calibration, y_h(0) 5 %. 350 rpm: kLa_b interpolated log-linearly "
          "between the 300 and 400 rpm one-way runs; 150 rpm is below the one-way runs (data only).", "",
          "Model cells: estimate (simulated sparger only / headspace only; true kLa_b).", "",
          "| rpm | sparger only | headspace only | data bubble part ± σ | data bubble share | S2 estimate | S2b estimate | S2 vs data | S2b vs data |",
          "|---|---|---|---|---|---|---|---|---|"]
    fb = out["fig1b_split"]
    for rpm, v in fb.items():
        cells = []
        for m in main2:
            sp_ = out["model_split"][m.name].get(rpm)
            cells.append((f"{sp_['bubble_est']:.2f} ({sp_['sparger']:.2f} / {sp_['headspace']:.2f}; {sp_['kLa_b']:.2f})", f"{(sp_['bubble_est'] - v['bubble']) / v['sigma']:+.1f} σ") if sp_ else ("-", "-"))
        L.append(f"| {rpm} | {v['sparger']:.2f} | {v['headspace']:.2f} | {v['bubble']:.2f} ± {v['sigma']:.2f} | {v['bubble_share_pct']:.0f} % | "
                 f"{cells[0][0]} | {cells[1][0]} | {cells[0][1]} | {cells[1][1]} |")
    L += ["", "Data rise of the bubble part from 350 to 500 rpm: " +
          (f"{100 * (fb[500]['bubble'] / fb[350]['bubble'] - 1):+.0f} % (headspace only {100 * (fb[500]['headspace'] / fb[350]['headspace'] - 1):+.0f} %, "
           f"sparger only {100 * (fb[500]['sparger'] / fb[350]['sparger'] - 1):+.0f} %); S2 " +
           f"{100 * (out['model_split'][main2[0].name][500]['bubble_est'] / out['model_split'][main2[0].name][350]['bubble_est'] - 1):+.0f} %, S2b "
           f"{100 * (out['model_split'][main2[1].name][500]['bubble_est'] / out['model_split'][main2[1].name][350]['bubble_est'] - 1):+.0f} % "
           "(estimates). The models' simulated headspace-only values match Fig. 1b (surface part: S1 calibrated at 350 rpm, "
           f"predicted at 500 rpm {out['model_split'][main2[0].name][500]['headspace']:.2f} vs {fb[500]['headspace']:.2f}), so under "
           "additivity the 500 rpm shortfall lies in the bubble part." if 350 in fb and 500 in fb else "-"), ""]
    L += ["## Two-phase F 500: holdup ratio 500/300, F vs one-way (headline check)", "",
          "**Hypothesis tested:** at higher speed the impellers capture and recirculate bubbles, raising the holdup more (or "
          "lowering it less) than the one-way model, which has a fixed slip and no momentum coupling, can show. If F's holdup "
          "ratio 500/300 is clearly above the one-way ratio, the one-way model under-predicts the speed trend of the bubble part, "
          "for S2 and S2b alike (both use the one-way α).", ""]
    if hr:
        L += ["| region | F 500/300 | one-way 500/300 | one-way vs F |", "|---|---|---|---|"]
        L += [f"| {reg} | {v['F']:.3f} | {v['oneway']:.3f} | {v['diff_pct']:+.1f} % |" for reg, v in hr.items()]
        L += ["", "(F's own a uses a fixed 3 mm size, so its a ratio is not the S2b a ratio; the holdup ratio is the like-for-like "
              "test of the α both models use.)", ""]
    else:
        L += [(f"F 500 (500 rpm two-phase): {fs['F500']}" if str(fs.get('F500', '')).startswith('not usable') else
               f"Pending: F 500 is {fs.get('F500', 'not started')}; added here when it settles."), ""]
        if str(fs.get('F500', '')).startswith('not usable'):
            from f500_lower_bound import lower_bound_lines
            L += lower_bound_lines("###")
    L += ["## Notes", "",
          "- The exponent −0.4 is the Hinze scaling for break-up in isotropic turbulence (d_max ∝ (σ/ρ)^0.6 ε^−0.4); C lumps "
          "surface tension, density and the ratio of mean to maximum size, and is fitted. The cap stands for the detachment "
          "size at the sparge outlet in low-ε regions.",
          "- ε is the single-phase RANS dissipation on mesh 0.71, which reads N_p about 10 % low (results/meshstudy4_report.md); "
          "an overall scale error in ε is absorbed by C, a spatial one is not.",
          "- Bubble and surface parts are the nominal values that enter the simulated measurement; their sum is the 'true' kLa, "
          "the measurement reads lower because the headspace starts low in oxygen (S2).",
          "- Model results vs digitised and tabulated measurements; nothing here is validated."]
    OUT.with_suffix(".md").write_text("\n".join(L) + "\n")
    print(f"written {OUT.with_suffix('.md')}; S2 reproduced to {rep:.1e}; 500 rpm fixed by cap 4 mm: {fixed500}")


if __name__ == "__main__":
    main()
