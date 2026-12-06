#!/usr/bin/env python3
"""Lightweight run watcher with phone alerts (ntfy via scripts/notify.sh). Reads files only; never touches the run.

Usage: python3 watch_run.py CASE [--driver-pid FILE] [--interval 120] [--dry] [--once]

Every --interval seconds (default 120) it reads the newest solver log in CASE (log.<solver>Foam), the force monitors
(postProcessing/impeller*Forces/*/moment.dat), the study's run log (driver lines naming the case), and free disk.
One-line alerts, at most one per alert type per 15 minutes:

Phase:      run started (a solver log being written) | torque settled | settle cap reached without settling |
            tracer injected | finished (key results: ami.json N_p / theta95, or checks.json N_p / status)
Divergence (after a startup grace of 20 time steps / iterations of each new log; calibrated on the AMI run, 2026-11-21):
            NaN or Inf anywhere in the log
            max Courant number > 3x its running median
            time step < 1/3 of its running median at 5 consecutive checks (only where the log prints deltaT)
            continuity error (per time step: the largest 'sum local'; correctPhi after mesh motion writes a larger one
              each step) > 100x the median of the recent 500 steps
            any initial residual (per step: the smallest of that field's solves; pcorr excluded, it starts at 1 by
              definition) above 0.1 for 20 consecutive steps
            per-impeller torque: the mean since the last check outside +-50 % of the mean of the previous 5 checks
              (from the 5th check on)
Errors:     FOAM FATAL | the solver died (log no longer open by any process and not ended with 'End') |
            log not updated for 15 min while it is open | free disk below 10 GB
Exit:       with --driver-pid: when that process has ended (after the final checks); otherwise when the log has ended
            with 'End' and nobody has it open for two consecutive checks.
State: CASE/.watch_state.json (written atomically; read at every check and after a restart): phases already sent,
last alert time per type, the identity of the log being read (inode + birth time; a new identity = a new log), read
offset and histories. Phase messages are sent once per run ("run started" once, for the first solver log; later solver
logs of the same run, e.g. the tracer phase, do not repeat it). One watcher per case: CASE/.watch.lock (flock).
"""
import argparse
import fcntl
import json
import os
import math
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ST = Path(__file__).resolve().parents[1]
RUNLOG = ST / "logs" / "run_log.md"
RATE_S = 15 * 60
GRACE = 20
DRY = False


# v3 (2026-12-04): alert type -> (title, ntfy priority, tags); see scripts/notify.py for what the priorities mean
KIND = {"nan": ("Divergence", "high", "x"), "fatal": ("FOAM FATAL", "high", "x"), "died": ("Solver died", "high", "x"),
        "solver_rc": ("Solver failed", "high", "x"), "noinject": ("Tracer not injected", "high", "x"),
        "stale": ("Run silent", "urgent", "zzz"), "disk": ("Low disk space", "high", "floppy_disk"),
        "courant": ("Warning: Courant", "default", "warning"), "continuity": ("Warning: continuity", "default", "warning"),
        "residual": ("Warning: residual", "default", "warning"), "deltaT": ("Warning: time step", "default", "warning"),
        "torque": ("Warning: torque jump", "default", "warning"), "watcher": ("Watcher error", "default", "warning"),
        "phase:started": ("Started", "low", "hourglass"), "phase:finished": ("Solver finished", "low", "white_check_mark"),
        "phase:settled": ("Torque settled", "low", "white_check_mark"), "phase:unsettled": ("Torque NOT settled", "default", "warning"),
        "phase:injected": ("Tracer injected", "low", "test_tube")}


def notify(msg, typ="", short=""):
    title, prio, tags = KIND.get(typ) or KIND.get(typ.split(":")[0]) or ("Watcher", "default", "")
    if DRY:
        print("ALERT:", prio, title, short, msg)
        return
    subprocess.run([sys.executable, str(ST / "scripts" / "notify.py"), "-t", f"{title}: {short}", "-p", prio, "-g", tags, msg],
                   timeout=60)


def holders(path):
    r = subprocess.run(["lsof", "-t", str(path)], capture_output=True, text=True)
    return [p for p in r.stdout.split() if p.strip()]


def pid_alive(pidfile):
    try:
        pid = Path(pidfile).read_text().strip()
    except OSError:
        return False
    return subprocess.run(["kill", "-0", pid], capture_output=True).returncode == 0


def newest_log(case):
    logs = [p for p in case.glob("log.*") if re.fullmatch(r"log\.[A-Za-z]+Foam", p.name)]
    return max(logs, key=lambda p: p.stat().st_mtime) if logs else None


def series(case, fo, col="total_z"):
    vals = {}
    for d in sorted((case / "postProcessing" / fo).glob("*"), key=lambda p: float(p.name) if re.fullmatch(r"[0-9.eE+-]+", p.name) else -1):
        f = d / "moment.dat"
        if not f.exists():
            continue
        names = None
        for l in f.read_text(errors="replace").splitlines():
            if l.startswith("# Time"):
                names = l.lstrip("#").split()
            elif l and not l.startswith("#") and names:
                v = l.replace("(", " ").replace(")", " ").split()
                try:
                    vals[float(v[0])] = float(v[names.index(col)])
                except (ValueError, IndexError):
                    pass
    t = np.array(sorted(vals))
    return t, np.array([vals[x] for x in t])


class Watch:
    def __init__(self, case, driver_pid):
        self.case, self.driver_pid = case, driver_pid
        self.short = case.name
        self.sf = case / ".watch_state.json"
        s = json.loads(self.sf.read_text()) if self.sf.exists() else {}
        self.s = dict(log=s.get("log"), log_id=s.get("log_id"), off=s.get("off", 0), steps=s.get("steps", 0), co=s.get("co", []), dt=s.get("dt", []), dt_low=s.get("dt_low", 0),
                      cont=s.get("cont", []), res_hi=s.get("res_hi", {}), torque=s.get("torque", {}), last=s.get("last", {}),
                      phases=s.get("phases", []), runlog_off=s.get("runlog_off", RUNLOG.stat().st_size if RUNLOG.exists() else 0),
                      ended_checks=s.get("ended_checks", 0), was_held=s.get("was_held", False), tq_t=s.get("tq_t", None))

    def save(self):
        tmp = self.sf.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.s, default=float))
        os.replace(tmp, self.sf)

    def alert(self, typ, msg, rate=True):
        now = time.time()
        if rate and now - self.s["last"].get(typ, 0) < RATE_S:
            return
        self.s["last"][typ] = now
        notify(msg, typ, self.short)

    def phase(self, key, msg):
        if key not in self.s["phases"]:
            self.s["phases"].append(key)
            self.alert("phase:" + key, msg, rate=False)

    # ---- solver log ----
    def read_log(self):
        log = newest_log(self.case)
        if log is None:
            return None, ""
        st = log.stat()
        lid = f"{log.name}:{st.st_ino}:{getattr(st, 'st_birthtime', 0):.3f}"   # file identity: unchanged by writes
        if self.s["log_id"] != lid:
            self.s.update(log=str(log), log_id=lid, off=0, steps=0, co=[], dt=[], dt_low=0, cont=[], res_hi={}, torque={}, was_held=False, ended_checks=0)
        with open(log, "rb") as f:
            f.seek(self.s["off"])
            new = f.read().decode(errors="replace")
        # only whole lines
        cut = new.rfind("\n") + 1
        new = new[:cut]
        self.s["off"] += len(new.encode())
        return log, new

    def check_log(self, log, new):
        if re.search(r"\b(nan|inf)\b", new, re.I):
            self.alert("nan", "NaN or Inf in the solver log (divergence?)")
        if "FOAM FATAL" in new:
            self.alert("fatal", "FOAM FATAL in the solver log")
        chunks = re.split(r"\n(?=Time = )", new)
        last_dt = None
        for ch in chunks:
            if not ch.startswith("Time = "):
                continue
            self.s["steps"] += 1
            step = self.s["steps"]
            m = re.search(r"Courant Number mean: \S+ max: (\S+)", ch)
            co = float(m.group(1)) if m else None
            m = re.search(r"deltaT = (\S+)", ch)
            dt = float(m.group(1)) if m else None
            last_dt = dt if dt is not None else last_dt
            cont = [float(x) for x in re.findall(r"continuity errors : sum local = ([\d.eE+-]+)", ch)]
            res = {}
            for f, r in re.findall(r"Solving for (\w+), Initial residual = ([\d.eE+-]+)", ch):
                if f.startswith("pcorr") or f in ("epsilonm", "km"):   # mixture k-eps fields: degenerate with no gas (gas-off 2026-11-22: 21 alerts)
                    continue
                res[f] = min(res.get(f, 1e9), float(r))
            if step > GRACE:
                if co is not None and len(self.s["co"]) >= 10 and co > 3 * float(np.median(self.s["co"])):
                    self.alert("courant", f"max Courant {co:.2f} > 3x its running median {np.median(self.s['co']):.2f}")
                if cont and len(self.s["cont"]) >= 20 and max(cont) > 100 * float(np.median(self.s["cont"][-500:])):
                    self.alert("continuity", f"continuity error {max(cont):.2e} > 100x its recent level {np.median(self.s['cont'][-500:]):.2e}")
                for f, r in res.items():
                    n = self.s["res_hi"].get(f, 0) + 1 if r > 0.1 else 0
                    self.s["res_hi"][f] = n
                    if n >= 20:
                        self.alert("residual:" + f, f"{f} initial residual above 0.1 for {n} steps (now {r:.2g})")
            if co is not None:
                self.s["co"] = (self.s["co"] + [co])[-2000:]
            if dt is not None:
                self.s["dt"] = (self.s["dt"] + [dt])[-2000:]
            if cont:
                self.s["cont"] = (self.s["cont"] + [max(cont)])[-2000:]
        # time step: alert only if the latest step is below 1/3 of the running median at 5 consecutive checks
        # (user 2026-11-22: brief dips in the gas-off run gave 4 alerts); a check with no new steps keeps the count
        if last_dt is not None and self.s["steps"] > GRACE and len(self.s["dt"]) >= 10:
            med = float(np.median(self.s["dt"]))
            self.s["dt_low"] = self.s.get("dt_low", 0) + 1 if last_dt < med / 3 else 0
            if self.s["dt_low"] >= 5:
                self.alert("deltaT", f"time step {last_dt:.3g} s below 1/3 of its running median {med:.3g} s "
                                     f"for {self.s['dt_low']} consecutive checks")

    def check_torque(self):
        for fo in ("impellerLowerForces", "impellerUpperForces"):
            if not (self.case / "postProcessing" / fo).exists():
                continue
            t, mz = series(self.case, fo)
            if not len(t):
                continue
            last_t = self.s["tq_t"] if self.s["tq_t"] is not None else -1
            m = t > last_t
            if not m.any():
                continue
            hist = self.s["torque"].setdefault(fo, [])
            cur = float(mz[m].mean())
            if len(hist) >= 5 and self.s["steps"] > 10 * GRACE:   # 2026-11-22: restart transients (gas-off 04:15) gave false alerts
                ref = float(np.mean(hist[-5:]))
                if ref and abs(cur / ref - 1) > 0.5:
                    self.alert("torque:" + fo, f"{fo[:-6]} torque {cur:.3g} N m is outside ±50 % of its recent mean {ref:.3g}")
            hist.append(cur)
            self.s["torque"][fo] = hist[-50:]
        try:
            self.s["tq_t"] = float(max(series(self.case, fo)[0].max() for fo in ("impellerLowerForces", "impellerUpperForces")
                                       if (self.case / "postProcessing" / fo).exists()))
        except ValueError:
            pass

    def check_runlog(self):
        if not RUNLOG.exists():
            return
        with open(RUNLOG, "rb") as f:
            f.seek(self.s["runlog_off"])
            new = f.read().decode(errors="replace")
        self.s["runlog_off"] += len(new.encode())
        lines = [l for l in new.splitlines() if self.case.name in l and "ntfy sent" not in l]
        txt = "\n".join(lines)
        if "settle: criterion met" in txt:
            tl = re.findall(r"settle: t = ([\d.]+) s", txt)
            self.phase("settled", f"torque settled at t ≈ {tl[-1] if tl else '?'} s")
        m = re.search(r"settle: pimpleFoam rc (-?\d+); settled (\w+)", txt)
        if m and m.group(1) != "0":
            self.alert("solver_rc", f"solver exited with rc {m.group(1)} in the settle phase")
        elif m and m.group(2) != "True":
            self.phase("unsettled", "torque NOT settled by the 12 s cap; injecting the tracer anyway (results labelled)")
        m = re.search(r"inject: tracer slug set at t = ([\d.eE+-]+) s", txt)
        if m:
            self.phase("injected", f"tracer injected at t = {float(m.group(1)):.2f} s")
        if "inject: NOT started" in txt:
            self.alert("noinject", "tracer NOT injected (the settle phase ended with an error)")
        m = re.search(r"tracer: pimpleFoam rc (-?\d+)", txt)
        if m and m.group(1) != "0":
            self.alert("solver_rc", f"solver exited with rc {m.group(1)} in the tracer phase")

    def results(self):
        aj, cj = self.case / "ami.json", self.case / "checks.json"
        try:
            if aj.exists():
                r = json.loads(aj.read_text())
                th = lambda k: (f"{r[k]['theta95_volume_CoV']:.2f}" if k in r and r[k]["theta95_volume_CoV"] == r[k]["theta95_volume_CoV"] else "n/a")  # noqa: E731
                lab = "" if r.get("torque_settled", True) else " [torque not settled]"
                return f"finished{lab}: N_p total {r['Np_total']:.3f}; θ95 volume {th('C07')} / {th('C09')} s (Sc_t 0.7/0.9)"
            if cj.exists():
                r = json.loads(cj.read_text())
                return f"finished: N_p total {r['Np_total']:.3f}, P_eps/P_shaft {r['P_ratio']:.2f}, checks {r['status']}"
        except Exception:  # noqa: BLE001
            pass
        tl = None
        lp = Path(self.s["log"]) if self.s.get("log") else None
        if lp and lp.exists():
            with open(lp, "rb") as fh:
                fh.seek(max(0, lp.stat().st_size - 200000))
                ts = re.findall(r"^Time = (\S+)", fh.read().decode(errors="replace"), re.M)
            tl = ts[-1] if ts else None
        return f"finished at t = {float(tl):.4g} s; no results file (expected for this case)" if tl else \
            "finished; no results file (expected for this case)"

    def step(self):
        log, new = self.read_log()
        if log is not None:
            held = bool(holders(log))
            if held:
                self.phase("started", f"run started ({log.name[4:]})")    # once per run (state file)
            self.check_log(log, new)
            tail = log.read_text(errors="replace")[-3000:]
            ended = bool(re.search(r"^End\s*$", tail, re.M))
            if self.s["was_held"] and not held and not ended and "FOAM FATAL" not in tail:
                self.alert("died", f"the solver died ({log.name}: no longer written, did not end with 'End')")
            if held and time.time() - log.stat().st_mtime > 15 * 60 and not (self.case / ".paused").exists():   # v3: E jobs paused on purpose
                self.alert("stale", f"{log.name} not updated for {int((time.time() - log.stat().st_mtime) / 60)} min")
            self.s["was_held"] = held
            self.s["ended_checks"] = self.s["ended_checks"] + 1 if (ended and not held) else 0
        self.check_torque()
        self.check_runlog()
        free = shutil.disk_usage(ST).free / 1024**3
        if free < 10:
            self.alert("disk", f"free disk {free:.1f} GB (< 10 GB)")
        # exit?
        done = False
        if self.driver_pid:
            done = not pid_alive(self.driver_pid)
        else:
            done = self.s["ended_checks"] >= 2
        if done:
            time.sleep(0 if DRY else 10)
            self.check_runlog()
            self.phase("finished", self.results())
        self.save()
        return done


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--driver-pid", help="pid file of the driver; the watcher ends when that process ends")
    ap.add_argument("--interval", type=float, default=120)
    ap.add_argument("--dry", action="store_true", help="print alerts instead of sending")
    ap.add_argument("--once", action="store_true", help="one check, then exit")
    a = ap.parse_args()
    global DRY
    DRY = a.dry
    case = Path(a.case).resolve()
    lock = open(case / ".watch.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit(f"another watcher is already running on {case.name} (.watch.lock)")
    w = Watch(case, a.driver_pid)
    while True:
        try:
            done = w.step()
        except Exception as e:  # noqa: BLE001
            w.alert("watcher", f"watcher error: {type(e).__name__}: {str(e)[:80]}")
            done = False
        if done or a.once:
            return
        time.sleep(a.interval)


if __name__ == "__main__":
    main()
