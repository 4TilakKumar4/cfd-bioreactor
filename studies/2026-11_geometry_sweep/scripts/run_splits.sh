#!/bin/bash
# B2 decomposition (user 2026-11-20): B2 (rerun with the per-case surface for 200 mL), B2a (no tube), B2b (heights only),
# B2c (tube outlet at r = 15 mm), as four serial jobs side by side. Per case: mesh_v2.py (surface for 200 mL +-0.1 %)
# -> mesh_quality_v2.py (FAIL stops the case) -> Allrun -> mesh_quality_v2.py --yplus -> check_case_v2.py.
# Then STOP and report (no sweep).
ROOT=$(cd "$(dirname "$0")/../../.." && pwd); cd "$ROOT" || exit 1
ST=studies/2026-11_geometry_sweep
echo $$ > $ST/logs/splits.pid
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a $ST/logs/run_log.md; }
one() {
    c=$1; d=$ST/cases/bridge/$c
    say "$c: mesh (surface for 200 mL)"
    python3 $ST/scripts/mesh_v2.py $d > $d/mesh_v2.out 2>&1; rc=$?
    say "$c: $(tail -1 $d/mesh_v2.out) (rc $rc)"
    [ $rc -eq 1 ] && { python3 $ST/scripts/errlog.py $c "meshing failed (mesh_v2.py rc 1)" --result stopped; return; }
    python3 $ST/scripts/mesh_quality_v2.py $d --id $c > $d/mesh_quality.out 2>&1
    flag=$(grep '^flag ' $d/mesh_quality.out | awk '{print $2}')
    say "$c: mesh $flag $(grep '^flag_reasons' $d/mesh_quality.out | cut -c26-)"
    [ "$flag" = "FAIL" ] && { python3 $ST/scripts/errlog.py $c "mesh FAIL: $(grep '^flag_reasons' $d/mesh_quality.out | cut -c26-)" --result "not run"; return; }
    ( cd $d && openfoam ./Allrun > run.out 2>&1 )
    python3 $ST/scripts/mesh_quality_v2.py $d --id $c --yplus > $d/mesh_quality.out 2>&1
    python3 $ST/scripts/check_case_v2.py $d --id $c > $d/checks.out 2>&1
    say "$c: done, checks $(grep '^status' $d/checks.out | awk '{print $2}'), N_p total $(grep '^Np_total' $d/checks.out | awk '{print $2}')"
}
for c in B2 B2a B2b B2c; do one $c & done
wait
say "splits: done; waiting for the user (no sweep)"
rm -f $ST/logs/splits.pid
