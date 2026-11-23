#!/bin/bash
# Prerequisite for the geometry sweep (study rule): the two sparge-plate controls of the stopped overnight queue,
# one after the other, serial. Existing project cases, run unchanged: cases/rung2s_noPlate, cases/rung3e_plate.
ROOT=$(cd "$(dirname "$0")/../../.." && pwd); cd "$ROOT" || exit 1
ST=studies/2026-11_geometry_sweep
echo $$ > $ST/logs/plate_controls.pid
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a cases/night_rung3.log >> $ST/logs/run_log.md; }
for C in rung2s_noPlate rung3e_plate; do
    say "$C: start (steady, serial; prerequisite of studies/2026-11_geometry_sweep)"
    echo "- $(date '+%Y-%m-%d %H:%M') run started (prerequisite of the geometry sweep, $ST/scripts/run_plate_controls.sh)" >> cases/$C/STATUS.md
    ( cd cases/$C && openfoam ./Allrun ) > cases/$C/run.out 2>&1
    tl=$(grep '^Time =' cases/$C/log.simpleFoam | tail -1)
    if tail -5 cases/$C/log.simpleFoam | grep -q '^End'; then say "$C: finished ($tl)"; echo "- $(date '+%Y-%m-%d %H:%M') run finished ($tl)" >> cases/$C/STATUS.md
    else say "$C: solver did NOT end normally ($tl)"; echo "- $(date '+%Y-%m-%d %H:%M') solver did not end normally ($tl)" >> cases/$C/STATUS.md; fi
done
python3 scripts/post/controls_20261120.py > cases/controls_20261120.log 2>&1 && say "controls_20261120.py -> results/controls_20261120.md" || say "controls_20261120.py FAILED (cases/controls_20261120.log)"
say "sparge-plate controls finished"
rm -f $ST/logs/plate_controls.pid
