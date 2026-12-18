#!/usr/bin/env python3
"""s2_bubbles.py: S2 bubble calibration from the one-way runs on the moved outlet (user 2026-12-07).

kLa_b per speed (300, 400, 500 rpm): one-way bubble runs cases/bubble_oneway/segment_m071_<rpm>rpm_tube20_1way (mesh 0.71,
sparge outlet r 20 mm, d_b 3 mm), gas field = mean of the written alpha fields of the last 1 s (bubble.json fields_used); liquid
eps per cell from the single-phase reference (cases/twophase_refs/segment_m071_<rpm>rpm_tube20, latest time).
  kLa_b = sum_cells k_L a V / V_L,  a = 6 alpha / d_b,  k_L = (2 / sqrt(pi)) sqrt(D) (eps / nu)^(1/4)
  (Higbie / Kolmogorov form, Xing et al. 2024 Eq. 5; D 3.05e-9 m2/s, nu 6.96e-7 m2/s as surface_kl.py). V_L = mesh volume.
  Nominal: whole tank; sensitivity: without the one-way outlet cells (alpha > 1).
Surface: kLa_s = c_s x (kLa_s per unit c_s at that speed) from S1 (surface_kl.table: step C, mesh 1.41, OLD tube, steady
variant; c_s from S1's calibration point, refitted per Monte Carlo draw with s1_surface's own tabulation).
Simulated measurement: kla_ode.py, sparge Q_b 10 mL/min of air, no headspace flow (Table 2 condition), V_h 150 mL, V_L 200 mL,
DO(0) 0, 12 s samples, run until DO > 90 % (cap 8 h), fit 20-80 %; y_h(0) = 0, 5, 10 % of air.
Calibration: d_b at 300 rpm against Table 2 (2.0 h-1), rescaling a = 6 alpha / d_b at fixed holdup (assumption: holdup roughly
independent of bubble size for 2-5 mm bubbles in water, near-constant rise velocity), i.e. kLa_b(d) = kLa_b(3 mm) x 3 mm / d.
Predictions: 400 and 500 rpm against Table 2 (2.4, 3.7 h-1). Second data set: Fig. 1a at 10 mL/min (data/xu2017_fig1a.csv):
(i) the Table-2 calibration compared with it, (ii) calibrated on its own 300 rpm value and predicting its 400 and 500.
Uncertainty as S1: sigma_total = sqrt(reading^2 + (0.06 kLa)^2); Table 2 reading uncertainty 0.03 h-1 (values given to 0.1:
rounding +-0.05, uniform -> 0.03). Monte Carlo 500 draws: S1 calibration point, the S2 calibration point and every tested point
perturbed by N(0, sigma_total); c_s and d_b refitted per draw; flag when |median - measured| > 2 sigma_total.
Speed: apparent kLa tabulated on a (kLa_b, kLa_s) log grid per y_h(0), checked against direct runs.
Also: the one-way vs two-phase check (results/bubble_oneway_compare.json, if valid for the moved-outlet F) and F's status
(results/f_status_s2.json, written by queue_20261207.py).
Outputs: results/s2_bubbles.md, results/s2_bubbles.json. Model results vs measurements (a test, not a validation).
"""
import csv
import json
import math
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
ST = HERE.parent
REPO = ST.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "scripts" / "post"))
import kla_ode as K  # noqa: E402
import s1_surface as S1  # noqa: E402
import surface_kl as SK  # noqa: E402
from fit_s1 import surface_interp  # noqa: E402
from foamio import read_internal  # noqa: E402

RPMS = (300, 400, 500)
OW = ST / "cases" / "bubble_oneway"
REFS = ST / "cases" / "twophase_refs"
D_B0 = 3e-3
QB = 10.0
TABLE2 = {300: 2.0, 400: 2.4, 500: 3.7}
TABLE2_UNC = 0.03
YH0 = S1.YH0
DRAWS = 500
SEED = 20261207
GB = np.logspace(np.log10(0.05), np.log10(20.0), 70)      # kLa_b grid (h-1)
GS = np.logspace(np.log10(0.2), np.log10(6.0), 30)        # kLa_s grid (h-1)
OUT = ST / "results" / "s2_bubbles"
F300 = ST / "cases" / "twophase" / "segment_m071_300rpm_tube20_2p"
TRAP_T0 = 0.8   # s: F 300's trapped-gas share levelled off from here (10.4-11 %; user 2026-12-07)


def trapped_unc():
    """Relative difference in a between F 300's whole-tank and without-trapped-cells values after settling (user 2026-12-07:
    carry it as an uncertainty in S2). Returns (fraction, n_fields, rows)."""
    o = json.loads((F300 / "twophase.json").read_text())
    rows = [r for r in o["trapped"] if r["t"] >= TRAP_T0 - 1e-9]
    return float(np.mean([1 - r["a_excl"] / r["a"] for r in rows])), len(rows), rows


def sig(kla, unc):
    return float(math.hypot(unc, S1.SCATTER * kla))


def kla_b_oneway(rpm):
    case = OW / f"segment_m071_{rpm}rpm_tube20_1way"
    b = json.loads((case / "bubble.json").read_text())
    ref = Path(b["src"])
    td = max((p for p in ref.iterdir() if p.is_dir() and p.name.isdigit()), key=lambda p: int(p.name))
    V = read_internal(td / "V")
    eps = read_internal(td / "epsilon")
    al = np.mean([read_internal(case / t / "alpha") for t in b["fields_used"]], axis=0)
    kl = (2 / math.sqrt(math.pi)) * math.sqrt(SK.D_O2) * (np.maximum(eps, 0) / SK.NU) ** 0.25
    a = 6 * al / D_B0
    VL = V.sum()
    out = {}
    for tag, m in (("whole", np.ones_like(al, bool)), ("excl_outlet", al <= 1.0)):
        out[tag] = dict(kLa_b_h=float(np.sum(kl[m] * a[m] * V[m]) / VL * 3600), holdup=float(np.sum(al[m] * V[m]) / VL),
                        a_m2_m3=float(np.sum(a[m] * V[m]) / VL),
                        kL_gas_weighted_m_s=float(np.sum(kl[m] * al[m] * V[m]) / max(np.sum(al[m] * V[m]), 1e-30)))
    out.update(case=str(case.relative_to(ST)), ref=str(ref.relative_to(ST)) + f"/{td.name}", fields=b["fields_used"],
               n_outlet_cells=int((al > 1).sum()), eps_tank=float(np.sum(eps * V) / VL), bubble_json_holdup=b["holdup"],
               bubble_json_a=b["a_tank_m2_m3"])
    return out


def tabulate():
    T = {}
    for y in YH0:
        A = np.array([[K.apparent_kla(kb, ks, qb_ml_min=QB, qhs_ml_min=0.0, yh0_pct_air=y, t_end_s=S1.T_END,
                                      stop_do_pct=S1.STOP_DO)["apparent_h"] for ks in GS] for kb in GB])
        T[y] = RegularGridInterpolator((np.log(GB), np.log(GS)), np.log(A), bounds_error=False, fill_value=np.nan)
    return T


def app(T, y, kb, ks):
    kb, ks = np.broadcast_arrays(np.asarray(kb, float), np.asarray(ks, float))
    return np.exp(T[y](np.c_[np.log(kb.ravel()), np.log(ks.ravel())])).reshape(kb.shape)


def check_tab(T):
    worst = 0.0
    for y in YH0:
        for kb, ks in ((0.5, 0.4), (1.5, 0.6), (3.0, 1.0), (6.0, 2.0)):
            d = K.apparent_kla(kb, ks, qb_ml_min=QB, qhs_ml_min=0.0, yh0_pct_air=y, t_end_s=S1.T_END, stop_do_pct=S1.STOP_DO)["apparent_h"]
            worst = max(worst, abs(float(app(T, y, kb, ks)) / d - 1))
    return worst


def kb_for(T, y, ks, target):
    """kLa_b that makes the simulated apparent kLa equal target at surface kLa_s (vectorised by bisection on the grid)."""
    ks, target = np.broadcast_arrays(np.asarray(ks, float), np.asarray(target, float))
    lo, hi = np.full(ks.shape, GB[0]), np.full(ks.shape, GB[-1])
    for _ in range(50):
        mid = np.sqrt(lo * hi)
        f = app(T, y, mid, ks) - target
        lo, hi = np.where(f < 0, mid, lo), np.where(f < 0, hi, mid)
    kb = np.sqrt(lo * hi)
    bad = (app(T, y, GB[0], ks) > target) | (app(T, y, GB[-1], ks) < target) | ~np.isfinite(app(T, y, kb, ks))
    return np.where(bad, np.nan, kb)


def load_fig1a():
    rows = [r for r in csv.DictReader(open(REPO / "data" / "xu2017_fig1a.csv")) if float(r["q_sparge_mL_min"]) == QB]
    return {int(float(r["rpm"])): (float(r["kla_h"]), float(r["reading_unc_h"]), r.get("note", "")) for r in rows
            if int(float(r["rpm"])) in RPMS}


def run_set(name, data, cal_rpm, KB, ksurf, T, T1, rng, ua=0.0):
    """data {rpm: (kla, unc)}; calibrate on cal_rpm, predict the rest. Returns per y_h(0) results.
    ua: trapped-gas uncertainty on a (fraction). Per draw and speed, kLa_b is multiplied by an independent U(1 - ua, 1) factor
    (true a between F's without-trapped value and its whole-tank upper bound). Independent across speeds: a common factor would
    cancel in the d_b calibration, so this is the conservative case. Drawn from its own generator, so the other draws are unchanged."""
    ru = np.random.default_rng(SEED + 1)
    s1cal = json.loads((ST / "results" / "s1_surface.json").read_text())["calibration"]
    res = []
    k350, _ = ksurf(s1cal["rpm"])
    for y in YH0:
        cs0 = float(S1.kls_of(T1, s1cal["q"], y, s1cal["kla"]) / k350)
        rpms = list(data)
        meas = np.array([data[r][0] for r in rpms])
        sg = np.array([sig(*data[r][:2]) for r in rpms])
        Z = rng.standard_normal((DRAWS, len(rpms) + 1))
        U = ru.uniform(1 - ua, 1.0, (DRAWS, len(rpms))) if ua > 0 else np.ones((DRAWS, len(rpms)))
        M = np.maximum(meas + Z[:, :-1] * sg, 1e-3)
        s1m = np.maximum(s1cal["kla"] + Z[:, -1] * s1cal["sigma"], 1e-3)
        cs = S1.kls_of(T1, s1cal["q"], y, s1m) / k350
        ic = rpms.index(cal_rpm)
        ks_cal = ksurf(cal_rpm)[0]
        kb0 = float(kb_for(T, y, cs0 * ks_cal, data[cal_rpm][0]))
        d0 = D_B0 * KB[cal_rpm] / kb0
        kbd = kb_for(T, y, cs * ks_cal, M[:, ic])
        dd = D_B0 * KB[cal_rpm] * U[:, ic] / kbd
        rows = []
        for j, r in enumerate(rpms):
            ks_r = ksurf(r)[0]
            kb_nom = KB[r] * D_B0 / d0
            run = K.apparent_kla(kb_nom, cs0 * ks_r, qb_ml_min=QB, qhs_ml_min=0.0, yh0_pct_air=y, t_end_s=S1.T_END, stop_do_pct=S1.STOP_DO)
            pred = app(T, y, KB[r] * U[:, j] * D_B0 / dd, cs * ks_r)
            ok = np.isfinite(pred)
            med, lo, hi = np.percentile(pred[ok], [50, 2.5, 97.5]) if ok.any() else (np.nan,) * 3
            rows.append(dict(rpm=r, kla=float(meas[j]), reading_unc=data[r][1], sigma_total=float(sg[j]), calibration=(j == ic),
                             kLa_b_3mm=KB[r], kLa_b_nominal=float(kb_nom), kLa_s_nominal=float(cs0 * ks_r),
                             true_sum_nominal=float(kb_nom + cs0 * ks_r), pred_nominal=float(run["apparent_h"]),
                             pred_median=float(med), pred_lo=float(lo), pred_hi=float(hi), miss=float(med - meas[j]),
                             miss_over_sigma=float((med - meas[j]) / sg[j]),
                             flag=bool(j != ic and abs(med - meas[j]) > 2 * sg[j]),
                             share_within_2sigma=float(np.mean(np.abs(pred[ok] - M[ok, j]) <= 2 * sg[j])) if ok.any() else float("nan"),
                             n_ok=int(ok.sum()), run_h=run.get("t_stop_s", float("nan")) / 3600, reached_stop_do=run.get("stopped")))
        okd = np.isfinite(dd)
        res.append(dict(set=name, yh0_pct_air=y, cs_nominal=cs0, d_b_nominal_mm=d0 * 1e3, kLa_b_cal=kb0,
                        d_b_median_mm=float(np.nanmedian(dd) * 1e3), d_b_lo_mm=float(np.nanpercentile(dd, 2.5) * 1e3),
                        d_b_hi_mm=float(np.nanpercentile(dd, 97.5) * 1e3), n_draws_ok=int(okd.sum()),
                        cs_lo=float(np.nanpercentile(cs, 2.5)), cs_hi=float(np.nanpercentile(cs, 97.5)), rows=rows))
    return res


def compare_vs(res, other):
    """Predictions of a fit (res rows) against another data set {rpm: (kla, unc)}."""
    out = []
    for fit in res:
        for r in fit["rows"]:
            k, u = other[r["rpm"]][:2]
            s = sig(k, u)
            out.append(dict(yh0_pct_air=fit["yh0_pct_air"], rpm=r["rpm"], kla=k, sigma_total=s, pred_median=r["pred_median"],
                            miss=r["pred_median"] - k, miss_over_sigma=(r["pred_median"] - k) / s, flag=abs(r["pred_median"] - k) > 2 * s))
    return out


def f(x, s="{:.2f}"):
    return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else s.format(x)


def main():
    B = {r: kla_b_oneway(r) for r in RPMS}
    KB = {r: B[r]["whole"]["kLa_b_h"] for r in RPMS}
    KBx = {r: B[r]["excl_outlet"]["kLa_b_h"] for r in RPMS}
    tab, meta = SK.table(SK.CSV, None, "none")
    ksurf = surface_interp(tab, False)
    T = tabulate()
    terr = check_tab(T)
    T1 = S1.tabulate([10.0])
    t2 = {r: (TABLE2[r], TABLE2_UNC) for r in RPMS}
    f1a = load_fig1a()
    fs = json.loads((ST / "results" / "f_status_s2.json").read_text()) if (ST / "results" / "f_status_s2.json").exists() else {}
    f300_ok = str(fs.get("F300", "")).startswith("accepted")
    UA, n_ua, ua_rows = trapped_unc() if f300_ok else (0.0, 0, [])
    rng = np.random.default_rng(SEED)
    res_t2 = run_set("Table 2", t2, 300, KB, ksurf, T, T1, rng, UA)
    rng = np.random.default_rng(SEED)
    res_t2_nou = run_set("Table 2, no trapped-gas uncertainty", t2, 300, KB, ksurf, T, T1, rng, 0.0) if UA > 0 else res_t2
    rng = np.random.default_rng(SEED)
    res_t2x = run_set("Table 2, kLa_b without outlet cells", t2, 300, KBx, ksurf, T, T1, rng, UA)
    rng = np.random.default_rng(SEED)
    res_f1a = run_set("Fig. 1a", {r: f1a[r][:2] for r in RPMS}, 300, KB, ksurf, T, T1, rng, UA)
    vs_f1a = compare_vs(res_t2, f1a)
    oc = ST / "results" / "bubble_oneway_compare.json"
    chk = json.loads(oc.read_text()) if oc.exists() else None
    chk_valid = bool(chk and "tube20" in str(chk.get("two_phase", "")) and "INVALID" not in
                     (ST / "results" / "bubble_oneway_compare.md").read_text()[:200]) if chk else False
    o5 = ST / "results" / "bubble_oneway_compare_500.json"
    chk5 = json.loads(o5.read_text()) if o5.exists() and chk_valid else None
    ratio = None
    if chk5:
        ratio = {}
        for reg in chk["summary"]:
            F3, F5 = chk["summary"][reg]["F"], chk5["summary"][reg]["F"]
            B3, B5 = chk["summary"][reg]["oneway"], chk5["summary"][reg]["oneway"]
            ratio[reg] = {q: dict(F=F5[q] / F3[q], oneway=B5[q] / B3[q], diff_pct=100 * ((B5[q] / B3[q]) / (F5[q] / F3[q]) - 1))
                          for q in ("holdup", "a")}
        ratio_pass = all(abs(v["a"]["diff_pct"]) <= 15 for v in ratio.values())
    out = dict(generated=datetime.now().isoformat(timespec="minutes"), kLa_b_oneway=B, surface=meta, tab_max_rel_err=terr,
               table2=res_t2, table2_excl_outlet=res_t2x, fig1a=res_f1a, table2_fit_vs_fig1a=vs_f1a, draws=DRAWS, seed=SEED,
               oneway_check_valid=chk_valid, f_status=fs, trapped_unc_a=UA, trapped_unc_fields=n_ua,
               table2_no_trapped_unc=res_t2_nou, ratio_500_300=ratio, ratio_500_300_pass=(ratio_pass if ratio else None))
    OUT.with_suffix(".json").write_text(json.dumps(out, indent=1, default=float))

    L = ["# S2: bubble calibration (d_b) from the one-way runs, moved sparge outlet", "",
         f"Generated {out['generated']} by `scripts/s2_bubbles.py` (`results/s2_bubbles.json`). Model results compared with Xu et "
         "al. (2017): one point is fitted (d_b at 300 rpm), the others are predictions (a test, not a validation).", "",
         "**Status:** " + ("one-way model checked against two-phase F at 300 rpm (model-to-model, within 15 %; with the trapped-gas "
                           "caveat below); speed trend " + ("checked at 500 rpm (see the ratio check)" if ratio else "to be checked at 500 rpm (F 500 pending)")
                           if f300_ok and chk_valid else "one-way model, unvalidated against two-phase") + ".", "",
         "## Set-up", "",
         "- **Bubbles:** one-way bubble runs on the mesh-0.71 single-phase flow with the sparge-tube outlet moved to r = 20 mm "
         "(`cases/bubble_oneway/segment_m071_<rpm>rpm_tube20_1way`; segment outline, probe, 200 mL, 10 mL/min, d_b 3 mm, "
         "linear transport with a fixed slip). Gas field: mean of the fields written in the last 1 s. ε per cell from the "
         "single-phase reference (`cases/twophase_refs/segment_m071_<rpm>rpm_tube20`).",
         "- kLa_b = Σ k_L a V / V_L with a = 6α/d_b and k_L = (2/√π) √D (ε/ν)^¼ (Higbie / Kolmogorov, Xing et al. 2024 Eq. 5; "
         "D 3.05e-9 m²/s, ν 6.96e-7 m²/s). V_L = meshed liquid volume.",
         f"- **Surface:** kLa_s = c_s × (S1's kLa_s per unit c_s at the speed): step C, mesh 1.41, **old sparge tube** "
         f"(`{Path(meta['csv']).name}`, {meta['planform']} outline, steady variant). The tube changes N_p by under 2 % (bridge runs; "
         "moved vs old outlet at 300 rpm on mesh 0.71: −0.58 %, `results/tube_move_np.json`). c_s from S1 (0.0665 at every y_h(0)), "
         "refitted per Monte Carlo draw on S1's perturbed calibration point.",
         "- **Simulated measurement** (`scripts/kla_ode.py`): air sparged at 10 mL/min, no headspace flow (Table 2 condition), "
         "V_h 150 mL, V_L 200 mL, DO(0) 0, 12 s samples, run until DO > 90 % (cap 8 h; Xu's stopping rule), slope of ln(100 − DO) "
         f"over 20–80 %; y_h(0) = 0, 5, 10 % of air. Apparent kLa tabulated on a (kLa_b, kLa_s) grid; largest difference from "
         f"direct runs {terr * 100:.2f} %.",
         "- **Calibration:** d_b at 300 rpm so that the simulated measurement gives Table 2's 2.0 h⁻¹, rescaling a = 6α/d_b at "
         "fixed holdup: kLa_b(d_b) = kLa_b(3 mm) × 3 mm / d_b. **Assumption:** the holdup is roughly independent of bubble size, "
         "which holds approximately for 2–5 mm bubbles in water (their rise velocity is nearly constant). The same d_b is used at "
         "400 and 500 rpm (no retuning).",
         f"- **Uncertainty (as S1):** σ_total = √(reading² + (0.06 kLa)²). Table 2 reading uncertainty {TABLE2_UNC} h⁻¹ (values given "
         "to 0.1 h⁻¹: rounding ±0.05, uniform). Fig. 1a reading uncertainties from `data/xu2017_fig1a.csv`. Monte Carlo "
         f"{DRAWS} draws (seed {SEED}): S1's calibration point, the S2 calibration point and every tested point perturbed by "
         "N(0, σ_total); c_s and d_b refitted per draw. Flag: |median − measured| > 2 σ_total." +
         (f" **Trapped-gas uncertainty on a ({100 * UA:.1f} %):** per draw and speed, kLa_b × U(1 − {UA:.3f}, 1), independent across "
          "speeds (true a between F 300's without-trapped value and its whole-tank upper bound; a common factor would cancel in the "
          "d_b calibration, so independent factors are the conservative case). Intervals without it: see the comparison below the "
          "Table 2 results." if UA > 0 else ""), "",
         "## Bubble kLa from the one-way runs (d_b = 3 mm)", "",
         "| rpm | holdup | a (m²/m³) | k_L, gas-weighted (m/s) | **kLa_b (h⁻¹)** | kLa_b without outlet cells | outlet cells (α > 1) | tank ε (m²/s³) |",
         "|---|---|---|---|---|---|---|---|"]
    for r in RPMS:
        w, x = B[r]["whole"], B[r]["excl_outlet"]
        L.append(f"| {r} | {w['holdup']:.3e} | {w['a_m2_m3']:.3g} | {w['kL_gas_weighted_m_s']:.3g} | **{w['kLa_b_h']:.3f}** | "
                 f"{x['kLa_b_h']:.3f} | {B[r]['n_outlet_cells']} | {B[r]['eps_tank']:.3g} |")
    L += ["", f"Holdup and a match `bubble.json` (300 rpm: {B[300]['bubble_json_holdup']:.3e}, {B[300]['bubble_json_a']:.3g} m²/m³).", ""]

    def table(res, title, data_label):
        L.extend([f"## {title}", ""])
        for fit in res:
            L.append(f"**y_h(0) = {fit['yh0_pct_air']:.0f} % of air:** c_s {fit['cs_nominal']:.4f} (95 % {fit['cs_lo']:.4f}–{fit['cs_hi']:.4f}); "
                     f"**d_b = {fit['d_b_nominal_mm']:.2f} mm** (median {fit['d_b_median_mm']:.2f}, 95 % {fit['d_b_lo_mm']:.2f}–{fit['d_b_hi_mm']:.2f} mm; "
                     f"{fit['n_draws_ok']} of {DRAWS} draws fitted).")
            L.extend(["", f"| rpm | {data_label} (h⁻¹) | σ_total | kLa_b | kLa_s | true sum | simulated (nominal) | median [95 %] | miss / σ | within 2σ (draws) | run (h) | flag |",
                      "|---|---|---|---|---|---|---|---|---|---|---|---|"])
            for r in fit["rows"]:
                L.append(f"| {r['rpm']} | {r['kla']:.2f}{' (fit)' if r['calibration'] else ''} | {r['sigma_total']:.2f} | {r['kLa_b_nominal']:.2f} | "
                         f"{r['kLa_s_nominal']:.2f} | {r['true_sum_nominal']:.2f} | {r['pred_nominal']:.2f} | {r['pred_median']:.2f} "
                         f"[{r['pred_lo']:.2f}–{r['pred_hi']:.2f}] | {'-' if r['calibration'] else f'{r['miss_over_sigma']:+.1f}'} | "
                         f"{'-' if r['calibration'] else f'{100 * r['share_within_2sigma']:.0f} %'} | {r['run_h']:.2f} | "
                         f"{'**FLAG**' if r['flag'] else ''} |")
            L.append("")
    table(res_t2, "Table 2 (primary target): calibrate at 300 rpm, predict 400 and 500 rpm", "Table 2")
    if UA > 0:
        L += ["**Effect of the trapped-gas uncertainty** (Table 2, median [95 %]):", "",
              "| y_h(0) | rpm | with | without |", "|---|---|---|---|"]
        for a_, b_ in zip(res_t2, res_t2_nou):
            for ra, rb in zip(a_["rows"], b_["rows"]):
                if not ra["calibration"]:
                    L.append(f"| {a_['yh0_pct_air']:.0f} % | {ra['rpm']} | {ra['pred_median']:.2f} [{ra['pred_lo']:.2f}–{ra['pred_hi']:.2f}] | "
                             f"{rb['pred_median']:.2f} [{rb['pred_lo']:.2f}–{rb['pred_hi']:.2f}] |")
        L.append("")
    # diagnostic: the d_b each speed would need on its own (nominal; not a fit used anywhere)
    s1c = json.loads((ST / "results" / "s1_surface.json").read_text())["calibration"]
    L += ["**Diagnostic: d_b that each speed would need on its own** (nominal, Table 2; shows the speed trend the single d_b "
          "cannot follow):", "", "| y_h(0) | 300 rpm | 400 rpm | 500 rpm | kLa_b needed at 500 rpm (h⁻¹) vs one-way 3 mm value |",
          "|---|---|---|---|---|"]
    need = {}
    for y in YH0:
        cs0 = float(S1.kls_of(T1, s1c["q"], y, s1c["kla"]) / ksurf(s1c["rpm"])[0])
        kbn = {r: float(kb_for(T, y, cs0 * ksurf(r)[0], TABLE2[r])) for r in RPMS}
        need[y] = {r: D_B0 * KB[r] / kbn[r] * 1e3 for r in RPMS}
        L.append(f"| {y:.0f} % | " + " | ".join(f"{need[y][r]:.2f} mm" for r in RPMS) + f" | {kbn[500]:.2f} vs {KB[500]:.2f} |")
    out["d_b_needed_mm"] = need
    OUT.with_suffix(".json").write_text(json.dumps(out, indent=1, default=float))
    L += [""]
    L += ["## Second data set: Fig. 1a at 10 mL/min", "",
          "Fig. 1a values at the same conditions (" + ", ".join(f"{r} rpm {f1a[r][0]:.2f} ± {f1a[r][1]:.2f}" for r in RPMS) +
          " h⁻¹; `data/xu2017_fig1a.csv`) differ from Table 2 by 3–10 % (Xu's reproducibility is ±10 %).", "",
          "(i) The Table-2 calibration against the Fig. 1a values:", "",
          "| y_h(0) | rpm | Fig. 1a | σ_total | Table-2 fit, median | miss / σ | flag |", "|---|---|---|---|---|---|---|"]
    L += [f"| {v['yh0_pct_air']:.0f} % | {v['rpm']} | {v['kla']:.2f} | {v['sigma_total']:.2f} | {v['pred_median']:.2f} | "
          f"{v['miss_over_sigma']:+.1f} | {'**FLAG**' if v['flag'] else ''} |" for v in vs_f1a]
    L += [""]
    table(res_f1a, "(ii) Fig. 1a: calibrated on its own 300 rpm value, predicting 400 and 500 rpm", "Fig. 1a")
    L += ["## Sensitivity: kLa_b without the one-way outlet cells", "",
          "The one-way model holds gas at α > 1 in a few cells at the outlet (forced inflow, linear transport). Leaving them out:", "",
          "| y_h(0) | d_b (mm) | 400 rpm median | 500 rpm median |", "|---|---|---|---|"]
    for fit, fx in zip(res_t2, res_t2x):
        p = {r["rpm"]: r for r in fx["rows"]}
        L.append(f"| {fit['yh0_pct_air']:.0f} % | {fx['d_b_nominal_mm']:.2f} (whole tank {fit['d_b_nominal_mm']:.2f}) | "
                 f"{p[400]['pred_median']:.2f} | {p[500]['pred_median']:.2f} |")
    L += ["", "## One-way vs two-phase", ""]
    if chk_valid and f300_ok:
        Sm = chk["summary"]
        w, x = Sm["whole tank"], Sm["without outlet, inlet and trapped cells"]
        L += ["F 300 (two-phase, moved outlet, fix attempt 1 with no blending) ran without a crash to t = "
              f"{fs.get('t_end', 1.28):.2f} s and met the 2 % stop rule. **Accepted with a caveat (user 2026-12-07):** the trapped-gas "
              "share (gas in cells with α > 0.3, excluding the inlet's own face cells) levelled off at 10.4–11 % from 0.8 s "
              "(about 230 cells, stable), just above the 10 % limit. That limit was a heuristic set for this check, not a physical "
              "criterion. Main result: the values without trapped cells; whole-tank values: upper bound "
              f"(`cases/twophase/{F300.name}/twophase_report.md`):", "",
              "| F 300 | holdup | a (m²/m³) |", "|---|---|---|",
              f"| without trapped and inlet cells (main) | {ua_rows[-1]['holdup_excl']:.2e} | {ua_rows[-1]['a_excl']:.2f} |",
              f"| whole tank (upper bound) | {ua_rows[-1]['holdup']:.2e} | {ua_rows[-1]['a']:.2f} |", "",
              f"(last written field, t = {ua_rows[-1]['t']:.2f} s; the difference in a, {100 * UA:.1f} % mean over {n_ua} fields from "
              f"{TRAP_T0} s, is carried as an uncertainty above.)", "",
              f"One-way vs two-phase at 300 rpm (`results/bubble_oneway_compare.md`: holdup and a by height, with and without outlet, "
              f"inlet and trapped cells; 15 % rule; F fields {', '.join(chk['fields_F'])} s): **one-way {'passes' if chk['rule']['pass'] else 'FAILS'}.**", "",
              "| region | holdup one-way / F | a one-way / F |", "|---|---|---|",
              f"| whole tank | {100 * (w['ratio_holdup'] - 1):+.0f} % | {100 * (w['ratio_a'] - 1):+.0f} % |",
              f"| without outlet, inlet and trapped cells ({chk['n_excluded']}) | {100 * (x['ratio_holdup'] - 1):+.0f} % | {100 * (x['ratio_a'] - 1):+.0f} % |", "",
              "This is a model-to-model check (F is not measured data). The d_b calibration at 300 rpm absorbs any overall offset in a, "
              "so the 300 rpm agreement supports the level of the one-way gas field but not its speed trend; the trend is tested by "
              "F 500 (ratio a(500)/a(300), F vs one-way).", "",
              "### Speed trend at 500 rpm (headline check): holdup ratio 500/300, F vs one-way", "",
              "**Hypothesis tested:** at higher speed the impellers capture and recirculate bubbles, raising the holdup more (or "
              "lowering it less) than the one-way model (fixed slip, no momentum coupling) shows. If F's holdup ratio 500/300 is "
              "clearly above the one-way ratio, the one-way model under-predicts the speed trend of the bubble part, for S2 and S2b "
              "alike. The a ratio is also given (for F, a ∝ α at a near-fixed size); F 400 runs if it differs by more than 15 % (as queued).", ""]
        if ratio:
            hh = [(reg, v["holdup"]) for reg, v in ratio.items()]
            L += ["**Holdup ratio 500/300:** " + "; ".join(f"{reg}: F {v['F']:.3f} vs one-way {v['oneway']:.3f} (one-way {v['diff_pct']:+.1f} %)"
                                                         for reg, v in hh) + ".", ""]
            L += ["| region | quantity | F 500/300 | one-way 500/300 | one-way vs F |", "|---|---|---|---|---|"]
            for reg, v in ratio.items():
                for q in ("holdup", "a"):
                    L.append(f"| {reg} | {q} | {v[q]['F']:.3f} | {v[q]['oneway']:.3f} | {v[q]['diff_pct']:+.1f} % |")
            s5 = chk5["summary"]
            L += ["", f"At 500 rpm (`results/bubble_oneway_compare_500.md`): {chk5['rule']['summary']}.", "",
                  f"**Ratio check (a, 15 %): {'PASS' if ratio_pass else 'FAIL'}.** " +
                  ("The one-way speed trend in a agrees with two-phase; the 500 rpm miss is not explained by gas recirculation in the "
                   "coupled flow." if ratio_pass else "The one-way speed trend in a differs from two-phase by more than 15 %; F 400 runs "
                   "(user 2026-12-07)."), ""]
        else:
            L += [(f"F 500 (500 rpm two-phase): {fs['F500']}" if str(fs.get('F500', '')).startswith('not usable') else
                   f"Pending: F 500 is {fs.get('F500', 'not started')}."), ""]
            if str(fs.get('F500', '')).startswith('not usable'):
                from f500_lower_bound import lower_bound_lines
                L += lower_bound_lines("####")
    elif chk_valid:
        L += [f"One-way vs two-phase at 300 rpm (moved outlet, F settled): **{chk['rule']['summary']}** "
              "(`results/bubble_oneway_compare.md`: holdup and a by height, with and without trapped and inlet cells; 15 % rule).", ""]
    elif fs.get("F300") == "failed":
        L += [f"**F 300 (two-phase, moved outlet) did not settle: {fs.get('why')}. No second fix attempt (user 2026-12-07). S2 stands "
              "on the one-way model, which is unvalidated against two-phase.**", ""]
    else:
        L += [f"Pending: F 300 (two-phase, moved outlet, fix attempt 1) is {fs.get('F300', 'not started')}. The check (holdup and a by "
              "height, with and without trapped and inlet cells; 15 % rule) is added here when F settles. Until then the one-way "
              "model is unvalidated against two-phase.", ""]
    n0 = need[0.0]
    L += ["## Finding", "",
          f"One d_b fitted at 300 rpm predicts 400 rpm within about 1 σ but misses 500 rpm by about 5–6 σ (Table 2: median "
          f"{res_t2[0]['rows'][2]['pred_median']:.2f} vs 3.7 h⁻¹; Fig. 1a calibration: {res_f1a[0]['rows'][2]['pred_median']:.2f} vs 3.81). "
          f"The measured kLa rises 85 % from 300 to 500 rpm; the one-way kLa_b at fixed d_b rises {100 * (KB[500] / KB[300] - 1):.0f} % "
          f"({KB[300]:.2f} → {KB[500]:.2f} h⁻¹) because the one-way holdup falls with speed ({B[300]['whole']['holdup']:.2e} → "
          f"{B[500]['whole']['holdup']:.2e}) while k_L rises with ε^¼. Fitting each speed on its own would need d_b "
          f"{n0[300]:.1f} / {n0[400]:.1f} / {n0[500]:.1f} mm (y_h(0) = 0). Candidate causes (not tested here): smaller bubbles at "
          "higher ε (break-up; fixed d_b in the one-way model), gas recirculated by the impellers raising the holdup (the one-way "
          "model has a fixed slip and no capture by the impeller flow), or extra surface transfer at 500 rpm (surface aeration) "
          "beyond the S1 surface model. The two-phase runs test the second (two-way coupling, gas carried by the impeller flow) through "
          "the ratio a(500)/a(300); their bubble size is fixed too, so they cannot test the first." +
          (f" At 300 rpm the one-way model is within 9 % of F (whole tank), so two-way coupling does not change the level there." if f300_ok and chk_valid else ""), ""]
    L += ["## Notes", "",
          "- d_b absorbs every bias common to all speeds (k_L form, one-way vs two-way coupling, surface model, headspace start). "
          "The test is the speed trend: whether one d_b fitted at 300 rpm predicts 400 and 500 rpm.",
          "- kLa_b and kLa_s come from different meshes and tubes (bubbles: mesh 0.71, moved outlet; surface: mesh 1.41, old tube).",
          "- Bubble size is a fitted parameter here, not a measurement; the calibrated d_b is a model-consistent effective size.",
          "- Model results vs digitised and tabulated measurements; nothing here is validated."]
    sb = ST / "results" / "s2b_breakup.json"
    if sb.exists():
        J = json.loads(sb.read_text())
        v = J.get("main_fixes_500")
        hdr = ["**Framing (user 2026-12-07):** S2 (this report, fixed bubble size: the baseline) and S2b (`results/s2b_breakup.md`, "
               "break-up model d_b = min(C ε^−0.4, 4 mm)) are reported on equal footing, with Xu et al.'s own correlation as a third "
               "comparison. " + ("S2b brings 500 rpm within 2 σ." if v else "Neither brings 500 rpm within 2 σ of Table 2; S2b narrows the miss."), ""]
        xc = J.get("xu_correlation") or {}
        for sn in ("Table 2", "Fig. 1a"):
            fx = [f for f in J["results"][f"{sn} | S2 fixed d_b"] if f["yh0_pct_air"] == 5.0][0]
            fb_ = [f for f in J["results"][f"{sn} | S2b break-up, cap 4 mm"] if f["yh0_pct_air"] == 5.0][0]
            hdr += [f"**{sn}, y_h(0) = 5 %** (median [95 %], miss in σ_total):", "",
                    f"| rpm | measured | S2 fixed d_b ({fx['theta_nominal'] * 1e3:.2f} mm) | S2b break-up, cap 4 mm | Xu correlation |", "|---|---|---|---|---|"]
            for a_, b_ in zip(fx["rows"], fb_["rows"]):
                c = xc.get(str(a_["rpm"]), xc.get(a_["rpm"]))
                cell = lambda r: (f"{r['pred_median']:.2f} [{r['pred_lo']:.2f}–{r['pred_hi']:.2f}]" + (" (fit)" if r["calibration"] else  # noqa: E731
                                  f", {r['miss_over_sigma']:+.1f} σ" + (" **FLAG**" if r["flag"] else "")))
                hdr.append(f"| {a_['rpm']} | {a_['kla']:.2f} | {cell(a_)} | {cell(b_)} | " +
                           (f"{c:.2f}, {100 * (c / a_['kla'] - 1):+.0f} %, {(c - a_['kla']) / a_['sigma_total']:+.1f} σ |" if c else "- |"))
            hdr.append("")
        hdr += ["Xu's correlation kLa = 0.31 (P/V)^0.25 G_g^0.61 (Xu et al. 2017, Fig. 1d; P/V from Table 2; values given by the user) "
                "also under-predicts 500 rpm (−16 % against Table 2), consistent with Xu's Fig. 1d.", ""]
        fb = J.get("fig1b_split") or {}
        ms = J.get("model_split") or {}
        if fb and ms:
            hdr += ["**Bubble / surface split, data-implied vs model** (bubble part ≈ sparger only − headspace only at 10 mL/min, Fig. 1b; "
                    "additivity approximation; the same estimator applied to the models; details in `results/s2b_breakup.md`):", "",
                    "| rpm | data bubble part ± σ | S2 | S2b | data headspace only | model headspace only |", "|---|---|---|---|---|---|"]
            for rpm in ("150", "350", "500"):
                d = fb.get(rpm)
                if not d:
                    continue
                a2, b2 = ms["S2 fixed d_b"].get(rpm), ms["S2b break-up, cap 4 mm"].get(rpm)
                hdr.append(f"| {rpm} | {d['bubble']:.2f} ± {d['sigma']:.2f} | " +
                           (f"{a2['bubble_est']:.2f} ({(a2['bubble_est'] - d['bubble']) / d['sigma']:+.1f} σ) | {b2['bubble_est']:.2f} "
                            f"({(b2['bubble_est'] - d['bubble']) / d['sigma']:+.1f} σ) | {d['headspace']:.2f} | {a2['headspace']:.2f} |" if a2 else
                            f"- | - | {d['headspace']:.2f} | - |"))
            hdr += ["", "The surface part (headspace only) matches (350 rpm by construction: S1's calibration point; 500 rpm a prediction); the 500 rpm shortfall lies in the bubble part (data +130 % from 350 to "
                    "500 rpm, S2 +1 %, S2b +31 %).", ""]
        L[6:6] = hdr
    OUT.with_suffix(".md").write_text("\n".join(L) + "\n")
    print(f"written {OUT.with_suffix('.md')}")


if __name__ == "__main__":
    main()
