#!/bin/bash
# User 2026-11-22 ~21:45: continue isolation test B (cases/rung4iB_gasOffKEpsilon) from 1.0 s to 2.8 s overnight with the
# watcher, then update results/twophase_isolation.md. Estimate ~5 h (B's measured cost ~9,900 s wall per simulated s).
ROOT=$(cd "$(dirname "$0")/.." && pwd)
ST=$ROOT/studies/2026-11_geometry_sweep
LOG=$ST/logs/run_log.md
C=$ROOT/cases/rung4iB_gasOffKEpsilon
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  isolation B extension chain: $*" >> "$LOG"; }

if pgrep -x pimpleFoam > /dev/null || pgrep -f reactingTwoPhaseEulerFoam > /dev/null; then
    say "NOT started: a solver is still running"; "$ST/scripts/notify.sh" "CFD isolation B extension NOT started: a solver is running"; exit 1
fi
cd "$C" || exit 1
sed -i '' -E 's|^endTime[[:space:]]+1\.0;.*$|endTime         2.8;            // RUNG 4iB: 0-1.0 s first, extended to 2.8 s (user 2026-11-22 evening)|' system/controlDict
grep -q "^endTime         2.8;" system/controlDict || { say "endTime not set to 2.8; stopping"; exit 1; }
# watcher: send started/finished again for this segment (log identity changes when Allrun renames the old log)
python3 - "$C/.watch_state.json" <<'PY'
import json, os, sys
p = sys.argv[1]; s = json.load(open(p)); s["phases"] = []
json.dump(s, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
PY
nohup caffeinate -dimsu openfoam ./Allrun > run.out 2>&1 &
echo $! > run.pid
say "Allrun started from t = 1.0 s to 2.8 s (run.pid $(cat run.pid))"
sleep 60
nohup python3 -u "$ST/scripts/watch_run.py" "$C" --driver-pid "$C/run.pid" > "$C/watch.out" 2>&1 &
say "watcher started (pid $!)"
sleep 540
python3 - "$C/log.reactingTwoPhaseEulerFoam" <<'PY' >> "$LOG"
import re, sys, time
t = open(sys.argv[1], errors="replace").read()
ts = [float(x) for x in re.findall(r"^Time = (\S+)", t, re.M)]
ex = [float(x) for x in re.findall(r"ExecutionTime = (\S+) s", t)]
if len(ts) > 20 and len(ex) > 20:
    k = len(ex) // 5
    rate = (ex[-1] - ex[k]) / (ts[-1] - ts[k])
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  isolation B extension chain: cost {rate:.0f} s wall per simulated s; "
          f"t = {ts[-1]:.4f} s; about {(2.8 - ts[-1]) * rate / 3600:.1f} h to go")
PY
while kill -0 "$(cat run.pid)" 2>/dev/null; do sleep 60; done
say "Allrun ended; latest time $(ls -d processor0/[0-9]* | xargs -n1 basename | sort -g | tail -1)"
openfoam -c "reconstructPar -fields '(U.water nut.water k.water)' -newTimes > log.reconstructPar.flowmon2 2>&1"
say "reconstruct for flowmon rc $?"
cd "$ROOT" && python3 scripts/post/flowmon.py cases/rung4iB_gasOffKEpsilon --name rung4iB_gasOffKEpsilon \
    --md results/figures/flowmon/rung4iB_gasOffKEpsilon.md > /dev/null 2>&1; say "flowmon rc $?"
python3 scripts/post/twophase_isolation.py >> "$LOG" 2>&1; say "report rc $?"
"$ST/scripts/notify.sh" "CFD isolation B to 2.8 s done; results/twophase_isolation.md updated"
say "chain finished"
