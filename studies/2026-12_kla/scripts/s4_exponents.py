#!/usr/bin/env python3
"""s4_exponents.py: S4, the exponent check (user 2026-12-09; plan KLA_PLAN_V2.md, S4 trends).

Fit kLa = K (P/V)^a G_g^b to the models' predicted kLa (S2 fixed d_b and S2b break-up, cap 4 mm; both calibrations, Table 2
and Fig. 1a) across every speed and gas rate computed:
  300 / 400 / 500 rpm at 10 mL/min (results/s2b_breakup.json, which reproduces S2's values), 450 rpm at 6 and 20 mL/min
  (results/s3_gas_rate.json). Main: y_h(0) = 5 % of air (as the reports); 0 and 10 % as a sensitivity.
P/V: ungassed single-phase shaft power of the reference flows the one-way runs were built on (results/twophase_refs.json,
P_shaft_W = 2 pi N M from the impeller torques), over V_L = 200 mL. G_g: sparge rate (mL/min; vvm = Q / 200 mL). Units only
change K, not a or b. Compared with Xu et al. (2017, Fig. 1d): a = 0.25, b = 0.61 (fitted to their whole data set).
The same 5-point fit is applied to the measured values at the same conditions (Fig. 1a: 300/400/500 rpm at 10 mL/min and 450 rpm
at 6 / 20 mL/min, one data set), to show what this 5-point design gives for the data.
Uncertainty: (i) the fit to the nominal instead of the median values; (ii) a bootstrap (2000, seed 20261209) perturbing each
point by a normal in ln kLa with sigma = ln(hi/lo)/3.92 from its 95 % interval, INDEPENDENTLY. The real Monte Carlo errors are
correlated across points (same calibration draw), which mostly moves K, so (ii) over-states the spread of a and b; per-draw
values were not stored. Least squares in ln kLa (3 parameters, 5 points, 2 degrees of freedom). Outputs results/s4_exponents.md
and .json. Model results only; no new runs.
"""
import json
import math
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ST = HERE.parent
R = ST / "results"
V_L = 200e-6
REFS = {300: "segment_m071_300rpm_tube20", 400: "segment_m071_400rpm_tube20", 500: "segment_m071_500rpm_tube20",
        450: "segment_m071_450rpm_tube20"}
XU = dict(a=0.25, b=0.61, K=0.31)
MEASURED_FIG1A = {(300, 10.0): 2.18, (400, 10.0): 2.66, (500, 10.0): 3.81, (450, 6.0): 2.12, (450, 20.0): 4.60}
MEASURED_T2 = {(300, 10.0): 2.0, (400, 10.0): 2.4, (500, 10.0): 3.7}
MODELS = ["S2 fixed d_b", "S2b break-up, cap 4 mm"]
CALS = ["Table 2", "Fig. 1a"]
SEED, NBOOT = 20261209, 2000


def fit(x):
    """x: list of (pv, q, kla) -> dict(K, a, b, resid_pct, r2)."""
    A = np.array([[1.0, math.log(p), math.log(q)] for p, q, _ in x])
    y = np.array([math.log(k) for _, _, k in x])
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    yh = A @ c
    ss = float(np.sum((y - yh) ** 2))
    return dict(K=float(math.exp(c[0])), a=float(c[1]), b=float(c[2]), resid_pct=[float((math.exp(r) - 1) * 100) for r in y - yh],
                rms_resid_pct=float(math.sqrt(ss / len(y)) * 100), r2=float(1 - ss / np.sum((y - y.mean()) ** 2)))


def main():
    refs = json.loads((R / "twophase_refs.json").read_text())
    PV = {rpm: refs[c]["P_shaft_W"] / V_L for rpm, c in REFS.items()}
    NP = {rpm: refs[c]["Np_total"] for rpm, c in REFS.items()}
    s2b = json.loads((R / "s2b_breakup.json").read_text())["results"]
    s3 = json.loads((R / "s3_gas_rate.json").read_text())["results"]
    rng = np.random.default_rng(SEED)
    out = dict(generated=datetime.now().isoformat(timespec="minutes"), PV_W_m3=PV, Np_ref=NP, V_L_m3=V_L, xu=XU, fits={})
    for cal in CALS:
        for m in MODELS:
            key = f"{cal} | {m}"
            for yi, yh in enumerate((0, 5, 10)):
                pts = []
                for row in s2b[key][yi]["rows"]:
                    pts.append(dict(rpm=row["rpm"], q=10.0, med=row["pred_median"], nom=row["pred_nominal"], lo=row["pred_lo"],
                                    hi=row["pred_hi"], cal=bool(row.get("calibration"))))
                assert abs(s2b[key][yi]["yh0_pct_air"] - yh) < 1e-9 and abs(s3[key][yi]["yh0_pct_air"] - yh) < 1e-9
                for row in s3[key][yi]["rows"]:
                    pts.append(dict(rpm=row["rpm"], q=row["q_mL_min"], med=row["pred_median"], nom=row["pred_nominal"],
                                    lo=row["pred_lo"], hi=row["pred_hi"], cal=False))
                for p in pts:  # the calibration point has no spread from the fit itself; use its nominal and the reported interval
                    p["pv"] = PV[p["rpm"]]
                f_med = fit([(p["pv"], p["q"], p["med"]) for p in pts])
                f_nom = fit([(p["pv"], p["q"], p["nom"]) for p in pts])
                boots = []
                for _ in range(NBOOT):
                    xs = []
                    for p in pts:
                        s = math.log(p["hi"] / p["lo"]) / 3.92 if p["hi"] > p["lo"] else 0.0
                        xs.append((p["pv"], p["q"], p["med"] * math.exp(rng.normal(0, s))))
                    ff = fit(xs)
                    boots.append((ff["a"], ff["b"]))
                bt = np.array(boots)
                out["fits"].setdefault(key, {})[yh] = dict(
                    points=pts, median_fit=f_med, nominal_fit=f_nom,
                    boot=dict(a_lo=float(np.percentile(bt[:, 0], 2.5)), a_hi=float(np.percentile(bt[:, 0], 97.5)),
                              b_lo=float(np.percentile(bt[:, 1], 2.5)), b_hi=float(np.percentile(bt[:, 1], 97.5))),
                    a_10mL_only=float(np.polyfit([math.log(p["pv"]) for p in pts if p["q"] == 10.0],
                                                 [math.log(p["med"]) for p in pts if p["q"] == 10.0], 1)[0]),
                    b_450_only=float(math.log(pts[4]["med"] / pts[3]["med"]) / math.log(pts[4]["q"] / pts[3]["q"])))
    meas = [(PV[r], q, k) for (r, q), k in MEASURED_FIG1A.items()]
    out["measured_fig1a"] = dict(fit=fit(meas), values={f"{r}/{q:g}": k for (r, q), k in MEASURED_FIG1A.items()},
                                 a_10mL_only=float(np.polyfit([math.log(PV[r]) for (r, q) in MEASURED_FIG1A if q == 10.0],
                                                              [math.log(k) for (r, q), k in MEASURED_FIG1A.items() if q == 10.0], 1)[0]),
                                 b_450_only=float(math.log(4.60 / 2.12) / math.log(20 / 6)))
    out["measured_table2_a_10mL_only"] = float(np.polyfit([math.log(PV[r]) for (r, q) in MEASURED_T2],
                                                          [math.log(k) for k in MEASURED_T2.values()], 1)[0])
    (R / "s4_exponents.json").write_text(json.dumps(out, indent=1, default=float))

    # ---- report
    mf = out["measured_fig1a"]
    L = ["# S4: the exponent check, kLa = K (P/V)^a G_g^b (user 2026-12-09)", "",
         f"Generated {out['generated']} by `scripts/s4_exponents.py` (`results/s4_exponents.json`). No new runs; model predictions "
         "from `results/s2b_breakup.json` (300 / 400 / 500 rpm, 10 mL/min; it reproduces S2's values) and `results/s3_gas_rate.json` "
         "(450 rpm, 6 and 20 mL/min), y_h(0) = 5 % of air unless stated. Compared with Xu et al. (2017, Fig. 1d): **a = 0.25, b = 0.61** "
         "(their fit over their whole data set). Model results; the measured values at the 300 rpm calibration point were used to fit "
         "each model, the others were not.", "",
         "## Inputs", "",
         "P/V = ungassed single-phase shaft power of the reference flow each one-way run was built on (`results/twophase_refs.json`, "
         "P_shaft = 2πN·M from the impeller torques, mesh 0.71, moved sparge outlet) over V_L = 200 mL. G_g = sparge rate (mL/min; "
         "vvm = Q / 200 mL); units change only K.", "",
         "| rpm | N_p (single phase) | P/V (W/m³) |", "|---|---|---|"]
    L += [f"| {r} | {NP[r]:.3f} | {PV[r]:.1f} |" for r in sorted(PV)]
    L += ["", "Design: speed varies at 10 mL/min (300 / 400 / 500 rpm) and gas rate at 450 rpm (6 / 20 mL/min), 5 points, 3 "
          "parameters (2 degrees of freedom). So b is set almost entirely by the 450 rpm pair (b ≈ ln(kLa₂₀/kLa₆) / ln(20/6)) and a "
          "mostly by the speed series; both are given separately as a check. Gassed power is not used (F 300 gives gassed N_p only at "
          "300 rpm; F 500 not usable), so a is the exponent on ungassed P/V.", "",
          "## Result (y_h(0) = 5 %)", "",
          "| calibration | model | **a** (Xu 0.25) | **b** (Xu 0.61) | a, nominal fit | b, nominal fit | a, 95 % (indep. bootstrap) | b, 95 % (indep. bootstrap) | a, speed series only | b, 450 pair only | rms residual |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, F in out["fits"].items():
        cal, m = key.split(" | ")
        f = F[5]
        L.append(f"| {cal} | {m} | **{f['median_fit']['a']:.3f}** | **{f['median_fit']['b']:.3f}** | {f['nominal_fit']['a']:.3f} | "
                 f"{f['nominal_fit']['b']:.3f} | {f['boot']['a_lo']:.2f}–{f['boot']['a_hi']:.2f} | {f['boot']['b_lo']:.2f}–{f['boot']['b_hi']:.2f} | "
                 f"{f['a_10mL_only']:.3f} | {f['b_450_only']:.3f} | {f['median_fit']['rms_resid_pct']:.1f} % |")
    L.append(f"| measured | Xu Fig. 1a (same 5 conditions) | **{mf['fit']['a']:.3f}** | **{mf['fit']['b']:.3f}** | – | – | – | – | "
             f"{mf['a_10mL_only']:.3f} | {mf['b_450_only']:.3f} | {mf['fit']['rms_resid_pct']:.1f} % |")
    L.append(f"| measured | Xu Table 2 (speed series only) | – | – | – | – | – | – | {out['measured_table2_a_10mL_only']:.3f} | – | – |")
    L += ["", "Sensitivity to the initial headspace oxygen y_h(0) (median fit):", "",
          "| calibration | model | a (0 %) | a (5 %) | a (10 %) | b (0 %) | b (5 %) | b (10 %) |", "|---|---|---|---|---|---|---|---|"]
    for key, F in out["fits"].items():
        cal, m = key.split(" | ")
        L.append(f"| {cal} | {m} | " + " | ".join(f"{F[y]['median_fit']['a']:.3f}" for y in (0, 5, 10)) + " | "
                 + " | ".join(f"{F[y]['median_fit']['b']:.3f}" for y in (0, 5, 10)) + " |")
    L += ["", "Residuals of the median fit, y_h(0) = 5 % (model value / fitted − 1):", "",
          "| calibration | model | 300/10 | 400/10 | 500/10 | 450/6 | 450/20 |", "|---|---|---|---|---|---|---|"]
    for key, F in out["fits"].items():
        cal, m = key.split(" | ")
        L.append(f"| {cal} | {m} | " + " | ".join(f"{r:+.1f} %" for r in F[5]["median_fit"]["resid_pct"]) + " |")
    L.append("| measured | Xu Fig. 1a | " + " | ".join(f"{r:+.1f} %" for r in mf["fit"]["resid_pct"]) + " |")
    a_rng = [F[5]["median_fit"]["a"] for F in out["fits"].values()]
    b_rng = [F[5]["median_fit"]["b"] for F in out["fits"].values()]
    S2k = [k for k in out["fits"] if "S2 fixed" in k]
    S2bk = [k for k in out["fits"] if "S2b" in k]
    ga = lambda ks: [out["fits"][k][5]["median_fit"]["a"] for k in ks]  # noqa: E731
    bo = lambda k: out["fits"][k][5]["boot"]  # noqa: E731
    rg = lambda v: f"{min(v):.2f}" if f"{min(v):.2f}" == f"{max(v):.2f}" else f"{min(v):.2f}–{max(v):.2f}"  # noqa: E731
    rms_max = max(F[5]["median_fit"]["rms_resid_pct"] for F in out["fits"].values())
    L += ["", "## Reading", "",
          f"- **b (gas rate): {min(b_rng):.2f}–{max(b_rng):.2f} from the models vs Xu's 0.61** ({mf['b_450_only']:.2f} from the measured "
          "450 rpm pair alone). All four are close to both and inside their bootstrap intervals. The bubble part scales with α, which "
          "is nearly proportional to Q in the one-way runs (holdup 6 → 20 mL/min ×3.20 for Q ×3.33), and the surface part does not "
          "depend on Q, so the blend gives b below 1. The models sit 0.03–0.13 above Xu's b, because they put a little more of kLa in "
          "(their 20/6 ratios, 2.19–2.45 in results/s3_gas_rate.md, are above the measured 2.17).",
          f"- **a (power): S2 {rg(ga(S2k))}, S2b {rg(ga(S2bk))}, vs Xu's 0.25.** S2b is close "
          f"to Xu's exponent; S2 is about half of it (Xu's 0.25 lies at the top of S2's bootstrap ranges, "
          f"{bo(S2k[0])['a_hi']:.2f} and {bo(S2k[1])['a_hi']:.2f}, inside S2b's). Against the measured values at these same 5 conditions the "
          f"picture is less kind: a = {mf['fit']['a']:.2f} (Fig. 1a, 5 points) and {out['measured_table2_a_10mL_only']:.2f} (Table 2, speed "
          "series), so every model rises too slowly with P/V here, and Xu's own 0.25 does too (it under-predicts 500 rpm by 16 %, "
          "results/s2b_breakup.md). In S2 the rise comes only from k_L ∝ ε^¼ and from the surface part, because the one-way holdup "
          "falls from 300 to 500 rpm (results/f500_lower_bound.md: one-way 500/300 0.91, F ≥ 1.07). S2b adds smaller bubbles at "
          "higher ε. Neither has more gas at higher speed, which F 500 suggests is missing.",
          f"- Each model's 5 points follow a single power law closely (rms residual ≤ {rms_max:.1f} %). The measured 5 points do not "
          f"(rms {mf['fit']['rms_resid_pct']:.1f} %, +{max(mf['fit']['resid_pct']):.0f} % at 500 rpm): the steep rise from 400 to 500 rpm, "
          "also visible as scatter about Xu's Fig. 1d fit, is not in the models.",
          "- The bootstrap intervals treat the points as independent, so they are wider than the real ones (the errors are shared "
          "through the calibration draw and mostly move K). The fit to the nominal values gives the same a and b to ±0.01.",
          "", "## Notes", "",
          "- Xu's exponents come from their full data set (several speeds, gas rates and fills); this check uses the 5 conditions "
          "computed here, so it tests the trends, not the regression itself.",
          "- 450 rpm uses the moved-outlet single-phase reference at 450 rpm (N_p 1.623, results/s3_gas_rate.md); the other speeds "
          "use their own references, all mesh 0.71."]
    (R / "s4_exponents.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
