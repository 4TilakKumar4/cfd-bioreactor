#!/usr/bin/env python3
"""End of the overnight run: rewrite the 'Running' part of STATUS.md with what finished and what was skipped, and
append ladder rows (project results/ladder.csv, note 'study 2026-11_geometry_sweep') for every completed sweep case
and candidate. Usage: python3 finish_status.py"""
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

ST = Path(__file__).resolve().parents[1]
REPO = ST.parents[1]
sys.path.insert(0, str(REPO / "scripts" / "post"))
from foamio import append_ladder, ladder_row  # noqa: E402


def main():
    rows = [r for r in csv.DictReader(open(ST / "results" / "blade_sweep.csv")) if r.get("height_mm", "") in ("", "24")] if (ST / "results" / "blade_sweep.csv").exists() else []
    done = [r for r in rows if r["checks_status"].startswith("OK")]
    failed = [r for r in rows if r["checks_status"].startswith("FAILED")]
    skipped = [r for r in rows if r["checks_status"] == "SKIPPED"]
    cands = json.loads((ST / "results" / "candidates.json").read_text())["candidates"] if (ST / "results" / "candidates.json").exists() else []
    cdone = {}
    for mode in ("250mL_441rpm", "117mL_441rpm"):
        for c in cands:
            p = ST / "cases" / "candidates" / f"{c['id']}_{mode}" / "checks.json"
            if p.exists():
                cdone[f"{c['id']}_{mode}"] = json.loads(p.read_text())
    tr = {}
    for c in cands:
        p = ST / "cases" / "candidates" / f"{c['id']}_250mL_441rpm_tracer" / "tracer.json"
        if p.exists() and "results" in json.loads(p.read_text()):
            tr[c["id"]] = json.loads(p.read_text())["results"]
    steps = (ST / "logs" / "overnight_steps.md").read_text() if (ST / "logs" / "overnight_steps.md").exists() else ""
    st = (ST / "STATUS.md").read_text()
    i, j = st.index("## Running"), st.index("## Decisions taken") if "## Decisions taken" in st else len(st)
    new = (f"## Running\n- Nothing ({datetime.now():%Y-%m-%d %H:%M}): the overnight run is over. Report: `results/geometry_sweep_report.md`.\n\n"
           "## Overnight result (2026-11-21)\n"
           f"- Sweep: {len(done)} of 36 cases completed with all checks; {len(failed)} FAILED; {len(skipped)} not started (deadline)."
           + (f" Failed: {', '.join(r['id'] for r in failed)}." if failed else "") + "\n"
           f"- Candidates selected: {', '.join(c['id'] for c in cands) or 'none'}.\n"
           f"- 250 mL / 441 rpm steady runs finished: {sum(1 for k in cdone if '250mL' in k)} of {len(cands)}; mixing times: {len(tr)} of {len(cands)}.\n"
           f"- 117.5 mL single-impeller runs finished: {sum(1 for k in cdone if '117mL' in k)} of {len(cands)}.\n"
           "- Steps run and skipped (logs/overnight_steps.md):\n" + "".join(f"  {l}\n" for l in steps.splitlines() if l.strip()) +
           "- Rung 3f is still paused at 7.985 s; the gas-off control was not started.\n\n")
    (ST / "STATUS.md").write_text(st[:i] + new + st[j:])
    lad = []
    note0 = "study 2026-11_geometry_sweep"
    for r in done:
        case = ST / "cases" / "sweep" / r["id"]
        note = f"{note0}; sweep {r['id']} (θ {r['theta']}°, t {r['t_mm']} mm, w {r['w']}); 200 mL, 300 rpm; P_eps/P_shaft {r['P_ratio']}; mesh {r['mesh_flag']}"
        lad.append(ladder_row("rungG_sweep", case, "Np_total", float(r["Np_total"]), "-", reference=1.34, note=note, rpm=300,
                              n_cells=r.get("cells"), iterations=3000))
    for k, c in cdone.items():
        case = ST / "cases" / "candidates" / k
        extra = ""
        cid = k.split("_250mL")[0].split("_117mL")[0]
        if "250mL" in k and cid in tr:
            extra = f"; theta95 volume Sc_t 0.7 {tr[cid]['C07']['theta95_volume_CoV']:.2f} s, 0.9 {tr[cid]['C09']['theta95_volume_CoV']:.2f} s (target 4.4 s)"
        if "117mL" in k:
            lad.append(ladder_row("rungG_candidate", case, "Np_impellerLower", c["Np_lower"], "-", reference=0.75,
                                  note=f"{note0}; {k}: single impeller, upper out of the liquid", rpm=441, n_cells=c.get("cells"), iterations=c["iterations"]))
        else:
            lad.append(ladder_row("rungG_candidate", case, "Np_total", c["Np_total"], "-", reference=1.34,
                                  note=f"{note0}; {k}; P_eps/P_shaft {c['P_ratio']:.3f}{extra}", rpm=441, n_cells=c.get("cells"), iterations=c["iterations"]))
    if lad:
        append_ladder(lad, str(REPO / "results" / "ladder.csv"))
    print(f"STATUS updated; {len(lad)} ladder rows")


if __name__ == "__main__":
    main()
