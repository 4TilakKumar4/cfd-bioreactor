#!/bin/bash
# One candidate (GEOMETRY_SWEEP.md 3.4): MODE = 250 (250 mL, 441 rpm, steady run + mixing time) or 117 (117.5 mL,
# 441 rpm, lower impeller only, steady run). Usage: run_candidate.sh MODE ID THETA T W
ROOT=$(cd "$(dirname "$0")/../../.." && pwd); cd "$ROOT" || exit 1
ST=studies/2026-11_geometry_sweep
MODE=$1; ID=$2; TH=$3; T=$4; W=$5
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a $ST/logs/run_log.md; }
if [ "$MODE" = "250" ]; then C=$ST/cases/candidates/${ID}_250mL_441rpm; EXTRA="--fill-mL 250 --keep-writes"
else C=$ST/cases/candidates/${ID}_117mL_441rpm; EXTRA="--fill-mL 117.5 --no-upper --keep-writes"; fi
N=$(basename $C)
say "$N: build + mesh"
python3 $ST/scripts/build_case_v2.py --case $C --blades ear --theta $TH --t $T --w $W --rpm 441 --r-out 0.008 $EXTRA \
    --label "candidate $ID at ${MODE} mL, 441 rpm" > /dev/null || { python3 $ST/scripts/errlog.py $N "build failed"; say "$N: build failed"; exit 1; }
python3 $ST/scripts/mesh_v2.py $C --passes 4 > $C/mesh_v2.out 2>&1; RC=$?
say "$N: $(tail -1 $C/mesh_v2.out) (rc $RC)"
[ $RC -ne 0 ] && { python3 $ST/scripts/errlog.py $N "meshing / volume failed (mesh_v2.py rc $RC)"; exit 1; }
python3 $ST/scripts/mesh_quality_v2.py $C --id $N > $C/mesh_quality.out 2>&1
FLAG=$(grep '^flag ' $C/mesh_quality.out | awk '{print $2}')
say "$N: mesh $FLAG $(grep '^flag_reasons' $C/mesh_quality.out | cut -c26-)"
[ "$FLAG" = "FAIL" ] && { python3 $ST/scripts/errlog.py $N "mesh FAIL: $(grep '^flag_reasons' $C/mesh_quality.out | cut -c26-)" --result "not run"; exit 1; }
( cd $C && openfoam ./Allrun > run.out 2>&1 ) || { python3 $ST/scripts/errlog.py $N "Allrun failed"; say "$N: solve failed"; exit 1; }
python3 $ST/scripts/mesh_quality_v2.py $C --id $N --yplus > $C/mesh_quality.out 2>&1
python3 $ST/scripts/check_case_v2.py $C --id $N > $C/checks.out 2>&1
ST_=$(grep '^status' $C/checks.out | awk '{print $2}')
say "$N: steady done, checks $ST_, N_p total $(grep '^Np_total' $C/checks.out | awk '{print $2}')"
case "$ST_" in FAILED*) python3 $ST/scripts/errlog.py $N "checks failed: $(grep '^fails' $C/checks.out | cut -c30-)";; esac
if [ "$MODE" = "250" ]; then
    python3 $ST/scripts/mixing_v2.py setup $C --tend 15 > $C/mixing_setup.out 2>&1
    say "$N: tracer (frozen flow, Sc_t 0.7 / 0.9, 15 s)"
    python3 $ST/scripts/mixing_v2.py run $C > $C/mixing_run.out 2>&1 || { python3 $ST/scripts/errlog.py $N "tracer run failed"; say "$N: tracer failed"; exit 1; }
    python3 $ST/scripts/mixing_v2.py analyse $C > $C/mixing.out 2>&1
    say "$N: mixing done ($(python3 -c "import json;d=json.load(open('${C}_tracer/tracer.json'))['results'];print('theta95 CoV Sc_t 0.7:', round(d['C07']['theta95_volume_CoV'],2), 's; 0.9:', round(d['C09']['theta95_volume_CoV'],2), 's')" 2>/dev/null))"
fi
