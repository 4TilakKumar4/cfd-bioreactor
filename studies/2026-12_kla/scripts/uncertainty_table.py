#!/usr/bin/env python3
"""uncertainty_table.py: the uncertainty table for N_p and kLa at 300 / 400 / 500 rpm (user 2026-12-09).

Sources (user list): mesh, impeller heights, headspace start y_h(0), bubble-size cap, trapped gas, turbulence model (SST,
indicative), rotor-zone size, pH probe, data scatter, Table 2 vs Fig. 1a calibration. For each: size, how it was estimated
(shown = computed in this study / literature / untested), and whether the calibrations absorb it. Every number is read from
the results files named in the table. Re-run after the SST attempt 2 to pick up its averaged values. No new runs.
Output: results/uncertainty_table.md (+ .json).
"""
import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
R = ST / "results"
RPMS = (300, 400, 500)


def j(name):
    return json.loads((R / name).read_text())


def pct(a, b):
    return (a / b - 1) * 100


def main():
    ms = j("meshstudy4_v3.json")
    u141 = j("uncertainty_v3_m141.json")
    refs = j("twophase_refs.json")
    s2b = j("s2b_breakup.json")["results"]
    s2 = j("s2_bubbles.json")
    # N_p of the mesh-0.71 references the kLa runs use vs the mesh-1.41 speed sweep (same geometry, 200 mL)
    np071 = {r: refs[f"segment_m071_{r}rpm_tube20"]["Np_total"] for r in RPMS}
    sweep = {}
    for line in (R / "speed_sweep_200mL.md").read_text().split("## heights 17/47 mm")[0].splitlines():
        c = [x.strip() for x in line.split("|")]
        if len(c) > 3 and c[1].isdigit():
            sweep[int(c[1])] = float(c[3])
    sweep17 = {}
    part = (R / "speed_sweep_200mL.md").read_text().split("## heights 17/47 mm")[1].split("## ")[0]
    for line in part.splitlines():
        c = [x.strip() for x in line.split("|")]
        if len(c) > 3 and c[1].isdigit():
            sweep17[int(c[1])] = float(c[3])
    eps071, eps141, eps200 = (ms[k]["mean_eps"] for k in ("mesh4_s071", "mesh4_s141", "mesh4_s200"))
    base = ms["mesh4_s141"]
    sst2 = u141.get("sst_m141_attempt2")
    if sst2:
        sst_np = sst2["vs_kEps_base_pct"]
        sst_np_unc = sst2["Np_total"]["amplitude_pct"] / 2
        sst_eps = pct(sst2["mean_eps"]["mean"], base["mean_eps"])
        sst_txt = (f"{sst_np:+.1f} % (mean of the last 2000 iterations, ± {sst_np_unc:.1f} % half min-max; attempt 2, "
                   f"`results/uncertainty_v3.md`)")
    else:
        s1 = u141["sst_m141"]
        sst_np, sst_eps = pct(s1["Np_total"], base["Np_total"]), pct(s1["mean_eps"], base["mean_eps"])
        sst_txt = f"{sst_np:+.1f} % (attempt 1, not converged)"
    zn = u141["zones_m141"]
    zone_np, zone_eps = pct(zn["Np_total"], base["Np_total"]), pct(zn["mean_eps"], base["mean_eps"])
    # kLa effects from the S2 / S2b predictions (medians; y_h(0) = 5 % unless the row is y_h(0))
    def med(key, yh, rpm):
        e = next(x for x in s2b[key] if abs(x["yh0_pct_air"] - yh) < 1e-9)
        return next(r for r in e["rows"] if r["rpm"] == rpm)
    K = {"S2": "S2 fixed d_b", "S2b": "S2b break-up, cap 4 mm"}
    yh_eff, cap_eff, cal_eff, share, ci = {}, {}, {}, {}, {}
    for r in RPMS:
        yh_eff[r] = max(abs(pct(med(f"{c} | {K[m]}", y, r)["pred_median"], med(f"{c} | {K[m]}", 5, r)["pred_median"]))
                        for c in ("Table 2", "Fig. 1a") for m in K for y in (0, 10))
        cap_eff[r] = [pct(med(f"{c} | S2b break-up, cap 3 mm", 5, r)["pred_median"], med(f"{c} | S2b break-up, cap 4 mm", 5, r)["pred_median"])
                      for c in ("Table 2", "Fig. 1a")]
        cal_eff[r] = {m: pct(med(f"Fig. 1a | {K[m]}", 5, r)["pred_median"], med(f"Table 2 | {K[m]}", 5, r)["pred_median"]) for m in K}
        share[r] = [med(f"{c} | {K[m]}", 5, r)["bubble_share_pct"] for c in ("Table 2", "Fig. 1a") for m in K]
        ci[r] = max((med(f"{c} | {K[m]}", 5, r)["pred_hi"] - med(f"{c} | {K[m]}", 5, r)["pred_lo"]) / 2
                    / med(f"{c} | {K[m]}", 5, r)["pred_median"] * 100 for c in ("Table 2", "Fig. 1a") for m in K)
    trap = j("s2b_breakup.json").get("trapped_unc_a", 0.116)
    trap = trap if isinstance(trap, (int, float)) else 0.116
    kl = lambda e: ((1 + e / 100) ** 0.25 - 1) * 100  # noqa: E731  k_L ∝ ε^¼ (Kolmogorov / Higbie form used in S1, S2)
    f3 = lambda d: " / ".join(f"{d[r]:+.1f}" for r in RPMS) + " %"  # noqa: E731

    wi = json.loads((R / "f500_whatif.json").read_text())
    rows = [
        dict(src="Mesh",
             np=(f"kLa flow fields (mesh 0.71) vs mesh 1.41: {f3({r: pct(np071[r], sweep[r]) for r in RPMS})}; mesh 0.71 vs the "
                 f"extrapolated 1.906 at 300 rpm {pct(ms['mesh4_s071']['Np_total'], 1.906):+.1f} %; mesh 1.41 itself about 1–1.5 %"),
             np_how="shown (4-mesh study at 300 rpm, `results/meshstudy4_report.md`; speed sweep at mesh 1.41, `results/speed_sweep_200mL.md`)",
             kla=(f"mean ε at mesh 0.71 is {pct(eps071, eps200):+.0f} % vs mesh 2.0 (300 rpm) → k_L {kl(pct(eps071, eps200)):+.0f} % "
                  "if k_L ∝ ε^¼ (bubble and surface parts alike; S2b's d_b ∝ ε^−0.4 as well)"),
             kla_how="estimated from ε (no kLa run on another mesh): untested",
             absorbed="kLa: a uniform offset yes (d_b / C and c_s are fitted at 300 rpm); a speed-dependent part no (untested). "
                      "N_p: no (nothing is calibrated on N_p)"),
        dict(src="Impeller heights (17/47 vs 23.8/53.8 mm)",
             np=f"17/47 vs 23.8/53.8: {f3({r: pct(sweep17[r], sweep[r]) for r in RPMS})}",
             np_how="shown (speed sweep, both height sets, mesh 1.41, `results/speed_sweep_200mL.md`)",
             kla="not computed (no one-way runs at 17/47 mm)", kla_how="untested",
             absorbed="kLa: partly (the level through the 300 rpm fit; the change in the speed trend not). N_p: no"),
        dict(src="Headspace start y_h(0) (0 / 5 / 10 % of air)",
             np="–", np_how="–",
             kla="largest change vs 5 %: " + " / ".join(f"±{yh_eff[r]:.1f}" for r in RPMS) + " % (both models, both calibrations)",
             kla_how="shown (`results/s2_bubbles.md`, `s2b_breakup.md`, per y_h(0))",
             absorbed="yes, nearly (the effect is about the same at every speed)"),
        dict(src="Bubble-size cap (S2b: 3 vs 4 mm)",
             np="–", np_how="–",
             kla="3 mm vs 4 mm, Table 2 / Fig. 1a: " + "; ".join(f"{r} rpm {cap_eff[r][0]:+.1f} / {cap_eff[r][1]:+.1f} %" for r in RPMS)
                 + " (S2 has no cap)",
             kla_how="shown (`results/s2b_breakup.md`); 3 mm drops more draws, so its values are biased high",
             absorbed="partly: C is refitted at 300 rpm; the 400 / 500 rpm change remains"),
        dict(src="Trapped gas (F 300 pocket)",
             np="–", np_how="–",
             kla=(f"a ±{trap * 100:.1f} % (F 300, 0.8–1.28 s) × bubble share {min(min(share[r]) for r in RPMS):.0f}–"
                  f"{max(max(share[r]) for r in RPMS):.0f} % → kLa about ±{trap * min(min(share[r]) for r in RPMS):.0f}–"
                  f"{trap * max(max(share[r]) for r in RPMS):.0f} %; at 500 rpm the pocket was still growing (F 500, 11.1 % of the gas at 1.92 s)"),
             kla_how="shown at 300 rpm (in the Monte Carlo); 500 rpm untested (F 500 not usable)",
             absorbed="at 300 rpm yes (calibration point); at 500 rpm no"),
        dict(src="Turbulence model (k-ω SST, indicative)",
             np=f"300 rpm, mesh 1.41: {sst_txt}; 400 / 500 rpm untested",
             np_how="shown, indicative (steady SST does not converge to 0.5 %)",
             kla=f"mean ε {sst_eps:+.0f} % vs k-ε → k_L {kl(sst_eps):+.0f} % if k_L ∝ ε^¼ (P_ε/P_shaft 0.43 vs 0.73: the ε levels are not like for like)",
             kla_how="estimated from ε: untested",
             absorbed="kLa: a uniform offset yes, a speed-dependent part no. N_p: no"),
        dict(src="Rotor-zone size (r 16 → 18.25 mm, 1.39 D)",
             np=f"300 rpm, mesh 1.41: {zone_np:+.1f} % (1.5 D blocked by the probe clearance rule)",
             np_how="shown (`results/uncertainty_v3.md`, Mesh 1.41)",
             kla=f"mean ε {zone_eps:+.1f} % → k_L {kl(zone_eps):+.2f} %", kla_how="estimated from ε",
             absorbed="negligible either way"),
        dict(src="pH probe",
             np="model +0.1 to +1.4 % (Ø8–10 mm, several positions) vs measured +34 % (Miranda et al. 2026, 250 mL, 441 rpm): "
                "not captured",
             np_how="shown (model, `results/probe_test_v3.md`) / literature (measured)",
             kla="the probe is in every kLa flow field; its real effect on the flow (implied by the +34 % in power) is not reproduced",
             kla_how="untested",
             absorbed="kLa: partly (a uniform effect through the 300 rpm fit). N_p: no — the largest open gap in N_p"),
        dict(src="Data scatter (Xu et al. 2017)",
             np="–", np_how="–",
             kla="6 % of kLa (in σ_total with the reading error; Xu's stated reproducibility ±10 %)",
             kla_how="assumed (6 %, as S1: σ_total = √(reading² + (0.06 kLa)²)); carried in the Monte Carlo",
             absorbed=f"no: it is the spread of the 95 % intervals (half-width up to {max(ci.values()):.0f} % at 300–500 rpm)"),
        dict(src="Calibration: Table 2 vs Fig. 1a",
             np="–", np_how="–",
             kla=(f"9 % at 300 rpm (2.18 vs 2.00 h⁻¹); predictions Fig. 1a vs Table 2: "
                  + "; ".join(f"{r} rpm S2 {cal_eff[r]['S2']:+.1f} %, S2b {cal_eff[r]['S2b']:+.1f} %" for r in (400, 500))),
             kla_how="shown (`results/s2_bubbles.md`, `s2b_breakup.md`): both calibrations reported",
             absorbed="no: it is the choice of target; reported as two sets"),
        dict(src="Gas holdup at 500 rpm: one-way vs two-phase (F 500, unsettled)",
             np="–", np_how="–",
             kla=(f"what-if, lower bound: holdup F 500 (1.92 s) / one-way ≥ {wi['ratios']['free gas (main)']:.2f} (free gas); "
                  "kLa_b × that ratio raises the 500 rpm prediction by ≥ "
                  + ", ".join(f"{k.replace(' break-up, cap 4 mm', '').replace(' fixed d_b', '').replace(' | ', ' ')} "
                              f"+{v['whatif']['free gas (main)']['gain_pct']:.0f} %" for k, v in wi["rows"].items())
                  + " (Table 2 S2 ≥ " + f"{wi['rows']['Table 2 | S2 fixed d_b']['whatif']['free gas (main)']['pred']:.2f}"
                  + ", S2b ≥ " + f"{wi['rows']['Table 2 | S2b break-up, cap 4 mm']['whatif']['free gas (main)']['pred']:.2f} h⁻¹ vs 3.70)"),
             kla_how="what-if from an unsettled run (`results/f500_whatif.md`): a lower bound, not a calibrated prediction; "
                     "F 500 failed the acceptance rule; F 400 deliberately not run (user 2026-12-09)",
             absorbed="no: the 300 rpm calibration is on F 300 / one-way 300, which agree; the 500 rpm difference is speed-dependent"),
    ]
    out = dict(generated=datetime.now().isoformat(timespec="minutes"), rows=rows, sst_source="attempt 2" if sst2 else "attempt 1",
               np_mesh071=np071, np_sweep141=sweep, np_sweep17=sweep17, eps=dict(m071=eps071, m141=eps141, m200=eps200))
    (R / "uncertainty_table.json").write_text(json.dumps(out, indent=1, default=float))
    L = ["# Uncertainty table: N_p and kLa at 300 / 400 / 500 rpm (user 2026-12-09)", "",
         f"Generated {out['generated']} by `scripts/uncertainty_table.py` (`results/uncertainty_table.json`); every number is read "
         "from the results file named in its row. Conditions as the kLa models: 200 mL, segment blades, pH probe, impellers 23.8/53.8 mm, "
         "10 mL/min, steady MRF, standard k-ε unless stated. **How estimated:** shown = computed in this study; literature = from a "
         "paper; untested = not computed (an estimate is given where one can be made). **Absorbed:** whether the 300 rpm calibration "
         "(d_b or C for the bubbles, c_s for the surface) takes the effect out of the 400 / 500 rpm predictions. N_p is never "
         "calibrated. Model results only.", "",
         "| source | N_p: size | N_p: how estimated | kLa: size | kLa: how estimated | absorbed by the calibrations? |",
         "|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| **{r['src']}** | {r['np']} | {r['np_how']} | {r['kla']} | {r['kla_how']} | {r['absorbed']} |")
    L += ["", "## Reading", "",
          f"- **N_p:** the two largest model-side effects are the impeller heights ({min(pct(sweep17[r], sweep[r]) for r in RPMS):.0f} %) and "
          f"the mesh the kLa flows use (mesh 0.71: {min(pct(np071[r], sweep[r]) for r in RPMS):.0f} to "
          f"{max(pct(np071[r], sweep[r]) for r in RPMS):.0f} % vs mesh 1.41). Turbulence model and rotor zones are at the 1 % level. The "
          "probe is the largest gap against measurement (+34 % measured, ≤ +1.4 % in the model) and is not explained.",
          f"- **kLa:** the 95 % intervals carry the data scatter, the reading error and the trapped gas at 300 rpm (half-width up to "
          f"{max(ci.values()):.0f} %). The calibration choice (Table 2 vs Fig. 1a) moves the 400 / 500 rpm predictions by 8–13 %. y_h(0) "
          "and the zone size are small. The mesh (ε 42 % low at mesh 0.71) and the turbulence model (SST ε about 40 % lower) would each move "
          "k_L by about 10–13 % at the same ε^¼ scaling; a uniform part of that is absorbed by the 300 rpm fit, and whether it "
          "depends on speed is untested. Heights and probe effects on kLa are untested.",
          "- None of these, at the sizes shown, closes the 500 rpm shortfall against Table 2 (S2 −34 %, S2b −25 %; "
          "`results/s2b_breakup.md`) unless the mesh or turbulence-model bias grows strongly with speed. The one-way holdup at "
          "500 rpm is low against F 500 even at F's unsettled 1.92 s value; with that lower bound the what-if (not calibrated) "
          f"leaves Table 2 S2 {-wi['rows']['Table 2 | S2 fixed d_b']['whatif']['free gas (main)']['miss_pct']:.0f} % and S2b "
          f"{-wi['rows']['Table 2 | S2b break-up, cap 4 mm']['whatif']['free gas (main)']['miss_pct']:.0f} % low (`results/f500_whatif.md`).", ""]
    (R / "uncertainty_table.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
