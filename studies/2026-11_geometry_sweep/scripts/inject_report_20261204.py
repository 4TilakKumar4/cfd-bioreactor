#!/usr/bin/env python3
"""inject_report_20261204.py: injection-position test (user 2026-12-03, item 3; started 2026-12-04 on the user's word).
Compares theta95 (each probe and the whole volume, Sc_t 0.7 and 0.9) of the low injection
(cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI_injLow) with the surface injection of the same AMI run
(cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI, injected at t = 16.5865 s from the same settled flow) and with 4.4 s.
Inputs: each case's ami.json (scripts/ami_v2.py analyse) and case.json (tracer origin, injection time).
Writes results/injection_position_20261204.md. Usage: python3 inject_report_20261204.py
"""
import json
import math
from datetime import datetime
from pathlib import Path

ST = Path(__file__).resolve().parents[1]
SURF = ST / "cases" / "candidates" / "th30_t1.5_w0.40_250mL_441rpm_AMI"
LOW = ST / "cases" / "candidates" / "th30_t1.5_w0.40_250mL_441rpm_AMI_injLow"
OUT = ST / "results" / "injection_position_20261204.md"
KEYS = [("theta95_floor_DO", "floor (DO probe)"), ("theta95_between_impellers", "between the impellers"),
        ("theta95_surface_wall", "surface, near the wall"), ("theta95_volume_CoV", "**whole volume (CoV ≤ 5 %)**")]


def f(x):
    return "not reached" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.2f}"


def main():
    s = json.loads((SURF / "ami.json").read_text())
    lo = json.loads((LOW / "ami.json").read_text()) if (LOW / "ami.json").exists() else None
    tj = json.loads((LOW / "case.json").read_text()).get("tracer", {})
    L = ["# Injection-position test: tracer injected low vs at the surface (24/54 mm, AMI)", "",
         "> Candidate th30_t1.5_w0.40 at 250 mL, 441 rpm, impellers 24/54 mm, rotating mesh (AMI), k-ε. Model results only; nothing "
         "is compared with measured data. PROVISIONAL.", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/inject_report_20261204.py`.", "",
         "**Set-up.** Both tracers start from the same settled flow (t = 16.5865 s of the AMI run) and use the same slug (C = 1 in "
         "a 4 mm sphere), probes, Sc_t 0.7 / 0.9 and stop rule (every probe and the volume CoV within the 5 % band for 2 s, at least "
         "6 s; cap: surface 10 s, low 12 s). "
         f"Surface: slug centre on the axis 3 mm below the free surface. Low: slug centre at ({tj.get('origin', '?')}) m = r 8 mm, "
         "2 mm below the lower impeller's lowest blade point (z 18.87 mm), azimuth 225° (opposite the sparge tube at 45°, so the "
         "slug does not overlap it). θ₉₅ = last time the signal leaves the ±5 % band, from the injection. "
         "'Not reached' = still outside the band at the end of the run.", ""]
    if lo is None:
        OUT.write_text("\n".join(L + ["**No results yet.**"]) + "\n")
        print(f"wrote {OUT} (no results)")
        return
    for sc, nm in (("0.7", "C07"), ("0.9", "C09")):
        L += [f"## Sc_t {sc}", "", "| θ₉₅ (s) | surface injection | low injection | low − surface | low vs 4.4 s |", "|---|---|---|---|---|"]
        for k, lab in KEYS:
            a, b = s[nm].get(k), lo[nm].get(k)
            ok = lambda x: x is not None and not (isinstance(x, float) and math.isnan(x))  # noqa: E731
            d = f"{b - a:+.2f}" if ok(a) and ok(b) else "–"
            r = f"{(b / 4.4 - 1) * 100:+.0f} %" if ok(b) else "–"
            L.append(f"| {lab} | {f(a)} | {f(b)} | {d} | {r} |")
        L += ["", f"Run length after injection: surface {s[nm]['t_end_after_inj']:.2f} s, low {lo[nm]['t_end_after_inj']:.2f} s; "
              f"tracer mass drift: surface {s[nm]['mass_drift_pct']:+.2f} %, low {lo[nm]['mass_drift_pct']:+.2f} %.", ""]
    L += [f"Flow during the low-injection run: N_p total {lo['Np_total']:.4f} (surface run's settled window: {s['Np_total']:.4f}); "
          f"FOAM FATAL / NaN in the logs: {lo['fatal_or_nan']}.", ""]
    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
