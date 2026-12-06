#!/bin/bash
# Item 3 of the plan of 2026-12-03 (injection-position test), started on the user's word of 2026-12-04 12:30: after the
# 17/47 mm state check. COPY of the 24/54 mm AMI case (the original is not changed) keeping only its settled flow at
# t = 16.5865 s (the surface injection's start), same slug 2 mm below the lower impeller's lowest blade point (z 18.873 mm)
# at r 8 mm, azimuth 225 deg; same probes, Sc_t 0.7 / 0.9, 2 s hold, at least 6 s, cap 12 s. 4 ranks; watcher; phone alerts.
ST=$(cd "$(dirname "$0")/.." && pwd)
SRC=$ST/cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI
C=$ST/cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI_injLow
LOG=$ST/logs/run_log.md
TS=16.586547950014459
echo $$ > "$ST/logs/chain_inject_20261204.pid"
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  injection test: $*" >> "$LOG"; }
note() { say "$*"; "$ST/scripts/notify.sh" "CFD injection test: $*" > /dev/null; }
status() { python3 - "$ST/STATUS.md" "$(date '+%Y-%m-%d %H:%M')" "$*" <<'EOF'
import sys
p, t, msg = sys.argv[1:]
s = open(p).read()
m = "<!-- plan 2026-12-03 chain notes -->"
s = s.replace(m, m + f"\n- {t} {msg}", 1) if m in s else s
open(p, "w").write(s)
EOF
}

# wait for the state check (serial jobs) so the 4-rank run does not share the cores
P=$(cat "$ST/logs/state_check_20261204.pid" 2>/dev/null)
say "waiting for the state check (pid $P)"
while [ -n "$P" ] && kill -0 "$P" 2>/dev/null; do sleep 60; done
while pgrep -x simpleFoam > /dev/null || pgrep -x pimpleFoam > /dev/null; do sleep 60; done

# copy: everything except other time folders, old tracer monitors, logs and results
if [ ! -d "$C" ]; then
    python3 - "$SRC" "$C" "$TS" <<'EOF'
import re, shutil, sys
from pathlib import Path
src, dst, ts = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
def ign(d, names):
    d = Path(d)
    out = []
    for n in names:
        num = re.fullmatch(r"[0-9.eE+-]+", n) is not None
        if d.name.startswith("processor") and num and n != ts:
            out.append(n)
        elif d == src and (num or n.startswith("log.") or n.endswith(".out") or n.endswith(".json") and n != "case.json"
                           or n in ("postProcessing.test", "case.foam")):
            out.append(n)
        elif d == src / "postProcessing" and n in ("tracerProbes", "tracerVolume"):
            out.append(n)
    return out
shutil.copytree(src, dst, ignore=ign)
(dst / "case.foam").touch()
EOF
    say "copied $SRC -> $C (settled flow at t = $TS only)"
fi
cd "$ST" || exit 1
nohup caffeinate -dimsu python3 -u scripts/ami_v2.py inject "$C" --tracer-cap 12 --inj-origin -0.0056569 -0.0056569 0.016873 \
    > "$C/inject.out" 2>&1 &
echo $! > "$C/run.pid"
note "started (low injection at r 8 mm, z 16.87 mm; 4 ranks; ends when mixed + 2 s hold, 6-12 s of flow = ~3.3-6.5 h)"
status "item 3 started (your word, 12:30): injection-position test, cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI_injLow, 6-12 s of AMI (~3.3-6.5 h)."
sleep 90
nohup python3 -u scripts/watch_run.py "$C" --driver-pid "$C/run.pid" > "$C/watch.out" 2>&1 &
say "watcher started (pid $!)"
sleep 510
read -r RATE FIN <<< "$(python3 - "$C/log.pimpleFoam" <<'EOF'
import re, sys, time
t = open(sys.argv[1], errors="replace").read()
ts = [float(x) for x in re.findall(r"^Time = (\S+)", t, re.M)]
ex = [float(x) for x in re.findall(r"ExecutionTime = (\S+) s", t)]
if len(ts) > 20 and len(ex) > 20:
    n = min(len(ts), len(ex)); k = n // 5
    rate = (ex[n - 1] - ex[k]) / (ts[n - 1] - ts[k])
    print(f"{rate:.0f} {int(time.time() + (16.5865 + 12 - ts[n - 1]) * rate)}")
else:
    print("nan 0")
EOF
)"
if [ "$RATE" = "nan" ]; then
    note "cost not measurable after 10 min (see $C/log.pimpleFoam); run continues, watcher on"
else
    note "cost $RATE s wall per simulated s (surface run 1,955); end at the 12 s cap ~$(date -r "$FIN" '+%H:%M'), earlier if mixed"
    status "item 3 cost $RATE s wall per simulated s; latest end (12 s cap) ~$(date -r "$FIN" '+%H:%M'), earlier if the mixing criterion is met."
fi
while kill -0 "$(cat "$C/run.pid")" 2>/dev/null; do sleep 60; done
python3 scripts/ami_v2.py analyse "$C" > "$C/analyse.out" 2>&1; say "analyse rc $?"
python3 scripts/inject_report_20261204.py > /dev/null 2>&1
V=$(python3 - "$C/ami.json" <<'EOF'
import json, math, sys
try:
    r = json.load(open(sys.argv[1]))
    g = lambda x: "not reached" if x is None or math.isnan(x) else f"{x:.2f} s"
    print(f"theta95 volume Sc_t 0.7 {g(r['C07']['theta95_volume_CoV'])}, 0.9 {g(r['C09']['theta95_volume_CoV'])} (surface 8.57 / 8.94 s)")
except Exception as e:
    print(f"analysis failed: {e}")
EOF
)
note "done: $V; results/injection_position_20261204.md"
status "item 3 finished: $V; results/injection_position_20261204.md."
rm -f "$ST/logs/chain_inject_20261204.pid"
