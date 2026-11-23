#!/bin/bash
# Overnight driver from 2026-11-21 00:4x (user: sweep may run until 10:00). Takes over from run_sweep2.sh after the
# first batch (its sweep_blades.py process keeps running). Stop rules: the projection says the 36 cases won't finish by
# 09:30, >= 2 failures in a batch, or a systematic error. Then the post-sweep chain (GEOMETRY_SWEEP.md 3.3 / 3.4):
# sweep report -> candidate selection -> candidates at 250 mL / 441 rpm (+ mixing time) -> if time remains 117.5 mL.
# Nothing new starts after 09:30; a step that can't finish by 10:00 is skipped and noted. Rung 3f stays paused; no
# gas-off control.
ROOT=$(cd "$(dirname "$0")/../../.." && pwd); cd "$ROOT" || exit 1
ST=studies/2026-11_geometry_sweep
echo $$ > $ST/logs/night_sweep.pid
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a $ST/logs/run_log.md; }
note() { echo "- $(date '+%Y-%m-%d %H:%M') $*" >> $ST/logs/overnight_steps.md; }
epoch() { date -j -f '%Y-%m-%d %H:%M:%S' "$1" +%s; }
DEAD_START=$(epoch "2026-11-21 09:30:00"); DEAD_END=$(epoch "2026-11-21 10:00:00")
B1PID=${1:-44093}
say "driver run_sweep3.sh took over (new limits: sweep projection must end by 09:30; all work by 10:00)"
while kill -0 $B1PID 2>/dev/null; do sleep 20; done
T0=$(epoch "$(grep 'sweep: start 4 cases' $ST/logs/run_log.md | tail -1 | cut -c1-19)")
T1=$(date +%s)
NF=$(python3 -c "
import csv
print(sum(1 for x in csv.DictReader(open('$ST/results/blade_sweep.csv')) if x['checks_status'].startswith('FAILED')))" 2>/dev/null || echo 4)
SYS=$(grep -c 'STOPPED: systematic' $ST/logs/sweep_batch1.out)
DT=$((T1-T0)); END=$((T1+8*DT))
say "sweep first batch (4 cases, B2 alongside): $((DT/60)) min wall; projected end of all 36 cases $(date -r $END '+%H:%M') (limit 09:30); failed in batch: $NF; systematic: $SYS"
echo "- $(date '+%Y-%m-%d %H:%M') first batch: $((DT/60)) min for 4 cases (B2 alongside); projected end of 36 cases $(date -r $END '+%H:%M'); failures $NF" >> $ST/logs/sweep_timing.md
if [ "$SYS" != "0" ] || [ "$NF" -ge 2 ] || [ $END -gt $DEAD_START ]; then
    say "sweep STOPPED after the first batch (projection after 09:30, >= 2 failures, or systematic): waiting for the user"
    rm -f $ST/logs/night_sweep.pid; exit 0
fi
say "sweep: continuing with the remaining 32 cases"
python3 $ST/scripts/sweep_blades.py --jobs 4 --skip 4 --r-out 0.008 --deadline 09:30 > $ST/logs/sweep_rest.out 2>&1; RC=$?
say "sweep: remaining cases finished (driver rc $RC)"
[ "$RC" = "3" ] && { say "sweep stopped on a systematic error: no post-sweep chain; waiting for the user"; rm -f $ST/logs/night_sweep.pid; exit 0; }
# ---- post-sweep chain ----
if [ -x $ST/scripts/post_sweep_chain.sh ]; then
    bash $ST/scripts/post_sweep_chain.sh
else
    say "post-sweep chain script missing: stopping after the sweep"; note "post-sweep chain not run (script missing)"
fi
rm -f $ST/logs/night_sweep.pid
