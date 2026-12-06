#!/bin/bash
# Limit 2026-12-04 22:00 (user, 12:40): if the injection-position run is still going at 21:55, stop it cleanly
# (stopAt writeNow: fields written, then the chain runs the analysis on what exists) and send a phone alert.
ST=$(cd "$(dirname "$0")/.." && pwd)
C=$ST/cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI_injLow
LIMIT=$(date -j -f '%Y-%m-%d %H:%M' "2026-12-04 21:55" +%s)
while [ "$(date +%s)" -lt "$LIMIT" ]; do
    [ -f "$ST/logs/chain_inject_20261204.pid" ] || exit 0          # chain finished: nothing to guard
    sleep 60
done
if [ -f "$C/run.pid" ] && kill -0 "$(cat "$C/run.pid")" 2>/dev/null; then
    (cd "$C" && openfoam -c "foamDictionary -entry stopAt -set writeNow system/controlDict" > /dev/null 2>&1)
    echo "$(date '+%Y-%m-%d %H:%M:%S')  injection test: 22:00 limit -> stopAt writeNow (run stopped before the mixing criterion / cap)" >> "$ST/logs/run_log.md"
    "$ST/scripts/notify.sh" "CFD injection test: stopped at the 22:00 limit (stopAt writeNow); analysis runs on what exists" > /dev/null
fi
