#!/bin/bash
# Bridge control B2b_zones (user 2026-11-21): B2b with rung 3e-size rotor zones (+-8 mm) and rung 3e's hubs.
# Same steps as the bridge cases (scripts/run_splits.sh): mesh_v2.py -> mesh_quality_v2.py -> Allrun -> --yplus -> check_case_v2.py
ROOT=$(cd "$(dirname "$0")/../../.." && pwd); cd "$ROOT" || exit 1
ST=studies/2026-11_geometry_sweep; c=B2b_zones; d=$ST/cases/bridge/$c
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a $ST/logs/run_log.md; }
say "$c: mesh (surface for 200 mL)"
python3 $ST/scripts/mesh_v2.py $d > $d/mesh_v2.out 2>&1; rc=$?
say "$c: $(tail -1 $d/mesh_v2.out) (rc $rc)"
[ $rc -eq 1 ] && { python3 $ST/scripts/errlog.py $c "meshing failed (mesh_v2.py rc 1)" --result stopped; exit 1; }
python3 $ST/scripts/mesh_quality_v2.py $d --id $c > $d/mesh_quality.out 2>&1
flag=$(grep '^flag ' $d/mesh_quality.out | awk '{print $2}')
say "$c: mesh $flag $(grep '^flag_reasons' $d/mesh_quality.out | cut -c26-)"
[ "$flag" = "FAIL" ] && { python3 $ST/scripts/errlog.py $c "mesh FAIL: $(grep '^flag_reasons' $d/mesh_quality.out | cut -c26-)" --result "not run"; exit 1; }
( cd $d && openfoam ./Allrun > run.out 2>&1 )
python3 $ST/scripts/mesh_quality_v2.py $d --id $c --yplus > $d/mesh_quality.out 2>&1
python3 $ST/scripts/check_case_v2.py $d --id $c > $d/checks.out 2>&1
say "$c: done, checks $(grep '^status' $d/checks.out | awk '{print $2}'), N_p total $(grep '^Np_total' $d/checks.out | awk '{print $2}')"
