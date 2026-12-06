#!/usr/bin/env python3
"""Append an error to logs/error_log.md following its structure. Safe against simultaneous writers (parallel sweep
jobs, threads or separate processes): the whole read-modify-write runs under an exclusive fcntl.flock on
logs/.error_log.lock (plus a thread lock), and the new file is written to a temporary file and os.replace'd, so a
reader never sees a half-written log. The log path can be overridden with ERRLOG_PATH (used by the test).
Original description: append an error to logs/error_log.md following its structure (user rule, 2026-11-21): the row goes at the END of
the table in section (a) (never below sections (b) or (c)), and the case's row in the counters table (b) is added or
updated in the same write.

add_error(case, error, cause="(to diagnose)", fix="-", result="case marked FAILED, skipped",
          counts="pending: an error is not an attempt; counted when a fix is applied", status="open",
          counter_note=None, attempts=None)
Usage from the shell: python3 errlog.py CASE "ERROR TEXT" [--cause ...] [--fix ...] [--result ...] [--status ...]
"""
import argparse
import fcntl
import os
import re
import threading
from datetime import datetime
from pathlib import Path

LOG = Path(os.environ.get("ERRLOG_PATH", Path(__file__).resolve().parents[1] / "logs" / "error_log.md"))
_LOCK = threading.Lock()


def _cell(s):
    return str(s).replace("|", "/").replace("\n", " ")


def add_error(case, error, cause="(to diagnose)", fix="-", result="case marked FAILED, skipped",
              counts="pending: an error is not an attempt; counted when a fix is applied", status="open",
              counter_note=None, attempts=None, when=None):
    when = when or datetime.now().strftime("%Y-%m-%d %H:%M")
    row = "| " + " | ".join(_cell(x) for x in (case, when, error, cause, fix, result, counts, status)) + " |"
    lockfile = LOG.parent / f".{LOG.stem}.lock"
    with _LOCK, open(lockfile, "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)          # blocks until no other process holds it; released on close
        t = LOG.read_text()
        b = t.index("\n## (b)")
        a_part = t[:b].rstrip("\n")
        t = a_part + "\n" + row + "\n" + t[b:]
        # counters table: update the case's row, or add it at the end of the (b) table
        b = t.index("\n## (b)")
        c = t.index("\n## (c)")
        sec = t[b:c]
        note = counter_note or f"open error {when}: see (a)"
        pat = re.compile(r"^\| " + re.escape(case) + r" \| (\d+) \| (.*) \|$", re.M)
        m = pat.search(sec)
        if m:
            n = attempts if attempts is not None else int(m.group(1))
            sec = sec[:m.start()] + f"| {case} | {n} | {_cell(m.group(2))}; {_cell(note)} |" + sec[m.end():]
        else:
            n = attempts if attempts is not None else 0
            sec = sec.rstrip("\n") + f"\n| {case} | {n} | {_cell(note)} |\n\n"
        t = t[:b] + sec + t[c:]
        tmp = LOG.with_name(f".{LOG.name}.{os.getpid()}.{threading.get_ident()}.tmp")
        tmp.write_text(t)
        os.replace(tmp, LOG)                    # atomic on the same file system


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("error")
    ap.add_argument("--cause", default="(to diagnose)")
    ap.add_argument("--fix", default="-")
    ap.add_argument("--result", default="case marked FAILED, skipped")
    ap.add_argument("--status", default="open")
    a = ap.parse_args()
    add_error(a.case, a.error, a.cause, a.fix, a.result, status=a.status)


if __name__ == "__main__":
    main()
