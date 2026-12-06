#!/usr/bin/env python3
"""queue_20261205.py: decisions of 2026-12-05 evening (user), run until 12:00 on 2026-12-06.

2  power gate re-run on mesh 1.41: 250 mL, 441 rpm, baseline heights 23.8/53.8 mm, ellipse + segment, with / without the pH
   probe, down-pumping (run_v3_checks.py --tag _m141 --mesh-scale 1.41 --no-tracer; cases/v3_checks_m141/). Gate rules as
   2026-12-04: an outline passes if N_p is within 10 % of 1.58 (no probe) and of 2.12 (probe); both pass -> the closer one;
   one passes -> it; no outline within 20 % -> STOP; best between 10 and 20 % -> continue, FLAGGED. results/gate_v3.md/.json:
   both outlines vs targets, mesh-1.0 values raw and scaled (x1.906/1.788, an estimate at 250 mL / 441 rpm), the model's
   probe effect vs the measured +34 %, the baseline outline from here on.
3  if the gate passes or flags: C (run_sweep200.py --mesh-scale 1.41 --first <baseline>, 24 cases, 4 serial jobs), then D
   (AMI from C's baseline 300 rpm case, queue_night_20261204.step_D: 2 % rule, cap 12 s, no tracer). If it stops: stop, tell.
4  F is NOT started (wall-time estimate in STATUS.md; waits for the user's go-ahead).
Deadline 2026-12-06 12:00: no C case starts after it; a running D is stopped cleanly (stopAt writeNow) and analysed as it is.
Before every step: free disk >= 15 GB. After every step: phone message + STATUS.md note. Errors via errlog.py. No git.
Usage: nohup python3 queue_20261205.py &
"""
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
from errlog import add_error  # noqa: E402
import notify as NT  # noqa: E402
import queue_night_20261204 as QN  # noqa: E402   (step_D, status_note, heartbeat; its main() is not run)

DEADLINE = datetime(2026, 12, 6, 12, 0)
RUN = ST / "logs" / "run_log.md"
TGT = {"noprobe": 1.58, "probe": 2.12}
PROBE_MEASURED = 2.12 / 1.58 - 1            # +34.2 % (Miranda et al. 2026, down-pumping, 250 mL)
SCALE10 = 1.906 / 1.788                     # mesh-1.0 -> extrapolated limit, measured at 200 mL / 300 rpm
GJ, GM = ST / "results" / "gate_v3.json", ST / "results" / "gate_v3.md"
NAMES = [f"{pf}_{pr}_z23.8_down" for pf in ("ellipse", "segment") for pr in ("noprobe", "probe")]


def say(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  queue 12-05: {msg}"
    print(line, flush=True)
    with open(RUN, "a") as f:
        f.write(line + "\n")


def notify(title, msg, prio="low", tags=""):
    try:
        NT.notify(title, msg, prio, tags)
    except Exception as e:  # noqa: BLE001
        say(f"notify failed: {e}")


def note(msg):
    QN.status_note(msg)


def disk_ok(step):
    g = shutil.disk_usage(str(ST)).free / 1e9
    if g < 15:
        add_error(f"step_{step}", f"not started: free disk {g:.1f} GB < 15 GB", cause="disk", result="step skipped")
        notify(f"Step {step} NOT started: low disk", f"free disk {g:.1f} GB < 15 GB; nothing deleted.", "high", "floppy_disk")
        note(f"step {step} NOT started: free disk {g:.1f} GB")
        return False
    say(f"step {step}: free disk {g:.1f} GB")
    return True


# ------------------------------------------------------------------------------------------------------------- gate
def run_gate_cases():
    note("gate on mesh 1.41 started: 4 cases (ellipse/segment x probe/no probe), 250 mL, 441 rpm, baseline heights; ~2 h")
    p = subprocess.run([sys.executable, "-u", str(HERE / "run_v3_checks.py"), "--tag", "_m141", "--mesh-scale", "1.41",
                        "--no-tracer", "--jobs", "4", "--only", *NAMES], cwd=ST,
                       stdout=open(ST / "logs" / "gate_m141_20261205.out", "a"), stderr=subprocess.STDOUT)
    return p.returncode


def evaluate():
    R = json.loads((ST / "results" / "v3_checks_m141.json").read_text())
    R10 = json.loads((ST / "results" / "v3_checks.json").read_text())
    out = dict(time=datetime.now().strftime("%Y-%m-%d %H:%M"), mesh="background scale 1.41", outlines={},
               rule="pass: |err| <= 10 % vs 1.58 (no probe) and vs 2.12 (probe); stop if the better outline is beyond 20 %")
    for pf in ("ellipse", "segment"):
        o = {}
        for pr in ("noprobe", "probe"):
            c = R.get(f"{pf}_{pr}_z23.8_down", {})
            c10 = R10.get(f"{pf}_{pr}_z23.8_down", {})
            trusted = bool(c.get("Np_total")) and not str(c.get("status", "")).startswith("FAILED")
            o[pr] = dict(Np=c.get("Np_total"), Np_lower=c.get("Np_lower"), Np_upper=c.get("Np_upper"), status=c.get("status"),
                         cells=c.get("cells"), trusted=trusted, P_ratio=c.get("P_ratio"),
                         err_pct=(c["Np_total"] / TGT[pr] - 1) * 100 if c.get("Np_total") else None,
                         Np_mesh10=c10.get("Np_total"), Np_mesh10_scaled=c10["Np_total"] * SCALE10 if c10.get("Np_total") else None)
        errs = [abs(o[p]["err_pct"]) for p in ("noprobe", "probe") if o[p]["err_pct"] is not None]
        complete = len(errs) == 2 and all(o[p]["trusted"] for p in ("noprobe", "probe"))
        o.update(complete=complete, max_abs_err=max(errs) if len(errs) == 2 else None,
                 mean_abs_err=sum(errs) / 2 if len(errs) == 2 else None,
                 passes=complete and max(errs) <= 10.0, within20=complete and max(errs) <= 20.0,
                 probe_effect=(o["probe"]["Np"] / o["noprobe"]["Np"] - 1) if o["probe"]["Np"] and o["noprobe"]["Np"] else None)
        out["outlines"][pf] = o
    O = out["outlines"]
    cand = [pf for pf in O if O[pf]["complete"]]
    passing = [pf for pf in cand if O[pf]["passes"]]
    best = min(cand, key=lambda pf: (O[pf]["mean_abs_err"], O[pf]["max_abs_err"])) if cand else None
    if passing:
        ch = min(passing, key=lambda pf: (O[pf]["mean_abs_err"], O[pf]["max_abs_err"]))
        out.update(chosen=ch, decision="PASS" + (" (both outlines pass; the closer one)" if len(passing) == 2 else " (one outline passes)"),
                   stop=False, flag="")
    elif best and O[best]["within20"]:
        out.update(chosen=best, decision="CONTINUE, FLAGGED: no outline within 10 %; the better one is within 20 %", stop=False,
                   flag=f"power gate (mesh 1.41): best outline '{best}' is {O[best]['max_abs_err']:.1f} % off (between 10 and 20 %)")
    else:
        out.update(chosen=best, decision="STOP: no outline within 20 % (or no trusted results)", stop=True,
                   flag=f"power gate (mesh 1.41) failed: best outline '{best}' "
                   + (f"{O[best]['max_abs_err']:.1f} % off" if best else "has no trusted results"))
    GJ.write_text(json.dumps(out, indent=1))
    write_md(out)
    return out


def f(x, fmt="{:.3f}"):
    return "–" if x is None else fmt.format(x)


def write_md(g):
    O = g["outlines"]
    L = ["# Power gate on mesh 1.41 (geometry v3)", "",
         f"> Evaluated {g['time']} by `scripts/queue_20261205.py` from `results/v3_checks_m141.json` (cases `cases/v3_checks_m141/`): "
         "steady MRF, standard k-ε, 250 mL, 441 rpm, impellers at 23.8/53.8 mm, down-pumping, water at 37 °C, mesh background scale "
         "1.41 (within ~1 % of mesh 2.0, `results/meshstudy4_report.md`). Targets: Miranda et al. (2026), measured: **1.58** baffled "
         "without internals, **2.12** with pH probe and sparger line. Nothing was tuned to these values. The model always has the "
         "sparge tube. Model results only.", "",
         "## N_p against the targets", "",
         "| outline | pH probe | N_p lower | N_p upper | **N_p total** | target | error | cells | checks | mesh 1.0 raw / scaled ×1.066 (estimate) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for pf, o in O.items():
        for pr in ("noprobe", "probe"):
            d = o[pr]
            L.append(f"| {pf} | {'yes' if pr == 'probe' else 'no'} | {f(d['Np_lower'])} | {f(d['Np_upper'])} | **{f(d['Np'])}** | "
                     f"{TGT[pr]:.2f} | {f(d['err_pct'], '{:+.1f} %')} | {d['cells'] or '–'} | {d['status'] or 'missing'} | "
                     f"{f(d['Np_mesh10'])} / {f(d['Np_mesh10_scaled'])} |")
    L += ["", "The mesh-1.0 column repeats the 2026-12-04 gate values (`results/power_gate.md`). The scaled value uses the factor "
          "1.906/1.788 measured at 200 mL and 300 rpm, so at 250 mL and 441 rpm it is an estimate; the mesh-1.41 values are the ones "
          "the gate uses.", "",
          "## Gate decision", "",
          "| outline | within 10 % on both | within 20 % on both | largest error | mean error |", "|---|---|---|---|---|"]
    for pf, o in O.items():
        L.append(f"| {pf} | {'yes' if o['passes'] else 'no'} | {'yes' if o['within20'] else 'no'} | {f(o['max_abs_err'], '{:.1f} %')} | "
                 f"{f(o['mean_abs_err'], '{:.1f} %')} |")
    L += ["", f"**Decision: {g['decision']}.**" + (f" Flag (carried into every report): {g['flag']}." if g["flag"] else ""), "",
          f"**Baseline outline from here on: {g['chosen']}.**" if not g["stop"] else
          f"**No baseline outline is released; C and D are not started.** (Best outline: {g['chosen']}.)", "",
          "## Effect of the pH probe on N_p", "",
          "| outline | N_p without probe | N_p with probe | model probe effect | measured (paper) |", "|---|---|---|---|---|"]
    low = []
    for pf, o in O.items():
        pe = o["probe_effect"]
        L.append(f"| {pf} | {f(o['noprobe']['Np'])} | {f(o['probe']['Np'])} | {f(pe * 100 if pe is not None else None, '{:+.1f} %')} | "
                 f"+{PROBE_MEASURED * 100:.0f} % (1.58 → 2.12) |")
        if pe is not None and pe < 0.5 * PROBE_MEASURED:
            low.append(pf)
    if low:
        L += ["", f"**Finding: the model's probe effect stays far below the measured +{PROBE_MEASURED * 100:.0f} %** "
              f"({', '.join(low)}). Likely causes:",
              "- the assumed probe dimensions and position (d 5 mm, axis at r 22 mm, azimuth 135°, tip at 0.45 H_L; all assumed in "
              "`config/geometry_v3.yaml`, not taken from the paper), and the 'sparger line' of the paper, which the model treats as "
              "always present;",
              "- the steady k-ε MRF model's limited response to internals: a slender baffle-like obstacle mostly adds unsteady "
              "wake and vortex-shedding losses, which a steady RANS solution captures only partly.",
              "Consequence: ε, and so k_L, may be under-predicted for the real vessel with its probe. The bubble-size calibration at "
              "300 rpm will partly absorb this (it fits the overall k_La), but not its change with speed."]
    else:
        L += ["", f"The model's probe effect is not far below the measured +{PROBE_MEASURED * 100:.0f} % (at least half of it)."]
    GM.write_text("\n".join(L) + "\n")


# ------------------------------------------------------------------------------------------------------------ C, D
def step_C(g):
    if not disk_ok("C"):
        return 1
    note(f"C started on mesh 1.41 (24 cases, 4 serial jobs; {g['chosen']} baseline 300 rpm first); no case starts after 12:00")
    env = dict(os.environ, V3_DEADLINE=DEADLINE.isoformat())
    p = subprocess.run([sys.executable, "-u", str(HERE / "run_sweep200.py"), "--mesh-scale", "1.41", "--first", g["chosen"],
                        "--jobs", "4"], cwd=ST, env=env, stdout=open(ST / "logs" / "sweep200_m141_20261205.out", "a"),
                       stderr=subprocess.STDOUT)
    R = json.loads((ST / "results" / "v3_sweep200.json").read_text()) if (ST / "results" / "v3_sweep200.json").exists() else {}
    ok = sum(1 for c in R.values() if c.get("Np_total") and not str(c.get("status", "")).startswith(("FAILED", "SKIPPED")))
    bad = [n for n, c in R.items() if str(c.get("status", "")).startswith(("FAILED", "SKIPPED"))]
    note(f"C ended (rc {p.returncode}): {ok}/24 cases OK" + (f"; not OK: {', '.join(bad)}" if bad else "") +
         "; results/speed_sweep_200mL.csv")
    return p.returncode


def deadline_guard(stop_evt):
    """At 12:00, stop a running AMI cleanly (stopAt writeNow) so it can be resumed later."""
    while not stop_evt.is_set():
        if datetime.now() >= DEADLINE:
            for cd in (ST / "cases" / "ami").glob("*_AMI/system/controlDict"):
                t = cd.read_text()
                if re.search(r"^stopAt\s+endTime;", t, re.M):
                    cd.write_text(re.sub(r"^stopAt\s+endTime;", "stopAt          writeNow;   // 12:00 deadline (user 2026-12-05)", t, flags=re.M))
                    say(f"deadline: stopAt writeNow in {cd.parents[1].name}")
                    notify("D stopped at the 12:00 deadline", f"{cd.parents[1].name}: stopAt writeNow; it is analysed as it is and "
                           "can be resumed (ami_v3.py settle).", "default", "alarm_clock")
                    note(f"D stopped at the 12:00 deadline (stopAt writeNow): {cd.parents[1].name}; not necessarily settled")
            return
        stop_evt.wait(60)


def main():
    (ST / "logs" / "queue_20261205.pid").write_text(str(os.getpid()))
    say("started")
    notify("Queue started: gate on mesh 1.41, then C and D",
           "4 gate cases (250 mL, 441 rpm, mesh 1.41), ~2 h; then, if the gate passes or flags, C (24 cases, ~10 h) and D (AMI).\n"
           "Nothing starts after 12:00; F waits for your go-ahead.", "default", "hourglass")
    if not disk_ok("gate"):
        return
    run_gate_cases()
    g = evaluate()
    O = g["outlines"]
    msg = "\n".join(f"{pf}: no probe {f(o['noprobe']['Np'], '{:.2f}')} ({f(o['noprobe']['err_pct'], '{:+.0f} %')}), probe "
                    f"{f(o['probe']['Np'], '{:.2f}')} ({f(o['probe']['err_pct'], '{:+.0f} %')}), probe effect "
                    f"{f(o['probe_effect'] * 100 if o['probe_effect'] is not None else None, '{:+.0f} %')} (paper +34 %)" for pf, o in O.items())
    notify(f"Gate (mesh 1.41): {g['decision'].split(':')[0]} -> {g['chosen']}", msg + "\nresults/gate_v3.md", "high",
           "no_entry" if g["stop"] else ("warning" if g["flag"] else "white_check_mark"))
    note(f"gate on mesh 1.41: {g['decision']}; baseline outline {g['chosen']}" + (f"; FLAG: {g['flag']}" if g["flag"] else "") +
         " (results/gate_v3.md)")
    if g["stop"]:
        say("gate stopped C and D")
        return
    if datetime.now() >= DEADLINE:
        note("C not started: past the 12:00 deadline")
        return
    step_C(g)
    if datetime.now() >= DEADLINE:
        note("D not started: past the 12:00 deadline")
        notify("D not started", "past the 12:00 deadline", "default", "alarm_clock")
        return
    stop_evt = threading.Event()
    threading.Thread(target=deadline_guard, args=(stop_evt,), daemon=True).start()
    a = QN.step_D(dict(chosen=g["chosen"], flag=g["flag"], stop=False))
    stop_evt.set()
    rep = ST / "results" / "ami_v3_report.md"
    if rep.exists():
        extra = ["", "Mesh: background scale 1.41 (the C case's mesh). The near-surface ε ratio uses the same cell layer as C "
                 "(the cells owning the freeSurface faces; volume mean in both runs). Use the ratio as the correction of the steady "
                 "near-surface ε for the surface model."]
        if datetime.now() >= DEADLINE:
            extra.append("**Stopped at the 12:00 deadline (stopAt writeNow): check 'torque settled' above before using the numbers.**")
        rep.write_text(rep.read_text() + "\n".join(extra) + "\n")
    say("finished (F waits for the user's go-ahead)")
    note("queue finished; F not started (waits for your go-ahead; estimate in STATUS.md)")


if __name__ == "__main__":
    main()
