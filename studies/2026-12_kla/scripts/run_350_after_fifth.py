#!/usr/bin/env python3
"""run_350_after_fifth.py: 350 rpm add-on to the speed sweep (user 2026-12-05 ~23:30), for the S1 calibration point.

Two steady cases on mesh 1.41: 200 mL, 350 rpm, the gate's outline (segment), with the probe, heights 23.8/53.8 and 17/47 mm.
Same settings and outputs as step C: run_sweep200.py (--rpms 350 --side) -> cases/sweep200/<outline>_probe_<z>_350rpm,
rows in results/speed_sweep_200mL.csv and results/v3_sweep200.json, surface_turb.py, watcher per case, phone messages.
Queued on the fifth core after the current fifth-core chain (queue_20261206.py: references, bubble test, probe tests): waits for
'fifth-core chain finished' in logs/run_log.md (or the queue process gone) and for C to have ended (one writer of the sweep CSV
at a time). One serial job (--jobs 1), nice 10, governed like the other fifth-core jobs (paused 60 min when it slows the main
line by > 15 %). Free disk >= 15 GB first. Afterwards: surface_kl.py + s1_surface.py again (the calibration point then uses
its own case; the interpolated value stays in the report for comparison), phone message and STATUS note.
Errors via errlog.py. No git.
Usage: nohup nice -n 19 python3 run_350_after_fifth.py > logs/run_350_after_fifth.out 2>&1 &
"""
import json
import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
from errlog import add_error  # noqa: E402
import notify as NT  # noqa: E402
import queue_night_20261204 as QN  # noqa: E402
import run_uncertainty_v3 as U  # noqa: E402
import s1_after_C as S1A  # noqa: E402   (step(); its main() is not run)

START = datetime.now()
RUN = ST / "logs" / "run_log.md"
QPID = ST / "logs" / "queue_20261206.pid"
RPM = 350


def say(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  350 rpm add-on: {msg}"
    print(line, flush=True)
    with open(RUN, "a") as f:
        f.write(line + "\n")


def alive(pidfile):
    try:
        os.kill(int(pidfile.read_text()), 0)
        return True
    except (OSError, ValueError):
        return False


def fifth_done():
    for ln in RUN.read_text().splitlines():
        if "fifth-core chain finished" in ln:
            try:
                if datetime.strptime(ln[:19], "%Y-%m-%d %H:%M:%S") >= START:
                    return True
            except ValueError:
                pass
    return not alive(QPID)


def main_logs():
    """As queue_20261206.main_logs, without this add-on's own cases (so the governor compares only the main line)."""
    out = {}
    for d in ("v3_checks_m141", "sweep200", "ami", "twophase", "twophase/_timing"):
        for lg in (ST / "cases" / d).glob("*/log.*Foam"):
            if f"_{RPM}rpm" in lg.parent.name:
                continue
            if lg.name.endswith(("simpleFoam", "pimpleFoam", "reactingTwoPhaseEulerFoam")) and time.time() - lg.stat().st_mtime < 180:
                with open(lg, "rb") as fh:
                    out[str(lg)] = fh.read().count(b"\nTime = ")
    return out


def main():
    (ST / "logs" / "run_350_after_fifth.pid").write_text(str(os.getpid()))
    g = json.loads((ST / "results" / "gate_v3.json").read_text())
    outline = g.get("chosen")
    if g.get("stop") or not outline:
        say("gate stopped the queue / no outline: not run")
        return
    say(f"waiting for the fifth-core chain to finish and for C to end ({outline}, {RPM} rpm, both heights)")
    while not (fifth_done() and S1A.note_seen("C ended")):
        time.sleep(300)
    free = shutil.disk_usage(ST).free / 1e9
    if free < 15:
        add_error(f"add-on {RPM} rpm", f"not started: free disk {free:.1f} GB < 15 GB", cause="disk", result="not run")
        NT.notify(f"{RPM} rpm add-on NOT started", f"free disk {free:.1f} GB < 15 GB", "high", "x")
        QN.status_note(f"{RPM} rpm add-on not started: free disk {free:.1f} GB < 15 GB")
        return
    names = [f"{outline}_probe_{z}_{RPM}rpm" for z in ("z23.8", "z17")]
    QN.status_note(f"{RPM} rpm add-on started on the fifth core: {', '.join(names)} (mesh 1.41, 200 mL, probe; serial, governed)")
    NT.notify(f"{RPM} rpm add-on started", f"{outline}, probe, 200 mL, mesh 1.41, heights 23.8/53.8 and 17/47\n"
              "serial on the fifth core (governed); then S1 is rerun", "low", "arrow_forward")
    U.main_logs = main_logs
    U.GOV = ST / "logs" / "governor_20261206.log"
    say("starting run_sweep200.py --rpms 350 --side (nice 10, governed)")
    gov = U.Governed([sys.executable, "-u", str(HERE / "run_sweep200.py"), "--mesh-scale", "1.41", "--first", outline,
                      "--rpms", str(RPM), "--jobs", "1", "--side", "--no-tracer"], ST, ST / "logs" / "run_sweep200_350.out", ST / "logs")
    rc = gov.wait()
    R = json.loads((ST / "results" / "v3_sweep200.json").read_text()) if (ST / "results" / "v3_sweep200.json").exists() else {}
    res = []
    for n in names:
        c = R.get(n, {})
        eps = (c.get("surface") or {}).get("eps_surf")
        res.append(f"{n}: {c.get('status', 'missing')}" + (f", N_p {c['Np_total']:.3f}" if "Np_total" in c else "")
                   + (f", eps_surf {eps:.3g} m2/s3" if eps else ""))
    say(f"run_sweep200 rc {rc}; " + "; ".join(res) + f" (paused {gov.paused_s / 60:.0f} min)")
    QN.status_note(f"{RPM} rpm add-on finished (rc {rc}): " + "; ".join(res) + " (results/speed_sweep_200mL.csv)")
    base = R.get(names[0], {})
    if rc or str(base.get("status", "FAILED")).startswith("FAILED") or not (base.get("surface") or {}).get("eps_surf"):
        add_error(f"add-on {RPM} rpm", f"baseline-height case not usable (rc {rc}, {base.get('status')})",
                  result="S1 keeps the interpolated calibration value")
        NT.notify(f"{RPM} rpm add-on: baseline case not usable", "S1 keeps the log-log interpolation at 350 rpm", "high", "x")
        return
    ami = bool(list((ST / "cases" / "ami").glob("*_AMI/ami.json")))
    S1A.step(f"{RPM} rpm case added" + (", steady and AMI-corrected" if ami else ", steady surface eps"), ami=ami)
    say("finished")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        add_error("run_350_after_fifth", f"driver exception: {e!r}", result="350 rpm add-on / S1 rerun not done")
        NT.notify("350 rpm add-on: driver error", repr(e), "high", "x")
        raise
