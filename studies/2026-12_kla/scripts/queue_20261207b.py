#!/usr/bin/env python3
"""queue_20261207b.py: decisions of 2026-12-07 afternoon (user). No git writes; phone alerts as usual.

F 300 (moved outlet, fix 1, no blending) accepted with the trapped-gas caveat (results/f_status_s2.json); the one-way check at
300 rpm is in results/bubble_oneway_compare.md and results/s2_bubbles.md.

Main line (4 ranks):
  F 500   twophase_v3.py all cases/twophase_refs/segment_m071_500rpm_tube20 -> cases/twophase/segment_m071_500rpm_tube20_2p,
          same settings as the accepted F 300 (V3_BLEND_NONE=1, V3_RESIDUAL_ALPHA_AIR=1e-6), trapped-gas check (both values
          reported), 2 % stop rule (min 1 s, cap 3 s). The trapped-gas flag is reported but does NOT fail the run (user: report
          both values); a crash, a missed stop rule or end-check problems do (held, alert, independent work; no automatic fix).
  check   oneway_check.py at 500 rpm -> results/bubble_oneway_compare_500.*; s2_bubbles.py adds the ratio a(500)/a(300), F vs
          one-way (15 %).
  F 400   only if that ratio check fails by more than 15 % (user 2026-12-07), same settings; then oneway_check at 400 rpm.
Queue rule (user 2026-12-07): if F is held or fails, carry on with independent work and alert.
Usage: nohup python3 -u scripts/queue_20261207b.py >> logs/queue_20261207b.out 2>&1 &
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
import queue_20261207 as Q7  # noqa: E402  (sets V3_RESIDUAL_ALPHA_AIR=1e-6, V3_BLEND_NONE=1)

PID = ST / "logs" / "queue_20261207b.pid"
TP = ST / "cases" / "twophase"
REFS = ST / "cases" / "twophase_refs"
HOLD = ST / "logs" / "F_HOLD"
say, note, notify, fstat, s2, summary = Q.say, Q.note, Q.notify, Q7.fstat, Q7.s2, Q7.summary
assert os.environ.get("V3_BLEND_NONE") == "1" and os.environ.get("V3_RESIDUAL_ALPHA_AIR") == "1e-6"


def usable(case, rc):
    """(ok, reason, trapped note): as QC.settled, but the trapped-gas flag is reported, not a failure (user 2026-12-07)."""
    ok, why = QC.settled(case, rc)
    o = json.loads((case / "twophase.json").read_text()) if (case / "twophase.json").exists() else {}
    tr = (o.get("trapped") or [{}])[-1]
    tnote = (f"trapped share {tr.get('share_pct', float('nan')):.1f} % (flag {'on' if o.get('trapped_flag') else 'off'}); "
             f"holdup {tr.get('holdup_excl', float('nan')):.2e} without / {tr.get('holdup', float('nan')):.2e} whole; "
             f"a {tr.get('a_excl', float('nan')):.3g} / {tr.get('a', float('nan')):.3g} m2/m3")
    if not ok and why.startswith("trapped-gas flag"):
        js = json.loads((case / "case.json").read_text())
        return True, f"settled at t = {js['stop_rule']['t']:.2f} s (trapped-gas flag on: reported, not a failure)", tnote
    return ok, why, tnote


def oneway(case, rpm):
    pre = ST / "results" / f"bubble_oneway_compare_{rpm}"
    p = subprocess.run([sys.executable, str(HERE / "oneway_check.py"), str(case), "--out-prefix", str(pre)], cwd=ST,
                       capture_output=True, text=True)
    (ST / "logs" / f"oneway_check_{rpm}.out").write_text(p.stdout + p.stderr)
    return p.returncode == 0 and pre.with_suffix(".json").exists(), (p.stdout.strip().splitlines() or [p.stderr[-300:]])[-1]


def run_F(rpm):
    src = REFS / f"segment_m071_{rpm}rpm_tube20"
    case = TP / f"{src.name}_2p"
    notify(f"F {rpm} rpm started (moved outlet)", "same settings as the accepted F 300 (no blending); 0.2 s check, then the 2 % "
           "stop rule (min 1 s, cap 3 s)", "default", "droplet")
    note(f"F {rpm} rpm started (moved outlet, no blending, residualAlpha 1e-6): {src.name} -> cases/twophase/{case.name}")
    fstat(**{f"F{rpm}": "running"})
    rc = QC.F(rpm, ["all", str(src)])
    if rc is None:
        return case, False, "not started (disk below 15 GB)", ""
    ok, why, tnote = usable(case, rc) if (case / "case.json").exists() else (False, f"rc {rc}", "")
    fstat(**{f"F{rpm}": ("settled: " if ok else "not usable: ") + why, f"F{rpm}_trapped": tnote})
    note(f"F {rpm} rpm ended rc {rc}: {why}; {summary(case) if case.exists() else ''}; {tnote}")
    if not ok:
        add_error(case.name, f"F {rpm} not usable: {why}", result="held; waiting for the user (no automatic fix)")
    return case, ok, why, tnote


def held(rpm, why):
    HOLD.write_text(f"queue 12-07b: F {rpm} not usable ({why}); waiting for the user\n")
    Q7.independent_work(f"F {rpm} not usable: {why}")


def main():
    PID.write_text(str(os.getpid()))
    subprocess.Popen([sys.executable, str(HERE / "watchdog.py")], stdout=open(ST / "logs" / "watchdog.out", "a"),
                     stderr=subprocess.STDOUT, start_new_session=True)
    try:
        main_line()
    except Exception as e:  # noqa: BLE001
        add_error("queue_20261207b", f"main line exception: {e!r}", result="main line stopped")
        notify("Queue 12-07b: main line error", repr(e), "urgent", "rotating_light")
        Q7.independent_work(f"queue error {e!r}")
    say("queue 12-07b finished")


def main_line():
    HOLD.unlink(missing_ok=True)
    c5, ok, why, tnote = run_F(500)
    if not ok:
        held(500, why)
        return
    v, msg = oneway(c5, 500)
    rc = s2()
    R = json.loads((ST / "results" / "s2_bubbles.json").read_text())
    rp = R.get("ratio_500_300_pass")
    rat = R.get("ratio_500_300") or {}
    w = (rat.get("whole tank") or {}).get("a", {})
    x = (rat.get("without outlet, inlet and trapped cells") or {}).get("a", {})
    fmt = lambda d: f"F {d.get('F', float('nan')):.3f} vs one-way {d.get('oneway', float('nan')):.3f} ({d.get('diff_pct', float('nan')):+.1f} %)"  # noqa: E731
    rtxt = (f"a(500)/a(300): whole {fmt(w)}; without excl. cells {fmt(x)}" if rat else "ratio not computed")
    fstat(ratio_500_300=dict(valid=v, passed=rp, summary=rtxt, oneway_500=msg))
    note(f"F 500 {why}; {tnote}. One-way at 500 rpm: {msg}. {rtxt}; ratio check {'PASS' if rp else 'FAIL' if rp is False else 'n/a'} "
         f"(results/s2_bubbles.md, s2 rc {rc})")
    notify(f"F 500: ratio check {'PASS' if rp else 'FAIL' if rp is False else 'not evaluated'}",
           f"{why}\n{tnote}\n{rtxt}\nresults/s2_bubbles.md" + ("\nF 400 starts next" if rp is False else ""),
           "default" if rp else "high", "bubbles")
    if rp is not False:
        note("F 400 not run: " + ("the 500 rpm ratio check passed" if rp else "ratio check not evaluated"))
        fstat(F400="skipped (" + ("ratio check passed" if rp else "ratio check not evaluated") + ")")
        return
    c4, ok, why, tnote = run_F(400)
    if not ok:
        held(400, why)
        return
    v, msg = oneway(c4, 400)
    s2()
    notify("F 400 finished", f"{why}\n{tnote}\none-way at 400 rpm: {msg}\nresults/bubble_oneway_compare_400.md", "high", "checkered_flag")


if __name__ == "__main__":
    main()
