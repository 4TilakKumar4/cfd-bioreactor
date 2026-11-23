#!/usr/bin/env python3
"""Phone notifications (ntfy) for the AMI run (user 2026-11-21). Runs beside scripts/run_ami.sh without touching it:
every 60 s it reads logs/run_log.md (the driver's own lines), the case's case.json / ami.json and log.pimpleFoam, and
the driver pid (logs/ami.pid), and sends one short status line per milestone:
  torque settled (with the time) | settle cap reached without settling (tracer injected anyway, labelled) |
  tracer injected (with the time) |
  run finished (N_p total, theta95 volume for Sc_t 0.7 / 0.9) | any error or stop (FOAM FATAL, non-zero solver exit,
  monitor error, driver gone without finishing, analysis missing).
Status only, no file contents. Each milestone is sent once (state in logs/.ami_notify_sent). Exits after the run ends.
Usage: python3 ami_notify.py [--topic tilak-cfd-8f3k2q9x]
"""
import argparse
import json
import os
import re
import subprocess
import time
from pathlib import Path

ST = Path(__file__).resolve().parents[1]
CASE = Path(os.environ.get("AMI_CASE", ST / "cases" / "candidates" / "th30_t1.5_w0.40_250mL_441rpm_AMI"))
RUNLOG = Path(os.environ.get("AMI_RUNLOG", ST / "logs" / "run_log.md"))
PIDF = Path(os.environ.get("AMI_PIDF", ST / "logs" / "ami.pid"))
SENT = Path(os.environ.get("AMI_SENT", ST / "logs" / ".ami_notify_sent"))
DRY = False


def send(topic, msg):
    if DRY:
        print("WOULD SEND:", msg[:200])
        return
    subprocess.run(["curl", "-s", "-o", "/dev/null", "-d", msg[:200], f"ntfy.sh/{topic}"], timeout=30)
    with open(RUNLOG, "a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  ntfy sent: {msg[:200]}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", default="tilak-cfd-8f3k2q9x")
    ap.add_argument("--dry", action="store_true", help="print instead of sending; one pass")
    a = ap.parse_args()
    global DRY
    DRY = a.dry
    sent = set(SENT.read_text().split("\n")) if SENT.exists() else set()
    name = os.environ.get("AMI_NAME", "th30_t1.5_w0.40_250mL_441rpm_AMI")

    def once(key, msg):
        if key not in sent:
            send(a.topic, msg)
            sent.add(key)
            SENT.write_text("\n".join(sorted(sent)))

    while True:
        lines = [l for l in RUNLOG.read_text(errors="replace").splitlines() if name in l or "AMI driver finished" in l]
        txt = "\n".join(lines)
        m = re.search(r"settle: criterion met", txt)
        if m:
            tl = re.findall(r"settle: t = ([\d.]+) s", txt)
            once("settled", f"CFD AMI: torque settled at t ≈ {tl[-1] if tl else '?'} s; injecting the tracer next")
        m = re.search(r"settle: pimpleFoam rc (-?\d+); settled (\w+)", txt)
        if m and m.group(1) != "0":
            once("settle_rc", f"CFD AMI ERROR: solver exited with rc {m.group(1)} in the settle phase; tracer not injected")
        elif m and m.group(2) != "True":
            once("unsettled", "CFD AMI: torque NOT settled by the 12 s cap; injecting the tracer anyway (results labelled)")
        m = re.search(r"inject: tracer slug set at t = ([\d.eE+-]+) s", txt)
        if m:
            once("injected", f"CFD AMI: tracer injected at t = {float(m.group(1)):.2f} s; mixing phase running")
        if "inject: NOT started" in txt and "settle_rc" not in sent:
            once("noinject", "CFD AMI STOP: tracer not injected (the settle phase ended with an error)")
        m = re.search(r"tracer: pimpleFoam rc (-?\d+)", txt)
        if m and m.group(1) != "0":
            once("tracer_rc", f"CFD AMI ERROR: solver exited with rc {m.group(1)} in the tracer phase")
        if "monitor error" in txt:
            once("monerr", "CFD AMI WARNING: the driver's monitor reported an error (run continues)")
        lp = CASE / "log.pimpleFoam"
        if lp.exists() and "FOAM FATAL" in lp.read_text(errors="replace")[-20000:]:
            once("fatal", "CFD AMI ERROR: FOAM FATAL in the solver log")
        finished = "AMI driver finished" in txt
        alive = PIDF.exists() and subprocess.run(["kill", "-0", PIDF.read_text().strip()], capture_output=True).returncode == 0
        if finished:
            aj = CASE / "ami.json"
            try:
                r = json.loads(aj.read_text())
                th = lambda k: (f"{r[k]['theta95_volume_CoV']:.2f}" if k in r and r[k]["theta95_volume_CoV"] == r[k]["theta95_volume_CoV"] else "n/a")  # noqa: E731
                lab = "" if r.get("torque_settled", True) else " [torque not settled]"
                once("finished", f"CFD AMI finished{lab}: N_p total {r['Np_total']:.3f} (steady 1.337, target 1.34); "
                                 f"θ95 volume {th('C07')} / {th('C09')} s (Sc_t 0.7/0.9; target 4.4)")
            except Exception:  # noqa: BLE001
                once("finished_noan", "CFD AMI finished, but the analysis is missing or failed")
            return
        if not alive and not finished:
            time.sleep(5)                                   # the finished line may be a moment behind
            if "AMI driver finished" not in RUNLOG.read_text(errors="replace"):
                once("gone", "CFD AMI STOP: the driver ended without finishing (killed or crashed)")
                return
            continue
        if DRY:
            return
        time.sleep(60)


if __name__ == "__main__":
    main()
