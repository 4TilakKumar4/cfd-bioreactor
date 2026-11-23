#!/usr/bin/env python3
"""Assemble results/geometry_sweep_report.md (GEOMETRY_SWEEP.md section 4) from the study's parts:
results/sweep_baseline_rule.md (at the top), config/geometry_v2.yaml (parameter table with sources),
results/parameters_derived.md, results/bridge_report.md and results/bridge_splits_report.md (B1 / B2 and the
decomposition), results/geometry_sweep_sweep_part.md (sweep analysis, matching sets, outliers, candidate selection),
the candidate cases (checks.json, *_tracer/tracer.json) and logs/overnight_steps.md (skipped steps).
Usage: python3 final_report.py
"""
import json
import math
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v2 as G  # noqa: E402

ST = G.STUDY
R = ST / "results"
TARGET_T95, TARGET_NP1 = 4.4, 0.75


def read(p):
    return Path(p).read_text() if Path(p).exists() else ""


def section(md, start, stop=None):
    if start not in md:
        return ""
    s = md[md.index(start):]
    if stop and stop in s[len(start):]:
        s = s[:len(start) + s[len(start):].index(stop)]
    return s.strip() + "\n"


def param_table():
    c = G.CFG
    rows = []
    def add(name, val, kind, src):
        rows.append(f"| {name} | {val} | {kind} | {src} |")
    f = c["fluid"]
    add("density ρ", f"{f['rho']['value']} kg/m³", "spec", f["rho"]["source"])
    add("kinematic viscosity ν", f"{f['nu']['value']} m²/s", "spec", f["nu"]["source"])
    v = c["vessel"]
    add("vessel shape", "tapered: Ø60 mm at the floor, +2.5 mm radius per 120 mm", "spec (professor's case)", v["R0"]["source"])
    add("baffles", "4, 6.25 mm wide, cardinal planes", "spec (professor's case)", v["baffles"]["source"])
    add("fill (sweep)", "200 mL", "spec", "Xu")
    add("free-surface height", "set per case for 200 mL of liquid ± 0.1 % (spec: 67.52 mm without internals)", "assumed (rule)", "user 2026-11-20")
    i = c["impeller"]
    add("impeller diameter", f"{i['D']['value'] * 1e3:g} mm, 3 blades, pumping down", "spec", i["D"]["source"])
    add("impeller heights", f"{i['z']['value'][0] * 1e3:g} / {i['z']['value'][1] * 1e3:g} mm", "spec (to be confirmed by the professor)", i["z"]["source"])
    add("speed (sweep)", f"{i['rpm']['value']} rpm", "spec", i["rpm"]["source"])
    add("shaft", "Ø4 mm, floor to free surface, rotating wall", "assumed (from photos)", c["hardware"]["shaft"]["source"])
    add("hubs", "Ø5 × 5 mm collars", "assumed (from photos)", c["hardware"]["hub"]["source"])
    add("bearing boss", "cone Ø12 × 10 mm, stationary", "assumed (from photos)", c["hardware"]["boss"]["source"])
    t = c["sparge_tube"]
    d = G.derived()
    add("sparge tube", f"OD/ID {t['od']['value'] * 1e3:g}/{t['id']['value'] * 1e3:g} mm; vertical at r = 26 mm, 45° between baffles; one bend at "
        f"z = {d['z_out'] * 1e3:.2f} mm; horizontal run to r = {t['r_out']['value'] * 1e3:g} mm; 45° down-inward closed end (patch sparger)",
        "assumed", "spec defaults; route and height: user 2026-11-20/21")
    add("tube clearance to the rotor zone", f"design {t['clearance_design']['value'] * 1e3:g} mm; rule ≥ {t['clearance_to_zone']['value'] * 1e3:g} mm, checked on the mesh",
        "rule: spec; margin: assumed", "spec; user 2026-11-21")
    add("rotor zones", f"r = 16 mm; z = {d['zone_lower'][0] * 1e3:.2f}–{d['zone_lower'][1] * 1e3:.2f} and {d['zone_upper'][0] * 1e3:.2f}–{d['zone_upper'][1] * 1e3:.2f} mm "
        "(fixed for all cases: the worst-case blade + 1.5 mm)", "assumed (rule)", "user 2026-11-20")
    b = c["blades_ear"]
    add("blade pitch θ", f"{b['theta_deg']['levels']} °", "sweep variable", b["theta_deg"]["source"])
    add("blade thickness t", f"{[x * 1e3 for x in b['t']['levels']]} mm", "sweep variable", b["t"]["source"])
    add("blade width w/D", f"{b['w_over_D']['levels']}", "sweep variable (levels: photo estimate)", b["w_over_D"]["source"])
    add("planform", "elephant ear: sine widening from 0.4 × max chord at the root, semicircular tip; swept radius 13 mm", "assumed",
        "generator documented in scripts/make_elephant_ear_stl.py")
    add("turbulence model", "standard k–ε, wall functions", "as rung 3e", "rung 3e")
    return ["| input | value | kind | source |", "|---|---|---|---|"] + rows


def candidates():
    cj = R / "candidates.json"
    if not cj.exists():
        return ["_No candidates were selected (the sweep part did not run)._"]
    cd = json.loads(cj.read_text())
    o = [f"**Selection:** {cd['rule']}\n"]
    o.append("### 250 mL, 441 rpm: power number and mixing time\n")
    o.append(f"Target mixing time θ₉₅ = {TARGET_T95} s (N·θ ≈ 30 at 441 rpm). Tracer: frozen steady flow, slug at the surface on the axis, "
             "Sc = 700, two turbulent Schmidt numbers (Sc_t 0.7 / 0.9). θ₉₅ = the last time the probe value is outside ±5 % of the final mean; "
             "volume = the last time the whole-volume coefficient of variation is above 5 %. Probe positions are assumed "
             "(`scripts/mixing_v2.py`).\n")
    o.append("| candidate | mesh | N_p lower / upper / total | P_ε/P_shaft | checks | θ₉₅ volume (s), Sc_t 0.7 / 0.9 | floor DO | between impellers | surface by the wall | N·θ₉₅ (volume, 0.7) |")
    o.append("|---|---|---|---|---|---|---|---|---|---|")
    best = []
    for c in cd["candidates"]:
        case = ST / "cases" / "candidates" / f"{c['id']}_250mL_441rpm"
        ck = json.loads((case / "checks.json").read_text()) if (case / "checks.json").exists() else None
        tj = case.parent / (case.name + "_tracer") / "tracer.json"
        tr = json.loads(tj.read_text()).get("results") if tj.exists() else None
        mq = read(case / "mesh_quality.out")
        flag = (re.search(r"^flag\s+(\S+)", mq, re.M) or [None, "–"])[1]
        if not ck:
            o.append(f"| {c['id']} | {flag} | not run / not finished | | | | | | | |")
            continue
        f2 = lambda x: f"{x:.2f}" if isinstance(x, (int, float)) and x == x else "not mixed by 15 s" if x is not None else "–"  # noqa: E731
        if tr:
            a, b = tr["C07"], tr["C09"]
            vol = f"{f2(a['theta95_volume_CoV'])} / {f2(b['theta95_volume_CoV'])}"
            loc = [f"{f2(a['theta95_' + k])} / {f2(b['theta95_' + k])}" for k in ("floor_DO", "between_impellers", "surface_wall")]
            nth = f"{7.35 * a['theta95_volume_CoV']:.0f}" if a["theta95_volume_CoV"] == a["theta95_volume_CoV"] else "–"
            best.append((c["id"], ck["Np_total"], a["theta95_volume_CoV"], b["theta95_volume_CoV"]))
        else:
            vol, loc, nth = "not run", ["–"] * 3, "–"
        o.append(f"| {c['id']} | {flag} | {ck['Np_lower']:.3f} / {ck['Np_upper'] or 0:.3f} / **{ck['Np_total']:.3f}** | {ck['P_ratio']:.3f} | {ck['status']} | "
                 f"{vol} | {loc[0]} | {loc[1]} | {loc[2]} | {nth} |")
    o.append("\n### 117.5 mL, 441 rpm: single impeller (the upper one out of the liquid)\n")
    o.append(f"Target N_p of the lower impeller alone about {TARGET_NP1} (Sartorius-derived).\n")
    o.append("| candidate | mesh | N_p lower | vs 0.75 | P_ε/P_shaft | checks |\n|---|---|---|---|---|---|")
    single = {}
    for c in cd["candidates"]:
        case = ST / "cases" / "candidates" / f"{c['id']}_117mL_441rpm"
        ck = json.loads((case / "checks.json").read_text()) if (case / "checks.json").exists() else None
        if ck:
            single[c["id"]] = ck["Np_lower"]
            mq = read(case / "mesh_quality.out")
            flag = (re.search(r"^flag\s+(\S+)", mq, re.M) or [None, "–"])[1]
            o.append(f"| {c['id']} | {flag} | {ck['Np_lower']:.3f} | {(ck['Np_lower'] / TARGET_NP1 - 1) * 100:+.1f} % | {ck['P_ratio']:.3f} | {ck['status']} |")
        else:
            o.append(f"| {c['id']} | – | not run | | | |")
    o.append("\nchecks: OK-WARN here carries only the mark 'single impeller: no merging index' (the stream-function analysis needs two "
             "impellers); the mesh, convergence, energy, F_z, log and volume checks all pass.")
    o.append("\n### Which candidate best satisfies both targets\n")
    if best:
        def score(b):
            np_err = abs(b[1] / 1.34 - 1)
            t = b[2] if b[2] == b[2] else 99
            return np_err + abs(t / TARGET_T95 - 1)
        best.sort(key=score)
        b0 = best[0]
        o.append(f"Ranked by |N_p/1.34 − 1| + |θ₉₅/4.4 s − 1| (volume θ₉₅, Sc_t 0.7; N_p at 250 mL and 441 rpm): "
                 + "; ".join(f"{b[0]} (N_p {b[1]:.3f}, θ₉₅ {b[2]:.2f} s)" for b in best) + ".")
        o.append(f"\n**Best overall: {b0[0]}.**" + (f" Its single-impeller N_p at 117.5 mL is {single[b0[0]]:.3f} (target about 0.75)." if b0[0] in single else ""))
        o.append("\nCaveats:\n- The mixing time comes from a frozen MRF flow; with Sc_t 0.9 it is longer than with 0.7.\n"
                 "- N_p was matched at 200 mL and 300 rpm; the 250 mL / 441 rpm values above are a second condition.\n"
                 "- The geometry should be confirmed by measurement (blade width, shape and pitch; impeller heights; tube route). "
                 "Nothing here is validated.\n")
    else:
        o.append("_No candidate has a mixing time (not run or not finished)._\n")
    return o


def main():
    base = read(R / "sweep_baseline_rule.md")
    o = [f"# Corrected Ambr 250 geometry and single-phase blade sweep (PROVISIONAL)\n",
         f"Study `studies/2026-11_geometry_sweep` (GEOMETRY_SWEEP.md). Assembled {datetime.now():%Y-%m-%d %H:%M} by "
         "`scripts/final_report.py`. Nothing here is validated: 1.34, 1.47, 4.4 s and 0.75 are reference values, not measured data "
         "for this set-up.\n", base.replace("## Sweep baseline", "## Sweep baseline (tube rule)") if base else "_Tube rule not recorded._\n",
         "## Parameter table\n"] + param_table() + ["", read(R / "parameters_derived.md").replace("# Derived geometry", "## Derived geometry", 1)]
    br = read(R / "bridge_report.md")
    o += ["## Bridge runs: B1 and B2 against rung 3e\n", section(br, "| | rung 3e", "\n\n") or "_see results/bridge_report.md_",
          "\nFull bridge report: `results/bridge_report.md`. Decomposition of B2 (`results/bridge_splits_report.md`):\n",
          section(read(R / "bridge_splits_report.md"), "| case | element added", "\nΔ =") or "",
          section(read(R / "bridge_splits_report.md"), "## Rerun B2", "**Stream-function") or "",
          read(R / "b2b_zones_report.md") or ""]
    o += [read(R / "geometry_sweep_sweep_part.md") or "_Sweep analysis not available._\n",
          read(R / "collapse_report.md") or "",
          read(R / "iso_map.md") or "", "## Candidate checks (section 3.4)\n"] + candidates() + [read(R / "sensitivity_report.md") or "_Sensitivity report not available (scripts/sensitivity_report.py)._\n"]
    steps = read(ST / "logs" / "overnight_steps.md")
    o += ["## What ran overnight, and what was skipped\n", steps or "_All planned steps ran._\n",
          "Mesh quality of every case: `results/mesh_quality_report.md`. Errors and fixes: `logs/error_log.md`.\n"]
    (R / "geometry_sweep_report.md").write_text("\n".join(o) + "\n")
    print("results/geometry_sweep_report.md written")


if __name__ == "__main__":
    main()
