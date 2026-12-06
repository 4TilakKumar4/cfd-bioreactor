#!/usr/bin/env python3
"""state_check_20261204.py: are the 17/47 mm steady results at 3000 iterations in their final flow state?
Why (2026-12-04): at 17/47 mm the lower impeller shows two states. Low: discharge 30-45 deg from straight down, lower N_p
~0.6 x the 24/54 value (35 of 37 sweep cases and the candidate baseline at 3000 iterations). High: discharge 60-73 deg (the
zone-r 19.5 and SST variants; +40 deg rotor and th30_t1.2_w0.30 moved low -> high between 3000 and 6000 iterations; the 17/47
AMI run's N_p 1.34-1.38 matches the high state, the steady baseline gave 1.20). The 0.5 % / last-20 % test can pass during a
slow transient.
What: COPIES of a sample (the candidate baseline + 11 sweep cases over the box corners and centre) to
cases/sensitivity/statecheck/<case>, restarted from their iteration-3000 fields to 9000 iterations; nothing else changed.
The original cases and their rows in blade_sweep.csv are untouched. Per copy: watcher + driver token, simpleFoam,
writeCellVolumes, mesh_quality_v2.py --yplus, check_case_v2.py (ids <id>_it9000). Results: results/state_check_20261204.json
and .md (3000 vs 9000: N_p lower / upper / total, lower discharge angle, lower torque every 1500 iterations).
4 serial jobs; no new copy starts after --deadline. Usage: python3 state_check_20261204.py [--deadline 13:55] [--report]
"""
import argparse
import csv
import glob
import json
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
from errlog import add_error  # noqa: E402

RUN = ST / "logs" / "run_log.md"
OUTJ = ST / "results" / "state_check_20261204.json"
OUTM = ST / "results" / "state_check_20261204.md"
DST = ST / "cases" / "sensitivity" / "statecheck"
LOCK = threading.Lock()
SW = ST / "cases" / "sweep_z17_47"
SAMPLE = [("th30_t1.5_w0.40_250mL_441rpm_z17_47", ST / "cases" / "candidates" / "th30_t1.5_w0.40_250mL_441rpm_z17_47")] + [
    (f"{c}_z17_47", SW / c) for c in (
        "th30_t1_w0.30", "th30_t1_w0.50", "th30_t1.5_w0.50", "th45_t1_w0.30", "th45_t1_w0.50", "th45_t1.5_w0.30",
        "th45_t1.5_w0.50", "th35_t1.2_w0.40", "th40_t1.2_w0.40", "th45_t1.2_w0.25", "th30_t1.5_w0.40")]
END = 9000


def say(msg):
    with LOCK:
        line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  state check 2026-12-04: {msg}"
        print(line, flush=True)
        with open(RUN, "a") as f:
            f.write(line + "\n")


def run(cmd, cwd, log):
    with open(log, "w") as f:
        return subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT).returncode


def copy(src, dst):
    def ign(d, names):
        if Path(d) == src:
            return [n for n in names if (re.fullmatch(r"[0-9.e+-]+", n) and n != "3000") or n.startswith("processor") or (n.startswith("log.") and n != "log.checkMesh")
                    or n.endswith(".out") or n.startswith("checks") or n in ("case.foam", ".driver.pid", "mixing", "0")]
        return []
    shutil.copytree(src, dst, ignore=ign)
    cd = dst / "system" / "controlDict"
    s = cd.read_text()
    s = s.replace('#include "../../../../../../', '#include "../../../../../../../')   # the copy sits one folder deeper
    s = re.sub(r"^endTime\s+\d+;", f"endTime         {END};", s, count=1, flags=re.M)
    s = re.sub(r"^startFrom\s+\w+;", "startFrom       latestTime;", s, count=1, flags=re.M)
    s = re.sub(r"^purgeWrite\s+\d+;", "purgeWrite      1;", s, count=1, flags=re.M)
    cd.write_text(s)


def record(i, d):
    with LOCK:
        R = json.loads(OUTJ.read_text()) if OUTJ.exists() else {}
        R[i] = d
        OUTJ.write_text(json.dumps(R, indent=1, default=str))


def torque_series(case):
    out = {}
    for fo in ("impellerLowerForces",):
        fs = sorted(glob.glob(str(case / "postProcessing" / fo / "*" / "moment.dat")), key=lambda p: float(Path(p).parent.name))
        d = np.vstack([np.loadtxt(f, comments="#", ndmin=2) for f in fs])
        for a in range(1500, END + 1, 1500):
            m = (d[:, 0] > a - 300) & (d[:, 0] <= a)
            if m.any():
                out[a] = float(abs(d[m, 3].mean()))
    return out


def one(i, src, deadline):
    if deadline and datetime.now() > deadline:
        say(f"{i}: not started (deadline {deadline:%H:%M})")
        record(i, dict(status="SKIPPED", note="deadline"))
        return i, "SKIPPED"
    t0 = time.time()
    case = DST / src.name
    if case.exists():
        say(f"{i}: copy exists, skipped")
        return i, "exists"
    copy(src, case)
    j = f"{i}_it9000"
    token = subprocess.Popen(["sleep", "86400"])
    (case / ".driver.pid").write_text(str(token.pid))
    watcher = subprocess.Popen([sys.executable, "-u", str(HERE / "watch_run.py"), str(case), "--driver-pid", str(case / ".driver.pid"),
                                "--interval", "60"], stdout=open(case / "watch.out", "w"), stderr=subprocess.STDOUT)
    say(f"{i}: copy restarted 3000 -> {END} iterations ({case.relative_to(ST)})")
    rc = run(["openfoam", "-c", "simpleFoam > log.simpleFoam 2>&1 && postProcess -latestTime -func writeCellVolumes > log.postProcess 2>&1"],
             case, case / "run.out")
    status = "solver failed"
    if rc:
        add_error(j, f"state-check restart failed (rc {rc}; see log.simpleFoam)", result="FAILED (diagnostic copy)")
        record(i, dict(status="FAILED", note=f"rc {rc}"))
    else:
        run([sys.executable, str(HERE / "mesh_quality_v2.py"), str(case), "--id", j], ST, case / "mesh_quality.out")
        run([sys.executable, str(HERE / "mesh_quality_v2.py"), str(case), "--id", j, "--yplus"], ST, case / "mesh_quality.out")
        run([sys.executable, str(HERE / "check_case_v2.py"), str(case), "--id", j], ST, case / "checks.out")
        c = json.loads((case / "checks.json").read_text())
        c0 = json.loads((src / "checks.json").read_text())
        c["at3000"] = {k: c0.get(k) for k in ("Np_lower", "Np_upper", "Np_total", "discharge_angle_lower_deg", "discharge_angle_upper_deg",
                                              "P_ratio", "M_streamfunction", "status", "convergence_pct")}
        c["torque_lower_abs"] = torque_series(case)
        c["wall_time_h"] = (time.time() - t0) / 3600
        record(i, c)
        status = c["status"]
        say(f"{i}: done at {c['iterations']}: N_p {c0['Np_total']:.4f} -> {c['Np_total']:.4f}, lower {c0['Np_lower']:.4f} -> "
            f"{c['Np_lower']:.4f}, lower discharge {c0.get('discharge_angle_lower_deg', float('nan')):.1f} -> "
            f"{c.get('discharge_angle_lower_deg', float('nan')):.1f} deg, {status}")
    token.kill()
    try:
        watcher.wait(timeout=600)
    except subprocess.TimeoutExpired:
        watcher.kill()
    return i, status


def report():
    R = json.loads(OUTJ.read_text()) if OUTJ.exists() else {}
    L = ["# State check: 17/47 mm steady cases continued from 3000 to 9000 iterations (2026-12-04)", "",
         "> Diagnostic on COPIES (`cases/sensitivity/statecheck/`); the sweep's own cases and rows are unchanged. 17/47 mm is the "
         "impeller-height sensitivity test. Model results only; nothing is compared with measured data. PROVISIONAL.", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/state_check_20261204.py --report`.", "",
         "**Question.** At 17/47 mm the lower impeller shows two steady states: *low* (discharge 30–45° from straight down) and "
         "*high* (60–73°, as at 24/54 mm). Two cases moved low → high between 3000 and 6000 iterations although the convergence "
         "test (change < 0.5 % over the last 20 %) had passed or nearly passed at 3000. Do the others move too if run longer?", "",
         "Candidate case: 250 mL, 441 rpm; sweep cases: 200 mL, 300 rpm. Lower torque |M_z| (mN m ×1000 = µN m) as the mean of "
         "the 300 iterations up to each mark.", "",
         "| case | N_p total 3000 → 9000 | N_p lower 3000 → 9000 | lower discharge (°) 3000 → 9000 | state at 9000 | "
         "|M_z| lower (µN m) at 1500 / 3000 / 4500 / 6000 / 7500 / 9000 | checks at 9000 |",
         "|---|---|---|---|---|---|---|"]
    moved = 0
    n = 0
    for i, c in R.items():
        if c.get("status") in ("SKIPPED", "FAILED"):
            L.append(f"| {i} | – | – | – | – | – | {c['status']} ({c.get('note', '')}) |")
            continue
        a = c["at3000"]
        d0, d1 = a.get("discharge_angle_lower_deg"), c.get("discharge_angle_lower_deg")
        st = "high" if d1 and d1 > 52 else "low"
        n += 1
        moved += (d0 is not None and d0 < 52 <= (d1 or 0))
        tq = c["torque_lower_abs"]
        L.append(f"| {i} | {a['Np_total']:.4f} → {c['Np_total']:.4f} ({(c['Np_total'] / a['Np_total'] - 1) * 100:+.1f} %) | "
                 f"{a['Np_lower']:.4f} → {c['Np_lower']:.4f} ({(c['Np_lower'] / a['Np_lower'] - 1) * 100:+.1f} %) | "
                 f"{d0:.1f} → {d1:.1f} | {st} | " + " / ".join(f"{tq[k] * 1e6:.1f}" for k in sorted(tq, key=int)) +
                 f" | {c['status']} |")
    L += ["", f"**{moved} of {n} finished copies moved from the low to the high state** (discharge angle crossing 52°)."]
    OUTM.write_text("\n".join(L) + "\n")
    print(f"wrote {OUTM}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--deadline", default="13:55", help="HH:MM today: no new copy starts after it")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    if a.report:
        return report()
    hh, mm = map(int, a.deadline.split(":"))
    dl = datetime.now().replace(hour=hh, minute=mm, second=0, microsecond=0)
    DST.mkdir(parents=True, exist_ok=True)
    (ST / "logs" / "state_check_20261204.pid").write_text(str(__import__("os").getpid()))
    todo = [(i, s) for i, s in SAMPLE if not a.only or i in a.only]
    with ThreadPoolExecutor(a.jobs) as ex:
        res = list(ex.map(lambda x: one(x[0], x[1], dl), todo))
    report()
    say("all done: " + "; ".join(f"{i} {s}" for i, s in res))
    subprocess.run([str(HERE / "notify.sh"), "CFD state check done: results/state_check_20261204.md"], stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    main()
