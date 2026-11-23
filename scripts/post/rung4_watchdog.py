#!/usr/bin/env python3
"""Watchdog for the unattended rung 4 run (RUNG4_TWOWAY.md Phase C, gates revised 2026-11-20).

Every --every seconds it reads the case's postProcessing monitors. Checks use running means over the last
--avg s of simulated time (0.01 s = 0.05 rev, so single-step spikes are ignored) and skip the first 2 ms after
EVERY start or restart (each re-initialises the pressure):

  G-top   (stops)  air influx through the top = (sumMag - sum)/2 of alphaPhi.air (topGasMag, topGas) < 1 % of
                   the sparge rate, and |water flux through the top| < 1 % of the sparge rate;
  G-pump  (stops)  BLADES-ONLY F_z > 0 for both impellers (impeller*Split, pure-water pressure reference) and
                   disc-mean U_z < 0 below both (below*Disc). Hub forces are not checked: gas pockets under
                   the hubs change them without any change in pumping (results/rung4_setup_notes.md);
  torque  (warns)  per-impeller N_p (impeller*Forces, pure-water reference) within +-25 % of ungassed rung 3 L1.
                   A change of state (enter / leave warning) is appended to CASE/STATUS.md; the run continues.

On a G-top or G-pump failure it writes the reason to CASE/WATCHDOG_STOP.md and sets `stopAt writeNow;` in
system/controlDict (runTimeModifiable yes): the solver writes the current time and ends, and Allrun
reconstructs it. It logs one status line per check to CASE/watchdog.log and exits when the solver exits.

Usage (start right after the run, from the repo root):
  nohup python3 scripts/post/rung4_watchdog.py cases/rung4_ambrBlades2p > /dev/null 2>&1 &
"""
import argparse
import datetime as dt
import math
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foamio import mrf_rpm  # noqa: E402
from rung4_morning import (D_IMP, Q_SET, RHO_W, RUNG3, TORQUE_WARN, column, dat, keep_mask,  # noqa: E402
                           start_times)

FRAC = 0.01


def running_mean(case, fo, t, y, avg):
    keep = keep_mask(t, start_times(case, fo))
    t, y = t[keep], y[keep]
    if len(t) == 0:
        return None
    return y[t >= t[-1] - avg].mean()


def check(case, avg):
    """Return (failures, warnings dict {imp: text or None}, status string)."""
    fails, st, warns = [], [], {}
    n_t, tg = dat(case, "topGas", "surfaceFieldValue.dat")
    n_m, tm = dat(case, "topGasMag", "surfaceFieldValue.dat")
    if tg is None:
        return [], {}, "waiting for data"
    t_now = tg[-1, 0]
    if tm is not None:
        k = min(len(tg), len(tm))
        infl = (tm[:k, column(n_m, "sumMag(alphaPhi.air)")] - tg[:k, column(n_t, "sum(alphaPhi.air)")]) / 2
        v = running_mean(case, "topGas", tg[:k, 0], infl, avg)
        if v is not None:
            st.append(f"air influx {v / Q_SET * 100:.3f} %")
            if v > FRAC * Q_SET:
                fails.append(f"G-top: air influx through the top {v:.3e} m^3/s = {v / Q_SET * 100:.2f} % of the sparge rate")
    w = running_mean(case, "topGas", tg[:, 0], np.abs(tg[:, column(n_t, "sum(alphaPhi.water)")]), avg)
    if w is not None:
        st.append(f"water {w / Q_SET * 100:.3f} %")
        if w > FRAC * Q_SET:
            fails.append(f"G-top: water flux through the top {w:.3e} m^3/s = {w / Q_SET * 100:.2f} % of the sparge rate")
    for imp in ("Lower", "Upper"):
        ns, s = dat(case, f"impeller{imp}Split", "split.dat")
        if s is not None:
            v = running_mean(case, f"impeller{imp}Split", s[:, 0], s[:, column(ns, "blades_Fz")], avg)
            h = running_mean(case, f"impeller{imp}Split", s[:, 0], s[:, column(ns, "hub_Fz")], avg)
            if v is not None:
                st.append(f"blades Fz {imp.lower()} {v:+.2e} (hub {h:+.2e})")
                if v <= 0:
                    fails.append(f"G-pump: blades-only F_z {imp.lower()} impeller {v:+.3e} N (not > 0)")
    for d in ("belowLowerDisc", "belowUpperDisc"):
        nd, a = dat(case, d, "surfaceFieldValue.dat")
        if a is not None:
            v = running_mean(case, d, a[:, 0], a[:, 3], avg)
            if v is not None:
                st.append(f"Uz {d[5:10].lower()} {v:+.4f}")
                if v >= 0:
                    fails.append(f"G-pump: disc-mean U_z {d} {v:+.4f} m/s (not < 0)")
    N = mrf_rpm(case) / 60
    for imp in ("Lower", "Upper"):
        nm, m = dat(case, f"impeller{imp}Forces", "moment.dat")
        if m is not None:
            mz = running_mean(case, f"impeller{imp}Forces", m[:, 0], m[:, column(nm, "total_z")], avg)
            if mz is not None:
                r = 2 * math.pi * N * abs(mz) / (RHO_W * N**3 * D_IMP**5) / RUNG3[f"Np_impeller{imp}"]
                st.append(f"torque {imp.lower()} {r:.3f}x")
                warns[imp] = (f"{imp.lower()} impeller N_p = {r:.3f} x ungassed rung 3 L1 (outside +-25 %)"
                              if abs(r - 1) > TORQUE_WARN else None)
    return fails, warns, f"t = {t_now:.4f} s; " + ", ".join(st)


def note_status(case, line):
    """Append a dated line under '## Watchdog warnings' in STATUS.md (section created if missing)."""
    f = case / "STATUS.md"
    txt = f.read_text() if f.exists() else ""
    if "## Watchdog warnings" not in txt:
        txt = txt.rstrip("\n") + "\n\n## Watchdog warnings\n\nTorque check (warning only, the run continues):\n\n"
    f.write_text(txt.rstrip("\n") + "\n" + line + "\n")


def solver_alive():
    return subprocess.run(["pgrep", "-f", "reactingTwoPhaseEulerFoam"], capture_output=True).returncode == 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--every", type=float, default=600, help="seconds of wall time between checks")
    ap.add_argument("--avg", type=float, default=0.01, help="running-mean window, s simulated")
    ap.add_argument("--first", type=float, default=120, help="seconds to wait before the first check")
    a = ap.parse_args()
    case = Path(a.case).resolve()
    log = case / "watchdog.log"
    warned = {}
    time.sleep(a.first)                  # let the restart and the first steps run
    while True:
        alive = solver_alive()
        try:
            fails, warns, status = check(case, a.avg)
        except Exception as e:           # a half-written line must not kill the watchdog
            fails, warns, status = [], {}, f"read error: {e}"
        now = dt.datetime.now().isoformat(timespec="seconds")
        flag = "  FAIL" if fails else ("  TORQUE WARNING" if any(warns.values()) else "")
        with log.open("a") as f:
            f.write(f"{now}  {status}{flag}\n")
        for imp, w in warns.items():
            if (w is not None) != (warned.get(imp) is not None):
                note_status(case, f"- {now}, {status.split(';')[0]}: "
                                  + (f"**WARNING** {w}" if w else f"{imp.lower()} impeller back within +-25 %"))
            warned[imp] = w
        if fails:
            (case / "WATCHDOG_STOP.md").write_text(
                f"# Run stopped by the watchdog at {now}\n\n{status}\n\n" + "\n".join(f"- {x}" for x in fails) + "\n")
            ctrl = case / "system" / "controlDict"
            ctrl.write_text(re.sub(r"^stopAt\s+\S+;.*$", "stopAt          writeNow;   // set by rung4_watchdog.py",
                                   ctrl.read_text(), flags=re.M))
            return
        if not alive:
            with log.open("a") as f:
                f.write(f"{now}  solver not running: watchdog exits\n")
            return
        time.sleep(a.every)


if __name__ == "__main__":
    main()
