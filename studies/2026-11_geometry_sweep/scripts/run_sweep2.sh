#!/bin/bash
# Restart after the clearance fix (user 2026-11-21: tube lowered 0.25 mm, tube surface level 2): B2 rerun alongside
# the first sweep batch; first batch timed; STOP if projected > 6 h, >= 2 of 4 fail, or systematic; else the rest.
# Tube baseline from results/sweep_baseline_rule.md: B2 hardware, outlet r = 8 mm. Rung 3f paused; no gas-off control.
ROOT=$(cd "$(dirname "$0")/../../.." && pwd); cd "$ROOT" || exit 1
ST=studies/2026-11_geometry_sweep
echo $$ > $ST/logs/night_sweep.pid
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a $ST/logs/run_log.md; }
(
  d=$ST/cases/bridge/B2
  say "B2 (clearance 1.25 mm): mesh"
  python3 $ST/scripts/mesh_v2.py $d > $d/mesh_v2.out 2>&1 || { say "B2: meshing failed"; exit 1; }
  python3 $ST/scripts/mesh_quality_v2.py $d --id B2 > $d/mesh_quality.out 2>&1
  say "B2: mesh $(grep '^flag ' $d/mesh_quality.out | awk '{print $2}') $(grep -E '^clr_tube_zone_mm' $d/mesh_quality.out | awk '{print "tube-zone", $2, "mm"}')"
  grep -q '^flag *FAIL' $d/mesh_quality.out && exit 1
  ( cd $d && openfoam ./Allrun > run.out 2>&1 )
  python3 $ST/scripts/mesh_quality_v2.py $d --id B2 --yplus > $d/mesh_quality.out 2>&1
  python3 $ST/scripts/check_case_v2.py $d --id B2 > $d/checks.out 2>&1
  say "B2: done, checks $(grep '^status' $d/checks.out | awk '{print $2}'), N_p total $(grep '^Np_total' $d/checks.out | awk '{print $2}')"
) &
PB2=$!
T0=$(date +%s)
python3 $ST/scripts/sweep_blades.py --jobs 4 --first 4 --r-out 0.008 > $ST/logs/sweep_batch1.out 2>&1; RC=$?
T1=$(date +%s)
NF=$(python3 -c "
import csv
r=list(csv.DictReader(open('$ST/results/blade_sweep.csv')))
print(sum(1 for x in r if x['checks_status'].startswith('FAILED')))" 2>/dev/null || echo 4)
PROJ=$(python3 -c "print(f'{($T1-$T0)*9/3600:.2f}')")
say "sweep first batch (4 cases, with B2 alongside): $(( (T1-T0)/60 )) min wall; projected total for 36 cases ${PROJ} h; failed in batch: $NF; driver rc $RC"
echo "- $(date '+%Y-%m-%d %H:%M') first batch (after the clearance fix, B2 running alongside): $(( (T1-T0)/60 )) min for 4 cases; projected 36 cases: ${PROJ} h; failures: $NF" >> $ST/logs/sweep_timing.md
if [ "$RC" = "3" ] || [ "$NF" -ge 2 ] || python3 -c "import sys; sys.exit(0 if $PROJ > 6 else 1)"; then
    say "sweep STOPPED after the first batch (projection > 6 h, >= 2 failures, or systematic): waiting for the user"
    wait $PB2; rm -f $ST/logs/night_sweep.pid; exit 0
fi
say "sweep: continuing with the remaining 32 cases"
python3 $ST/scripts/sweep_blades.py --jobs 4 --skip 4 --r-out 0.008 > $ST/logs/sweep_rest.out 2>&1; RC=$?
say "sweep: all cases finished (driver rc $RC)"
wait $PB2
rm -f $ST/logs/night_sweep.pid
