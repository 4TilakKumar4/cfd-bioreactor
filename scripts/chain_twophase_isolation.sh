#!/bin/bash
# User 2026-11-22: after the AMI tracer rerun has finished and been analysed, run the two isolation tests (serial, 4 ranks
# each, watcher on), then write results/twophase_isolation.md:
#   A cases/rung4iA_singlePhaseGasOffNumerics  to 2.8 s  (estimate ~25-40 min)
#   B cases/rung4iB_gasOffKEpsilon             to 1.0 s  (estimate ~3 h at the control's measured ~10,300 s per simulated s)
# B stops at 1.0 s; continuing to 2.8 s waits for the user.
ROOT=$(cd "$(dirname "$0")/.." && pwd)
ST=$ROOT/studies/2026-11_geometry_sweep
LOG=$ST/logs/run_log.md
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  twophase isolation chain: $*" >> "$LOG"; }

APID=$(cat "$ST/logs/chain_ami_tracer.pid")
say "waiting for the AMI tracer-rerun chain (pid $APID) to end"
while kill -0 "$APID" 2>/dev/null; do sleep 60; done
sleep 30
if pgrep -x pimpleFoam > /dev/null || pgrep -f reactingTwoPhaseEulerFoam > /dev/null; then
    say "NOT started: a solver is still running"; "$ST/scripts/notify.sh" "CFD isolation tests NOT started: a solver is still running"; exit 1
fi

run_case() {   # $1 case folder name, $2 solver log name
    local C=$ROOT/cases/$1
    cd "$C" || return 1
    nohup caffeinate -dimsu openfoam ./Allrun > run.out 2>&1 &
    echo $! > run.pid
    say "$1: Allrun started (run.pid $(cat run.pid))"
    sleep 60
    nohup python3 -u "$ST/scripts/watch_run.py" "$C" --driver-pid "$C/run.pid" > "$C/watch.out" 2>&1 &
    say "$1: watcher started (pid $!)"
    sleep 540                                             # cost after ~10 min
    if [ -f "$C/$2" ]; then
        python3 - "$C/$2" "$3" <<'EOF' >> "$LOG"
import re, sys, time
t = open(sys.argv[1], errors="replace").read()
ts = [float(x) for x in re.findall(r"^Time = (\S+)", t, re.M)]
ex = [float(x) for x in re.findall(r"ExecutionTime = (\S+) s", t)]
if len(ts) > 20 and len(ex) > 20:
    k = len(ex) // 5
    rate = (ex[-1] - ex[k]) / (ts[-1] - ts[k])
    rem = (float(sys.argv[2]) - ts[-1]) * rate / 3600
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  twophase isolation chain: {sys.argv[1].split('/')[-2]}: cost {rate:.0f} s wall per simulated s; "
          f"t = {ts[-1]:.4f} s; about {rem:.1f} h to go")
EOF
    fi
    while kill -0 "$(cat "$C/run.pid")" 2>/dev/null; do sleep 60; done
    say "$1: Allrun ended; latest time $(ls -d "$C"/[0-9]* | xargs -n1 basename | sort -g | tail -1)"
}

run_case rung4iA_singlePhaseGasOffNumerics log.pimpleFoam 2.8
cd "$ROOT" && python3 scripts/post/flowmon.py cases/rung4iA_singlePhaseGasOffNumerics --name rung4iA_singlePhaseGasOffNumerics \
    --md results/figures/flowmon/rung4iA_singlePhaseGasOffNumerics.md > /dev/null 2>&1; say "A: flowmon rc $?"
python3 scripts/post/twophase_isolation.py >> "$LOG" 2>&1; say "report after A rc $?"

run_case rung4iB_gasOffKEpsilon log.reactingTwoPhaseEulerFoam 1.0
cd "$ROOT/cases/rung4iB_gasOffKEpsilon" && openfoam -c "reconstructPar -fields '(U.water nut.water k.water)' -newTimes > log.reconstructPar.flowmon 2>&1"
say "B: reconstruct for flowmon rc $?"
cd "$ROOT" && python3 scripts/post/flowmon.py cases/rung4iB_gasOffKEpsilon --name rung4iB_gasOffKEpsilon \
    --md results/figures/flowmon/rung4iB_gasOffKEpsilon.md > /dev/null 2>&1; say "B: flowmon rc $?"
python3 scripts/post/twophase_isolation.py >> "$LOG" 2>&1; say "report after B rc $?"
"$ST/scripts/notify.sh" "CFD isolation tests A and B done; results/twophase_isolation.md written"
say "chain finished"
