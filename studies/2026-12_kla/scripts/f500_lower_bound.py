#!/usr/bin/env python3
"""f500_lower_bound.py: F 500 as a LOWER BOUND (user 2026-12-09).

F 500 was stopped at t = 1.92 s, not settled (results/f500_acceptance_check.md: free-gas holdup still rising about 15 %/s), so
its last fields give a lower bound of the settled holdup and a, not a value. Compared with the one-way model at 500 rpm and
with F 300's settled values (its averaging window), with the 500/300 ratios.
  F 500   : cases/twophase/segment_m071_500rpm_tube20_2p, the single saved time 1.922618 s (instantaneous, not a window mean)
  one-way : cases/bubble_oneway/segment_m071_500rpm_tube20_1way (the fields of its last 1 s, as oneway_check.py)
  F 300 / one-way 300: results/bubble_oneway_compare.json (oneway_check.py at 300 rpm, F window 0.78-1.28 s)
Cells excluded as oneway_check.py: one-way outlet cells (alpha > 1), F's inlet cells, F's trapped cells (alpha > 0.3); the
masks are each speed's own. Outputs results/f500_lower_bound.json and .md. Model vs model only.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
import oneway_check as OC  # noqa: E402
from oneway_check import read_internal, T  # noqa: E402

F500 = ST / "cases" / "twophase" / "segment_m071_500rpm_tube20_2p"
OW500 = ST / "cases" / "bubble_oneway" / "segment_m071_500rpm_tube20_1way"
TEND = "1.922618"
OUT = ST / "results" / "f500_lower_bound"


def main():
    td = F500 / TEND
    alF = read_internal(td / "alpha.air")
    if (td / "d.air").exists():
        d = read_internal(td / "d.air")
        d = np.full_like(alF, float(d)) if np.size(d) == 1 else d
        dsrc = "d.air"
    else:
        d = T.D_B0 * (T.P0 / read_internal(td / "p")) ** (1 / 3)
        dsrc = "d from p (3 mm at 1 bar)"
    aF = 6 * alF / d
    alB, aB, tB, BJ, binfo = OC.one_way(OW500)
    ci = json.loads((F500 / "case.json").read_text())
    src = Path(ci["src"]) if Path(ci["src"]).is_absolute() else ST / ci["src"]
    ref = OC.latest_src(src)
    V = read_internal(ref / "V")
    assert len(alF) == len(alB) == len(V), "not the same mesh"
    outlet = alB > 1.0
    inlet = np.zeros_like(V, bool)
    inlet[T.inlet_cells(F500)] = True
    trap = (alF > T.TRAP_ALPHA) & ~inlet
    keep = ~(outlet | inlet | trap)
    S500 = {}
    for tag, m in (("whole tank", np.ones_like(V, bool)), ("without outlet, inlet and trapped cells", keep)):
        S500[tag] = dict(F=OC.stats(alF, aF, V, m), oneway=OC.stats(alB, aB, V, m))
    C3 = json.loads((ST / "results" / "bubble_oneway_compare.json").read_text())
    assert C3["rpm"] == 300
    S300 = C3["summary"]
    R = dict(generated=datetime.now().isoformat(timespec="minutes"), F500_time_s=float(TEND), F500_d=dsrc,
             F500_case=OC.rel(F500), oneway500=OC.rel(OW500), oneway500_fields=tB, F300_window_s=C3["F_avg_window_s"],
             n_excluded_500=dict(outlet=int(outlet.sum()), inlet=int(inlet.sum()), trapped=int(trap.sum())),
             n_trapped_300=C3["n_trapped_cells"], rows={})
    for tag in S500:
        r = {}
        for q in ("holdup", "a"):
            f5, b5 = S500[tag]["F"][q], S500[tag]["oneway"][q]
            f3, b3 = S300[tag]["F"][q], S300[tag]["oneway"][q]
            r[q] = dict(F500_lb=f5, oneway500=b5, F300=f3, oneway300=b3, ratio_F_lb=f5 / f3, ratio_oneway=b5 / b3,
                        oneway_vs_F500_lb=b5 / f5, oneway_ratio_vs_F_ratio_lb=(b5 / b3) / (f5 / f3))
        R["rows"][tag] = r
    OUT.with_suffix(".json").write_text(json.dumps(R, indent=1, default=float))
    L = ["# F 500 at 1.92 s as a lower bound: vs the one-way model and F 300 (user 2026-12-09)", "",
         f"Generated {R['generated']} by `scripts/f500_lower_bound.py` (results/f500_lower_bound.json). F 500 (`{R['F500_case']}`) was "
         "stopped at t = 1.92 s before it settled (results/f500_acceptance_check.md: the free-gas holdup was still rising, about 15 % "
         "per second), so its values at 1.92 s (one saved time, not a window mean) are a **lower bound** of the settled values, and "
         "the F ratio 500/300 below is a lower bound too. F 300: its averaging window "
         f"{R['F300_window_s'][0]:.2f}–{R['F300_window_s'][1]:.2f} s (results/bubble_oneway_compare.json). One-way: d_b fixed "
         f"{binfo['d_b'] * 1e3:g} mm, fields of the last 1 s; F: d from {dsrc}. 10 mL/min, mesh 0.71, same source flows. "
         f"Excluded at 500 rpm: {R['n_excluded_500']['outlet']} one-way outlet, {R['n_excluded_500']['inlet']} inlet and "
         f"{R['n_excluded_500']['trapped']} trapped cells (300 rpm: {R['n_trapped_300']} trapped; each speed's own cells). Model vs model only.", "",
         "| region | quantity | F 500 (≥, 1.92 s) | one-way 500 | F 300 | one-way 300 | F 500/300 (≥) | one-way 500/300 | one-way/F at 500 (≤) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for tag, r in R["rows"].items():
        for q, x in r.items():
            fmt = (lambda v: f"{v:.3e}") if q == "holdup" else (lambda v: f"{v:.3f}")
            L.append(f"| {tag} | {q}{' (m²/m³)' if q == 'a' else ''} | {fmt(x['F500_lb'])} | {fmt(x['oneway500'])} | {fmt(x['F300'])} | "
                     f"{fmt(x['oneway300'])} | {x['ratio_F_lb']:.3f} | {x['ratio_oneway']:.3f} | {x['oneway_vs_F500_lb']:.3f} |")
    k = R["rows"]["without outlet, inlet and trapped cells"]["holdup"]
    w = R["rows"]["whole tank"]["holdup"]
    L += ["", "Reading: " + (
        f"without the excluded cells the one-way holdup ratio 500/300 is {k['ratio_oneway']:.2f}, F's is at least {k['ratio_F_lb']:.2f} "
        f"(whole tank {w['ratio_oneway']:.2f} vs ≥ {w['ratio_F_lb']:.2f}). "
        + ("Since F was still rising, F's settled ratio would be higher still, so the one-way ratio is at most "
           f"{k['oneway_ratio_vs_F_ratio_lb']:.2f}× F's"
           + (f": the one-way model predicts a FALL in holdup from 300 to 500 rpm ({(k['ratio_oneway'] - 1) * 100:+.0f} %) where F shows a "
              f"rise of at least {(k['ratio_F_lb'] - 1) * 100:+.0f} %." if k['ratio_oneway'] < 1 < k['ratio_F_lb'] else ".")
           + f" At 500 rpm the one-way holdup is at most {k['oneway_vs_F500_lb']:.2f}× F's without the excluded cells "
           f"({w['oneway_vs_F500_lb']:.2f}× whole tank): outside the 15 % rule even against this lower bound."
           if k['oneway_ratio_vs_F_ratio_lb'] < 1 else
           "F's settled ratio is not bounded from above by this run, so the one-way trend may be equal to F's or lower; "
           "this run alone cannot show that the one-way model over-states the trend.")),
          "", "Lower bound only: F 500 is not usable as a settled value (user acceptance rule 2026-12-08, failed). No 500 rpm two-phase "
          "value is used in any calibration or prediction."]
    OUT.with_suffix(".md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def lower_bound_lines(level="###"):
    """Lines for the S2 / S2b reports (user 2026-12-09): the lower-bound section from results/f500_lower_bound.md, if present."""
    p = OUT.with_suffix(".md")
    if not p.exists():
        return []
    body = p.read_text().split("\n")
    from f500_whatif import whatif_lines
    return [f"{level} F 500 at 1.92 s as a lower bound (user 2026-12-09)", "", *body[2:], *whatif_lines(level)]


if __name__ == "__main__":
    main()
