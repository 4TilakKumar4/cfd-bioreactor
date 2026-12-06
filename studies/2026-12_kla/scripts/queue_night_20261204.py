#!/usr/bin/env python3
"""queue_night_20261204.py: the night queue of 2026-12-04 (user ~18:40, "queue everything, don't wait for my replies, apply
the rules at each decision point"). Steps and rules:

A  geometry v3 checks: scripts/run_v3_checks.py (started 18:37 by chain_v3_20261204.sh); this script only waits for it.
B  power gate (automatic), as soon as the 4 baseline down-pumping cases of A are done: an outline PASSES if its N_p is within
   +-10 % of 1.58 without the probe AND of 2.12 with it. Both pass -> the closer one (smaller mean |error|); one passes -> it.
   Neither passes: if the better outline (smaller mean |error|) is within +-20 % on both -> continue with it, FLAGGED in
   every report; otherwise STOP C, D and F and run only E (with the better outline). results/power_gate.json / .md.
C  speed sweep 200 mL (scripts/run_sweep200.py) when A has finished (4 serial jobs; never with another 4-core step).
D  AMI (scripts/build_ami_v3.py + ami_v3.py settle --cap 12 + analyse) from the C case <outline>_probe_z23.8_300rpm, after C.
   Rule: needs that steady case with trusted checks (status not FAILED); otherwise D is skipped and logged.
E  scripts/run_uncertainty_v3.py on the fifth core (nice 10, governed), started right after B.
F  two-phase reference (scripts/twophase_v3.py) after D, only if B did not stop; same source case as D.
Before every step: free disk (< 15 GB: the step is not started, logged, phone alert). After every step: a phone message and a
note in STATUS.md. Status snapshot logs/status.json (watchdog) during D and F. 08:00 summary: scripts/summary_0800.py.
Usage: nohup python3 queue_night_20261204.py &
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

RUN = ST / "logs" / "run_log.md"
GATE_J, GATE_M = ST / "results" / "power_gate.json", ST / "results" / "power_gate.md"
DISK_MIN = 15.0
TGT = {"noprobe": 1.58, "probe": 2.12}


def say(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  night queue: {msg}"
    print(line, flush=True)
    with open(RUN, "a") as f:
        f.write(line + "\n")


def notify(title, msg, prio="default", tags=""):
    try:
        NT.notify(title, msg, prio, tags)
    except Exception as e:  # noqa: BLE001
        say(f"notify failed {e!r}")


def status_note(msg):
    """Newest-first note under the night-queue marker in STATUS.md (after every step)."""
    p = ST / "STATUS.md"
    s = p.read_text()
    m = "<!-- night queue notes -->"
    if m not in s:
        s = s.replace("## Running", f"## Night queue 2026-12-04 (your message ~18:40): notes, newest first\n{m}\n\n## Running", 1)
    s = s.replace(m, m + f"\n- {datetime.now():%Y-%m-%d %H:%M} {msg}", 1)
    s = s.replace(s.split("\n")[2], f"_Updated {datetime.now():%Y-%m-%d %H:%M}_", 1) if s.split("\n")[2].startswith("_Updated") else s
    p.write_text(s)


def free_gb():
    return shutil.disk_usage(str(ST)).free / 1e9


def disk_ok(step):
    g = free_gb()
    if g < DISK_MIN:
        add_error(f"step_{step}", f"step {step} not started: free disk {g:.1f} GB < {DISK_MIN:.0f} GB", cause="disk", result="step skipped")
        notify(f"Step {step} NOT started: low disk", f"free disk {g:.1f} GB (< {DISK_MIN:.0f} GB). Steps that need disk are skipped; "
               "nothing is deleted (your rule).", "high", "floppy_disk")
        status_note(f"step {step} NOT started: free disk {g:.1f} GB < {DISK_MIN:.0f} GB")
        return False
    say(f"step {step}: free disk {g:.1f} GB")
    return True


def alive_file(pidfile):
    try:
        os.kill(int(Path(pidfile).read_text()), 0)
        return True
    except (OSError, ValueError):
        return False


# ---------------------------------------------------------------- B: power gate
def gate():
    R = {}
    names = {f"{pf}_{pr}_z23.8_down": (pf, pr) for pf in ("ellipse", "segment") for pr in ("noprobe", "probe")}
    while True:
        R = json.loads((ST / "results" / "v3_checks.json").read_text()) if (ST / "results" / "v3_checks.json").exists() else {}
        if all(n in R and ("Np_total" in R[n] or str(R[n].get("status", "")).startswith("FAILED")) for n in names):
            break
        if not alive_file(ST / "logs" / "chain_v3_20261204.pid") and not alive_file(ST / "logs" / "run_v3_checks.pid"):
            break
        time.sleep(60)
    out = dict(time=datetime.now().strftime("%Y-%m-%d %H:%M"), rule="pass: |err| <= 10 % vs 1.58 (no probe) and vs 2.12 (probe); "
               "stop C/D/F if the better outline is beyond 20 % on either", outlines={})
    for pf in ("ellipse", "segment"):
        o = {}
        for pr in ("noprobe", "probe"):
            c = R.get(f"{pf}_{pr}_z23.8_down", {})
            o[pr] = dict(Np=c.get("Np_total"), status=c.get("status"), trusted=bool(c.get("Np_total")) and not str(c.get("status", "")).startswith("FAILED"))
            o[pr]["err_pct"] = (c["Np_total"] / TGT[pr] - 1) * 100 if c.get("Np_total") else None
        errs = [abs(o[p]["err_pct"]) for p in ("noprobe", "probe") if o[p]["err_pct"] is not None]
        complete = len(errs) == 2 and all(o[p]["trusted"] for p in ("noprobe", "probe"))
        o.update(complete=complete, max_abs_err=max(errs) if len(errs) == 2 else None, mean_abs_err=sum(errs) / 2 if len(errs) == 2 else None,
                 passes=complete and max(errs) <= 10.0, within20=complete and max(errs) <= 20.0)
        out["outlines"][pf] = o
    O = out["outlines"]
    cand = [pf for pf in O if O[pf]["complete"]]
    passing = [pf for pf in cand if O[pf]["passes"]]
    best = min(cand, key=lambda pf: (O[pf]["mean_abs_err"], O[pf]["max_abs_err"])) if cand else None
    if passing:
        chosen = min(passing, key=lambda pf: (O[pf]["mean_abs_err"], O[pf]["max_abs_err"]))
        out.update(chosen=chosen, decision="PASS" + (" (both outlines pass; closer one)" if len(passing) == 2 else " (one outline passes)"),
                   stop=False, flag="")
    elif best and O[best]["within20"]:
        out.update(chosen=best, decision="CONTINUE, FLAGGED: no outline within 10 %; the better one is within 20 %", stop=False,
                   flag=f"power gate: best outline '{best}' is {O[best]['max_abs_err']:.1f} % off (between 10 and 20 %)")
    else:
        out.update(chosen=best or "ellipse", decision="STOP C, D, F: no outline within 20 % (or no trusted results); only E runs",
                   stop=True, flag=f"power gate failed: best outline '{best}' "
                   + (f"{O[best]['max_abs_err']:.1f} % off" if best else "has no trusted results"))
    GATE_J.write_text(json.dumps(out, indent=1))
    L = ["# Power gate (night queue step B, automatic)", "", f"Evaluated {out['time']} by `scripts/queue_night_20261204.py` from "
         "`results/v3_checks.json` (steady MRF, k-ε, 250 mL, 441 rpm, baseline heights 23.8/53.8 mm, down-pumping). Targets: paper "
         "(Miranda et al. 2026) 1.58 without internals, 2.12 with pH probe and sparger line. The model always has the sparge tube.", "",
         "| outline | N_p no probe | error vs 1.58 | N_p with probe | error vs 2.12 | within 10 % | within 20 % |", "|---|---|---|---|---|---|---|"]
    for pf, o in O.items():
        f = lambda x, n=3: "–" if x is None else f"{x:.{n}f}"  # noqa: E731
        L.append(f"| {pf} | {f(o['noprobe']['Np'])} | {f(o['noprobe']['err_pct'], 1)} % | {f(o['probe']['Np'])} | {f(o['probe']['err_pct'], 1)} % | "
                 f"{'yes' if o['passes'] else 'no'} | {'yes' if o['within20'] else 'no'} |")
    L += ["", f"**Decision: {out['decision']}. Outline used from here on: {out['chosen']}.**" + (f" Flag: {out['flag']}." if out["flag"] else "")]
    GATE_M.write_text("\n".join(L) + "\n")
    return out


def step_E(g):
    args = [sys.executable, "-u", str(HERE / "run_uncertainty_v3.py"), "--outline", g["chosen"]] + (["--own-medium"] if g["stop"] else [])
    p = subprocess.Popen(args, cwd=ST, stdout=open(ST / "logs" / "run_uncertainty_v3.out", "a"), stderr=subprocess.STDOUT, start_new_session=True)
    say(f"E started (pid {p.pid}, outline {g['chosen']})")
    status_note(f"E started: mesh study + zones + SST on the fifth core (outline {g['chosen']}; pid {p.pid})")
    return p


def heartbeat_status(step, logs_glob, total, extra):
    """Snapshot for the watchdog while D / F run: refreshed every 10 min while the solver log moves."""
    stop = threading.Event()

    def loop():
        while not stop.is_set():
            fresh = [p for p in ST.glob(logs_glob) if time.time() - p.stat().st_mtime < 1200]
            if fresh:
                NT.set_status(state="running", batch=step, total=total, done=0, failed=0, running=[step], next=extra.get("next", ""),
                              eta=extra.get("eta", "?"), expected_silence_s=1800, driver_pid=os.getpid(), cases=[])
            stop.wait(600)
    NT.set_status(state="running", batch=step, total=total, done=0, failed=0, running=[step], next=extra.get("next", ""),
                  eta=extra.get("eta", "?"), expected_silence_s=3600, driver_pid=os.getpid(), cases=[])
    threading.Thread(target=loop, daemon=True).start()
    return stop


def watcher(case, pidfile):
    return subprocess.Popen([sys.executable, "-u", str(HERE / "watch_run.py"), str(case), "--driver-pid", str(pidfile), "--interval", "120"],
                            stdout=open(case / "watch.out", "a"), stderr=subprocess.STDOUT)


def step_D(g):
    src = ST / "cases" / "sweep200" / f"{g['chosen']}_probe_z23.8_300rpm"
    ck = json.loads((src / "checks.json").read_text()) if (src / "checks.json").exists() else {}
    if not ck or str(ck.get("status", "")).startswith("FAILED"):
        add_error("step_D", f"D skipped: source steady case {src.name} missing or its checks FAILED ({ck.get('status')})", result="skipped")
        notify("Step D skipped", f"The AMI needs a trusted steady solution; {src.name}: {ck.get('status', 'missing')}.", "high", "x")
        status_note(f"D skipped: source {src.name} {ck.get('status', 'missing')}")
        return None
    if not disk_ok("D"):
        return None
    case = ST / "cases" / "ami" / f"{src.name}_AMI"
    (ST / "cases" / "ami").mkdir(exist_ok=True)
    r = subprocess.run([sys.executable, str(HERE / "build_ami_v3.py"), str(src), "--write-interval", "2"], cwd=ST, capture_output=True, text=True)
    if r.returncode:
        add_error("step_D", f"build_ami_v3 failed: {r.stderr[-300:]}")
        notify("Step D FAILED (build)", r.stderr[-200:], "high", "x")
        return None
    r = subprocess.run(["openfoam", "./Allrun.pre"], cwd=case, capture_output=True, text=True)
    if r.returncode:
        add_error(case.name, f"Allrun.pre failed (rc {r.returncode})")
        notify("Step D FAILED (Allrun.pre)", f"rc {r.returncode}; see {case.name}", "high", "x")
        return None
    info = json.loads((case / "case.json").read_text())
    notify("Step D started: AMI, 200 mL, 300 rpm", f"{case.name}\nfrom the steady solution (N_p {ck['Np_total']:.2f}); settle by the 2 % rule, "
           "cap 12 s, no tracer. About 2-4.5 h." + (f"\nFLAG: {g['flag']}" if g["flag"] else ""), "default", "hourglass")
    status_note(f"D started: {case.relative_to(ST)} (settle, cap 12 s)")
    pidf = case / "run.pid"
    p = subprocess.Popen([sys.executable, "-u", str(HERE / "ami_v3.py"), "settle", str(case), "--cap", "12"], cwd=ST,
                         stdout=open(case / "settle.out", "a"), stderr=subprocess.STDOUT)
    pidf.write_text(str(p.pid))
    time.sleep(60)
    w = watcher(case, pidf)
    hb = heartbeat_status("D: AMI 300 rpm", f"cases/ami/{case.name}/log.pimpleFoam", 1, dict(next="F (two-phase)" if not g["stop"] else ""))
    rc = p.wait()
    hb.set()
    subprocess.run([sys.executable, str(HERE / "ami_v3.py"), "analyse", str(case)], cwd=ST, stdout=open(case / "analyse.out", "w"), stderr=subprocess.STDOUT)
    try:
        a = json.loads((case / "ami.json").read_text())
    except Exception as e:  # noqa: BLE001
        add_error(case.name, f"AMI analyse failed: {e!r} (settle rc {rc})")
        notify("Step D FAILED (analysis)", f"settle rc {rc}; {e!r}", "high", "x")
        return None
    js = json.loads((case / "case.json").read_text())
    st = js.get("settle", {})
    L = ["# AMI at the v3 baseline (night queue step D)", "", f"> {case.name}: rotating mesh (AMI), k-ε, pH probe, 200 mL, 300 rpm, from the "
         f"steady solution of `{src.relative_to(ST)}`. Model results only. PROVISIONAL." + (f" **{g['flag']}**" if g["flag"] else ""), "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/queue_night_20261204.py` from `{case.relative_to(ST)}/ami.json`.", "",
         "| quantity | value | source |", "|---|---|---|",
         f"| torque settled (2 % rule, two 2 s windows) | {a.get('torque_settled')} (written t = {st.get('t_written')} s) | settle state in case.json |",
         f"| settle window | {a['window_s'][0]:.2f}–{a['window_s'][1]:.2f} s ({a['n_rev']} revolutions) | ami.json |",
         f"| N_p lower / upper | {a['Np_lower']:.3f} / {a['Np_upper']:.3f} | ami.json |",
         f"| **N_p total (time-accurate)** | **{a['Np_total']:.3f}** ({(a['Np_total'] / 2.12 - 1) * 100:+.1f} % vs the paper's 2.12, which is at 250 mL "
         "and 441 rpm) | ami.json; paper |",
         f"| steady N_p (same case) / AMI-to-steady ratio | {a.get('Np_total_steady', float('nan')):.3f} / {a.get('ratio_Np_ami_steady', float('nan')):.3f} | checks.json |",
         f"| P_ε/P_shaft | {a['P_ratio']:.3f} | ami.json |",
         f"| near-surface ε (layer under the surface, volume mean): AMI / steady | {a.get('eps_surf_vol_ami', float('nan')):.3g} / "
         f"{a.get('eps_surf_vol_steady', float('nan')):.3g} m²/s³ -> **ratio {a.get('ratio_eps_surf_ami_steady', float('nan')):.2f}** | ami.json, surface_turb.json |",
         f"| near-surface k: AMI / steady | ratio {a.get('ratio_k_surf_ami_steady', float('nan')):.2f} | ami.json |",
         f"| tank-mean ε: AMI / steady | ratio {a.get('ratio_eps_tank_ami_steady', float('nan')):.2f} | ami.json |",
         f"| FOAM FATAL / NaN | {a.get('fatal_or_nan')} | logs |"]
    (ST / "results" / "ami_v3_report.md").write_text("\n".join(L) + "\n")
    notify(f"Step D finished: AMI N_p {a['Np_total']:.2f}", f"time-accurate N_p {a['Np_total']:.2f} vs paper 2.12 ({(a['Np_total'] / 2.12 - 1) * 100:+.0f} %); "
           f"steady {a.get('Np_total_steady', float('nan')):.2f}\nnear-surface eps AMI/steady {a.get('ratio_eps_surf_ami_steady', float('nan')):.2f}\n"
           f"settled: {a.get('torque_settled')}\nresults/ami_v3_report.md", "high", "tada")
    status_note(f"D finished: AMI N_p {a['Np_total']:.3f} (settled {a.get('torque_settled')}), near-surface eps AMI/steady "
                f"{a.get('ratio_eps_surf_ami_steady', float('nan')):.2f}; results/ami_v3_report.md")
    w.wait(timeout=900) if w.poll() is None else None
    return a


def step_F(g):
    src = ST / "cases" / "sweep200" / f"{g['chosen']}_probe_z23.8_300rpm"
    if not (src / "checks.json").exists():
        add_error("step_F", f"F skipped: source steady case {src.name} missing", result="skipped")
        notify("Step F skipped", f"no steady source case {src.name}", "high", "x")
        status_note("F skipped: no steady source case")
        return None
    if not disk_ok("F"):
        return None
    notify("Step F started: two-phase, 10 mL/min air", f"from {src.name}; first 0.2 s (gas balance, divergence), then to 3 s."
           + (f"\nFLAG: {g['flag']}" if g["flag"] else ""), "default", "hourglass")
    status_note("F started: two-phase reference (first 0.2 s, then to 3 s)")
    p = subprocess.Popen([sys.executable, "-u", str(HERE / "twophase_v3.py"), "all", str(src)] + (["--flag", g["flag"]] if g["flag"] else []),
                         cwd=ST, stdout=open(ST / "logs" / "twophase_v3.out", "a"), stderr=subprocess.STDOUT)
    hb = heartbeat_status("F: two-phase", "cases/twophase/*/log.reactingTwoPhaseEulerFoam*", 1, {})
    rc = p.wait()
    hb.set()
    status_note(f"F ended (rc {rc}); results/twophase_v3_report.md")
    return rc


def main():
    (ST / "logs" / "queue_night_20261204.pid").write_text(str(os.getpid()))
    say("started; waiting for the 4 baseline cases of A for the power gate")
    status_note("night queue started (`scripts/queue_night_20261204.py`): A running; B when its 4 baseline cases are done")
    g = gate()
    msg = "\n".join(f"{pf}: no probe {o['noprobe']['Np'] or float('nan'):.2f} ({(o['noprobe']['err_pct'] or float('nan')):+.0f} %), probe "
                    f"{o['probe']['Np'] or float('nan'):.2f} ({(o['probe']['err_pct'] or float('nan')):+.0f} %)" for pf, o in g["outlines"].items())
    notify(f"Step B power gate: {g['decision'].split(':')[0].split(' (')[0]} ({g['chosen']})", msg + f"\n-> {g['decision']}", "high" if g["stop"] or g["flag"] else "default",
           "x" if g["stop"] else ("warning" if g["flag"] else "white_check_mark"))
    status_note(f"B power gate: {g['decision']}; outline {g['chosen']}" + (f"; FLAG {g['flag']}" if g["flag"] else "") + "; results/power_gate.md")
    say(f"gate: {g['decision']} -> {g['chosen']}")
    pE = step_E(g)
    if g["stop"]:
        say("gate stopped C, D, F; only E runs")
        pE.wait()
        notify("Night queue: only E ran (gate stop)", "see results/power_gate.md and results/uncertainty_v3.md", "high", "tada")
        return
    while alive_file(ST / "logs" / "chain_v3_20261204.pid"):
        time.sleep(60)
    status_note("A finished; starting C")
    if disk_ok("C"):
        rc = subprocess.run([sys.executable, "-u", str(HERE / "run_sweep200.py"), "--jobs", "4"], cwd=ST,
                            stdout=open(ST / "logs" / "run_sweep200.out", "a"), stderr=subprocess.STDOUT).returncode
        R = json.loads((ST / "results" / "v3_sweep200.json").read_text()) if (ST / "results" / "v3_sweep200.json").exists() else {}
        ok = sum(1 for c in R.values() if c.get("Np_total") and not str(c.get("status", "")).startswith("FAILED"))
        status_note(f"C finished (rc {rc}): {ok} of 24 cases with trusted checks; results/speed_sweep_200mL.csv")
    step_D(g)
    step_F(g)
    say("all steps ended")
    notify("Night queue: all steps ended", "A-F done or skipped as logged; see STATUS.md", "high", "tada")


if __name__ == "__main__":
    main()
