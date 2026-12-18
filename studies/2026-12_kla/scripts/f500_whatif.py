#!/usr/bin/env python3
"""f500_whatif.py: lower-bound "what-if" for the 500 rpm prediction from F 500's unsettled holdup (user 2026-12-09).

NOT a calibrated prediction. F 500 stopped at 1.92 s before settling (results/f500_acceptance_check.md), so its free-gas holdup
is a lower bound (results/f500_lower_bound.json). The ratio R = holdup(F 500 at 1.92 s) / holdup(one-way 500 rpm) >= 1 + x is
applied to the bubble part kLa_b of S2 and S2b (cap 4 mm) at 500 rpm, i.e. kLa_b scales with holdup at unchanged k_L and bubble
size (a = 6 holdup / d). The surface part kLa_s, the 300 rpm calibration (d_b or C) and y_h(0) are unchanged. The apparent kLa
is recomputed with the same DO-probe model (kla_ode.apparent_kla) as S2 / S2b. The 95 % range is the S2 / S2b one scaled by
the ratio of the nominal apparent values (approximate; the Monte Carlo was not re-run).
  R main : without outlet, inlet and trapped cells (free gas only; the same masks on both sides)  -> conservative
  R alt  : whole tank (includes F's trapped gas, which is not free)                                -> shown for reference
Inputs: results/f500_lower_bound.json, results/s2_bubbles.json, results/s2b_breakup.json. Outputs results/f500_whatif.json/.md.
Also records the user's F 400 decision (2026-12-09). Model vs model; no new runs.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
from s2_bubbles import K, S1, QB  # noqa: E402

R = ST / "results"
OUT = R / "f500_whatif"
Y = 5.0  # headline y_h(0) of the S2 / S2b side-by-side tables
MEAS = {"Table 2": 3.70, "Fig. 1a": 3.81}

F400_NOTE = ("**F 400 deliberately not run (user 2026-12-09).** The queue rule (start F 400 when the 500 rpm check fails) was "
             "overridden on purpose: S2b already matches 400 rpm (+0.1 σ), F 400 would probably not settle in the time left "
             "(F 500 did not), and a 400 rpm run would not test the 500 rpm gap.")


def headline_rows():
    s2 = json.loads((R / "s2_bubbles.json").read_text())
    s2b = json.loads((R / "s2b_breakup.json").read_text())
    out = {}
    for cal, key in (("Table 2", "table2"), ("Fig. 1a", "fig1a")):
        e = next(x for x in s2[key] if x["yh0_pct_air"] == Y)
        out[f"{cal} | S2 fixed d_b"] = next(r for r in e["rows"] if r["rpm"] == 500)
        e = next(x for x in s2b["results"][f"{cal} | S2b break-up, cap 4 mm"] if x["yh0_pct_air"] == Y)
        out[f"{cal} | S2b break-up, cap 4 mm"] = next(r for r in e["rows"] if r["rpm"] == 500)
    return out


def apparent(kb, ks):
    return K.apparent_kla(kb, ks, qb_ml_min=QB, qhs_ml_min=0.0, yh0_pct_air=Y, t_end_s=S1.T_END,
                          stop_do_pct=S1.STOP_DO)["apparent_h"]


def main():
    lb = json.loads((R / "f500_lower_bound.json").read_text())["rows"]
    ratios = {"free gas (main)": 1 / lb["without outlet, inlet and trapped cells"]["holdup"]["oneway_vs_F500_lb"],
              "whole tank": 1 / lb["whole tank"]["holdup"]["oneway_vs_F500_lb"]}
    res = {}
    for name, r in headline_rows().items():
        cal = name.split(" | ")[0]
        p0 = apparent(r["kLa_b_nominal"], r["kLa_s_nominal"])
        d = dict(measured=MEAS[cal], sigma=r["sigma_total"], kLa_b=r["kLa_b_nominal"], kLa_s=r["kLa_s_nominal"],
                 pred_nominal=p0, pred_median=r["pred_median"], pred_lo=r["pred_lo"], pred_hi=r["pred_hi"], whatif={})
        for rn, Rv in ratios.items():
            p = apparent(Rv * r["kLa_b_nominal"], r["kLa_s_nominal"])
            f = p / p0
            d["whatif"][rn] = dict(R=Rv, pred=p * r["pred_median"] / p0, lo=r["pred_lo"] * f, hi=r["pred_hi"] * f,
                                   gain_pct=100 * (f - 1), miss_pct=100 * (p * r["pred_median"] / p0 / MEAS[cal] - 1),
                                   miss_sigma=(p * r["pred_median"] / p0 - MEAS[cal]) / r["sigma_total"])
        res[name] = d
    json.dump(dict(generated=datetime.now().isoformat(timespec="minutes"), yh0_pct_air=Y, ratios=ratios, rows=res,
                   label="lower-bound what-if from an unsettled run; not a calibrated prediction"),
              open(OUT.with_suffix(".json"), "w"), indent=1)

    rm, rw = ratios["free gas (main)"], ratios["whole tank"]
    L = [f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/f500_whatif.py` (results/f500_whatif.json).", "",
         "**Lower-bound what-if from an unsettled run: NOT a calibrated prediction.** F 500 was stopped at 1.92 s before its "
         "holdup settled, and failed the acceptance rule; nothing here enters any calibration.", "",
         f"Holdup ratio F 500 (1.92 s, lower bound) / one-way 500 rpm: **R ≥ {rm:.2f}** (x ≥ {rm - 1:.2f}) on free gas "
         f"(outlet, inlet and trapped cells excluded on both sides; main), R ≥ {rw:.2f} over the whole tank (includes F's "
         "trapped gas, which is not free; reference only). Source: results/f500_lower_bound.json.", "",
         f"Applied to the bubble part kLa_b at 500 rpm only (kLa_b ∝ holdup at the same k_L and bubble size); kLa_s, the 300 rpm "
         f"calibration and y_h(0) = {Y:g} % unchanged; apparent kLa recomputed with the same DO-probe model. The 95 % range is "
         "the S2 / S2b range scaled by the nominal ratio (approximate; the Monte Carlo was not re-run).", "",
         "| calibration, model | measured (h⁻¹) | as reported: median [95 %%] | what-if, R ≥ %.2f (free gas): ≥ median [95 %%] | "
         "vs measured | what-if, R ≥ %.2f (whole tank) |" % (rm, rw), "|---|---|---|---|---|---|"]
    for name, d in res.items():
        m, w = d["whatif"]["free gas (main)"], d["whatif"]["whole tank"]
        L.append(f"| {name.replace(' | ', ', ')} | {d['measured']:.2f} | {d['pred_median']:.2f} [{d['pred_lo']:.2f}–{d['pred_hi']:.2f}] | "
                 f"≥ {m['pred']:.2f} [{m['lo']:.2f}–{m['hi']:.2f}] (+{m['gain_pct']:.0f} %) | {m['miss_pct']:+.0f} %, "
                 f"{m['miss_sigma']:+.1f} σ | ≥ {w['pred']:.2f} ({w['miss_pct']:+.0f} %, {w['miss_sigma']:+.1f} σ) |")
    t2 = res["Table 2 | S2b break-up, cap 4 mm"]["whatif"]["free gas (main)"]
    t2s = res["Table 2 | S2 fixed d_b"]["whatif"]["free gas (main)"]
    L += ["", f"Reading: if F's settled free-gas holdup is at least its 1.92 s value, the one-way under-estimate of the 500 rpm "
          f"holdup would raise the 500 rpm prediction by at least {t2s['gain_pct']:.0f} % (S2) and {t2['gain_pct']:.0f} % (S2b) "
          f"against Table 2. On this lower bound alone S2 stays {-t2s['miss_pct']:.0f} % and S2b {-t2['miss_pct']:.0f} % below Table 2 (Fig. 1a: see the table). "
          "The gap would close further only if F's holdup keeps rising, which this run cannot show. Model vs model; "
          "how far the settled holdup lies above the 1.92 s value is unknown.", "", F400_NOTE]
    OUT.with_suffix(".md").write_text("# F 500 lower-bound what-if for the 500 rpm kLa (user 2026-12-09)\n\n" + "\n".join(L) + "\n")
    print("\n".join(L))


def whatif_lines(level="####"):
    p = OUT.with_suffix(".md")
    if not p.exists():
        return []
    return ["", f"{level} What-if: 500 rpm prediction with F 500's holdup lower bound (lower bound, not calibrated)", "",
            *p.read_text().split("\n")[2:]]


if __name__ == "__main__":
    main()
