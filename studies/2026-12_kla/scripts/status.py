#!/usr/bin/env python3
"""status.py: where the batch is, at a glance. Prints logs/status.json (the snapshot, with its age), the per-case table of
the current batch, and the last N events (logs/events.jsonl). Usage: python3 status.py [-n 15]"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from notify import events, get_status  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("-n", type=int, default=15)
a = ap.parse_args()
s = get_status()
if not s:
    print("no status yet (logs/status.json)")
else:
    print(f"{s.get('batch', '?')}: {s.get('state', '?').upper()}  done {s.get('done')}/{s.get('total')}, failed {s.get('failed', 0)}; "
          f"updated {s.get('updated')} ({s['seconds_since_update'] / 60:.0f} min ago; silence normal up to "
          f"{s.get('expected_silence_s', 0) / 60:.0f} min)")
    print(f"  running: {', '.join(s.get('running') or []) or '-'}")
    print(f"  next:    {s.get('next') or '-'}")
    print(f"  ETA:     {s.get('eta', '?')}")
    for row in s.get("cases", []):
        print(f"    {row}")
print(f"\nlast {a.n} events:")
for e in reversed(events(a.n)):
    print(f"  {e['time']}  {e['priority']:7s} {'' if e['pushed'] else '(not pushed) '}{e['title']}: {e['message'].splitlines()[0] if e['message'] else ''}")
