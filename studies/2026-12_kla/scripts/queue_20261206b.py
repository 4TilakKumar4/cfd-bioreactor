#!/usr/bin/env python3
"""queue_20261206b.py: today's queue (user decisions 2026-12-06 ~10:15). No git.

Main line (4 ranks, one job at a time):
  F 300  twophase_v3.py resume cases/twophase/mesh4_s071_2p: attempt 0 (original settings, maxCo 0.5) continued from its
         0.2 s state with the 2 % stop rule (min 1 s, cap 3 s). (Attempt 1, maxCo 0.25, kept as mesh4_s071_2p_attempt1.)
  check  oneway_check.py: one-way vs two-phase at 300 rpm (holdup and a, whole tank and by height, with and without the
         sparger-outlet cells) and the 15 % rule (plan, Mon 7): F 400 runs only if the one-way model fails it.
         If the check cannot be evaluated, F 400 runs (conservative) and the reason is logged.
  F 500  twophase_v3.py all cases/twophase_refs/segment_m071_500rpm (0.2 s check, then the stop rule).
  F 400  only if the 15 % rule failed: twophase_v3.py all cases/twophase_refs/segment_m071_400rpm.
Fifth core (serial, governed as before): probe tests with the two probes moved 0.1 mm outward, d 10 mm at r 22.1 mm and
  d 8 mm at r 21.1 mm (mesh 1.41, 250 mL, 441 rpm, segment) -> results/probe_test_v3.json / .md (all three probes vs +34 %).
Every step: free disk >= 15 GB first, phone message + STATUS.md note after; errors via errlog.py. One watchdog (singleton).
Usage: nohup python3 -u queue_20261206b.py > logs/queue_20261206b.out 2>&1 &
"""
import json
import os
import subprocess
import sys
import threading
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
from errlog import add_error  # noqa: E402
import queue_20261206 as Q  # noqa: E402   (helpers; sets the governor's main_logs; its main() is not run)

Q.PID = ST / "logs" / "queue_20261206b.pid"
TP = ST / "cases" / "twophase"
PROBES_B = [("d8_r22", 0.008, 0.022, "run 2026-12-06 04:44"),
            ("d10_r22p1", 0.010, 0.0221, "moved 0.1 mm outward from r 22 mm (meshed clearance there 0.955 mm < 1 mm)"),
            ("d8_r21p1", 0.008, 0.0211, "moved 0.1 mm outward from r 21 mm (meshed clearance there 0.982 mm < 1 mm); "
                                         "substitute for the requested r 18 mm")]
STATE = dict(probes={}, fifth="starting")
say, note, notify = Q.say, Q.note, Q.notify


def f(x, s="{:.3g}"):
    return "-" if x is None else s.format(x)


def run_F(rpm, args):
    if not Q.disk_ok(f"F {rpm} rpm"):
        return None
    log = ST / "logs" / f"twophase_{rpm}rpm.out"
    rc = subprocess.run([sys.executable, "-u", str(HERE / "twophase_v3.py"), *args], cwd=ST, stdout=open(log, "a"),
                        stderr=subprocess.STDOUT).returncode
    return rc


def F_note(rpm, case, rc):
    o = json.loads((case / "twophase.json").read_text()) if (case / "twophase.json").exists() else {}
    note(f"F {rpm} rpm ended rc {rc}: gassed/gas-free N_p {f(o.get('ratio_Np_gassed_steady'), '{:.3f}')}, holdup "
         f"{f(o.get('holdup_mean_window'), '{:.2e}')}, a {f(o.get('a_tank_m2_m3'))} m2/m3, stop at t = "
         f"{f((json.loads((case / 'case.json').read_text()).get('stop_rule') or {}).get('t'), '{:.2f}')} s (results/twophase_v3_report.md)")


def oneway_check(case):
    """-> (run_400, reason)."""
    out = ST / "results" / "bubble_oneway_compare.json"
    p = subprocess.run([sys.executable, str(HERE / "oneway_check.py"), str(case)], cwd=ST, capture_output=True, text=True)
    (ST / "logs" / "oneway_check.out").write_text(p.stdout + p.stderr)
    if p.returncode or not out.exists():
        add_error("oneway_check", f"rc {p.returncode}: {p.stderr[-300:]}", result="15 % rule not evaluated: F 400 runs (conservative)")
        return True, "check could not be evaluated (logs/oneway_check.out): F 400 runs"
    R = json.loads(out.read_text())
    return (not R["rule"]["pass"]), R["rule"]["summary"]


def main_line(g):
    flag = ["--flag", g["flag"]] if g.get("flag") else []
    # F 300: resume
    c300 = TP / "mesh4_s071_2p"
    note("F 300 rpm restarted: attempt 0 (maxCo 0.5) resumed from its 0.2 s state (check bug fixed; counter reset); 2 % stop "
         "rule, min 1 s, cap 3 s; ~6.2 h per simulated second -> ~5-17 h")
    notify("F 300 rpm restarted", "attempt 0 resumed from 0.2 s (check bug fixed)\n2 % stop rule, 1-3 s: ~5-17 h at 6.2 h per sim s",
           "default", "droplet")
    rc = run_F(300, ["resume", str(c300), *flag])
    if rc is None:
        return
    F_note(300, c300, rc)
    run_400, why = True, "F 300 rpm did not finish: F 400 runs (conservative)"
    if rc in (0, 1) and (c300 / "twophase.json").exists():
        run_400, why = oneway_check(c300)
    note(f"one-way vs two-phase at 300 rpm: {why} (results/bubble_oneway_compare.md)")
    notify("One-way check at 300 rpm", f"{why}\nresults/bubble_oneway_compare.md", "default", "bubbles")
    # F 500, then conditional F 400
    for rpm in (500, 400):
        if rpm == 400 and not run_400:
            note("F 400 rpm not run: the one-way model passed the 15 % rule at 300 rpm")
            continue
        src = Q.ref_case(g["chosen"], rpm)
        if not Q.ref_ok(src):
            add_error(f"F_{rpm}", f"no trusted mesh-0.71 reference ({src.name})", result="F at this speed skipped")
            note(f"F {rpm} rpm skipped: no trusted mesh-0.71 reference")
            continue
        note(f"F {rpm} rpm started: {src.name} -> cases/twophase/{src.name}_2p (0.2 s check, then the 2 % stop rule, min 1 s, cap 3 s)")
        notify(f"F {rpm} rpm started", f"two-phase, mesh 0.71, from {src.name}; 0.2 s check, then 2 % rule (1-3 s)", "default", "droplet")
        rc = run_F(rpm, ["all", str(src), *flag])
        if rc is None:
            return
        F_note(rpm, TP / f"{src.name}_2p", rc)
        if rc == 3:
            add_error("step_F", f"F {rpm} rpm: the 0.2 s check failed twice", result="remaining speeds stopped")
            notify("F STOPPED: 0.2 s check failed twice", f"{rpm} rpm; remaining speeds not run", "high", "no_entry")
            note(f"F STOPPED: the 0.2 s check failed twice at {rpm} rpm")
            return


def probe_report(outline):
    R = json.loads((ST / "results" / "v3_checks_m141.json").read_text())
    ref, p5 = R.get(f"{outline}_noprobe_z23.8_down", {}), R.get(f"{outline}_probe_z23.8_down", {})
    P = json.loads((ST / "results" / "probe_test_v3.json").read_text()) if (ST / "results" / "probe_test_v3.json").exists() else {}
    n0 = ref.get("Np_total")
    pct = lambda x: "-" if not (x and n0) else f"{(x / n0 - 1) * 100:+.1f} %"  # noqa: E731
    L = ["# Larger pH-probe test, mesh 1.41 (user 2026-12-05 item 5; probes moved 2026-12-06)", "",
         f"Steady MRF k-ε, **{outline}** outline (the power gate's choice), baseline heights 23.8/53.8 mm, 250 mL, 441 rpm, "
         "down-pumping, water at 37 °C, mesh background scale 1.41. Probe tip at z = 0.45 H_L, azimuth 135°. Model results only.",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/queue_20261206b.py`. Sources: `results/probe_test_v3.json` "
         "(cases `cases/probe_test/`); no-probe and d 5 mm values from `results/v3_checks_m141.json` (the mesh-1.41 gate).", "",
         "Measured probe effect (Miranda et al. 2026, down-pumping, 250 mL): N_p 1.58 -> 2.12, **+34 %**. The paper's probe set "
         "includes the sparger line; the model's no-probe case also has the sparge tube, so the model effect is the probe alone.", "",
         "| case | probe d (mm) | axis r (mm) | nominal clearance to the rotor zone (mm) | N_p total | vs no probe | measured | status |",
         "|---|---|---|---|---|---|---|---|",
         f"| no probe (gate) | - | - | - | {f(n0, '{:.3f}')} | - | 1.58 | {ref.get('status', '-')} |",
         f"| d 5 mm (gate) | 5 | 22 | 3.5 | {f(p5.get('Np_total'), '{:.3f}')} | {pct(p5.get('Np_total'))} | +34 % | {p5.get('status', '-')} |"]
    for tag, d, r, why in PROBES_B:
        c = P.get(f"{outline}_{tag}", {})
        L.append(f"| {tag} ({why}) | {d * 1e3:.0f} | {r * 1e3:.1f} | {(r - d / 2 - 0.016) * 1e3:.2f} | {f(c.get('Np_total'), '{:.3f}')} | "
                 f"{pct(c.get('Np_total'))} | +34 % | {c.get('status', STATE['probes'].get(tag, 'not run yet'))} |")
    L += ["", "Notes:",
          "- First try (2026-12-06 04:50 / 04:56): d 10 mm at r 22 mm and d 8 mm at r 21 mm were nominally at exactly 1 mm clearance; "
          "the meshed clearances were 0.955 and 0.982 mm, below the 1 mm rule, so they were not run. Moved 0.1 mm outward (user).",
          "- The requested r 18 mm with d 8 mm is not possible: the probe would cross the upper rotor zone (r 16 mm, z 46.4–61.2 mm).",
          "- N_p from steady MRF on mesh 1.41 (~1–1.5 % mesh uncertainty, results/meshstudy4_report.md)."]
    (ST / "results" / "probe_test_v3.md").write_text("\n".join(L) + "\n")


def fifth_core(outline):
    Q.U.UD, Q.U.OUTJ = Q.PROBE_DIR, ST / "results" / "probe_test_v3.json"
    for tag, d, r, why in PROBES_B[1:]:
        name = f"{outline}_{tag}"
        STATE["fifth"] = f"probe test {name}"
        ck = Q.fifth_job(name, outline, ["--mesh-scale", "1.41", "--fill-mL", "250", "--rpm", "441", "--probe-d", str(d), "--probe-r", str(r)],
                         Q.PROBE_DIR, ST / "results" / "probe_test_v3.json",
                         f"probe test {name}: {outline}, probe d {d * 1e3:.0f} mm at r {r * 1e3:.1f} mm, 250 mL, 441 rpm, mesh 1.41 ({why})")
        STATE["probes"][tag] = (ck or {}).get("status", "FAILED (see logs/error_log.md)")
        try:
            probe_report(outline)
        except Exception as e:  # noqa: BLE001
            add_error("probe_report", repr(e))
        note(f"fifth core: probe test {name}: " + (f"N_p {ck['Np_total']:.3f} ({ck['status']})" if ck and ck.get("Np_total") else "FAILED")
             + "; results/probe_test_v3.md")
    notify("Probe tests (moved probes) finished", "\n".join(f"{t}: {s}" for t, s in STATE["probes"].items()) + "\nresults/probe_test_v3.md",
           "default", "test_tube")
    STATE["fifth"] = "finished"


def main():
    Q.PID.write_text(str(os.getpid()))
    subprocess.Popen([sys.executable, str(HERE / "watchdog.py")], stdout=open(ST / "logs" / "watchdog.out", "a"),
                     stderr=subprocess.STDOUT, start_new_session=True)
    g = json.loads((ST / "results" / "gate_v3.json").read_text())
    say("start: F 300 resume -> one-way check (15 % rule) -> F 500 -> F 400 if needed; fifth core: 2 moved probe tests")
    th = threading.Thread(target=fifth_core, args=(g["chosen"],), daemon=False)
    th.start()
    try:
        main_line(g)
    except Exception as e:  # noqa: BLE001
        add_error("queue_20261206b", f"main line exception: {e!r}", result="main line stopped")
        notify("Queue 12-06b: main line error", repr(e), "urgent", "rotating_light")
    th.join()
    note(f"queue 12-06b finished; fifth core: {STATE['fifth']}")
    notify("Queue 12-06b finished", "see STATUS.md", "high", "checkered_flag")


if __name__ == "__main__":
    main()
