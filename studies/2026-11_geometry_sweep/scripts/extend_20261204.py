#!/usr/bin/env python3
"""extend_20261204.py: fix attempt 1 for the five steady cases of the 2026-12-03 plan that failed only the convergence check
(change > 0.5 % over the last 20 % of 3000 iterations; every other check passed). Allowed fix (study CLAUDE.md: numerical
robustness / iteration count, restarts): restart simpleFoam from the saved iteration-3000 fields and run to 6000 iterations,
nothing else changed. The convergence window is then iterations 4800-6000 (check_case_v2.py: last 20 %).
Per case: controlDict endTime 3000 -> 6000 and startFrom latestTime (the case's own copy), log.simpleFoam of the first 3000
kept as log.simpleFoam.0-3000, watcher + driver token, simpleFoam, writeCellVolumes, mesh_quality_v2.py --yplus,
check_case_v2.py, then the case's row in results/blade_sweep.csv (sweep cases) or results/sensitivities_20261203.json
(sensitivity cases) is replaced, and logs/error_log.md gets the attempt (errlog.py, attempts 1).
4 serial jobs at a time. Usage: python3 extend_20261204.py [--only NAME ...] [--end 6000]
"""
import argparse
import csv
import json
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
from errlog import add_error  # noqa: E402

RUN = ST / "logs" / "run_log.md"
CSV = ST / "results" / "blade_sweep.csv"
SENS = ST / "results" / "sensitivities_20261203.json"
LOCK = threading.Lock()
TAG = {}
S = ST / "cases" / "sensitivity"
CASES = {   # id: (folder, kind)
    "th30_t1.5_w0.40_250mL_441rpm_sst": (S / "th30_t1.5_w0.40_250mL_441rpm_sst", "sens"),
    "th30_t1.5_w0.40_250mL_441rpm_z17_47_sst": (S / "th30_t1.5_w0.40_250mL_441rpm_z17_47_sst", "sens"),
    "th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40": (S / "th30_t1.5_w0.40_250mL_441rpm_z17_47_rot40", "sens"),
    "th30_t1.2_w0.30_z17_47": (ST / "cases" / "sweep_z17_47" / "th30_t1.2_w0.30", "sweep"),
    "th45_t1.2_w0.15_z17_47": (ST / "cases" / "sweep_z17_47" / "th45_t1.2_w0.15", "sweep"),
}


def say(msg):
    with LOCK:
        line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  extend 2026-12-04: {msg}"
        print(line, flush=True)
        with open(RUN, "a") as f:
            f.write(line + "\n")


def run(cmd, cwd, log):
    with open(log, "w") as f:
        return subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT).returncode


def update_sweep_row(i, c):
    with LOCK:
        rows = list(csv.DictReader(open(CSV)))
        cols = list(rows[0].keys())
        for r in rows:
            if r["id"] != i:
                continue
            conv_ok = all(v < 0.5 for v in c["convergence_pct"].values())
            r.update(Np_lower=round(c["Np_lower"], 5), Np_upper=round(c["Np_upper"], 5), Np_total=round(c["Np_total"], 5),
                     P_shaft_mW=round(c["P_shaft_W"] * 1e3, 5), P_eps_mW=round(c["P_eps_W"] * 1e3, 5), P_ratio=round(c["P_ratio"], 4),
                     M_streamfunction=round(c.get("M_streamfunction", float("nan")), 4),
                     M_disc_v2=round(c.get("M_disc_v2", float("nan")), 4),
                     disch_lower_deg=round(c.get("discharge_angle_lower_deg", float("nan")), 1),
                     disch_upper_deg=round(c.get("discharge_angle_upper_deg", float("nan")), 1),
                     Np_shaft=round(c.get("Np_shaft", float("nan")), 5), iterations=c["iterations"],
                     converged="yes" if conv_ok else "no", checks_status=c["status"],
                     notes="; ".join(c["fails"] + c["marks"] + [TAG.get(i, "")]))
        with open(CSV, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)


def update_sens(i, c):
    with LOCK:
        R = json.loads(SENS.read_text())
        old = R.get(i, {})
        c.update({k: old[k] for k in ("height", "var", "mesh_flag") if k in old})
        c["note"] = TAG.get(i, "")
        R[i] = c
        SENS.write_text(json.dumps(R, indent=1, default=str))


def one(i, end, attempt=1, relax=None):
    case, kind = CASES[i]
    tag = f"fix attempt {attempt} (2026-12-04): restarted to {end} iterations" + (f", under-relaxation 0.7 -> {relax}" if relax else "")
    if relax:
        fv = case / "system" / "fvSolution"
        t = fv.read_text()
        if not (case / "system" / "fvSolution.relax0.7").exists():
            (case / "system" / "fvSolution.relax0.7").write_text(t)
        t = re.sub(r'(^\s+U\s+)0\.7;', rf'\g<1>{relax};', t, count=1, flags=re.M)
        t = re.sub(r'(^\s+"\.\*"\s+)0\.7;', rf'\g<1>{relax};', t, count=1, flags=re.M)
        fv.write_text(t)
    t0 = time.time()
    cd = case / "system" / "controlDict"
    s = cd.read_text()
    s = re.sub(r"^endTime\s+\d+;", f"endTime         {end};", s, count=1, flags=re.M)
    s = re.sub(r"^startFrom\s+\w+;", "startFrom       latestTime;", s, count=1, flags=re.M)
    cd.write_text(s)
    prev = {1: "0-3000", 2: "3000-6000"}[attempt]
    if (case / "log.simpleFoam").exists() and not (case / f"log.simpleFoam.{prev}").exists():
        (case / "log.simpleFoam").rename(case / f"log.simpleFoam.{prev}")
    add_error(i, f"not converged after {3000 * attempt} iterations (see the rows above)",
              cause="slow drift of the steady solution" if attempt == 1 else "sustained ~2 % torque oscillation (k-omega SST, frozen rotor)",
              fix=f"fix attempt {attempt}: " + tag.split(": ", 1)[1] + " (numerics only)",
              result="running", counts=f"yes ({attempt} of 2)", status="open", attempts=attempt,
              counter_note=f"attempt {attempt} {datetime.now():%Y-%m-%d %H:%M}: " + tag.split(": ", 1)[1])
    token = subprocess.Popen(["sleep", "86400"])
    (case / ".driver.pid").write_text(str(token.pid))
    watcher = subprocess.Popen([sys.executable, "-u", str(HERE / "watch_run.py"), str(case), "--driver-pid", str(case / ".driver.pid"),
                                "--interval", "60"], stdout=open(case / "watch.out", "w"), stderr=subprocess.STDOUT)
    TAG[i] = tag
    say(f"{i}: {tag}")
    rc = run(["openfoam", "-c", "simpleFoam > log.simpleFoam 2>&1 && postProcess -latestTime -func writeCellVolumes > log.postProcess 2>&1"],
             case, case / "run.extend.out")
    status = "solver failed"
    if rc:
        add_error(i, f"restart failed (rc {rc}; see log.simpleFoam)", fix="-", result="FAILED", counts="-", status="open")
    else:
        run([sys.executable, str(HERE / "mesh_quality_v2.py"), str(case), "--id", i, "--yplus"], ST, case / "mesh_quality.out")
        run([sys.executable, str(HERE / "check_case_v2.py"), str(case), "--id", i], ST, case / "checks.out")
        c = json.loads((case / "checks.json").read_text())
        (update_sweep_row if kind == "sweep" else update_sens)(i, dict(c))
        status = c["status"]
        conv = ", ".join(f"{k} {v:.2f} %" for k, v in c["convergence_pct"].items())
        if c["fails"]:
            add_error(i, f"after fix attempt {attempt}: " + "; ".join(c["fails"]), cause="(see convergence)", fix="-",
                      result="kept, flagged" if attempt == 1 else "FAILED after 2 attempts (kept, flagged)", counts="-", status="open")
        say(f"{i}: done at {c['iterations']} iterations, N_p {c['Np_total']:.4f} (lower {c['Np_lower']:.4f}), "
            f"P_eps/P_shaft {c['P_ratio']:.3f}, {status}; change over last 20 %: {conv}; {(time.time() - t0) / 3600:.2f} h")
    token.kill()
    try:
        watcher.wait(timeout=600)
    except subprocess.TimeoutExpired:
        watcher.kill()
    return i, status


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--end", type=int, default=6000)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--attempt", type=int, default=1)
    ap.add_argument("--relax", type=float, help="attempt 2: under-relaxation for U and the other equations (was 0.7)")
    a = ap.parse_args()
    ids = [i for i in CASES if not a.only or i in a.only]
    (ST / "logs" / f"extend_20261204_a{a.attempt}.pid").write_text(str(__import__("os").getpid()))
    with ThreadPoolExecutor(a.jobs) as ex:
        res = list(ex.map(lambda i: one(i, a.end, a.attempt, a.relax), ids))
    say("all done: " + "; ".join(f"{i} {s}" for i, s in res))
    subprocess.run([str(HERE / "notify.sh"), "CFD extend: " + "; ".join(f"{i.replace('th30_t1.5_w0.40_250mL_441rpm_', '')} {s}" for i, s in res)],
                   stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    main()
