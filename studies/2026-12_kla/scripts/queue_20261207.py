#!/usr/bin/env python3
"""queue_20261207.py: decisions of 2026-12-07 (user). No git writes; phone alerts as usual.

Main line (4 ranks):
  F 300 fix attempt 1   twophase_v3.py fixblend cases/twophase/segment_m071_300rpm_tube20_2p: restart from its 0.4 s state with
                        no blending (air always dispersed in continuous water, all interphase models); all else unchanged
                        (residualAlpha air 1e-6, limitTemperature air, maxCo 0.5); trapped-gas check without the inlet's own
                        face cells; 2 % stop rule (min 1 s, cap 3 s).
     crash / unsettled  no attempt 2. S2 stands on the one-way model, reported as unvalidated against two-phase
                        (results/f_status_s2.json -> s2_bubbles.md). F held, alert, carry on with independent work.
  one-way check         only if F 300 settled (QC.settled): oneway_check.py (holdup and a by height, with and without trapped
                        and inlet cells; 15 % rule) -> added to results/s2_bubbles.md (s2_bubbles.py rerun).
  F 500                 only if F 300 settled by Tue 2026-12-08 12:00; otherwise skipped and noted. Same settings (built with
                        V3_BLEND_NONE=1, V3_RESIDUAL_ALPHA_AIR=1e-6).
  F 400                 only if a VALID one-way check failed the 15 % rule (rule of 2026-12-06), same settings.
Queue rule (user 2026-12-07): if F is held or fails, carry on with independent work instead of idling, and alert.
Nothing here gates on gassed vs single-phase N_p.
Usage: nohup python3 -u scripts/queue_20261207.py >> logs/queue_20261207.out 2>&1 &
"""
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
from errlog import add_error  # noqa: E402
import queue_20261206 as Q  # noqa: E402
import queue_20261206c as QC  # noqa: E402

PID = ST / "logs" / "queue_20261207.pid"
TP = ST / "cases" / "twophase"
REFS = ST / "cases" / "twophase_refs"
HOLD = ST / "logs" / "F_HOLD"
FSTAT = ST / "results" / "f_status_s2.json"
F500_DEADLINE = datetime(2026, 12, 8, 12, 0)
say, note, notify = Q.say, Q.note, Q.notify
os.environ["V3_RESIDUAL_ALPHA_AIR"] = "1e-6"     # production value since the residualAlpha check (2026-12-06)
os.environ["V3_BLEND_NONE"] = "1"                # F 500 / 400 builds get the fix-1 setting


def fstat(**kw):
    d = json.loads(FSTAT.read_text()) if FSTAT.exists() else {}
    d.update(kw, updated=datetime.now().isoformat(timespec="minutes"))
    FSTAT.write_text(json.dumps(d, indent=1))


def s2():
    p = subprocess.run(["nice", "-n", "10", sys.executable, str(HERE / "s2_bubbles.py")], cwd=ST, capture_output=True, text=True)
    (ST / "logs" / "s2_bubbles.out").open("a").write(f"--- {datetime.now():%F %T}\n{p.stdout}{p.stderr}")
    return p.returncode


def independent_work(why):
    """Queue rule 2026-12-07: F held or failed -> carry on with independent work, alert."""
    rc = s2()
    notify("F held: carrying on with independent work", f"{why}\nS2 report refreshed (rc {rc}): results/s2_bubbles.md\nF waits for you",
           "high", "raised_hand")
    note(f"F held ({why}); queue carried on with independent work: S2 refreshed (rc {rc}); nothing else independent pending")


def summary(case):
    o = json.loads((case / "twophase.json").read_text()) if (case / "twophase.json").exists() else {}
    tr = (o.get("trapped") or [{}])[-1]
    return (f"gassed N_p {Q.Q5.f(o.get('Np_total_gassed'), '{:.3f}')}, holdup {Q.Q5.f(o.get('holdup_mean_window'), '{:.2e}')}, "
            f"a {Q.Q5.f(o.get('a_tank_m2_m3'), '{:.3g}')} m2/m3, trapped share (excl. inlet) {Q.Q5.f(tr.get('share_pct'), '{:.1f}')} %")


def main():
    PID.write_text(str(os.getpid()))
    subprocess.Popen([sys.executable, str(HERE / "watchdog.py")], stdout=open(ST / "logs" / "watchdog.out", "a"),
                     stderr=subprocess.STDOUT, start_new_session=True)
    try:
        main_line()
    except Exception as e:  # noqa: BLE001
        add_error("queue_20261207", f"main line exception: {e!r}", result="main line stopped")
        notify("Queue 12-07: main line error", repr(e), "urgent", "rotating_light")
        independent_work(f"queue error {e!r}")
    say("queue 12-07 finished")


def main_line():
    c300 = TP / "segment_m071_300rpm_tube20_2p"
    HOLD.unlink(missing_ok=True)
    fstat(F300="running", note="fix attempt 1 (no blending) from 0.4 s")
    note("F 300 (moved outlet) fix attempt 1 started: restart from 0.4 s, blending none (air dispersed in continuous water), all "
         "else unchanged; trapped-gas check without the inlet cells; 2 % stop rule (min 1 s, cap 3 s)")
    rc = QC.F(300, ["fixblend", str(c300)])
    if rc is None:
        independent_work("F 300 not started (disk)")
        return
    ok, why = QC.settled(c300, rc)
    note(f"F 300 (moved outlet, fix 1) ended rc {rc}: {why}; {summary(c300)} (results/twophase_v3_report.md)")
    if not ok:
        add_error(c300.name, f"fix attempt 1 (no blending) not usable: {why}", fix="attempt 1 used; no attempt 2 (user 2026-12-07)",
                  result="S2 on the one-way model, unvalidated against two-phase", counts="attempt 1 of 2", attempts=1)
        fstat(F300="failed", why=why)
        HOLD.write_text(f"queue 12-07: F 300 fix 1 not usable ({why}); no attempt 2; waiting for the user\n")
        independent_work(f"F 300 fix 1 not usable: {why}; no attempt 2; S2 stands on the one-way model (unvalidated vs two-phase)")
        return
    fstat(F300="settled", why=why, settled_at=datetime.now().isoformat(timespec="minutes"))
    p = subprocess.run([sys.executable, str(HERE / "oneway_check.py"), str(c300)], cwd=ST, capture_output=True, text=True)
    (ST / "logs" / "oneway_check.out").write_text(p.stdout + p.stderr)
    out = ST / "results" / "bubble_oneway_compare.json"
    valid = p.returncode == 0 and out.exists()
    R = json.loads(out.read_text()) if valid else {}
    msg = R["rule"]["summary"] if valid else f"one-way check could not be evaluated (rc {p.returncode})"
    fstat(oneway_check=dict(valid=valid, passed=(R.get("rule") or {}).get("pass"), summary=msg))
    s2()
    note(f"one-way vs two-phase at 300 rpm (moved outlet, F settled): {msg}; added to results/s2_bubbles.md")
    notify("One-way check at 300 rpm (valid)" if valid else "One-way check failed to run", f"{msg}\nresults/s2_bubbles.md",
           "default" if valid else "high", "bubbles")
    run_400 = valid and not R["rule"]["pass"]
    for rpm in (500, 400):
        if rpm == 500 and datetime.now() > F500_DEADLINE:
            note(f"F 500 skipped: F 300 settled after the deadline (Tue 12:00; settled {datetime.now():%a %H:%M})")
            fstat(F500="skipped (F 300 settled after Tue 12:00)")
            continue
        if rpm == 400 and not run_400:
            note("F 400 not run: " + ("the one-way model passed the 15 % rule" if valid else "no valid one-way check"))
            continue
        src = REFS / f"segment_m071_{rpm}rpm_tube20"
        notify(f"F {rpm} rpm started (moved outlet)", "fix-1 settings (no blending); 0.2 s check, then the 2 % stop rule", "default", "droplet")
        note(f"F {rpm} rpm started (moved outlet, no blending): {src.name} -> cases/twophase/{src.name}_2p")
        rc = QC.F(rpm, ["all", str(src)])
        case = TP / f"{src.name}_2p"
        ok, why = QC.settled(case, rc) if rc is not None and (case / "case.json").exists() else (False, f"rc {rc}")
        fstat(**{f"F{rpm}": "settled" if ok else f"not usable: {why}"})
        note(f"F {rpm} rpm ended rc {rc}: {why}; {summary(case) if case.exists() else ''}")
        if not ok:
            independent_work(f"F {rpm} not usable: {why}")
            return
    s2()


if __name__ == "__main__":
    main()
