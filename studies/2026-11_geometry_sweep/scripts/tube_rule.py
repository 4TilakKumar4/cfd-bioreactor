#!/usr/bin/env python3
"""Choose the sweep's sparge-tube baseline from the B2 decomposition (user rule, 2026-11-20) and record it in
results/sweep_baseline_rule.md (copied to the top of the sweep report).

Lower-impeller N_p change B1 -> B2 split into steps (CASE/checks.json, N_p lower; the B2 step uses cases/bridge/
B2_clear1.00, the B2 that ran with the splits, renamed when B2 was rerun with the lowered tube on 2026-11-21):
  heights     B1  -> B2b      shaft+boss  B2b -> B2a      tube in     B2a -> B2c      tube length B2c -> B2
Rule: if the geometry steps (heights + shaft/boss) carry >= 2/3 of the change AND the tube steps together (counted by
size, |tube in| + |tube length|, so two large tube effects that cancel count as 'mixed') carry <= 1/3 of |change|,
the change is a geometry effect not tied to the assumed tube position -> sweep on the B2 hardware (outlet r = 8 mm).
Otherwise (a substantial tube share, or a mixed picture) -> sweep with the B2c tube (outlet r = 15 mm, outside the
blade sweep), stated as the provisional baseline.
Prints the outlet radius in metres on the last line; exit 0, or 2 if a needed case is missing or failed its checks.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

ST = Path(__file__).resolve().parents[1]


def main():
    c = {}
    src = {"B1": "B1", "B2b": "B2b", "B2a": "B2a", "B2c": "B2c", "B2": "B2_clear1.00"}   # B2 step = the B2 run with the splits (same tube height)
    for k in ("B1", "B2b", "B2a", "B2c", "B2"):
        p = ST / "cases" / "bridge" / src[k] / "checks.json"
        if not p.exists():
            print(f"missing {p}"); sys.exit(2)
        c[k] = json.loads(p.read_text())
        if c[k]["status"].startswith("FAILED"):
            print(f"{k} failed its checks: {c[k]['fails']}"); sys.exit(2)
    n = {k: v["Np_lower"] for k, v in c.items()}
    total = n["B2"] - n["B1"]
    steps = {"heights (B1 -> B2b)": n["B2b"] - n["B1"], "shaft and boss (B2b -> B2a)": n["B2a"] - n["B2b"],
             "tube, outlet r = 15 mm (B2a -> B2c)": n["B2c"] - n["B2a"], "tube outlet r = 15 -> 8 mm (B2c -> B2)": n["B2"] - n["B2c"]}
    vals = list(steps.values())
    geo = (vals[0] + vals[1]) / total
    tube_abs = (abs(vals[2]) + abs(vals[3])) / abs(total)
    rule_a = geo >= 2 / 3 and tube_abs <= 1 / 3
    r_out = 0.008 if rule_a else 0.015
    o = [f"## Sweep baseline: which sparge-tube position, and why (decided {datetime.now():%Y-%m-%d %H:%M} by `scripts/tube_rule.py`)\n",
         f"Lower-impeller N_p, B1 {n['B1']:.4f} -> B2 {n['B2']:.4f}: change **{total:+.4f}** ({total / n['B1'] * 100:+.1f} %). Steps "
         "(`cases/bridge/*/checks.json`):\n", "| step | ΔN_p lower | share of the change |", "|---|---|---|"]
    for k, v in steps.items():
        o.append(f"| {k} | {v:+.4f} | {v / total * 100:+.0f} % |")
    o.append(f"\nGeometry steps (heights + shaft/boss): **{geo * 100:.0f} %** of the change; tube steps by size "
             f"(|tube in| + |tube length|): **{tube_abs * 100:.0f} %** of |change|.\n")
    if rule_a:
        o.append("**Rule applied: geometry effect.** At least two-thirds of the change comes from the heights and the shaft/boss, "
                 "and the tube steps carry at most one-third. So the change isn't tied to the assumed tube position, and the sweep runs on "
                 "the **B2 hardware as specified** (sparge outlet at r = 8 mm, under the blades).\n")
    else:
        o.append("**Rule applied: tube-dependent or mixed.** A substantial share of the change comes from the tube steps, or the picture is "
                 "mixed. So the sweep runs with the **B2c tube** (outlet at r = 15 mm, outside the 13 mm blade sweep, same height and route "
                 "otherwise). This is less dependent on the assumed tube route. **It is the provisional baseline:** the spec's outlet "
                 "position (r = 8 mm) is assumed, and B2 against B2c shows how much it matters.\n")
    s = "\n".join(o) + "\n"
    (ST / "results" / "sweep_baseline_rule.md").write_text(s)
    print(s)
    print(r_out)


if __name__ == "__main__":
    main()
