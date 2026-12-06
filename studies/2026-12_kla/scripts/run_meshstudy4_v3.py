#!/usr/bin/env python3
"""run_meshstudy4_v3.py: four-mesh study for total N_p (user 2026-12-05, after E's three-mesh study came out divergent).

Same case as E (results/uncertainty_v3.md): baseline heights 23.8/53.8 mm, segment outline, pH probe, 200 mL, 300 rpm, steady
MRF k-epsilon, water at 37 C. Meshes: background scale 0.71 / 1.0 / 1.41 / 2.0 (V3_MESH_SCALE; snappy levels unchanged).
Scale 1.0 = E's mesh_medium (cases/uncertainty/mesh_medium, reused). Why these scales: in E the cell count grew about as
scale^2.3, so a scale step of 1.41 gives a cell-count ratio ~2.2, i.e. r = (N1/N2)^(1/3) ~1.3, the minimum Celik et al.
(2008) recommend (E used 1.25 steps -> r ~1.18).
The three new meshes run at the same time as three serial jobs (nice 10; the steady-batch rule allows 4), each through
run_uncertainty_v3.job(): build, mesh_v3 (4 passes), mesh quality, watcher + phone alerts, Allrun, checks, automatic fix
attempt 1 (restart to 6000 iterations) if only convergence fails, errors via errlog.py.
Then results/meshstudy4_v3.md + .json: N_p per mesh, Celik for the triplets (0.71, 1.0, 1.41) and (1.0, 1.41, 2.0).
Usage: nohup python3 run_meshstudy4_v3.py &      |   python3 run_meshstudy4_v3.py --report
"""
import json
import os
import shutil
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
import notify as NT  # noqa: E402
import run_uncertainty_v3 as U  # noqa: E402

OUTJ = ST / "results" / "meshstudy4_v3.json"
OUTM = ST / "results" / "meshstudy4_v3.md"
OUTLINE = "segment"
NEW = [("mesh4_s071", 0.71), ("mesh4_s141", 1.41), ("mesh4_s200", 2.0)]
MED = ST / "cases" / "uncertainty" / "mesh_medium"
LOCK = threading.Lock()
STATE = {}

U.OUTJ = OUTJ                                   # job() records into this study's json, not E's
_rec = U.record


def _locked_record(name, d):
    with LOCK:
        _rec(name, d)


U.record = _locked_record


def status(state="running"):
    done = [n for n, s in STATE.items() if s == "done"]
    failed = [n for n, s in STATE.items() if s == "failed"]
    running = [n for n, s in STATE.items() if s == "running"]
    NT.set_status(state=state, batch="four-mesh study (N_p, segment, 200 mL, 300 rpm)", total=len(NEW), done=len(done),
                  failed=len(failed), running=running, next="-", eta="~5-6 h from 2026-12-05 start (scale 2.0 sets the pace)",
                  expected_silence_s=3600, driver_pid=os.getpid(), cases=[f"{n}: {s}" for n, s in STATE.items()])


def one(name, scale):
    STATE[name] = "running"
    status()
    try:
        ck = U.job(name, OUTLINE, ["--mesh-scale", str(scale)])
    except Exception as e:  # noqa: BLE001
        U.add_error(f"E4_{name}", f"driver exception: {e!r}", result="case marked FAILED")
        ck = None
    STATE[name] = "done" if ck and not str(ck.get("status", "")).startswith("FAILED") else "failed"
    if ck:
        with LOCK:
            R = json.loads(OUTJ.read_text()) if OUTJ.exists() else {}
            R.setdefault(name, {})["mesh_scale"] = scale
            OUTJ.write_text(json.dumps(R, indent=1, default=str))
    status()


def report():
    R = json.loads(OUTJ.read_text()) if OUTJ.exists() else {}
    med = json.loads((MED / "checks.json").read_text())
    rows = [("mesh4_s071", 0.71), ("mesh_medium (E)", 1.0), ("mesh4_s141", 1.41), ("mesh4_s200", 2.0)]
    data = {}
    for n, s in rows:
        c = med if n.startswith("mesh_medium") else R.get(n)
        if c and c.get("Np_total"):
            data[n] = dict(c, mesh_scale=s)
    L = ["# Four-mesh study, geometry v3 baseline (user 2026-12-05)", "",
         "> Baseline heights 23.8/53.8 mm, outline **segment**, pH probe, 200 mL, 300 rpm, steady MRF k-ε, water at 37 °C. "
         "Model results only. PROVISIONAL. Follows the divergent three-mesh study in `results/uncertainty_v3.md`.", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/run_meshstudy4_v3.py` (`results/meshstudy4_v3.json`; scale 1.0 = "
         "`cases/uncertainty/mesh_medium/checks.json`).", "",
         "| mesh | background scale | cells | N_p lower | N_p upper | **N_p total** | vs scale 1.0 | y+ blades mean / max | P_ε/P_shaft | checks | wall (h) |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    m0 = med["Np_total"]
    for n, s in rows:
        c = data.get(n)
        if not c:
            st = (R.get(n) or {}).get("status", "not run / failed")
            L.append(f"| {n} | {s} | - | - | - | - | - | - | - | {st} | - |")
            continue
        L.append(f"| {n} | {s} | {c.get('cells')} | {c['Np_lower']:.4f} | {c['Np_upper']:.4f} | **{c['Np_total']:.4f}** | "
                 f"{100 * (c['Np_total'] / m0 - 1):+.2f} % | {c.get('yplus_blades_avg')} / {c.get('yplus_blades_max')} | "
                 f"{c.get('P_ratio', float('nan')):.3f} | {c.get('status')} | {c.get('wall_time_h', float('nan')):.2f} |")
    out = {}
    order = [n for n, _ in rows]
    for trip in (order[0:3], order[1:4]):
        if all(t in data for t in trip):
            C, M, F = (data[t] for t in trip)
            o = U.gci(F["Np_total"], M["Np_total"], C["Np_total"], int(F["cells"]), int(M["cells"]), int(C["cells"]))
            out[" / ".join(trip)] = o
    L += ["", "## Celik et al. (2008) per triplet (coarse / medium / fine)", ""]
    if not out:
        L.append("No complete triplet yet.")
    for k, o in out.items():
        L += [f"**{k}**: r21 {o['r21']:.3f}, r32 {o['r32']:.3f}; convergence **{o.get('convergence', o.get('note'))}**"]
        if o.get("convergence") == "monotonic":
            L += [f"- apparent order p {o['p']:.2f}, extrapolated N_p {o['f_ext']:.4f}, GCI fine {o['GCI_fine_pct']:.2f} %, "
                  f"GCI medium {o['GCI_medium_pct']:.2f} %"]
        elif o.get("convergence") == "oscillatory":
            L += [f"- oscillatory: GCI only indicative (p {o['p']:.2f}, GCI fine {o['GCI_fine_pct']:.2f} %)"]
        else:
            L += ["- not monotonic convergence: no apparent order or GCI quoted (the change grows with refinement)"]
        L.append("")
    L += ["Notes: k-ε with standard wall functions; blade y+ in the buffer layer on every mesh (see table), so part of the mesh "
          "dependence may be the wall treatment changing with y+, not discretisation error alone."]
    OUTM.write_text("\n".join(L) + "\n")
    R["gci"] = out
    OUTJ.write_text(json.dumps(R, indent=1, default=str))
    return OUTM, data, out


def main():
    if "--report" in sys.argv:
        print(report()[0])
        return
    (ST / "logs" / "run_meshstudy4_v3.pid").write_text(str(os.getpid()))
    free = shutil.disk_usage(str(ST)).free / 1e9
    U.say(f"four-mesh study started (scales 0.71 / 1.0 reused / 1.41 / 2.0; 3 serial jobs at once); free disk {free:.1f} GB")
    NT.notify("Four-mesh study started", f"segment, probe, 200 mL, 300 rpm; new meshes at scale 0.71, 1.41, 2.0 (1.0 = E's medium)\n"
              f"3 serial jobs at once, ~5-6 h (the 2.0 mesh sets the pace)\ndisk {free:.0f} GB free", "default", "triangular_ruler")
    th = [threading.Thread(target=one, args=nm) for nm in NEW]
    for t in th:
        t.start()
        time.sleep(20)
    for t in th:
        t.join()
    path, data, out = report()
    status("finished")
    lines = [f"{n}: N_p {c['Np_total']:.3f} ({c.get('cells')} cells)" for n, c in data.items()]
    lines += [f"{k.split(' / ')[0]}..: {o.get('convergence', o.get('note'))}" +
              (f", GCI medium {o['GCI_medium_pct']:.1f} %" if o.get("convergence") == "monotonic" else "") for k, o in out.items()]
    NT.notify("Four-mesh study finished", "\n".join(lines) + "\nresults/meshstudy4_v3.md", "high", "checkered_flag")
    U.say("four-mesh study finished: " + "; ".join(lines))


if __name__ == "__main__":
    main()
