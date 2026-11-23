#!/bin/bash
# User 2026-11-21 22:40: "once the ami is done start the gas-off and run it to completion".
# Waits until the AMI driver (logs/ami.pid) has ended, whatever its outcome, then resumes cases/rung4c_gasOff
# (paused at t = 0.0505548 s, endTime 2.8 s; ~9.5 h at 12,100-12,900 s wall per simulated s) with the restart
# commands from its STATUS.md: Allrun under caffeinate, rung 4 watchdog, plus this study's phone watcher.
# When the run ends it writes the control report (scripts/post/rung4_torque_turb.py, light).
ST=$(cd "$(dirname "$0")/.." && pwd)
ROOT=$(cd "$ST/../.." && pwd)
CASE="$ROOT/cases/rung4c_gasOff"
LOG="$ST/logs/run_log.md"
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  rung4c_gasOff chain: $*" >> "$LOG"; }

say "waiting for the AMI driver (pid $(cat "$ST/logs/ami.pid")) to end"
while kill -0 "$(cat "$ST/logs/ami.pid")" 2>/dev/null; do sleep 60; done
sleep 30                                    # let the AMI analysis/watcher finish
if pgrep -x pimpleFoam > /dev/null || pgrep -f reactingTwoPhaseEulerFoam > /dev/null; then
    say "NOT started: a solver is still running"; "$ST/scripts/notify.sh" "CFD gas-off NOT started: a solver is still running"; exit 1
fi
say "AMI driver ended; starting the gas-off control"

cd "$CASE" || exit 1
nohup caffeinate -dimsu openfoam ./Allrun > run.out 2>&1 &
echo $! > run.pid
say "Allrun started (run.pid $(cat run.pid))"
sleep 120                                   # solver log exists before the watchers look
cd "$ROOT" && nohup python3 scripts/post/rung4_watchdog.py cases/rung4c_gasOff > /dev/null 2>&1 &
nohup python3 -u "$ST/scripts/watch_run.py" "$CASE" --driver-pid "$CASE/run.pid" > "$ST/logs/watch_gasOff.out" 2>&1 &
echo $! > "$ST/logs/watch_gasOff.pid"
say "watchers started (rung4_watchdog; watch_run pid $(cat "$ST/logs/watch_gasOff.pid"))"

while kill -0 "$(cat "$CASE/run.pid")" 2>/dev/null; do sleep 120; done
tl=$(ls -d "$CASE"/[0-9]* 2>/dev/null | xargs -n1 basename | sort -g | tail -1)
say "Allrun ended; latest reconstructed time $tl"
cd "$ROOT" && python3 scripts/post/rung4_torque_turb.py --control cases/rung4c_gasOff --md results/rung4c_control.md \
    > "$ST/logs/gasoff_report.out" 2>&1
say "control report rc $? (results/rung4c_control.md)"
say "chain finished"
