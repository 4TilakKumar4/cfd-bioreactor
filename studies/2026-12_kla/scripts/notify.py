#!/usr/bin/env python3
"""notify.py: phone notifications and the study's status snapshot (studies/2026-12_kla, 2026-12-04).

Two kinds of message, both plain JSON dicts (design after the user's windfarm notify server, simplified: no local server,
the files below are the history and the snapshot, and they survive restarts):

1. EVENT (something happened): notify(title, message, priority, tags)
   * pushed to ntfy.sh/<topic> (topic: config/ntfy_topic or $NTFY_TOPIC): message = UTF-8 body; title, priority, tags as
     headers. Titles must be ASCII (HTTP header rule): other characters are replaced (alpha -> a, deg, ...), so put Greek
     letters and units in the message.
   * stored as one JSON line in logs/events.jsonl {time, title, message, priority, tags, pushed} and one line in
     logs/run_log.md.
   Priorities (ntfy 2..5) and how this study uses them:
     low      silent on the phone      "Case 3/12 done" (checks OK), "Case started", watcher phase changes
     default  normal                   "Batch started", warnings that need no action yet (Courant / residual / torque jumps)
     high     louder                   "Case FAILED", "Solver died", "Divergence", "Low disk space", "Batch finished"
     urgent   through Do Not Disturb   "Runner crashed", "Runner silent" (watchdog), "Run stale" (log not written)
   Tags = ntfy emoji shortcodes: white_check_mark, x, warning, rotating_light, hourglass, tada, floppy_disk, zzz.

2. STATUS (snapshot of where the batch is): set_status(**fields) replaces logs/status.json entirely (never merged, never
   pushed). Fields: state (running | finished | aborted | crashed), batch, total, done, failed, running (list), next,
   eta, expected_silence_s (how long silence is still normal), driver_pid, updated.
   scripts/watchdog.py reads it every 60 s and sends ONE urgent event when state == running and either the driver pid is
   gone ("Runner crashed") or the snapshot is older than expected_silence_s ("Runner silent"); a new snapshot re-arms it.
   scripts/status.py prints the snapshot, the progress table and the last events.

Old one-line calls (scripts/notify.sh "CFD ...: text") still work: the text becomes the message and a title / priority is
guessed from it (FAILED / FATAL / died / NaN -> high, stale / crashed -> urgent, done / OK -> low).

CLI: notify.py [-t TITLE] [-p low|default|high|urgent] [-g TAGS] MESSAGE
"""
import argparse
import json
import os
import re
import subprocess
import time
import unicodedata
from datetime import datetime
from pathlib import Path

ST = Path(__file__).resolve().parents[1]
EVENTS = ST / "logs" / "events.jsonl"
STATUS = ST / "logs" / "status.json"
RUNLOG = ST / "logs" / "run_log.md"
PRIO = {"low": 2, "default": 3, "high": 4, "urgent": 5}
STUDY_TAG = "kla"


def topic():
    t = os.environ.get("NTFY_TOPIC")
    if t:
        return t
    try:
        return (ST / "config" / "ntfy_topic").read_text().split()[0]
    except (OSError, IndexError):
        return None


def ascii_title(s):
    s = s.replace("α", "alpha").replace("θ", "theta").replace("°", " deg").replace("ε", "eps").replace("–", "-").replace("→", "->")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "replace").decode()
    return s[:120]


def guess(msg):
    """(title, priority, tags) for an old-style one-line message."""
    m = re.match(r"^CFD(?: v3)?\s*([^:]*):\s*(.*)$", msg, re.S)
    who, body = (m.group(1).strip(), m.group(2)) if m else ("", msg)
    low = body.lower()
    if re.search(r"crash", low):
        return f"Runner crashed {who}".strip(), "urgent", "rotating_light", body
    if re.search(r"not updated for|stale|silent", low):
        return f"Run silent: {who}".strip(": "), "urgent", "zzz", body
    if re.search(r"fatal|died|failed|nan or inf|\brc [1-9]|not injected", low):
        return f"FAILED: {who}".strip(": "), "high", "x", body
    if re.search(r"disk", low):
        return "Low disk space", "high", "floppy_disk", body
    if re.search(r"courant|residual|continuity|torque .* outside|time step", low):
        return f"Warning: {who}".strip(": "), "default", "warning", body
    if re.search(r"all done|batch finished", low):
        return f"Batch finished {who}".strip(), "high", "tada", body
    if re.search(r"\bdone\b|finished|settled|\bok\b", low):
        return f"Done: {who}".strip(": "), "low", "white_check_mark", body
    if re.search(r"start", low):
        return f"Started: {who}".strip(": "), "low", "hourglass", body
    return (who or "CFD"), "default", "", body


def notify(title, message="", priority="default", tags=""):
    priority = priority if priority in PRIO else "default"
    title = ascii_title(f"[{STUDY_TAG}] {title}")
    ev = dict(time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"), title=title, message=message, priority=priority, tags=tags,
              pushed=False)
    tp = topic()
    if tp:
        cmd = ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-m", "30", "-H", f"Title: {title}",
               "-H", f"Priority: {PRIO[priority]}"] + (["-H", f"Tags: {tags}"] if tags else []) + \
              ["--data-binary", message.encode("utf-8") or b" ", f"https://ntfy.sh/{tp}"]
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=45)
            ev["pushed"] = r.stdout.decode().strip() == "200"
        except (subprocess.SubprocessError, OSError):
            pass
    EVENTS.parent.mkdir(parents=True, exist_ok=True)
    with open(EVENTS, "a") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")
    with open(RUNLOG, "a") as f:
        f.write(f"{ev['time']}  ntfy {priority}{'' if ev['pushed'] else ' (NOT pushed)'}: {title} | {message.splitlines()[0] if message else ''}\n")
    return ev


def set_status(**fields):
    fields["updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    fields["updated_epoch"] = time.time()
    tmp = STATUS.with_suffix(".tmp")
    tmp.write_text(json.dumps(fields, indent=1, default=str))
    os.replace(tmp, STATUS)


def get_status():
    try:
        s = json.loads(STATUS.read_text())
        s["seconds_since_update"] = time.time() - s.get("updated_epoch", 0)
        return s
    except (OSError, ValueError):
        return {}


def events(n=None):
    try:
        L = [json.loads(x) for x in EVENTS.read_text().splitlines() if x.strip()]
    except OSError:
        return []
    return L[-n:] if n else L


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("message", nargs="?", default="")
    ap.add_argument("-t", "--title")
    ap.add_argument("-p", "--priority")
    ap.add_argument("-g", "--tags", default=None)
    a = ap.parse_args()
    if a.title is None:
        t, p, g, body = guess(a.message)
        ev = notify(t, body, a.priority or p, a.tags if a.tags is not None else g)
    else:
        ev = notify(a.title, a.message, a.priority or "default", a.tags or "")
    raise SystemExit(0 if ev["pushed"] else 1)


if __name__ == "__main__":
    main()
