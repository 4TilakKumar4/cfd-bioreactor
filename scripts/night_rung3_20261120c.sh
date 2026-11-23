#!/bin/bash
# 2026-11-20, part c: after part b (scripts/night_rung3_20261120b.sh: rung 3t to 6 s, rung 3f 6 -> 16 s) has ended.
# One run at a time, nothing else alongside.
#   1. cases/rung2s_noPlate   rung 2 without the sparge plate (steady, ~7 min serial)
#   2. cases/rung3e_plate     rung 3e with the sparge plate restored, non-rotating (steady, ~20 min serial)
#      -> scripts/post/controls_20261120.py -> results/controls_20261120.md
#   3. cases/rung4c_gasOff    resume the gas-off control 0.0506 -> 2.8 s (4 ranks; ~9.3 h at 12,100 s wall per
#                             simulated s), purgeWrite 0, writes every 0.1 s, flow-pattern monitors, force object with
#                             explicit snGrad (identical numbers), watchdog as before; then reconstructPar -newTimes.
# Start (from the repo root): nohup caffeinate -dimsu bash scripts/night_rung3_20261120c.sh > cases/night_rung3c.out 2>&1 &
# Stop: kill $(cat cases/night_rung3c.pid), then bash scripts/stop_rung4.sh cases/<running case>.
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT" || exit 1
echo $$ > cases/night_rung3c.pid
LOG=cases/night_rung3.log
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a "$LOG"; }
note() { echo "- $(date '+%Y-%m-%d %H:%M') $2" >> "cases/$1/STATUS.md"; }
solver_run() { ( cd "cases/$1" && exec openfoam -c "$2" ) > "cases/$1/run.out" 2>&1 & echo $! > "cases/$1/run.pid"; }
wait_pid() { while kill -0 "$1" 2>/dev/null; do sleep 30; done; }

# wait for part b (it removes cases/night_rung3.pid at its end)
while [ -f cases/night_rung3.pid ] && kill -0 "$(cat cases/night_rung3.pid)" 2>/dev/null; do sleep 60; done
say "part c start (driver scripts/night_rung3_20261120c.sh): controls rung2s_noPlate, rung3e_plate; then rung4c_gasOff to 2.8 s"

for C in rung2s_noPlate rung3e_plate; do
    say "$C: start (steady, serial)"; note $C "run started (driver scripts/night_rung3_20261120c.sh)"
    solver_run $C './Allrun'
    wait_pid "$(cat cases/$C/run.pid)"
    tl=$(grep '^Time =' cases/$C/log.simpleFoam | tail -1)
    if tail -5 cases/$C/log.simpleFoam | grep -q '^End'; then say "$C: finished ($tl)"; note $C "run finished ($tl)"
    else say "$C: solver did NOT end normally ($tl)"; note $C "solver did not end normally ($tl)"; fi
done
python3 scripts/post/controls_20261120.py > cases/controls_20261120.log 2>&1 && say "controls_20261120.py -> results/controls_20261120.md" \
    || say "controls_20261120.py FAILED (see cases/controls_20261120.log)"

C=rung4c_gasOff
say "$C: resume from 0.0506 s to 2.8 s (4 ranks; ~9.3 h expected)"
note $C "resumed 0.0506 -> 2.8 s (purgeWrite 0, writes 0.1 s, flow-pattern monitors, force object with explicit snGrad), driver scripts/night_rung3_20261120c.sh"
solver_run $C './Allrun'
sleep 60
nohup python3 scripts/post/rung4_watchdog.py cases/$C > /dev/null 2>&1 &
say "$C: watchdog started (pid $!)"
wait_pid "$(cat cases/$C/run.pid)"
tl=$(grep '^Time =' cases/$C/log.reactingTwoPhaseEulerFoam | tail -1)
if tail -5 cases/$C/log.reactingTwoPhaseEulerFoam | grep -q '^End'; then say "$C: solver ended ($tl)"; note $C "solver ended ($tl)"
else say "$C: solver did NOT end normally ($tl)"; note $C "solver did not end normally ($tl)"; fi
( cd cases/$C && openfoam -c 'reconstructPar -newTimes > log.reconstructPar.newTimes 2>&1' ); say "$C: reconstructPar -newTimes done"
say "night end (part c)"
rm -f cases/night_rung3c.pid
