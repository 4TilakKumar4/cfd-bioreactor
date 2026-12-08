#!/usr/bin/env python3
"""queue_20261206d.py: moved sparge outlet as the main path for F (user decision 2026-12-06 ~12:00). No git.

Fifth core (serial, governed; runs beside queue_20261206b's last probe tests):
  mesh-0.71 single-phase references with the sparge outlet at r = 20 mm (build_case_v3.py --r-out 0.020; same height, same
  45-deg down-inward end, shorter horizontal run; clearance checked: 2.5 mm to the rotor zone), segment, probe, 200 mL:
  300 rpm -> one-way bubble run on it -> 500 rpm -> 400 rpm -> one-way runs at 500 and 400 rpm.
  cases/twophase_refs/segment_m071_<rpm>rpm_tube20, cases/bubble_oneway/segment_m071_<rpm>rpm_tube20_1way.
  Tube-position effect on N_p at 300 rpm (new outlet vs mesh4_s071, old outlet) noted.
Main line (4 ranks):
  1. F 300 fix attempt 1 (old outlet) keeps running as fallback / stability check until the 300 rpm moved-outlet reference
     and its one-way run are ready; then stopped cleanly (stopAt writeNow; fields kept; analysed and reported as a fallback).
  2. residualAlpha check (ra_check.py, 0.2 -> 0.3 s from the original state, ~40 min): flag > 5 % -> production uses 1e-6.
  3. F 300 on the moved outlet (production): fix-1 settings (residualAlpha per step 2), trapped-gas check, 2 % stop rule.
  4. One-way check ONLY on a settled F 300 (stop rule met, clean end check, no trapped-gas flag).
  5. F 500 on the moved outlet if F 300 settled; F 400 only if a valid one-way check failed the 15 % rule.
Phone alerts as usual, STATUS.md notes, errors via errlog.py.
Usage: nohup python3 -u queue_20261206d.py > logs/queue_20261206d.out 2>&1 &
"""
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
from errlog import add_error  # noqa: E402
import queue_20261206 as Q  # noqa: E402
import queue_20261206c as QC  # noqa: E402   (settled())
import twophase_v3 as T  # noqa: E402

PID = ST / "logs" / "queue_20261206d.pid"
TP = ST / "cases" / "twophase"
REFS = ST / "cases" / "twophase_refs"
OW = ST / "cases" / "bubble_oneway"
HOLD = ST / "logs" / "F_HOLD"
R_OUT = 0.020
say, note, notify = Q.say, Q.note, Q.notify
READY = {300: threading.Event(), 500: threading.Event(), 400: threading.Event()}
OK = {}


def ref_name(rpm):
    return f"segment_m071_{rpm}rpm_tube20"


def oneway(rpm):
    src = REFS / ref_name(rpm)
    dest = OW / f"{src.name}_1way"
    if (dest / "bubble.json").exists():
        return True
    if not Q.disk_ok(f"one-way {rpm} rpm (moved outlet)"):
        return False
    OW.mkdir(parents=True, exist_ok=True)
    g = Q.U.Governed([sys.executable, "-u", str(HERE / "bubble_oneway.py"), "all", str(src), "--dest", str(dest)], ST,
                     ST / "logs" / f"bubble_oneway_{rpm}rpm_tube20.out", ST / "logs")
    rc = g.wait()
    ok = rc == 0 and (dest / "bubble.json").exists()
    if ok:
        b = json.loads((dest / "bubble.json").read_text())
        note(f"fifth core: one-way bubble run {dest.name}: holdup {b.get('holdup', float('nan')):.2e}, a {b.get('a_tank_m2_m3', float('nan')):.3g} m2/m3, "
             f"gas balance {b.get('balance_err_pct', float('nan')):+.2f} %, alpha>1 cells {b.get('alpha_gt1_cells')} "
             f"({b.get('gas_share_in_alpha_gt1_cells_pct', float('nan')):.1f} % of the gas)")
        notify(f"One-way {rpm} rpm (moved outlet) done", f"holdup {b.get('holdup', float('nan')):.2e}, a {b.get('a_tank_m2_m3', float('nan')):.3g} m2/m3; "
               f"alpha>1 cells {b.get('alpha_gt1_cells')}", "low", "bubbles")
    else:
        add_error(f"oneway_{rpm}_tube20", f"bubble_oneway.py all rc {rc}", result="one-way run missing")
        notify(f"One-way {rpm} rpm (moved outlet) FAILED", f"rc {rc}", "high", "x")
    return ok


def fifth():
    Q.U.UD, Q.U.OUTJ = REFS, ST / "results" / "twophase_refs.json"
    order = [("ref", 300), ("ow", 300), ("ref", 500), ("ref", 400), ("ow", 500), ("ow", 400)]
    for kind, rpm in order:
        name = ref_name(rpm)
        if kind == "ref":
            ck = Q.fifth_job(name, "segment", ["--mesh-scale", "0.71", "--rpm", str(rpm), "--r-out", str(R_OUT)], REFS,
                             ST / "results" / "twophase_refs.json",
                             f"moved-outlet reference {name}: segment, probe, 200 mL, {rpm} rpm, mesh 0.71, sparge outlet r 20 mm")
            OK[("ref", rpm)] = bool(ck) and not str(ck.get("status", "")).startswith("FAILED") and bool(ck.get("Np_total"))
            msg = f"N_p {ck['Np_total']:.3f} ({ck['status']})" if ck and ck.get("Np_total") else "FAILED"
            if rpm == 300 and OK[("ref", 300)]:
                old = json.loads((ST / "cases" / "uncertainty" / "mesh4_s071" / "checks.json").read_text())
                d = 100 * (ck["Np_total"] / old["Np_total"] - 1)
                msg += f"; vs the old outlet (mesh4_s071, N_p {old['Np_total']:.3f}): {d:+.2f} %"
                (ST / "results" / "tube_move_np.json").write_text(json.dumps(dict(new=ck["Np_total"], old=old["Np_total"], diff_pct=d,
                                                                                  new_case=f"cases/twophase_refs/{name}", old_case="cases/uncertainty/mesh4_s071"), indent=1))
            note(f"fifth core: moved-outlet reference {name}: {msg}")
            notify(f"Moved-outlet ref {rpm} rpm", msg, "low" if OK[("ref", rpm)] else "high", "white_check_mark" if OK[("ref", rpm)] else "x")
            if not OK[("ref", rpm)]:
                READY[rpm].set()
        else:
            OK[("ow", rpm)] = OK.get(("ref", rpm), False) and oneway(rpm)
            READY[rpm].set()
    note("fifth core: moved-outlet references and one-way runs finished")


def stop_attempt1():
    case = TP / "mesh4_s071_2p"
    drv = subprocess.run(["pgrep", "-f", "twophase_v3.py fix1"], capture_output=True, text=True).stdout.split()
    running = bool(subprocess.run(["pgrep", "-f", "reactingTwoPhaseEulerFoam"], capture_output=True, text=True).stdout.split())
    for p in drv:
        os.kill(int(p), 15)
    if running:
        cd = case / "system" / "controlDict"
        cd.write_text(re.sub(r"^stopAt\s+\w+;", "stopAt          writeNow;", cd.read_text(), flags=re.M))
        t0 = time.time()
        while subprocess.run(["pgrep", "-f", "reactingTwoPhaseEulerFoam"], capture_output=True, text=True).stdout.split() and time.time() - t0 < 3600:
            time.sleep(30)
    T.stop_watchers(case)
    t_end = T.sim_time(case)
    try:
        T.analyse(case)
        T.report(case, None, stage=f"**Fallback run (fix attempt 1, old outlet r = 8 mm), stopped by plan at t = {t_end} s when the "
                 "moved-outlet reference was ready (user 2026-12-06). Not the production result.**")
    except Exception as e:  # noqa: BLE001
        add_error("mesh4_s071_2p", f"analysis of the stopped fallback failed: {e!r}", result="fields kept; not analysed")
    c = T.check(case)
    T.add_error("mesh4_s071_2p", f"fix attempt 1 (fallback) stopped by plan at t = {t_end} s; check: {'; '.join(c['problems']) or 'clean'}",
                cause="plan change (moved outlet is the main path)", fix="attempt 1 used", result="fields kept (fallback)",
                counts="attempt 1 of 2", status="resolved", attempts=1)
    return t_end, c


def main_line(g):
    flag = ["--flag", g["flag"]] if g.get("flag") else []
    HOLD.unlink(missing_ok=True)
    READY[300].wait()
    if not (OK.get(("ref", 300)) and OK.get(("ow", 300))):
        HOLD.write_text("queue 12-06d: moved-outlet 300 rpm reference or one-way run failed; attempt 1 left running\n")
        notify("Moved outlet: 300 rpm prerequisites failed", "reference or one-way run failed; attempt 1 left running; waiting for you", "high", "raised_hand")
        note("moved outlet: 300 rpm reference or one-way run failed; attempt 1 (old outlet) left running; waiting for the user")
        return
    t_end, c = stop_attempt1()
    tr = T.trapped(TP / "mesh4_s071_2p")
    note(f"F 300 fix attempt 1 (old outlet, fallback) stopped by plan at t = {t_end} s; check {'; '.join(c['problems']) or 'clean'}; "
         f"trapped-gas share at the last write {tr[-1]['share_pct']:.1f} % (t = {tr[-1]['t']}) (cases/twophase/mesh4_s071_2p)")
    notify("F 300 attempt 1 stopped (fallback kept)", f"t = {t_end} s; {'; '.join(c['problems']) or 'clean'}; trapped gas {tr[-1]['share_pct']:.1f} %",
           "default", "stop_button")
    # residualAlpha check
    if not Q.disk_ok("residualAlpha check"):
        return
    note("residualAlpha check started: original 0.2 s state rerun to 0.3 s with fix 1 (~40 min, 4 ranks)")
    p = subprocess.run([sys.executable, "-u", str(HERE / "ra_check.py"), "run"], cwd=ST, stdout=open(ST / "logs" / "ra_check.out", "a"), stderr=subprocess.STDOUT)
    p2 = subprocess.run([sys.executable, "-u", str(HERE / "ra_check.py"), "compare"], cwd=ST, capture_output=True, text=True)
    (ST / "logs" / "ra_check.out").open("a").write(p2.stdout + p2.stderr)
    rj = ST / "results" / "residual_alpha_check.json"
    if p.returncode or p2.returncode or not rj.exists():
        ra = 1e-6
        add_error("ra_check", f"run rc {p.returncode}, compare rc {p2.returncode}", result="production uses residualAlpha 1e-6 (original value)")
        msg = "check could not be completed: production uses the original 1e-6 (+ temperature limit)"
    else:
        R = json.loads(rj.read_text())
        ra = R["use_residualAlpha_air"]
        msg = (f"{'FLAG' if R['flag'] else 'OK'}: holdup {R['diff_pct']['holdup_mean']:+.1f} %, gas in tank {R['diff_pct']['V_gas_end_mm3']:+.1f} %, "
               f"a {R['diff_pct']['a_tank_0p3']:+.1f} %, worst height bin {R['bin_max_abs_diff_pct']:.1f} % -> residualAlpha {ra:g}")
    note(f"residualAlpha check: {msg} (results/residual_alpha_check.md)")
    notify("residualAlpha check", msg, "default", "mag")
    os.environ["V3_RESIDUAL_ALPHA_AIR"] = repr(ra)
    # production F on the moved outlet
    run_400, valid = False, False
    for rpm in (300, 500, 400):
        READY[rpm].wait()
        if rpm == 400 and not run_400:
            note("F 400 rpm (moved outlet) not run: " + ("the one-way model passed the 15 % rule" if valid else "no valid one-way check"))
            continue
        if not OK.get(("ref", rpm)):
            note(f"F {rpm} rpm (moved outlet) not run: no trusted reference")
            continue
        src = REFS / ref_name(rpm)
        note(f"F {rpm} rpm (moved outlet, production) started: {src.name} -> cases/twophase/{src.name}_2p; residualAlpha air {ra:g}, "
             "limitTemperature air, maxCo 0.5; 0.2 s check, trapped-gas check, 2 % stop rule (1-3 s)")
        notify(f"F {rpm} rpm (moved outlet) started", f"residualAlpha {ra:g}; 0.2 s check, then the 2 % stop rule", "default", "droplet")
        rc = QC.F(rpm, ["all", str(src), *flag])
        case = TP / f"{src.name}_2p"
        ok, why = QC.settled(case, rc) if rc is not None and (case / "case.json").exists() else (False, f"rc {rc}")
        o = json.loads((case / "twophase.json").read_text()) if (case / "twophase.json").exists() else {}
        trr = (o.get("trapped") or [{}])[-1]
        note(f"F {rpm} rpm (moved outlet) ended rc {rc}: {why}; gassed/gas-free N_p {Q.Q5.f(o.get('ratio_Np_gassed_steady'), '{:.3f}')}, "
             f"holdup {Q.Q5.f(o.get('holdup_mean_window'), '{:.2e}')}, trapped gas {Q.Q5.f(trr.get('share_pct'), '{:.1f}')} % (results/twophase_v3_report.md)")
        if rpm == 300:
            if not ok:
                HOLD.write_text(f"queue 12-06d: F 300 (moved outlet) not usable ({why}); waiting for the user\n")
                notify("F 300 (moved outlet) not usable", f"{why}\nOne-way check, F 500, F 400 NOT run; waiting for you", "high", "raised_hand")
                note(f"F 300 (moved outlet) not usable ({why}): one-way check, F 500 and F 400 not run; F held; waiting for the user")
                return
            pr = subprocess.run([sys.executable, str(HERE / "oneway_check.py"), str(case)], cwd=ST, capture_output=True, text=True)
            (ST / "logs" / "oneway_check.out").write_text(pr.stdout + pr.stderr)
            out = ST / "results" / "bubble_oneway_compare.json"
            valid = pr.returncode == 0 and out.exists()
            R = json.loads(out.read_text()) if valid else {}
            run_400 = valid and not R["rule"]["pass"]
            m = R["rule"]["summary"] if valid else f"one-way check failed to evaluate (rc {pr.returncode}); F 400 decision open"
            note(f"one-way vs two-phase at 300 rpm (moved outlet, F settled): {m} (results/bubble_oneway_compare.md)")
            notify("One-way check at 300 rpm (valid)", m, "default", "bubbles")
        elif rc is None or rc == 3:
            return


def main():
    PID.write_text(str(os.getpid()))
    subprocess.Popen([sys.executable, str(HERE / "watchdog.py")], stdout=open(ST / "logs" / "watchdog.out", "a"),
                     stderr=subprocess.STDOUT, start_new_session=True)
    g = json.loads((ST / "results" / "gate_v3.json").read_text())
    note("queue 12-06d started: moved sparge outlet (r 20 mm) is the main path; fifth core builds the mesh-0.71 references "
         "(300, 500, 400 rpm) and one-way runs; F 300 attempt 1 (old outlet) continues as fallback until the 300 rpm "
         "reference and its one-way run are ready")
    th = threading.Thread(target=fifth, daemon=False)
    th.start()
    try:
        main_line(g)
    except Exception as e:  # noqa: BLE001
        add_error("queue_20261206d", f"main line exception: {e!r}", result="main line stopped")
        notify("Queue 12-06d: main line error", repr(e), "urgent", "rotating_light")
    th.join()
    say("queue 12-06d finished")


if __name__ == "__main__":
    main()
