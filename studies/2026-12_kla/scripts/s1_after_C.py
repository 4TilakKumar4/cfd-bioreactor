#!/usr/bin/env python3
"""s1_after_C.py: run S1 when its inputs exist (user 2026-12-05 ~22:00). Light: a few seconds of CPU per step, nice 19.

1. Waits for queue_20261206's STATUS note 'C ended' (after this script started), then runs surface_kl.py (steady only) and
   s1_surface.py -> results/surface_kl.md, results/s1_surface.md (steady variant), phone message + STATUS note.
2. Waits for D to end (STATUS note 'D finished' / 'D skipped' / 'timing test started'); if cases/ami/*_AMI/ami.json exists,
   reruns surface_kl.py and s1_surface.py with the AMI ratio -> both variants in results/s1_surface.md.
Stops if the gate stopped the queue. Errors via errlog.py. No git.
Usage: nohup nice -n 19 python3 s1_after_C.py > logs/s1_after_C.out 2>&1 &
"""
import json
import os
import re
import subprocess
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

START = datetime.now().replace(second=0, microsecond=0)


def say(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  s1_after_C: {msg}"
    print(line, flush=True)
    with open(ST / "logs" / "run_log.md", "a") as f:
        f.write(line + "\n")


def note_seen(*keys):
    for m in re.finditer(r"^- (\d{4}-\d\d-\d\d \d\d:\d\d) (.*)$", (ST / "STATUS.md").read_text(), re.M):
        if datetime.strptime(m.group(1), "%Y-%m-%d %H:%M") >= START and any(m.group(2).startswith(k) for k in keys):
            return m.group(2)
    return None


def gate_stopped():
    g = ST / "results" / "gate_v3.json"
    return g.exists() and json.loads(g.read_text()).get("stop") and datetime.fromtimestamp(g.stat().st_mtime) >= START


def step(tag, ami):
    out = []
    for cmd in ([sys.executable, str(HERE / "surface_kl.py")] + (["--ami", "none"] if not ami else []),
                [sys.executable, str(HERE / "s1_surface.py")]):
        r = subprocess.run(cmd, cwd=ST, capture_output=True, text=True)
        out.append(r.stdout[-2000:] + r.stderr[-2000:])
        if r.returncode:
            add_error(f"S1_{tag}", f"{Path(cmd[1]).name} failed (rc {r.returncode}): {r.stderr[-300:]}", result="S1 not updated")
            NT.notify(f"S1 ({tag}) FAILED", f"{Path(cmd[1]).name} rc {r.returncode}; see logs/error_log.md", "high", "x")
            QN.status_note(f"S1 ({tag}) FAILED in {Path(cmd[1]).name} (rc {r.returncode}); logs/error_log.md")
            return False
    R = json.loads((ST / "results" / "s1_surface.json").read_text())
    lines = []
    for name, V in R["variants"].items():
        for F in V["fits"]:
            lines.append(f"{name}, y_h(0) {F['yh0_pct_air']:g} %: c_s {F['cs_nominal']:.3f}, flagged {F['n_flagged']}/{F['n_tested']}, "
                         f"mean |err| {F['mean_abs_err_pct']:.0f} %")
    NT.notify(f"S1 surface fit done ({tag})", "\n".join(lines) + "\nresults/s1_surface.md", "default", "chart_with_upwards_trend")
    QN.status_note(f"S1 ({tag}) done: " + "; ".join(lines) + " (results/s1_surface.md, results/surface_kl.md)")
    say(f"{tag}: " + "; ".join(lines))
    return True


def main():
    (ST / "logs" / "s1_after_C.pid").write_text(str(os.getpid()))
    say("waiting for C to end")
    while not note_seen("C ended"):
        if gate_stopped():
            say("gate stopped the queue: S1 not run")
            return
        time.sleep(300)
    if not (ST / "results" / "speed_sweep_200mL.csv").exists():
        add_error("S1", "C ended but results/speed_sweep_200mL.csv is missing", result="S1 not run")
        return
    step("steady surface eps", ami=False)
    say("waiting for D to end")
    while not note_seen("D finished", "D skipped", "timing test started"):
        time.sleep(600)
    if list((ST / "cases" / "ami").glob("*_AMI/ami.json")):
        step("steady and AMI-corrected", ami=True)
    else:
        QN.status_note("S1: no AMI result (D skipped or failed); results/s1_surface.md keeps the steady variant only")
    say("finished")


if __name__ == "__main__":
    main()
