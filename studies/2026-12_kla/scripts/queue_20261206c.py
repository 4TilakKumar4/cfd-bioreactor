#!/usr/bin/env python3
"""queue_20261206c.py: F decisions of 2026-12-06 ~11:40 (replace the earlier ones). No git.

Main line (4 ranks):
  F 300 fix attempt 1  twophase_v3.py fix1 cases/twophase/mesh4_s071_2p: restart from its 0.3 s state with air residualAlpha
                       1e-4 and limitTemperature on the air phase (maxCo unchanged 0.5; partial elimination is not available in
                       reactingTwoPhaseEulerFoam v2606), run to 0.5 s, gate (clean run AND trapped-gas share <= 10 %), then the
                       2 % stop rule (min 1 s, cap 3 s).
     rc 5 / 6          (failed before 0.5 s / trapped share > 10 %): no attempt 2 on numerics. Write the sparger-move proposal
                       (results/sparger_move_proposal.md), phone message, STATUS note, re-create logs/F_HOLD, stop. Ask the user.
  one-way check        ONLY if F 300 settled under the stop rule (case.json stop_rule.met, solver rc 0, end check OK) and is not
                       flagged for trapped gas. Never on a crashed or unsettled run.
  F 500                same settings (new build includes fix 1), only if F 300 settled and passed the trapped-gas check.
  F 400                only if a VALID one-way check failed the 15 % rule.
Fifth core: after queue_20261206b's probe tests finish (its process exits): pocket_diag.py (analysis only); again after F 300.
Phone alerts as usual; STATUS.md notes; errors via errlog.py.
Usage: nohup python3 -u queue_20261206c.py > logs/queue_20261206c.out 2>&1 &
"""
import json
import os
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

PID = ST / "logs" / "queue_20261206c.pid"
TP = ST / "cases" / "twophase"
HOLD = ST / "logs" / "F_HOLD"
say, note, notify = Q.say, Q.note, Q.notify


def F(rpm, args):
    if not Q.disk_ok(f"F {rpm} rpm"):
        return None
    return subprocess.run([sys.executable, "-u", str(HERE / "twophase_v3.py"), *args], cwd=ST,
                          stdout=open(ST / "logs" / f"twophase_{rpm}rpm.out", "a"), stderr=subprocess.STDOUT).returncode


def settled(case, rc):
    """(ok, reason): settled under the stop rule, clean end check, not trapped-gas flagged."""
    js = json.loads((case / "case.json").read_text())
    if rc != 0:
        return False, f"solver/driver rc {rc}"
    if not (js.get("stop_rule") or {}).get("met"):
        return False, "stop rule not met (cap reached or run ended early)"
    ce = json.loads((case / "check_end.json").read_text()) if (case / "check_end.json").exists() else {}
    if not ce.get("ok"):
        return False, f"end check problems: {'; '.join(ce.get('problems', ['missing']))}"
    o = json.loads((case / "twophase.json").read_text()) if (case / "twophase.json").exists() else {}
    if o.get("trapped_flag"):
        return False, f"trapped-gas flag: {o['trapped'][-1]['share_pct']:.1f} % of the gas in cells with alpha > 0.3 after settling"
    return True, f"settled at t = {js['stop_rule']['t']:.2f} s"


def propose_sparger_move(rc, case):
    c = json.loads((case / "check_fix1_0p5.json").read_text()) if (case / "check_fix1_0p5.json").exists() else {}
    T = c.get("trapped") or []
    why = (f"fix attempt 1 failed before 0.5 s (t = {c.get('t_end')}; {'; '.join(c.get('problems', []))})" if rc == 5 else
           f"fix attempt 1 ran to 0.5 s but {T[-1]['share_pct']:.1f} % of the gas sits in cells with alpha > 0.3" if T else f"rc {rc}")
    L = ["# Proposal: move the sparge-tube outlet outward (awaiting your decision)", "",
         f"Why: F at 300 rpm, {why}. Per your rule (2026-12-06), attempt 2 is not spent on numerics.", "",
         "Proposal: move the sparge-tube outlet from r ≈ 8 mm (azimuth 45°, z 13.7 mm, under the lower impeller hub) outward to "
         "r ≈ 20 mm, closer to the sparger line in Miranda et al.'s Fig. 7, so that the plume no longer rises into the hub "
         "region where the pocket forms (results/f300_pocket_diagnosis.md).", "",
         "If you approve, everything two-phase uses the new outlet: F (300, 500, conditional 400), its mesh-0.71 single-phase "
         "reference(s) (rebuilt and re-solved with the moved tube), and the one-way bubble runs. C and S1 keep the old tube; "
         "the difference is under 2 % in N_p (bridge runs) and will be stated in every report that mixes them.", "",
         "Cost estimate (before any run): mesh-0.71 reference ~25 min on the fifth core; F 300 again from 0 s at ~6 h per "
         "simulated second (stop rule 1–3 s: 6–18 h), then F 500. Nothing has been changed or run. Waiting for you."]
    (ST / "results" / "sparger_move_proposal.md").write_text("\n".join(L) + "\n")
    HOLD.write_text(f"queue 12-06c: F 300 fix 1 ended rc {rc}; sparger-move proposal waiting for the user\n")
    Q.NT.set_status(state="held", batch="F: two-phase reference", total=1, done=0, failed=1, running=[], eta="-", expected_silence_s=86400,
                    driver_pid=None, cases=[f"mesh4_s071_2p: fix 1 rc {rc}; waiting for the user (results/sparger_move_proposal.md)"])
    note(f"F 300 fix attempt 1: {why}. No attempt 2 on numerics; proposal written: results/sparger_move_proposal.md (move the "
         "outlet to r ~20 mm). F held (logs/F_HOLD); waiting for the user.")
    notify("F 300 fix 1 did not pass: your decision", f"{why}\nProposal: move the sparger outlet to r ~20 mm\nresults/sparger_move_proposal.md",
           "high", "raised_hand")


def main_line(g):
    flag = ["--flag", g["flag"]] if g.get("flag") else []
    c300 = TP / "mesh4_s071_2p"
    note("F 300 fix attempt 1 started: restart from 0.3 s with air residualAlpha 1e-4 + limitTemperature (air, 300-320 K); maxCo 0.5 "
         "unchanged; gate at 0.5 s (clean run, trapped-gas share <= 10 %), then the 2 % stop rule")
    notify("F 300 fix 1 started", "restart from 0.3 s: air residualAlpha 1e-4, air T limited 300-320 K\ngate at 0.5 s (clean + trapped gas <= 10 %), "
           "~1.5-2 h; then the stop rule", "default", "wrench")
    rc = F(300, ["fix1", str(c300), *flag])
    if rc is None:
        return
    if rc in (5, 6):
        propose_sparger_move(rc, c300)
        return
    ok, why = settled(c300, rc)
    o = json.loads((c300 / "twophase.json").read_text()) if (c300 / "twophase.json").exists() else {}
    tr = (o.get("trapped") or [{}])[-1]
    note(f"F 300 ended rc {rc}: {why}; gassed/gas-free N_p {Q.Q5.f(o.get('ratio_Np_gassed_steady'), '{:.3f}')}, holdup "
         f"{Q.Q5.f(o.get('holdup_mean_window'), '{:.2e}')}, trapped-gas share {Q.Q5.f(tr.get('share_pct'), '{:.1f}')} % (results/twophase_v3_report.md)")
    subprocess.run([sys.executable, str(HERE / "pocket_diag.py"), str(c300)], cwd=ST, stdout=open(ST / "logs" / "pocket_diag.out", "a"),
                   stderr=subprocess.STDOUT)
    if not ok:
        HOLD.write_text(f"queue 12-06c: F 300 not usable ({why}); one-way check and F 500 not run; waiting for the user\n")
        notify("F 300 not usable: waiting for you", f"{why}\nOne-way check and F 500 NOT run.", "high", "raised_hand")
        note(f"F 300 not usable ({why}): one-way check NOT run, F 500 NOT run; F held (logs/F_HOLD); waiting for the user")
        return
    p = subprocess.run([sys.executable, str(HERE / "oneway_check.py"), str(c300)], cwd=ST, capture_output=True, text=True)
    (ST / "logs" / "oneway_check.out").write_text(p.stdout + p.stderr)
    out = ST / "results" / "bubble_oneway_compare.json"
    valid = p.returncode == 0 and out.exists()
    R = json.loads(out.read_text()) if valid else {}
    run_400 = valid and not R["rule"]["pass"]
    msg = R["rule"]["summary"] if valid else f"one-way check could not be evaluated (rc {p.returncode}); F 400 decision open"
    note(f"one-way vs two-phase at 300 rpm (F settled): {msg} (results/bubble_oneway_compare.md)")
    notify("One-way check at 300 rpm (valid)", f"{msg}\nresults/bubble_oneway_compare.md", "default", "bubbles")
    for rpm in (500, 400):
        if rpm == 400 and not run_400:
            note("F 400 rpm not run: " + ("the one-way model passed the 15 % rule" if valid else "no valid one-way check"))
            continue
        src = Q.ref_case(g["chosen"], rpm)
        note(f"F {rpm} rpm started (fix-1 settings): {src.name} -> cases/twophase/{src.name}_2p")
        notify(f"F {rpm} rpm started", "fix-1 settings; 0.2 s check, then the 2 % stop rule (1-3 s)", "default", "droplet")
        rc = F(rpm, ["all", str(src), *flag])
        case = TP / f"{src.name}_2p"
        ok, why = settled(case, rc) if rc is not None and (case / "case.json").exists() else (False, f"rc {rc}")
        note(f"F {rpm} rpm ended rc {rc}: {why} (results/twophase_v3_report.md)")
        if rc is None or rc == 3:
            return


def fifth():
    bp = ST / "logs" / "queue_20261206b.pid"
    while Q.alive(int(bp.read_text())) if bp.exists() else False:
        time.sleep(300)
    say("fifth core: probe tests done; pocket diagnosis (analysis only)")
    subprocess.run(["nice", "-n", "10", sys.executable, str(HERE / "pocket_diag.py")], cwd=ST,
                   stdout=open(ST / "logs" / "pocket_diag.out", "a"), stderr=subprocess.STDOUT)
    note("fifth core: pocket diagnosis written (results/f300_pocket_diagnosis.md); rerun automatically when F 300 ends")


def main():
    PID.write_text(str(os.getpid()))
    subprocess.Popen([sys.executable, str(HERE / "watchdog.py")], stdout=open(ST / "logs" / "watchdog.out", "a"),
                     stderr=subprocess.STDOUT, start_new_session=True)
    g = json.loads((ST / "results" / "gate_v3.json").read_text())
    th = threading.Thread(target=fifth, daemon=False)
    th.start()
    try:
        main_line(g)
    except Exception as e:  # noqa: BLE001
        add_error("queue_20261206c", f"main line exception: {e!r}", result="main line stopped")
        notify("Queue 12-06c: main line error", repr(e), "urgent", "rotating_light")
    th.join()
    say("queue 12-06c finished")


if __name__ == "__main__":
    main()
