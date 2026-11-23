#!/bin/bash
# Bridge runs B1 and B2 (GEOMETRY_SWEEP.md 3.1), as two serial jobs side by side, after the sparge-plate controls.
# B2's mesh is checked first; a FAIL stops B2 (logged). After both: y+, checks, bridge report; then STOP for the user.
ROOT=$(cd "$(dirname "$0")/../../.." && pwd); cd "$ROOT" || exit 1
ST=studies/2026-11_geometry_sweep
echo $$ > $ST/logs/bridge.pid
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a $ST/logs/run_log.md; }
while [ -f $ST/logs/plate_controls.pid ] && kill -0 "$(cat $ST/logs/plate_controls.pid)" 2>/dev/null; do sleep 30; done
say "bridge: plate controls done; starting B1 (solve) and B2 (mesh, check, solve)"
( cd $ST/cases/bridge/B1 && openfoam ./Allrun > run.out 2>&1; echo $? > run.rc ) &
P1=$!
(
  cd $ST/cases/bridge/B2 || exit 1
  openfoam ./Allmesh > mesh.out 2>&1 || { echo "mesh failed" > run.rc; exit 1; }
  python3 ../../../scripts/mesh_quality_v2.py . --id B2 > mesh_quality.out 2>&1 || { echo "mesh_quality failed" > run.rc; exit 1; }
  grep -q '^flag *FAIL' mesh_quality.out && { echo "mesh FAIL" > run.rc; exit 1; }
  openfoam ./Allrun > run.out 2>&1; echo $? > run.rc
) &
P2=$!
wait $P1; say "B1: ended (rc $(cat $ST/cases/bridge/B1/run.rc 2>/dev/null))"
python3 $ST/scripts/mesh_quality_v2.py $ST/cases/bridge/B1 --id B1 --yplus > $ST/cases/bridge/B1/mesh_quality.out 2>&1
python3 $ST/scripts/check_case_v2.py $ST/cases/bridge/B1 --id B1 > $ST/cases/bridge/B1/checks.out 2>&1
say "B1: mesh $(grep '^flag ' $ST/cases/bridge/B1/mesh_quality.out | awk '{print $2}'), checks $(grep '^status' $ST/cases/bridge/B1/checks.out | awk '{print $2}')"
wait $P2; say "B2: ended ($(cat $ST/cases/bridge/B2/run.rc 2>/dev/null))"
if [ "$(cat $ST/cases/bridge/B2/run.rc 2>/dev/null)" = "0" ]; then
    python3 $ST/scripts/mesh_quality_v2.py $ST/cases/bridge/B2 --id B2 --yplus > $ST/cases/bridge/B2/mesh_quality.out 2>&1
    python3 $ST/scripts/check_case_v2.py $ST/cases/bridge/B2 --id B2 > $ST/cases/bridge/B2/checks.out 2>&1
    say "B2: mesh $(grep '^flag ' $ST/cases/bridge/B2/mesh_quality.out | awk '{print $2}'), checks $(grep '^status' $ST/cases/bridge/B2/checks.out | awk '{print $2}')"
fi
say "bridge: done; waiting for the user before the sweep"
rm -f $ST/logs/bridge.pid
