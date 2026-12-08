#!/usr/bin/env python3
"""s1_surface.py: S1 surface calibration with data uncertainty (user 2026-12-05 ~22:00).

Data: data/xu2017_fig1b.csv (project data folder; digitised by the user from Xu et al. 2017 Fig. 1b, headspace air only,
no sparging; method and reading uncertainties in data/Digitised Data - Xu 2017 Fig 1.md).
Calibration: c_s on ONE point (default headspace 10 mL/min, 350 rpm, 1.46 h-1) so that kla_ode.py's simulated measurement
(no bubbles; headspace inflow Q of air; headspace starting at y_h(0); DO(0) = 0; 12 s sampling; 20-80 % fit; V_h 150 mL,
V_L 200 mL) returns the measured kLa; the same c_s predicts the other eight points. y_h(0) = 0, 5, 10 % of air; surface eps
steady and steady x AMI ratio (when step D's ami.json exists).
Surface coefficient per unit c_s: surface_kl.table() (step C, mesh 1.41, the gate's outline, 200 mL). The calibration speed
(350 rpm) comes from its own steady case when that exists in the sweep CSV (user 2026-12-05: two 350 rpm cases added on the
fifth core); the log-log interpolation between 300 and 400 rpm is then also run and reported for comparison. Without the
350 rpm case, the interpolation is used (flagged).
Simulated run length (user 2026-12-05, Xu's stopping rule): each run ends at the first sample after DO exceeds 90 % (cap 8 h);
the kLa fit stays 20-80 % DO.
Uncertainty (user): per point sigma_total = sqrt(reading_unc^2 + (0.06 kLa)^2); 6 % = experimental scatter from Xu's repeated
conditions. Monte Carlo, 500 draws: every data point perturbed (normal, sigma_total), c_s refitted on the perturbed calibration
point, the rest predicted. Reported: median and 95 % interval of each prediction vs the measured value and its sigma_total;
flag when |median - measured| > 2 sigma_total. Also the share of draws whose prediction is within 2 sigma_total of that draw's
perturbed measurement.
Speed: the simulated measurement depends on c_s only through kLa_s, so apparent kLa(kLa_s) is tabulated once per (Q, y_h(0))
on a fine log grid and every fit / prediction is an interpolation (checked against direct calls).
Outputs: results/s1_surface.md, results/s1_surface.json. Usage: python3 s1_surface.py [--point 350,10] [--draws 500]
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ST = HERE.parent
REPO = ST.parents[1]
sys.path.insert(0, str(HERE))
import kla_ode as K  # noqa: E402
import surface_kl as S  # noqa: E402
from fit_s1 import surface_interp  # noqa: E402

DATA = REPO / "data" / "xu2017_fig1b.csv"
FIG1C = REPO / "data" / "xu2017_fig1c.csv"
C_LS = 0.4             # Lamont & Scott (1970), same form k_L = c sqrt(D) (eps/nu)^(1/4) (user 2026-12-06: ~0.4)
SCATTER = 0.06
YH0 = (0.0, 5.0, 10.0)
SEED = 20261205
GRID = np.logspace(np.log10(0.05), np.log10(30.0), 500)     # kLa_s grid, h-1
T_END = 8 * 3600.0     # cap on the simulated run (h); the run normally ends when DO passes STOP_DO
STOP_DO = 90.0         # Xu et al. 2017: experiment terminated once DO exceeded 90 %; fit window stays 20-80 % DO


def load(path):
    import csv
    rows = list(csv.DictReader(open(path)))
    pts = [dict(rpm=float(r["rpm"]), q=float(r["q_hs_mL_min"]), kla=float(r["kla_h"]), unc=float(r["reading_unc_h"])) for r in rows]
    for p in pts:
        p["sigma"] = float(np.hypot(p["unc"], SCATTER * p["kla"]))
    return pts


def tabulate(qs):
    """{(q, yh0): (kLa_s grid, apparent)} restricted to where the apparent kLa is defined and increasing."""
    T = {}
    for q in qs:
        for y in YH0:
            app = np.array([K.apparent_kla(0.0, k, qhs_ml_min=q, yh0_pct_air=y, t_end_s=T_END, stop_do_pct=STOP_DO)["apparent_h"] for k in GRID])
            ok = np.isfinite(app)
            g, a = GRID[ok], app[ok]
            keep = np.concatenate([[True], np.diff(a) > 0])
            T[(q, y)] = (g[keep], a[keep])
    return T


def app_of(T, q, y, kls):
    g, a = T[(q, y)]
    kls = np.asarray(kls, float)
    out = np.exp(np.interp(np.log(np.clip(kls, g[0], g[-1])), np.log(g), np.log(a)))
    return np.where((kls < g[0]) | (kls > g[-1]), np.nan, out)


def kls_of(T, q, y, app):
    g, a = T[(q, y)]
    app = np.asarray(app, float)
    out = np.exp(np.interp(np.log(np.clip(app, a[0], a[-1])), np.log(a), np.log(g)))
    return np.where((app < a[0]) | (app > a[-1]), np.nan, out)


def run_variant(pts, cal, ksurf, T, draws, rng):
    """One surface variant (steady or AMI): nominal fit and Monte Carlo, for each y_h(0)."""
    kcal, howcal = ksurf(cal["rpm"])
    res = []
    for y in YH0:
        cs0 = float(kls_of(T, cal["q"], y, cal["kla"]) / kcal)
        Z = rng.standard_normal((draws, len(pts)))
        meas = np.array([p["kla"] for p in pts])
        sig = np.array([p["sigma"] for p in pts])
        M = np.maximum(meas + Z * sig, 1e-3)                      # perturbed data (all points)
        ic = pts.index(cal)
        cs = kls_of(T, cal["q"], y, M[:, ic]) / kcal                # refit per draw
        rows = []
        for j, p in enumerate(pts):
            kp, how = ksurf(p["rpm"])
            nominal = float(app_of(T, p["q"], y, cs0 * kp)) if kp == kp else float("nan")
            run = K.apparent_kla(0.0, cs0 * kp, qhs_ml_min=p["q"], yh0_pct_air=y, t_end_s=T_END, stop_do_pct=STOP_DO) if kp == kp else {}
            pred = app_of(T, p["q"], y, cs * kp) if kp == kp else np.full(draws, np.nan)
            okd = np.isfinite(pred)
            med, lo, hi = (np.percentile(pred[okd], [50, 2.5, 97.5]) if okd.any() else (np.nan,) * 3)
            within = float(np.mean(np.abs(pred[okd] - M[okd, j]) <= 2 * sig[j])) if okd.any() else float("nan")
            miss = med - p["kla"]
            rows.append(dict(rpm=p["rpm"], q=p["q"], kla=p["kla"], reading_unc=p["unc"], sigma_total=p["sigma"],
                             calibration=(j == ic), surface=how, kLas_true_nominal=float(cs0 * kp) if kp == kp else None,
                             pred_nominal=nominal, pred_median=float(med), pred_lo=float(lo), pred_hi=float(hi),
                             miss=float(miss), miss_over_sigma=float(miss / p["sigma"]), flag=bool(j != ic and abs(miss) > 2 * p["sigma"]),
                             share_draws_within_2sigma=within, n_draws_ok=int(okd.sum()),
                             run_h_nominal=run.get("t_stop_s", float("nan")) / 3600, reached_stop_do=run.get("stopped")))
        tested = [r for r in rows if not r["calibration"]]
        res.append(dict(yh0_pct_air=y, cs_nominal=cs0, kLas_per_cs_cal_h=kcal, cs_median=float(np.nanmedian(cs)),
                        cs_lo=float(np.nanpercentile(cs, 2.5)), cs_hi=float(np.nanpercentile(cs, 97.5)), cal_surface=howcal,
                        n_flagged=sum(r["flag"] for r in tested), n_tested=len(tested),
                        mean_abs_err_pct=float(np.nanmean([abs(r["pred_median"] / r["kla"] - 1) * 100 for r in tested])), rows=rows))
    return res


def check_tab(T, pts):
    """Interpolated vs direct simulated measurement at a few kLa_s values (max relative difference)."""
    worst = 0.0
    for q in sorted({p["q"] for p in pts}):
        for y in YH0:
            for k in (0.3, 1.0, 3.0):
                d = K.apparent_kla(0.0, k, qhs_ml_min=q, yh0_pct_air=y, t_end_s=T_END, stop_do_pct=STOP_DO)["apparent_h"]
                i = float(app_of(T, q, y, k))
                if np.isfinite(d) and np.isfinite(i):
                    worst = max(worst, abs(i / d - 1))
    return worst


def fmt(x, s="{:.2f}"):
    return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else s.format(x)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--point", default="350,10", help="RPM,Q of the calibration point")
    ap.add_argument("--draws", type=int, default=500)
    ap.add_argument("--csv", default=str(DATA))
    ap.add_argument("--surface-csv", default=str(S.CSV))
    ap.add_argument("--planform")
    ap.add_argument("--out-prefix", default=str(ST / "results" / "s1_surface"))
    a = ap.parse_args()
    for f in (a.csv, a.surface_csv):
        if not Path(f).exists():
            raise SystemExit(f"{f} missing: not run")
    pts = load(a.csv)
    rpm0, q0 = (float(x) for x in a.point.split(","))
    cal = next(p for p in pts if p["rpm"] == rpm0 and p["q"] == q0)
    T = tabulate(sorted({p["q"] for p in pts}))
    tab_err = check_tab(T, pts)
    variants = {}
    tab0, meta0 = S.table(a.surface_csv, a.planform, "none")
    variants["steady"] = (tab0, meta0, False)
    tabA, metaA = S.table(a.surface_csv, a.planform, None)
    if metaA["ami_ratio"]:
        variants["AMI-corrected"] = (tabA, metaA, True)
    out = dict(generated=datetime.now().isoformat(timespec="minutes"), data=str(Path(a.csv).relative_to(REPO)), calibration=cal,
               draws=a.draws, scatter=SCATTER, seed=SEED, tabulation_max_rel_err=tab_err, variants={})
    cal_in_sweep = any(d["rpm"] == cal["rpm"] for d in tab0)
    out["calibration_surface"] = "own steady case" if cal_in_sweep else "log-log interpolated"
    for name, (tab, meta, use_ami) in variants.items():
        rng = np.random.default_rng(SEED)
        out["variants"][name] = dict(surface=meta, fits=run_variant(pts, cal, surface_interp(tab, use_ami), T, a.draws, rng))
        if cal_in_sweep:            # comparison: the same fit with the calibration speed interpolated (its own case left out)
            rng = np.random.default_rng(SEED)
            tab_i = [d for d in tab if d["rpm"] != cal["rpm"]]
            out["variants"][name]["fits_interp_cal"] = run_variant(pts, cal, surface_interp(tab_i, use_ami), T, a.draws, rng)
    Path(a.out_prefix + ".json").write_text(json.dumps(out, indent=1, default=str))

    m0 = meta0
    L = ["# S1: surface constant c_s from Xu Fig. 1b, with data uncertainty", "",
         f"Generated {out['generated']} by `scripts/s1_surface.py` (`results/s1_surface.json`). Model results compared with "
         "digitised measurements; one point is fitted, the other eight are predictions (a test of the surface model, not a validation).", "",
         "## Set-up", "",
         f"- Data: `{out['data']}` (Xu et al. 2017 Fig. 1b, headspace air only, no sparging, water 200 mL, 37 °C, down-pumping), "
         "reading uncertainties from `data/Digitised Data - Xu 2017 Fig 1.md`.",
         f"- Calibration point: {cal['rpm']:.0f} rpm, headspace {cal['q']:g} mL/min, {cal['kla']} ± {cal['unc']} h⁻¹ (reading).",
         f"- Surface model: k_L,s = c_s √D (ε/ν)^¼, kLa_s = k_L,s A_s / V_L; ε = area-weighted ε of the cell layer under the free "
         f"surface from step C (`{Path(m0['csv']).name}`, {m0['planform']} outline, mesh 1.41, steady MRF k-ε; `results/surface_kl.md`). "
         + (f"Calibration speed {cal['rpm']:.0f} rpm: its own steady case (added to the sweep on the fifth core); the log-log "
            "interpolation between 300 and 400 rpm is shown for comparison below." if cal_in_sweep else
            f"{cal['rpm']:.0f} rpm is not in the sweep yet: interpolated log-log between 300 and 400 rpm (its own steady case is queued; "
            "the report is regenerated when it is done)."),
         "- AMI correction: " + (f"ε × {metaA['ami_ratio']:.3f} (`{metaA['ami_source']}`). **The AMI variant uses a single correction "
                                  "ratio measured at 300 rpm, applied at every speed; the c_s fit largely absorbs it, so it is not an "
                                  "independent test** of the surface model (it differs from the steady variant only through the shape "
                                  "of the headspace response)." if metaA["ami_ratio"] else "not available yet (step D); only the steady variant is shown."),
         "- Simulated measurement: `scripts/kla_ode.py` (V_h 150 mL, V_L 200 mL, headspace inflow of air at Q, no bubbles, DO(0) = 0, "
         "12 s samples, slope of ln(100 − DO) over 20–80 % DO), for y_h(0) = 0, 5 and 10 % of air. **Each simulated run ends when DO "
         "exceeds 90 % (cap 8 h), matching Xu's method** (the experiment was terminated once DO exceeded 90 %); the fit window stays "
         "20–80 %. The nominal run length per point is in the tables (column 'run'); at the slowest points it is several hours.",
         f"- Uncertainty: σ_total = √(reading² + (0.06 kLa)²) per point; Monte Carlo {a.draws} draws (seed {SEED}): every point perturbed "
         "by N(0, σ_total), c_s refitted on the perturbed calibration point, the others predicted. Flag: |median − measured| > 2 σ_total. "
         f"(Apparent kLa tabulated against kLa_s; interpolation error vs direct runs ≤ {tab_err * 100:.2f} %.)", ""]
    for name, V in out["variants"].items():
        L += [f"## {name} surface ε", ""]
        L += ["| y_h(0) | c_s nominal | c_s median [95 %] | points flagged (> 2σ) | mean abs error of the medians |", "|---|---|---|---|---|"]
        for F in V["fits"]:
            L.append(f"| {F['yh0_pct_air']:g} % | {F['cs_nominal']:.4f} | {F['cs_median']:.4f} [{F['cs_lo']:.4f}, {F['cs_hi']:.4f}] | "
                     f"{F['n_flagged']} / {F['n_tested']} | {F['mean_abs_err_pct']:.1f} % |")
        L.append("")
        if name != "steady":
            L += ["Not an independent test: the single 300 rpm AMI ratio is largely absorbed by the c_s fit.", ""]
        if "fits_interp_cal" in V:
            L += [f"Calibration speed from its own case vs interpolated (log-log, 300–400 rpm), {name} ε:", "",
                  "| y_h(0) | kLa_s/c_s at cal. (h⁻¹): own case | interpolated | difference | c_s nominal: own case | interpolated | "
                  "flagged: own case | interpolated | mean abs error: own case | interpolated |", "|---|---|---|---|---|---|---|---|---|---|"]
            for F, G in zip(V["fits"], V["fits_interp_cal"]):
                L.append(f"| {F['yh0_pct_air']:g} % | {F['kLas_per_cs_cal_h']:.4f} | {G['kLas_per_cs_cal_h']:.4f} | "
                         f"{(G['kLas_per_cs_cal_h'] / F['kLas_per_cs_cal_h'] - 1) * 100:+.1f} % | {F['cs_nominal']:.4f} | {G['cs_nominal']:.4f} | "
                         f"{F['n_flagged']} / {F['n_tested']} | {G['n_flagged']} / {G['n_tested']} | {F['mean_abs_err_pct']:.1f} % | {G['mean_abs_err_pct']:.1f} % |")
            L.append("")
        for F in V["fits"]:
            L += [f"### {name}, y_h(0) = {F['yh0_pct_air']:g} % of air", "",
                  "| rpm | Q_hs (mL/min) | measured (h⁻¹) ± reading | σ_total | predicted nominal | predicted median [95 %] | miss (median − measured) | miss / σ | draws within 2σ | run (h) | flag |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
            for r in sorted(F["rows"], key=lambda r: (r["q"], r["rpm"])):
                tag = "calibration" if r["calibration"] else ("**> 2σ**" if r["flag"] else "")
                surf = "" if r["surface"] == "sweep" else " ¹"
                L.append(f"| {r['rpm']:.0f}{surf} | {r['q']:g} | {r['kla']:.2f} ± {r['reading_unc']:.2f} | {r['sigma_total']:.3f} | "
                         f"{fmt(r['pred_nominal'])} | {fmt(r['pred_median'])} [{fmt(r['pred_lo'])}, {fmt(r['pred_hi'])}] | "
                         f"{fmt(r['miss'], '{:+.2f}')} | {fmt(r['miss_over_sigma'], '{:+.1f}')} | {fmt(r['share_draws_within_2sigma'] * 100, '{:.0f} %')} | "
                         f"{fmt(r.get('run_h_nominal'), '{:.1f}')}{'' if r.get('reached_stop_do', True) else ' (cap, DO < 90 %)'} | {tag} |")
            L.append("")
        if any(r["surface"] != "sweep" for F in V["fits"] for r in F["rows"]):
            L += ["¹ surface value interpolated log-log between the neighbouring sweep speeds.", ""]
    # (b) user 2026-12-06: the Fig. 1b marker at 350 rpm, 5 mL/min is hidden; re-check against Fig. 1c (same condition)
    import csv as _csv
    c1 = next((r for r in _csv.DictReader(open(FIG1C)) if float(r["rpm"]) == 350 and r["direction"] == "down"
               and r["gas_path"] == "headspace" and float(r["q_mL_min"]) == 5), None) if FIG1C.exists() else None
    if c1:
        k1, u1 = float(c1["kla_h"]), float(c1["reading_unc_h"])
        s1 = float(np.hypot(u1, SCATTER * k1))
        b1 = next((p for p in pts if p["rpm"] == 350 and p["q"] == 5), None)
        L += ["## 350 rpm, 5 mL/min re-checked against Fig. 1c", "",
              f"The Fig. 1b marker for this point is partly hidden, so its reading ({b1['kla']:.2f} ± {b1['unc']:.2f} h⁻¹) is uncertain. "
              f"Fig. 1c shows the same condition (headspace, 5 mL/min, down-pumping, 350 rpm): **{k1:.2f} ± {u1:.2f} h⁻¹** "
              f"(`data/xu2017_fig1c.csv`), σ_total {s1:.3f} h⁻¹ with the same 6 % scatter. Same predictions as above, compared with "
              "both readings:", "",
              "| variant | y_h(0) | predicted median [95 %] | vs Fig. 1b: miss / σ | vs Fig. 1c: miss (h⁻¹) | miss / σ | > 2σ |", "|---|---|---|---|---|---|---|"]
        out["fig1c_recheck"] = []
        for name, V in out["variants"].items():
            for F in V["fits"]:
                r = next(r for r in F["rows"] if r["rpm"] == 350 and r["q"] == 5)
                m = r["pred_median"] - k1
                out["fig1c_recheck"].append(dict(variant=name, yh0=F["yh0_pct_air"], fig1c=k1, sigma=s1, miss=m, miss_over_sigma=m / s1))
                L.append(f"| {name} | {F['yh0_pct_air']:g} % | {r['pred_median']:.2f} [{r['pred_lo']:.2f}, {r['pred_hi']:.2f}] | "
                         f"{r['miss_over_sigma']:+.1f} | {m:+.2f} | {m / s1:+.1f} | {'**yes**' if abs(m) > 2 * s1 else 'no'} |")
        L += ["", "The two panels differ by up to 0.2 h⁻¹ for the same condition (`data/Digitised Data - Xu 2017 Fig 1.md`), which "
              "is the run-to-run scatter behind the 6 % term. The flag on this point in the tables above depends on which "
              "reading is used.", ""]
    # (a) user 2026-12-06: c_s against Lamont & Scott
    cs_all = [F["cs_nominal"] for V in out["variants"].values() for F in V["fits"]]
    cs_st = [F for F in out["variants"]["steady"]["fits"]]
    csn = cs_st[0]["cs_nominal"]
    L += ["## c_s against Lamont and Scott", "",
          f"Fitted c_s = **{(f'{min(cs_all):.4f}' if f'{min(cs_all):.4f}' == f'{max(cs_all):.4f}' else f'{min(cs_all):.4f}–{max(cs_all):.4f}')}** (all variants and y_h(0) 0–10 %; 95 % interval from the data uncertainty "
          f"{cs_st[0]['cs_lo']:.4f}–{cs_st[0]['cs_hi']:.4f}). Lamont and Scott's eddy-cell model has the same form, "
          f"k_L = c √D (ε/ν)^¼, with c ≈ {C_LS}. The fitted value is **{csn / C_LS:.2f} times** theirs ({C_LS / csn:.1f} times smaller).", "",
          "c_s is therefore an **empirical constant of this model**, not Lamont and Scott's constant: it absorbs everything the "
          "surface model gets wrong at this scale, and it should not be carried to another vessel or mesh without refitting.", "",
          f"Likely cause: the near-surface ε. The free surface is modelled as a flat rigid lid (slip wall), and the k-ε model has no "
          "free-surface damping. The ε of the first cell layer is close to the bulk value, because the turbulence there isn't "
          "damped as it is at a real surface, where surface-normal fluctuations die out and the eddies that renew the surface "
          "are weaker. Because k_L ∝ ε^¼, matching c = 0.4 would need the near-surface ε to be about "
          f"(0.4 / c_s)⁴ ≈ {(C_LS / csn) ** 4:.0f} times smaller than the model's (at 350 rpm, ε_surf = "
          f"{next((d['eps_surf'] for d in tab0 if d['rpm'] == cal['rpm']), float('nan')):.3g} m²/s³). That factor is too large to come from ε alone; "
          "part of the gap can also come from the surface area (flat meshed area vs the real meniscus), from how deep the "
          "averaging layer is, and from the range of conditions behind the 0.4. These are not separated here.", ""]
    L += ["## Uncertainty sources", "",
          "Included in the Monte Carlo:",
          "- **Reading uncertainty** of the digitised markers (±0.03–0.05 h⁻¹ for these nine points; `reading_unc_h`).",
          "- **Experimental scatter, 6 %** of kLa: estimated from Xu's repeated conditions (duplicates at 450 rpm, Fig. 1b vs 1c, "
          "Table 2 vs Fig. 1a). It dominates σ_total for all points above ~0.6 h⁻¹. Through the calibration point it moves c_s, so "
          "every prediction carries it.",
          "Shown as separate cases, not sampled:",
          "- **Initial headspace oxygen y_h(0)** (0, 5, 10 % of air): not reported by Xu; a lower start lowers the apparent kLa, most "
          "at low headspace flow (slow refresh).",
          "- **AMI correction of the near-surface ε**: one ratio measured at 300 rpm (step D) applied at all speeds; k_L,s scales with "
          "its fourth root. Because c_s is refitted, the c_s fit largely absorbs the ratio: it cancels at the calibration point and only "
          "changes the predictions through the shape of the headspace response, so the AMI variant is not an independent test.",
          "Not included (model side; to be assessed separately):",
          "- Mesh uncertainty of ε (mesh 1.41: ~1–1.5 % in N_p, `results/meshstudy4_report.md`; k_L ∝ ε^¼ -> < 0.5 %).",
          "- Steady RANS near-surface ε and its speed dependence"
          + ("; the calibration speed's own case vs the interpolation is compared above" if cal_in_sweep else "; the 350 rpm interpolation")
          + "; a flat free surface (no vortex) for A_s.",
          "- Measurement length: the simulated run follows Xu's rule (stop when DO > 90 %, fit 20–80 %). The fit uses only 20–80 % DO, "
          "so the stop at 90 % gives the same slope as any longer run; it would matter only for a run cut off below 80 %.",
          "- ODE assumptions: well-mixed headspace of 150 mL (from the vessel's 350 mL total), no DO sensor lag, DO(0) = 0 (Xu: < 5 %), "
          "D_O2 = 3.05e-9 m²/s, Henry's law constant at 37 °C.",
          "- Model form: one constant c_s for all speeds and flows; the flow dependence comes only from the headspace dynamics.",
          "", "Sparge tube: S1 uses the surface values of C, which keeps the original tube with its outlet at r = 8 mm. The two-phase work (F, its references and the one-way runs) moved the outlet to r = 20 mm on 2026-12-06 (results/sparger_move_proposal.md); the tube changes N_p by under 2 % (2026-11 bridge runs, studies/2026-11_geometry_sweep/results/bridge_splits_report.md: tube +1.7 %, outlet r 15 -> 8 mm +0.1 %)."]
    Path(a.out_prefix + ".md").write_text("\n".join(L) + "\n")
    Path(a.out_prefix + ".json").write_text(json.dumps(out, indent=1, default=str))
    print(a.out_prefix + ".md")


if __name__ == "__main__":
    main()
