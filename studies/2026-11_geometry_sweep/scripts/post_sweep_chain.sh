#!/bin/bash
# Post-sweep chain (user 2026-11-21): sweep report -> candidates at 250 mL / 441 rpm (steady + mixing time, in
# parallel) -> if time remains 117.5 mL single-impeller N_p -> final report, ladder rows, STATUS. Nothing new starts
# after 09:30; a step whose estimated duration would end after 10:00 is skipped and noted (logs/overnight_steps.md).
ROOT=$(cd "$(dirname "$0")/../../.." && pwd); cd "$ROOT" || exit 1
ST=studies/2026-11_geometry_sweep
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a $ST/logs/run_log.md; }
note() { echo "- $(date '+%Y-%m-%d %H:%M') $*" >> $ST/logs/overnight_steps.md; }
epoch() { date -j -f '%Y-%m-%d %H:%M:%S' "$1" +%s; }
DEAD_START=$(epoch "2026-11-21 09:30:00"); DEAD_END=$(epoch "2026-11-21 10:00:00")
can_start() {   # $1 = step name, $2 = estimated minutes
    local now=$(date +%s)
    if [ $now -gt $DEAD_START ]; then say "$1: SKIPPED (after 09:30)"; note "$1 skipped: it would have started after 09:30"; return 1; fi
    if [ $((now + $2*60)) -gt $DEAD_END ]; then say "$1: SKIPPED (estimated $2 min would end after 10:00)"; note "$1 skipped: estimated $2 min, would end after 10:00"; return 1; fi
    return 0
}
note "sweep finished; post-sweep chain started"
if can_start "sweep report" 20; then
    python3 $ST/scripts/sweep_report.py > $ST/logs/sweep_report.out 2>&1 && { say "sweep report written (results/geometry_sweep_sweep_part.md, mesh_quality_report.md, candidates.json)"; note "sweep report and mesh-quality report written"; } \
        || { say "sweep_report.py FAILED (logs/sweep_report.out)"; note "sweep report FAILED (logs/sweep_report.out)"; }
fi
python3 $ST/scripts/final_report.py > /dev/null 2>&1
# candidates at 250 mL / 441 rpm: mesh ~5 + solve ~35 + tracer ~40 min, in parallel
if [ -f $ST/results/candidates.json ] && can_start "candidates 250 mL / 441 rpm (steady + mixing time)" 90; then
    note "candidates at 250 mL / 441 rpm started: $(python3 -c "import json;print(', '.join(c['id'] for c in json.load(open('$ST/results/candidates.json'))['candidates']))")"
    CANDS=()
    while read -r line; do CANDS+=("$line"); done < <(python3 -c "
import json
for c in json.load(open('$ST/results/candidates.json'))['candidates']:
    print(c['id'], c['theta'], c['t'], c['w'])")
    for line in "${CANDS[@]}"; do
        set -- $line
        bash $ST/scripts/run_candidate.sh 250 $1 $2 $3 $4 &
    done
    wait
    note "candidates at 250 mL / 441 rpm finished"
fi
python3 $ST/scripts/final_report.py > /dev/null 2>&1
# 117.5 mL single impeller: mesh ~3 + solve ~25 min
if [ -f $ST/results/candidates.json ] && can_start "candidates 117.5 mL / 441 rpm (single impeller)" 40; then
    note "candidates at 117.5 mL started"
    CANDS=()
    while read -r line; do CANDS+=("$line"); done < <(python3 -c "
import json
for c in json.load(open('$ST/results/candidates.json'))['candidates']:
    print(c['id'], c['theta'], c['t'], c['w'])")
    for line in "${CANDS[@]}"; do
        set -- $line
        bash $ST/scripts/run_candidate.sh 117 $1 $2 $3 $4 &
    done
    wait
    note "candidates at 117.5 mL finished"
fi
python3 $ST/scripts/final_report.py > $ST/logs/final_report.out 2>&1 && say "results/geometry_sweep_report.md written"
python3 $ST/scripts/finish_status.py > $ST/logs/finish_status.out 2>&1 && say "STATUS.md and ladder rows updated"
say "post-sweep chain done"
