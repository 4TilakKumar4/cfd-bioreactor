#!/usr/bin/env python3
"""queue_20261206.py: continuous queue (user 2026-12-05 ~21:20, "Extend tonight's queue so the Mac runs continuously").
Replaces queue_20261205.py, which had a 12:00 deadline; the gate cases it started keep running and are awaited here.

Main line (4 cores):
  gate   wait for run_v3_checks --tag _m141 (pid logs/run_v3_checks_m141.pid), evaluate (queue_20261205.evaluate ->
         results/gate_v3.md/.json). STOP -> stop everything and tell the user.
  C      run_sweep200.py --mesh-scale 1.41 --first <outline>: that outline only, 12 cases, 4 serial jobs, no deadline.
  D      AMI from C's <outline> 300 rpm case (queue_night_20261204.step_D: 2 % rule, cap 12 s), no deadline.
  T      timing test: the F case on mesh 0.71 and on mesh 1.0, 0.03 s each on 4 ranks (twophase_v3.timing) -> s/step,
         settled dt -> results/twophase_plan.md updated. Mesh 0.71 source = the 300 rpm mesh-0.71 reference of the outline
         (ellipse: built first on the fifth core); mesh 1.0 source = cases/uncertainty/mesh_medium (segment; timing only).
  F      twophase_v3.py all <mesh-0.71 reference> at 300, then 500, then 400 rpm (0.2 s check, 2 % stop rule, min 1 s, cap 3 s);
         each waits for its reference. The 0.2 s check failing twice (rc 3) stops F and the remaining speeds.
Fifth core (one serial job at a time, nice 10, run_uncertainty_v3.Governed: paused 60 min if it slows the main line > 15 %):
  refs   mesh-0.71 single-phase references, <outline>, probe, 200 mL: [300 rpm if ellipse], 500, 400 rpm (cases/twophase_refs/)
  bubble one-way bubble model test on the 300 rpm reference (scripts/bubble_oneway.py), when the script is marked ready
  probe  mesh 1.41, 250 mL, 441 rpm, <outline>: probe d 8 mm and 10 mm at r 22 mm, d 8 mm at r 21 mm (the requested r 18 mm
         puts the probe inside the upper rotor zone: clearance -2 mm; r 21 mm is the nearest position with 1 mm) ->
         results/probe_test_v3.md
Every step: free disk >= 15 GB first, phone message + STATUS.md note after. Errors via errlog.py. No git.
Usage: nohup python3 queue_20261206.py > logs/queue_20261206.out 2>&1 &
"""
import json
import os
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
import queue_night_20261204 as QN  # noqa: E402
import queue_20261205 as Q5  # noqa: E402   (evaluate, write_md, f; its main() is not run)
import run_uncertainty_v3 as U  # noqa: E402

RUN = ST / "logs" / "run_log.md"
PID = ST / "logs" / "queue_20261206.pid"
REFS = ST / "cases" / "twophase_refs"
PROBE_DIR = ST / "cases" / "probe_test"
TIMING_DIR = ST / "cases" / "twophase" / "_timing"
PLAN = ST / "results" / "twophase_plan.md"
F_RPMS = (300, 500, 400)
PROBES = [("d8_r22", 0.008, 0.022, ""), ("d10_r22", 0.010, 0.022, ""),
          ("d8_r21", 0.008, 0.021, "substitute for the requested r = 18 mm (clearance -2 mm there: inside the upper rotor zone)")]
STATE = dict(outline=None, flag="", refs={}, bubble=None, probes={}, fifth="waiting for the gate")
LOCK = threading.Lock()


def say(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  queue 12-06: {msg}"
    print(line, flush=True)
    with LOCK, open(RUN, "a") as f:
        f.write(line + "\n")


def notify(title, msg, prio="low", tags=""):
    try:
        NT.notify(title, msg, prio, tags)
    except Exception as e:  # noqa: BLE001
        say(f"notify failed: {e}")


def note(msg):
    with LOCK:
        QN.status_note(msg)


def free_gb():
    return shutil.disk_usage(str(ST)).free / 1e9


def disk_ok(step):
    g = free_gb()
    if g < 15:
        add_error(f"step_{step}", f"not started: free disk {g:.1f} GB < 15 GB", cause="disk", result="step skipped")
        notify(f"{step} NOT started: low disk", f"free disk {g:.1f} GB < 15 GB; nothing deleted.", "high", "floppy_disk")
        note(f"{step} NOT started: free disk {g:.1f} GB < 15 GB")
        return False
    say(f"{step}: free disk {g:.1f} GB")
    return True


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, ValueError):
        return False
    except PermissionError:
        return True


# ------------------------------------------------------------------------------------------- governor for the 5th core
def main_logs():
    """Solver logs of the main line written in the last 3 min -> number of 'Time =' lines (Governed compares these)."""
    out = {}
    for d in ("v3_checks_m141", "sweep200", "ami", "twophase", "twophase/_timing"):
        for lg in (ST / "cases" / d).glob("*/log.*Foam"):
            if lg.name.endswith(("simpleFoam", "pimpleFoam", "reactingTwoPhaseEulerFoam")) and time.time() - lg.stat().st_mtime < 180:
                with open(lg, "rb") as fh:
                    out[str(lg)] = fh.read().count(b"\nTime = ")
    return out


U.main_logs = main_logs
U.GOV = ST / "logs" / "governor_20261206.log"


def fifth_job(name, outline, extra, ud, outj, label):
    """One governed serial job (build, mesh, solve, checks) through run_uncertainty_v3.job."""
    if not disk_ok(f"fifth core {name}"):
        return None
    U.UD, U.OUTJ = ud, outj
    ud.mkdir(parents=True, exist_ok=True)
    try:
        return U.job(name, outline, extra, label=label)
    except Exception as e:  # noqa: BLE001
        add_error(f"5th_{name}", f"driver exception: {e!r}", result="case marked FAILED")
        return None


def ref_case(outline, rpm):
    if outline == "segment" and rpm == 300:
        return ST / "cases" / "uncertainty" / "mesh4_s071"
    return REFS / f"{outline}_m071_{rpm}rpm"


def ref_ok(case):
    ck = case / "checks.json"
    if not ck.exists():
        return None
    c = json.loads(ck.read_text())
    return not str(c.get("status", "")).startswith("FAILED") and bool(c.get("Np_total"))


def bubble_ready():
    s = HERE / "bubble_oneway.py"
    return s.exists() and "READY = True" in s.read_text()


def run_bubble(outline):
    src = ref_case(outline, 300)
    dest = ST / "cases" / "bubble_oneway" / f"{src.name}_1way"
    if not disk_ok("one-way bubble test"):
        return None
    dest.parent.mkdir(parents=True, exist_ok=True)
    say(f"one-way bubble model test on {src.name} (governed)")
    g = U.Governed([sys.executable, "-u", str(HERE / "bubble_oneway.py"), "all", str(src), "--dest", str(dest)], ST,
                   ST / "logs" / "bubble_oneway_test.out", dest if dest.exists() else ST / "logs")
    rc = g.wait()
    res = dest / "bubble.json"
    ok = rc == 0 and res.exists()
    if ok:
        b = json.loads(res.read_text())
        notify("One-way bubble test done", f"{src.name}: holdup {b.get('holdup', float('nan')):.2e}, a {b.get('a_tank_m2_m3', float('nan')):.3g} "
               f"m2/m3, gas balance {b.get('balance_err_pct', float('nan')):+.1f} %\nresults/bubble_oneway_test.md", "low", "bubbles")
        note(f"one-way bubble test done on {src.name}: holdup {b.get('holdup', float('nan')):.2e}, a {b.get('a_tank_m2_m3', float('nan')):.3g} m2/m3 "
             "(results/bubble_oneway_test.md)")
    else:
        add_error("bubble_oneway_test", f"bubble_oneway.py all rc {rc} (logs/bubble_oneway_test.out)", result="test failed")
        notify("One-way bubble test FAILED", f"rc {rc}; logs/bubble_oneway_test.out", "high", "x")
        note(f"one-way bubble test FAILED (rc {rc}); logs/bubble_oneway_test.out")
    return ok


def probe_report(outline):
    R = json.loads((ST / "results" / "v3_checks_m141.json").read_text())
    ref = R.get(f"{outline}_noprobe_z23.8_down", {})
    p5 = R.get(f"{outline}_probe_z23.8_down", {})
    P = json.loads((ST / "results" / "probe_test_v3.json").read_text()) if (ST / "results" / "probe_test_v3.json").exists() else {}
    n0 = ref.get("Np_total")
    fm = lambda x, s="{:.3f}": "-" if x is None else s.format(x)  # noqa: E731
    L = ["# Larger pH-probe test, mesh 1.41 (user 2026-12-05, item 5)", "",
         f"Steady MRF k-ε, **{outline}** outline (the power gate's choice), baseline heights 23.8/53.8 mm, 250 mL, 441 rpm, "
         "down-pumping, water at 37 °C, mesh background scale 1.41. Probe tip at z = 0.45 H_L, azimuth 135°. Model results only.",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/queue_20261206.py`. Sources: `results/probe_test_v3.json` "
         "(cases `cases/probe_test/`), no-probe and d 5 mm values from `results/v3_checks_m141.json` (the mesh-1.41 gate).", "",
         "Measured probe effect (Miranda et al. 2026, down-pumping, 250 mL): 1.58 -> 2.12, **+34 %**. The paper's probe set "
         "includes the sparger line; the model's no-probe case also has the sparge tube, so the model effect is the probe alone.", "",
         "| case | probe d (mm) | axis r (mm) | clearance to the zones (mm, nominal) | N_p total | vs no probe | measured | status |",
         "|---|---|---|---|---|---|---|---|",
         f"| no probe (gate) | - | - | - | {fm(n0)} | - | 1.58 | {ref.get('status', '-')} |",
         f"| d 5 mm (gate) | 5 | 22 | 3.5 | {fm(p5.get('Np_total'))} | "
         f"{fm((p5['Np_total'] / n0 - 1) * 100 if p5.get('Np_total') and n0 else None, '{:+.1f} %')} | +34 % | {p5.get('status', '-')} |"]
    for tag, d, r, why in PROBES:
        c = P.get(f"{outline}_{tag}", {})
        npt = c.get("Np_total")
        L.append(f"| {tag}{' (' + why + ')' if why else ''} | {d * 1e3:.0f} | {r * 1e3:.0f} | {(r - d / 2 - 0.016) * 1e3:.2f} | {fm(npt)} | "
                 f"{fm((npt / n0 - 1) * 100 if npt and n0 else None, '{:+.1f} %')} | +34 % | {c.get('status', STATE['probes'].get(tag, 'not run'))} |")
    L += ["", "Notes:", "- The requested r = 18 mm with d 8 mm is not possible: the probe surface would be at r = 14 mm, inside the "
          "upper rotor zone (r 16 mm, z 46.4–61.2 mm), which the probe crosses on its way from the lid to the tip. r = 21 mm "
          "is the closest position that keeps the 1 mm clearance rule; it is flagged as a substitute.",
          "- d 10 mm at r 22 mm and d 8 mm at r 21 mm sit exactly at the 1 mm clearance limit (nominal); the meshed clearance can "
          "differ slightly (see each case's mesh_quality.out).",
          "- N_p from steady MRF on mesh 1.41 (~1–1.5 % mesh uncertainty, results/meshstudy4_report.md)."]
    (ST / "results" / "probe_test_v3.md").write_text("\n".join(L) + "\n")


def fifth_core(outline):
    """Serial chain on the fifth core."""
    todo = ([300] if outline != "segment" else []) + [500, 400]
    for rpm in todo:
        c = ref_case(outline, rpm)
        STATE["fifth"] = f"reference {c.name}"
        ck = fifth_job(c.name, outline, ["--mesh-scale", "0.71", "--rpm", str(rpm)], REFS, ST / "results" / "twophase_refs.json",
                       f"F reference {c.name}: {outline}, probe, 200 mL, {rpm} rpm, mesh 0.71 (single phase)")
        STATE["refs"][rpm] = "done" if ck and not str(ck.get("status", "")).startswith("FAILED") else "failed"
        note(f"fifth core: mesh-0.71 reference {c.name}: " + (f"N_p {ck['Np_total']:.3f}, {ck['status']}" if ck else "FAILED"))
    if bubble_ready():
        STATE["fifth"] = "one-way bubble test"
        STATE["bubble"] = run_bubble(outline)
    U.UD, U.OUTJ = PROBE_DIR, ST / "results" / "probe_test_v3.json"
    for tag, d, r, why in PROBES:
        name = f"{outline}_{tag}"
        STATE["fifth"] = f"probe test {name}"
        ck = fifth_job(name, outline, ["--mesh-scale", "1.41", "--fill-mL", "250", "--rpm", "441", "--probe-d", str(d), "--probe-r", str(r)],
                       PROBE_DIR, ST / "results" / "probe_test_v3.json",
                       f"probe test {name}: {outline}, probe d {d * 1e3:.0f} mm at r {r * 1e3:.0f} mm, 250 mL, 441 rpm, mesh 1.41"
                       + (f" ({why})" if why else ""))
        STATE["probes"][tag] = (ck or {}).get("status", "FAILED (see logs/error_log.md)")
        try:
            probe_report(outline)
        except Exception as e:  # noqa: BLE001
            add_error("probe_report", repr(e))
        note(f"fifth core: probe test {name}: " + (f"N_p {ck['Np_total']:.3f} ({ck['status']})" if ck else "FAILED") +
             "; results/probe_test_v3.md")
    notify("Probe tests finished", "\n".join(f"{t}: {s}" for t, s in STATE["probes"].items()) + "\nresults/probe_test_v3.md", "default", "test_tube")
    if STATE["bubble"] is None:
        t0 = time.time()
        while not bubble_ready() and time.time() - t0 < 12 * 3600:
            STATE["fifth"] = "waiting for bubble_oneway.py"
            time.sleep(600)
        if bubble_ready():
            STATE["fifth"] = "one-way bubble test"
            STATE["bubble"] = run_bubble(outline)
    STATE["fifth"] = "finished"
    say("fifth-core chain finished")


# --------------------------------------------------------------------------------------------------------- main line
def gate():
    pf = ST / "logs" / "run_v3_checks_m141.pid"
    pid = int(pf.read_text()) if pf.exists() else None
    while pid and alive(pid):
        time.sleep(60)
    g = Q5.evaluate()
    O = g["outlines"]
    f = Q5.f
    msg = "\n".join(f"{pf_}: no probe {f(o['noprobe']['Np'], '{:.2f}')} ({f(o['noprobe']['err_pct'], '{:+.0f} %')}), probe "
                    f"{f(o['probe']['Np'], '{:.2f}')} ({f(o['probe']['err_pct'], '{:+.0f} %')}), probe effect "
                    f"{f(o['probe_effect'] * 100 if o['probe_effect'] is not None else None, '{:+.0f} %')} (paper +34 %)" for pf_, o in O.items())
    notify(f"Gate (mesh 1.41): {g['decision'].split(':')[0]} -> {g['chosen']}", msg + "\nresults/gate_v3.md", "high",
           "no_entry" if g["stop"] else ("warning" if g["flag"] else "white_check_mark"))
    note(f"gate on mesh 1.41: {g['decision']}; baseline outline {g['chosen']}" + (f"; FLAG: {g['flag']}" if g["flag"] else "") +
         " (results/gate_v3.md)")
    return g


def step_C(g):
    if not disk_ok("C"):
        return 1
    note(f"C started on mesh 1.41: {g['chosen']} only, 12 cases, 4 serial jobs, 300 rpm first; no deadline")
    env = {k: v for k, v in os.environ.items() if k != "V3_DEADLINE"}
    p = subprocess.run([sys.executable, "-u", str(HERE / "run_sweep200.py"), "--mesh-scale", "1.41", "--first", g["chosen"],
                        "--jobs", "4"], cwd=ST, env=env, stdout=open(ST / "logs" / "sweep200_m141_20261206.out", "a"),
                       stderr=subprocess.STDOUT)
    R = json.loads((ST / "results" / "v3_sweep200.json").read_text()) if (ST / "results" / "v3_sweep200.json").exists() else {}
    mine = {n: c for n, c in R.items() if n.startswith(g["chosen"] + "_")}
    ok = sum(1 for c in mine.values() if c.get("Np_total") and not str(c.get("status", "")).startswith(("FAILED", "SKIPPED")))
    bad = [n for n, c in mine.items() if str(c.get("status", "")).startswith(("FAILED", "SKIPPED"))]
    note(f"C ended (rc {p.returncode}): {ok}/12 cases OK" + (f"; not OK: {', '.join(bad)}" if bad else "") +
         "; results/speed_sweep_200mL.csv")
    notify(f"Step C finished: {ok}/12 OK", (f"not OK: {', '.join(bad)}\n" if bad else "") + "results/speed_sweep_200mL.csv; D next",
           "default", "checkered_flag")
    return p.returncode


def step_D(g):
    a = QN.step_D(dict(chosen=g["chosen"], flag=g["flag"], stop=False))
    rep = ST / "results" / "ami_v3_report.md"
    if a and rep.exists():
        rep.write_text(rep.read_text() + "\nMesh: background scale 1.41 (the C case's mesh). The near-surface ε ratio uses the same "
                       "cell layer as C (the cells owning the freeSurface faces; volume mean in both runs). Use the ratio as the "
                       "correction of the steady near-surface ε for the surface model. No deadline (user 2026-12-05: run until "
                       "it settles, cap 12 s).\n")
    return a


def wait_ref(outline, rpm, max_h=24):
    c = ref_case(outline, rpm)
    t0 = time.time()
    while ref_ok(c) is None and STATE["refs"].get(rpm) != "failed" and time.time() - t0 < max_h * 3600:
        time.sleep(300)
    return c if ref_ok(c) else None


def step_T(g):
    if not disk_ok("timing test"):
        return None
    src71 = wait_ref(g["chosen"], 300)
    srcs = [("0.71", src71), ("1.0", ST / "cases" / "uncertainty" / "mesh_medium")]
    note("timing test started: F case on mesh 0.71 and 1.0, 0.03 s each on 4 ranks")
    notify("Timing test started", "F case, 0.03 s on mesh 0.71, then on mesh 1.0 (4 ranks); ~35-45 min", "low", "stopwatch")
    sys.path.insert(0, str(HERE))
    import twophase_v3 as T
    res = {}
    for mesh, src in srcs:
        if src is None:
            add_error("timing_test", f"mesh {mesh}: no trusted source case", result="skipped")
            continue
        try:
            res[mesh] = T.timing(src, TIMING_DIR / f"{src.name}_2p_timing", 0.03)
        except BaseException as e:  # noqa: BLE001  (build raises SystemExit)
            add_error("timing_test", f"mesh {mesh}: {e!r}", result="no timing")
    (ST / "results" / "twophase_timing.json").write_text(json.dumps(res, indent=1))
    L = ["", f"## Timing test result ({datetime.now():%Y-%m-%d %H:%M}; replaces the estimates above)", "",
         "Source: `results/twophase_timing.json` (cases in `cases/twophase/_timing/`, 0.03 s each on 4 ranks, second half of the "
         "steps). Mesh 1.0 timing uses the segment case `cases/uncertainty/mesh_medium` (cost only).", "",
         "| mesh | cells | steps | s per step | settled dt (median, s) | wall s per simulated s | stop at 1.0 s | stop at ~2.25 s | cap 3 s |",
         "|---|---|---|---|---|---|---|---|---|"]
    for mesh, r in res.items():
        h = r.get("hours") or {}
        L.append(f"| {mesh} | {r.get('cells')} | {r.get('steps')} | {Q5.f(r.get('s_per_step'), '{:.2f}')} | "
                 f"{Q5.f(r.get('dt_settled_median'), '{:.2e}')} | {Q5.f(r.get('wall_s_per_sim_s'), '{:.0f}')} | "
                 f"{Q5.f(h.get('stop_1s'), '{:.1f} h')} | {Q5.f(h.get('stop_2.25s'), '{:.1f} h')} | {Q5.f(h.get('stop_3s'), '{:.1f} h')} |")
    L += ["", "The 0.2 s checks add the restart overhead (~1 min). dt may drift once the bubble plume develops; the 0.2 s check "
          "re-measures the rate."]
    PLAN.write_text(PLAN.read_text() + "\n".join(L) + "\n")
    msg = "\n".join(f"mesh {m}: {Q5.f(r.get('s_per_step'), '{:.2f}')} s/step, dt {Q5.f(r.get('dt_settled_median'), '{:.1e}')} s -> "
                    f"1 s {Q5.f((r.get('hours') or {}).get('stop_1s'), '{:.1f}')} h, 3 s {Q5.f((r.get('hours') or {}).get('stop_3s'), '{:.1f}')} h"
                    for m, r in res.items())
    notify("Timing test done", msg + "\nresults/twophase_plan.md; F 300 rpm (mesh 0.71) next", "default", "stopwatch")
    note("timing test done: " + msg.replace("\n", "; ") + " (results/twophase_plan.md)")
    return res


def step_F(g):
    done = []
    for rpm in F_RPMS:
        src = wait_ref(g["chosen"], rpm)
        if src is None:
            add_error(f"F_{rpm}", f"no trusted mesh-0.71 reference at {rpm} rpm ({ref_case(g['chosen'], rpm).name})", result="F at this speed skipped")
            notify(f"F {rpm} rpm skipped", f"no trusted mesh-0.71 reference ({ref_case(g['chosen'], rpm).name})", "high", "x")
            note(f"F {rpm} rpm skipped: no trusted mesh-0.71 reference")
            continue
        if not disk_ok(f"F {rpm} rpm"):
            break
        note(f"F {rpm} rpm started: {src.name} -> cases/twophase/{src.name}_2p (0.2 s check, then the 2 % stop rule, min 1 s, cap 3 s)")
        notify(f"F {rpm} rpm started", f"two-phase, mesh 0.71, from {src.name}; 0.2 s check, then 2 % rule (1-3 s)", "default", "droplet")
        args = [sys.executable, "-u", str(HERE / "twophase_v3.py"), "all", str(src)] + (["--flag", g["flag"]] if g["flag"] else [])
        rc = subprocess.run(args, cwd=ST, stdout=open(ST / "logs" / f"twophase_{rpm}rpm.out", "a"), stderr=subprocess.STDOUT).returncode
        case = ST / "cases" / "twophase" / f"{src.name}_2p"
        o = json.loads((case / "twophase.json").read_text()) if (case / "twophase.json").exists() else {}
        note(f"F {rpm} rpm ended rc {rc}: gassed/gas-free N_p {Q5.f(o.get('ratio_Np_gassed_steady'))}, holdup "
             f"{Q5.f(o.get('holdup_mean_window'), '{:.2e}')}, a {Q5.f(o.get('a_tank_m2_m3'), '{:.3g}')} m2/m3 (results/twophase_v3_report.md)")
        done.append(rpm)
        if rpm == 300 and bubble_ready() and (HERE / "bubble_oneway.py").exists():
            subprocess.run([sys.executable, str(HERE / "bubble_oneway.py"), "compare", str(case)], cwd=ST,
                           stdout=open(ST / "logs" / "bubble_compare.out", "a"), stderr=subprocess.STDOUT)
        if rc == 3:
            add_error("step_F", f"F {rpm} rpm: the 0.2 s check failed twice", result="F and the remaining speeds stopped")
            notify("F STOPPED: 0.2 s check failed twice", f"{rpm} rpm; remaining speeds not run. See results/twophase_v3_report.md", "high", "no_entry")
            note(f"F STOPPED: the 0.2 s check failed twice at {rpm} rpm; remaining speeds not run")
            return done
    return done


def main():
    PID.write_text(str(os.getpid()))
    say("started (replaces queue_20261205.py; no deadline)")
    g = gate()
    if g["stop"]:
        say("gate STOP: nothing else runs")
        notify("Queue stopped at the gate", "No outline within 20 % on mesh 1.41. C, D, timing, F and the fifth-core work are not "
               "started. results/gate_v3.md", "high", "no_entry")
        return
    STATE.update(outline=g["chosen"], flag=g["flag"])
    th = threading.Thread(target=fifth_core, args=(g["chosen"],), daemon=False)
    th.start()
    note(f"fifth core started: {'ellipse 300, ' if g['chosen'] != 'segment' else ''}500, 400 rpm mesh-0.71 references, then the "
         "probe tests (and the one-way bubble test when its script is ready); one serial governed job at a time")
    step_C(g)
    step_D(g)
    step_T(g)
    done = step_F(g)
    note(f"main line finished: F done at {', '.join(map(str, done)) or 'no'} rpm; fifth core: {STATE['fifth']}")
    notify("Main line finished", f"C, D, timing test, F ({', '.join(map(str, done)) or 'none'} rpm) done.\nfifth core: {STATE['fifth']}",
           "high", "checkered_flag")
    th.join()
    say("finished")


if __name__ == "__main__":
    main()
