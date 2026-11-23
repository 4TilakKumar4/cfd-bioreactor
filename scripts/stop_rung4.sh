#!/bin/sh
# Stop a rung 4 run cleanly, then make the case restartable.
#   bash scripts/stop_rung4.sh                       gassed run, cases/rung4_ambrBlades2p
#   bash scripts/stop_rung4.sh cases/rung4c_gasOff   any other case (path from the repo root, or absolute)
# (paths are resolved from this file, so it works from anywhere)
#
# 1. sets `stopAt writeNow;` in system/controlDict (runTimeModifiable yes): the solver writes the current time,
#    ends, and Allrun reconstructs it;
# 2. waits until the run (run.pid = the caffeinate/Allrun process) has finished;
# 3. sets `stopAt endTime;` back, so a later `./Allrun` continues from the latest time.
ROOT=$(cd "$(dirname "$0")/.." && pwd)
CASE="${1:-cases/rung4_ambrBlades2p}"
case "$CASE" in /*) ;; *) CASE="$ROOT/$CASE" ;; esac
REL=${CASE#"$ROOT"/}
CTRL="$CASE/system/controlDict"

pid=$(cat "$CASE/run.pid" 2>/dev/null)
if [ -z "$pid" ] || ! ps -p "$pid" > /dev/null 2>&1; then
    echo "$REL is not running (run.pid: ${pid:-missing})."
else
    sed -i '' -E 's|^stopAt[[:space:]].*$|stopAt          writeNow;   // set by scripts/stop_rung4.sh|' "$CTRL"
    echo "stopAt writeNow set at $(date '+%H:%M:%S'); waiting for the solver to write and exit (pid $pid)..."
    while ps -p "$pid" > /dev/null 2>&1; do sleep 10; done
    echo "run finished at $(date '+%H:%M:%S'); latest time: $(ls -d "$CASE"/processor0/[0-9]* | sed 's|.*/||' | sort -g | tail -1) s"
fi
sed -i '' -E 's|^stopAt[[:space:]].*$|stopAt          endTime;|' "$CTRL"
grep -E '^(stopAt|endTime)' "$CTRL"
echo "restart:  cd $REL && nohup caffeinate -dimsu openfoam ./Allrun > run.out 2>&1 & echo \$! > run.pid"
