#!/usr/bin/env python3
"""watchdog.py: notices a batch driver that stopped reporting (it cannot report its own crash or hang).
Every 60 s reads logs/status.json (scripts/notify.py set_status). If state == "running" and
  * the driver pid (driver_pid) no longer exists                  -> one URGENT "Runner crashed" event, or
  * the snapshot is older than expected_silence_s                 -> one URGENT "Runner silent" event.
A newer snapshot (another 'updated') re-arms it. Exits when the state is no longer "running" for 10 min, or with --once.
Usage: nohup python3 watchdog.py &   (one per study; pid in logs/watchdog.pid)
"""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from notify import ST, get_status, notify  # noqa: E402


def alive(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, ValueError, TypeError):
        return False


def other_watchdog():
    """pid of another live watchdog.py (one per study, 2026-12-06: three copies sent triple 'Runner silent' alerts)."""
    import subprocess
    out = subprocess.run(["pgrep", "-f", "watchdog.py"], capture_output=True, text=True).stdout.split()
    return next((int(p) for p in out if int(p) != os.getpid()), None)


def main():
    o = other_watchdog()
    if o:
        print(f"another watchdog is running (pid {o}); exiting", flush=True)
        return
    (ST / "logs" / "watchdog.pid").write_text(str(os.getpid()))
    fired_for, idle_since = None, None
    while True:
        s = get_status()
        if s.get("state") == "running":
            idle_since = None
            key = s.get("updated")
            if fired_for != key:
                if s.get("driver_pid") and not alive(s["driver_pid"]):
                    notify(f"Runner crashed: {s.get('batch', '?')}", f"The driver (pid {s['driver_pid']}) is gone but the status still "
                           f"says running. Last update {s.get('updated')}; done {s.get('done')}/{s.get('total')}; was running: "
                           f"{', '.join(s.get('running') or []) or '-'}.", "urgent", "rotating_light")
                    fired_for = key
                elif s["seconds_since_update"] > s.get("expected_silence_s", 7200):
                    notify(f"Runner silent: {s.get('batch', '?')}", f"No status update for {s['seconds_since_update'] / 60:.0f} min "
                           f"(normal up to {s.get('expected_silence_s', 7200) / 60:.0f} min). Running: "
                           f"{', '.join(s.get('running') or []) or '-'}; done {s.get('done')}/{s.get('total')}.", "urgent", "zzz")
                    fired_for = key
        else:
            idle_since = idle_since or time.time()
            if time.time() - idle_since > 600:
                break
        if "--once" in sys.argv:
            break
        time.sleep(60)


if __name__ == "__main__":
    main()
